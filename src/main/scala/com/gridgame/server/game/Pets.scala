package com.gridgame.server.game

import com.gridgame.common.model.{Pet, Player, Quest, Shop}
import com.gridgame.common.observability.{Attrs, Metrics}
import com.gridgame.common.protocol.{GoldAction, GoldPacket, PetChange, ShopRefusal}

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap

/**
 * The pets of a world that doesn't end (the MMO's: design/mmo.md, *Pets*; common/model `Pet`): small creatures a
 * town's shop sells that follow whoever bought them about the world, up to `Pet.MostAtOnce` (three) at once, each in
 * a place of their own. **Nothing to the game**: no `Player` of the registry, no cell, no blow; the server keeps
 * only who has which, and tells it. Where one walks is each client's to work out from where its owner walks.
 *
 *  - **A request to adopt one** (GOLD ADOPT, from `ChestRequests`) is judged against the server's own view: a pet
 *    there is, the player alive and standing by a keeper of a shop in this zone (as near as a talk, and the
 *    server's slack: `Shop.keeperNear`), the pet the one that keeper's shop sells (`Pet.soldBy`: each town's its
 *    own), the price the one they were shown (`Pet.Price`), a place free (`PETS_FULL` otherwise) and the gold in
 *    their purse. **The gold taken and the place taken are one step** (`Gold.payFor`, under the purse's lock, and
 *    inside it the pets' own, `petLock`: the order the two are always taken in), so two requests at once with the
 *    gold for one, or a place for one, adopt one. Adopted, the player is told their purse (GOLD PURSE, ADOPTED:
 *    what it cost, which pet, where the keeper stands), and they and everyone in sight of them the pets that follow
 *    them now (GOLD PETS, ADOPTED, naming the place). The journal says it, `gridgame.pets.adopted` counts it.
 *  - **A request to let one go** (GOLD LET_GO, naming the place): from anywhere, alive or dead; told as an adoption
 *    is (PETS, LET_GO). One of an empty place is answered with the pets as they stand all the same (a client that
 *    thought otherwise forgets); one of no place there is (`Pet.isPlace`) refused, nothing said, and journalled.
 *  - **Refused**, the player is told why (GOLD ADOPT_REFUSED, `ShopRefusal`), and so are the journal and
 *    `gridgame.validation.failed` (kind `pet`).
 *  - **Who sees them**: whoever is in sight of their owner, as who the owner is (`petsSaid`, which `Nearby` says with
 *    their join wherever it introduces them and says it again: design/mmo.md, *Told only what is near*); a change,
 *    to whoever is in sight and the owner wherever they are (`Nearby.tell`, GoldAction.PETS).
 *  - **Kept through a death; carried through a gate or a door** (`petsCarried` into `Carried.pets`, `petsArrive`,
 *    which tells the owner as they arrive: PETS, SYNC); forgotten with a player who leaves (`forgetPetsOf`): going in
 *    afresh, nobody has any (the owner's, as with a purse).
 *
 * No clock and nothing per tick: a look through the zone's people and two locks a request, and a map lookup each
 * time someone is introduced. A match that is no world takes no request and says nothing.
 */
trait Pets { this: GameInstance =>
  // Who has which pets: a pet's id a place, 0 for an empty one. An entry is never changed, only replaced, under
  // `petLock`, so a reader on any thread (the pass introducing someone) reads one whole without a lock
  private val pets = new ConcurrentHashMap[UUID, Array[Byte]]()
  private val petLock = new Object

  /** The pets following `id` (a pet's id a place, 0 for none), or null for none at all. Not to be changed. Allocates
    * nothing. */
  private[server] def petsOf(id: UUID): Array[Byte] = if (pets.isEmpty) null else pets.get(id)

  /** GOLD ADOPT or LET_GO, from `player`'s client. */
  private[game] def petRequest(player: Player, packet: GoldPacket): Unit = {
    // Pets are the world's: a match has none, and says nothing of them
    if (!persistent) return
    if (packet.getAction == GoldAction.LET_GO) letGoRequest(player, packet.getPlace)
    else adoptRequest(player, packet)
  }

  private def adoptRequest(player: Player, packet: GoldPacket): Unit = {
    val id = player.getId
    val pet = Pet.get(packet.getPet)
    def what: String = s"${if (pet != null) pet.name else s"pet ${packet.getPet}"} for ${packet.getPrice}"
    def refuse(why: Byte): Unit = {
      Metrics.validationFailed.add(1L, Attrs.VfPet)
      journal.refused(player, s"adoption refused (${ShopRefusal.nameOf(why)}): $what")
      try outbox.sendRaw(GoldPacket.adoptRefused(outbox.nextSeq(), id, packet.getPet, why).serialize(), true, player)
      catch { case _: Exception => }
    }
    if (pet == null) return refuse(ShopRefusal.NOT_SOLD)
    if (player.isDead) return refuse(ShopRefusal.DEAD)
    val at = player.getPosition
    val keeper = Shop.keeperNear(world, at.getX, at.getY, Quest.TalkSlackCells)
    if (keeper == null) return refuse(ShopRefusal.TOO_FAR)
    // Each town's shop sells its own
    if (Pet.soldBy(keeper.who) ne pet) return refuse(ShopRefusal.NOT_SOLD)
    if (packet.getPrice != Pet.Price) return refuse(ShopRefusal.PRICE)
    var place = -1
    var now: Array[Byte] = null
    val paid = payFor(player, Pet.Price, {
      petLock.synchronized {
        val had = pets.get(id)
        val free = if (had == null) 0 else Pet.freePlace(had)
        if (free < 0) false
        else {
          val next = if (had == null) Pet.none else had.clone()
          next(free) = pet.id
          pets.put(id, next)
          place = free; now = next
          true
        }
      }
    })(left => GoldPacket.adoptedPurse(outbox.nextSeq(), id, left, Pet.Price, pet.id, keeper.x, keeper.y))
    if (paid == Gold.Paid) {
      tellPets(player, now, PetChange.ADOPTED, place, pet.id)
      journal.note(player, s"adopted a ${pet.name} for ${Pet.Price} gold from ${keeper.who.name}, into place $place")
      Metrics.petsAdopted.add(1L)
    } else refuse(if (paid == Gold.Poor) ShopRefusal.POOR else ShopRefusal.PETS_FULL)
  }

  private def letGoRequest(player: Player, place: Int): Unit = {
    val id = player.getId
    if (!Pet.isPlace(place)) {
      Metrics.validationFailed.add(1L, Attrs.VfPet)
      journal.refused(player, s"letting a pet go refused: no place $place")
      return
    }
    var was: Byte = 0
    val now = petLock.synchronized {
      val had = pets.get(id)
      if (had == null || had(place) == 0) had
      else {
        was = had(place)
        val next = had.clone()
        next(place) = 0
        if (Pet.count(next) == 0) pets.remove(id) else pets.put(id, next)
        next
      }
    }
    if (was != 0) {
      val pet = Pet.get(was)
      journal.note(player, s"let their ${if (pet != null) pet.name else s"pet $was"} in place $place go")
      tellPets(player, now, PetChange.LET_GO, place, was)
    } else {
      // Nobody there: the pets as they stand, so a client that thought otherwise forgets, to them alone
      try outbox.sendRaw(petsPacket(player, now, PetChange.SYNC, place, 0).serialize(), true, player)
      catch { case _: Exception => }
    }
  }

  /** The pets following `player` as `places` says (null: none), what changed of them, to whoever is in sight of
    * them and to them wherever they are (Nearby.tell: GoldAction.PETS). */
  private def tellPets(player: Player, places: Array[Byte], change: Byte, place: Int, pet: Byte): Unit =
    broadcastToInstance(petsPacket(player, places, change, place, pet))

  private def petsPacket(player: Player, places: Array[Byte], change: Byte, place: Int, pet: Byte): GoldPacket = {
    val at = player.getPosition
    GoldPacket.pets(outbox.nextSeq(), player.getId, Pet.pack(places), change, place, pet, at.getX, at.getY)
  }

  /** Who `player`'s pets are, as whoever they come into sight of is told it (Nearby, beside their join), or null for
    * someone with none: a SYNC, numbered now. */
  private[server] def petsSaid(player: Player): Array[Byte] = {
    val places = petsOf(player.getId)
    if (places == null) null else petsPacket(player, places, PetChange.SYNC, 0, 0).serialize()
  }

  /** The pets following `id` as they go through a gate or a door with them (Carried.pets): a place each, or none. */
  private[game] def petsCarried(id: UUID): Seq[Byte] = {
    val places = petsOf(id)
    if (places == null) Nil else places.toSeq
  }

  /** `player` has arrived carrying `carried` pets (a gate, a door: Carried.pets), made good (Pet.cleaned): theirs
    * here as they were there, before anyone is told who they are. */
  private[game] def petsArrive(player: Player, carried: Seq[Byte]): Unit = {
    if (!persistent || carried == null || carried.isEmpty) return
    val places = Pet.cleaned(carried)
    if (Pet.count(places) > 0) pets.put(player.getId, places)
  }

  /** `player`, arrived through a gate or a door, told what follows them here (a SYNC, nobody too: what their client
    * kept through the crossing is set by it), and whoever is in sight of them too. */
  private[game] def tellPetsOnArrival(player: Player): Unit = {
    if (!persistent) return
    val places = petsOf(player.getId)
    if (places != null) tellPets(player, places, PetChange.SYNC, 0, 0)
    else try outbox.sendRaw(petsPacket(player, null, PetChange.SYNC, 0, 0).serialize(), true, player)
    catch { case _: Exception => }
  }

  /** `id` is out of this world (they left, or crossed out carrying their pets): forgotten here. */
  private[game] def forgetPetsOf(id: UUID): Unit = if (!pets.isEmpty) pets.remove(id)

  /** Everyone's, as the world stops. */
  private[game] def forgetPets(): Unit = pets.clear()

  /** Give `id` these pets, with no gold and no shop: the world's own bots, who come in with what a player of theirs
    * might have bought (server/bots WorldBots), and the tests. Nobody is told: whoever they come into sight of is. */
  private[server] def givePets(id: UUID, places: Seq[Byte]): Unit = {
    if (!persistent) return
    val made = Pet.cleaned(places)
    petLock.synchronized { if (Pet.count(made) > 0) pets.put(id, made) else pets.remove(id) }
  }
}
