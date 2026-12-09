package com.gridgame.client.game

import com.gridgame.client.audio.AudioManager
import com.gridgame.client.i18n.I18n
import com.gridgame.common.model.{Pet, PetDef}
import com.gridgame.common.protocol.{GoldAction, GoldPacket, PetChange, ShopRefusal}

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap

/**
 * The pets of the MMO's world (design/mmo.md, *Pets*), as our zone's server says, and nothing else: ours, and those
 * that follow whoever else is in our sight. Where each walks is the renderer's (render `PetFollow`), from where its
 * owner is drawn; here is only who has which.
 *
 *  - **`ourPets`** are ours, a pet's id a place (`Pet.MostAtOnce` places, 0 for an empty one), as the server last
 *    said (GOLD PETS about us, which it says to us wherever we are), replaced whole as they change so a frame reads
 *    one set. Kept through a crossing, the next zone saying them again (a SYNC); forgotten with the match: the world
 *    gone into afresh has none.
 *  - **Everyone else's** are theirs as the server said with who they are (a PETS beside their join, again now and
 *    then, and as they change) (`petsOf`); forgotten with the zone.
 *  - **`petAdopted`** is the last pet seen adopted, ours or anyone's in sight: whose, which place, when (the
 *    renderer's burst of hearts, once).
 *  - **Asking**: `adoptPet`, a GOLD ADOPT for the pet the shop we stand by sells (`Pet.soldBy`) at its price,
 *    nothing sent without the gold, with every place taken, or by no keeper of one, the HUD saying why; `letGoPet`,
 *    a GOLD LET_GO naming a place. The purse's word (a PURSE that ADOPTED) says what it cost and is heard as coins;
 *    the pets' word (a PETS) changes what follows us.
 */
trait Pets { this: GameClient =>
  /** Our pets, a pet's id a place: as the server last said. Never changed: replaced. */
  @volatile var ourPets: Array[Byte] = Pet.none

  // Everyone else's in our sight, by their id, as last said. Each array never changed: replaced
  private val othersPets = new ConcurrentHashMap[UUID, Array[Byte]]()

  /** The last pet seen adopted, ours or anyone's, or null. */
  @volatile var petAdopted: Pets.Adoption = _

  /** A count that moves with every change of ours: the card's words follow it. */
  @volatile var petsVersion: Int = 0

  /** The pets following `id` (us too), or null for none. Allocates nothing. */
  def petsOf(id: UUID): Array[Byte] =
    if (id == null) null
    else if (id.equals(localPlayerId)) { val p = ourPets; if (Pet.count(p) > 0) p else null }
    else if (othersPets.isEmpty) null
    else othersPets.get(id)

  /** Everyone else's pets in our sight, by their id (each array never changed: replaced): for the renderer to walk
    * them, without making anything. Not to be changed. */
  def othersWithPets: java.util.Map[UUID, Array[Byte]] = othersPets

  /** How many pets follow us. */
  def petCount: Int = Pet.count(ourPets)

  /** Whether every place is taken. */
  def petsFull: Boolean = petCount >= Pet.MostAtOnce

  /** The pet the shop we stand by sells, or null (by no keeper of a shop). */
  def petForSale: PetDef = {
    val keeper = shopkeeperInReach
    if (keeper == null) null else Pet.soldBy(keeper.who)
  }

  /** GOLD PETS and ADOPT_REFUSED, from our zone's server. */
  private[game] def handlePets(packet: GoldPacket): Unit = {
    val now = System.currentTimeMillis()
    packet.getAction match {
      case GoldAction.PETS =>
        val whose = packet.getPlayerId
        val places = Pet.unpack(packet.getPets)
        val change = packet.getWord
        if (whose.equals(localPlayerId)) {
          ourPets = places
          petsVersion += 1
          if (change == PetChange.ADOPTED) petAdopted = new Pets.Adoption(whose, packet.getPlace, now)
          else if (change == PetChange.LET_GO) {
            val pet = Pet.get(packet.getPet)
            goldNotice = new Gold.Notice(Gold.PetLetGo, 0, if (pet != null) I18n.petName(pet) else null, now)
          }
        } else {
          if (Pet.count(places) == 0) othersPets.remove(whose) else othersPets.put(whose, places)
          if (change == PetChange.ADOPTED) petAdopted = new Pets.Adoption(whose, packet.getPlace, now)
        }
      case GoldAction.ADOPT_REFUSED =>
        if (!packet.getPlayerId.equals(localPlayerId)) return
        val pet = Pet.get(packet.getPet)
        val name = if (pet != null) I18n.petName(pet) else null
        packet.getWord match {
          case ShopRefusal.POOR => goldNotice = new Gold.Notice(Gold.PetPoor, Pet.Price, name, now)
          case ShopRefusal.PETS_FULL => goldNotice = new Gold.Notice(Gold.PetsFull, Pet.MostAtOnce, name, now)
          case ShopRefusal.TOO_FAR => goldNotice = new Gold.Notice(Gold.NotByAKeeper, 0, null, now)
          case ShopRefusal.NOT_SOLD => goldNotice = new Gold.Notice(Gold.PetNotSoldHere, 0, name, now)
          case ShopRefusal.PRICE => goldNotice = new Gold.Notice(Gold.PriceChanged, 0, null, now)
          case _ => // dead: nothing the player could mend
        }
      case _ =>
    }
  }

  /** A PURSE that ADOPTED: what it cost, and which pet (the pet itself comes in a PETS). */
  private[game] def heardAdopted(cost: Int, pet: Byte, now: Long): Unit = {
    val p = Pet.get(pet)
    goldNotice = new Gold.Notice(Gold.Adopted, cost, if (p != null) I18n.petName(p) else null, now)
    AudioManager.playCoins()
  }

  /**
   * Ask the shopkeeper we stand by for `pet`, at its price (Pet.Price): whether there was a keeper to ask. Without
   * the gold, with every place taken, or for a pet this shop doesn't sell, nothing is sent and the HUD says why: the
   * server would say the same.
   */
  def adoptPet(pet: PetDef): Boolean = {
    if (pet == null || localPlayerId == null || shopkeeperInReach == null) return false
    val now = System.currentTimeMillis()
    val name = I18n.petName(pet)
    if (petForSale ne pet) goldNotice = new Gold.Notice(Gold.PetNotSoldHere, 0, name, now)
    else if (petsFull) goldNotice = new Gold.Notice(Gold.PetsFull, Pet.MostAtOnce, name, now)
    else if (gold < Pet.Price) goldNotice = new Gold.Notice(Gold.PetPoor, Pet.Price, name, now)
    else send(GoldPacket.adopt(sequenceNumber.getAndIncrement(), localPlayerId, pet.id, Pet.Price))
    true
  }

  /** Let the pet in `place` go: whether there was one there to let go. */
  def letGoPet(place: Int): Boolean = {
    if (!Pet.isPlace(place) || localPlayerId == null || ourPets(place) == 0) return false
    send(GoldPacket.letGo(sequenceNumber.getAndIncrement(), localPlayerId, place))
    true
  }

  /** Have these pets as ours, with no server: the dev tools' scenes and the tests. */
  def holdPets(places: Array[Byte]): Unit = { ourPets = Pet.cleaned(places.toSeq); petsVersion += 1 }

  /** Have `id` followed by these pets, with no server: the dev tools' scenes and the tests. */
  def holdPetsOf(id: UUID, places: Array[Byte]): Unit = {
    val made = Pet.cleaned(places.toSeq)
    if (Pet.count(made) == 0) othersPets.remove(id) else othersPets.put(id, made)
  }

  /** Everyone else's: the zone's, at a crossing's cut (ours are kept: the next zone says them again). */
  private[game] def forgetOthersPets(): Unit = { othersPets.clear(); petAdopted = null }

  /** All of them: a new match, or the world gone into afresh. */
  private[game] def forgetPets(): Unit = {
    ourPets = Pet.none
    petsVersion += 1
    forgetOthersPets()
  }
}

object Pets {
  /** A pet seen adopted: whose (us too), into which place, when (System.currentTimeMillis). */
  final class Adoption(val owner: UUID, val place: Int, val atMs: Long)
}
