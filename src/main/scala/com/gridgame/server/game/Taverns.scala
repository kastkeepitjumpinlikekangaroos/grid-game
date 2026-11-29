package com.gridgame.server.game

import com.gridgame.common.GameClock
import com.gridgame.common.model.{Player, Quest, Tavern}
import com.gridgame.common.observability.{Attrs, Metrics}
import com.gridgame.common.protocol.{GoldPacket, ShopRefusal}

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap

/**
 * The taverns of a world that doesn't end (the MMO's: design/mmo.md, *Taverns*). A town's tavern is the
 * inside of its building, and its barkeep stands behind its bar: one of the inside's map's people who keeps
 * the tavern (`NpcDef.keepsTavern`), who pours a beer for a little gold, drunk there and then (common/model
 * `Tavern`: what, for how much, and how drunk it makes whoever drinks it and for how long).
 *
 *  - **A request to be poured one** (GOLD DRINK, from `ChestRequests`) is judged against the server's own
 *    view, never the client's: a drink a tavern pours, the player alive and standing by a barkeep in this zone
 *    (as near as a talk, `Quest.TalkCells`, and the server's slack for where it has them), the price the one
 *    they were shown, fewer than `Tavern.MostDrinks` in them already and the gold in their purse.
 *  - **Poured**: the gold taken and the drink drunk as one step, under the purse's lock (`Gold.payFor`), the
 *    drink put in them under their own entry's (`pour`): two requests at once with the gold for one, or room
 *    for one more, pour one. The player is told by TCP: their purse (GOLD PURSE, DRANK: what it cost, which
 *    drink, where the barkeep stands, how long they are drunk for now); and everyone in sight sees it drunk
 *    (GOLD DRANK, which the drinker hears wherever they are), and is told how drunk they are as that changes
 *    (`tellDrunk`). The journal says what was drunk, and `gridgame.drinks.poured` counts it.
 *  - **Refused**, the player is told why (GOLD DRINK_REFUSED, `ShopRefusal`: HAD_ENOUGH among them), and so
 *    are the journal and `gridgame.validation.failed` (kind `tavern`).
 *
 * **How drunk everyone is** is a time each, when they are sober again (`drinkers`): told in every
 * PLAYER_UPDATE about them as a level (`drunkLevel`, two bits of its effect flags 2: `PlayerSync.playerFlags2`),
 * and, as the level changes, said to everyone in sight and to them by TCP (`tellDrunk`, as a town's wanting
 * them is). It wears off on the player tick (`wearOff`, every 200ms, which looks at nobody while nobody has
 * drunk); a death takes all of it away (`soberUp`, from `Lives.recordKill`); it is carried through a gate or a
 * door (`drunkMsLeft` into `Carried.drunkMs`, and `drunkArrives`) and forgotten with a player who leaves
 * (`forgetDrinksOf`). Nothing else in the game reads it: drunk is something to see, never a rule.
 *
 * No clock of its own, and nothing per tick but a look at whoever has drink in them. A match that is no world
 * takes no request and says nothing.
 */
trait Taverns { this: GameInstance =>
  // Whoever has drink in them: when they are sober again (GameClock), and the level everyone was last told.
  // An entry is changed only by replacing it, under the map's own lock for its key (compute), so a drink
  // poured and the same drinker's wearing off on the player tick never lose each other's change
  private val drinkers = new ConcurrentHashMap[UUID, Taverns.Drinking]()

  /** How drunk `id` is now (`Tavern`'s level, 0 sober): what every PLAYER_UPDATE about them says. Allocates
    * nothing: asked of every update the world builds. */
  private[server] def drunkLevel(id: UUID): Int = {
    if (drinkers.isEmpty) return Tavern.Sober
    val d = drinkers.get(id)
    if (d == null) Tavern.Sober else Tavern.levelOf(d.soberAt - GameClock.now())
  }

  /** How long `id` is drunk for yet, in ms (0: sober): what they carry through a gate or a door. */
  private[server] def drunkMsLeft(id: UUID): Long = {
    if (drinkers.isEmpty) return 0L
    val d = drinkers.get(id)
    if (d == null) 0L else Math.max(0L, d.soberAt - GameClock.now())
  }

  private[game] def drinkRequest(player: Player, packet: GoldPacket): Unit = {
    // Taverns are the world's: a match has none, and says nothing of them
    if (!persistent) return
    val id = player.getId
    val drink = Tavern.drinkOf(packet.getItem)
    def what: String = s"${if (drink != null) drink.name else s"drink ${packet.getItem}"} for ${packet.getPrice}"
    def refuse(why: Byte): Unit = {
      Metrics.validationFailed.add(1L, Attrs.VfTavern)
      journal.refused(player, s"drink refused (${ShopRefusal.nameOf(why)}): $what")
      try outbox.sendRaw(GoldPacket.drinkRefused(outbox.nextSeq(), id, packet.getItem, why).serialize(), true, player)
      catch { case _: Exception => }
    }
    if (drink == null) return refuse(ShopRefusal.NOT_SOLD)
    if (player.isDead) return refuse(ShopRefusal.DEAD)
    val at = player.getPosition
    val barkeep = Tavern.barkeepNear(world, at.getX, at.getY, Quest.TalkSlackCells)
    if (barkeep == null) return refuse(ShopRefusal.TOO_FAR)
    if (packet.getPrice != drink.price) return refuse(ShopRefusal.PRICE)
    // Had enough, they are told so whatever is in their purse (pour asks again, as one step with the paying)
    if (!Tavern.mayPour(drunkMsLeft(id))) return refuse(ShopRefusal.HAD_ENOUGH)
    var drunkMs = -1L
    val paid = payFor(player, drink.price, { drunkMs = pour(id, GameClock.now()); drunkMs > 0L }) { left =>
      GoldPacket.drankPurse(outbox.nextSeq(), id, left, drink.price, drink.id, barkeep.x, barkeep.y, Taverns.onTheWire(drunkMs))
    }
    if (paid == Gold.Paid) {
      // Everyone in sight sees it drunk (Nearby: the drinker too, wherever they are), and how drunk it leaves them
      broadcastToInstance(GoldPacket.drank(outbox.nextSeq(), id, drink.id, at.getX, at.getY, Tavern.levelOf(drunkMs),
        Taverns.onTheWire(drunkMs)))
      tellDrunk(player)
      journal.note(player, s"drank a ${drink.name} for ${drink.price} gold from ${barkeep.who.name}: " +
        s"${Tavern.drinksIn(drunkMs)} in them, ${drunkMs / 1000}s of it")
      Metrics.drinksPoured.add(1L)
    } else refuse(if (paid == Gold.Poor) ShopRefusal.POOR else ShopRefusal.HAD_ENOUGH)
  }

  /** One more drink in `id` at `now`: how long they are drunk for now, or -1 if they have had enough
    * (`Tavern.mayPour`) and none was poured. One step under the map's lock for them. */
  private def pour(id: UUID, now: Long): Long = {
    var left = -1L
    drinkers.compute(id, (_, d) => {
      val soberAt = if (d == null) 0L else d.soberAt
      if (!Tavern.mayPour(soberAt - now)) d
      else {
        val after = Tavern.soberAfterOneMore(soberAt, now)
        left = after - now
        new Taverns.Drinking(after, if (d == null) Tavern.Sober else d.told)
      }
    })
    left
  }

  /**
   * How drunk `player` is may have changed (a drink poured, worn off, carried in): if it isn't what everyone
   * was last told, everyone in sight is told how they are now, and they themselves by TCP, which a datagram
   * lost would leave them not knowing.
   */
  private def tellDrunk(player: Player): Unit = {
    val id = player.getId
    val now = GameClock.now()
    var changed = false
    drinkers.computeIfPresent(id, (_, d) => {
      val level = Tavern.levelOf(d.soberAt - now)
      if (level == d.told) d
      else {
        changed = true
        if (level == Tavern.Sober) null else new Taverns.Drinking(d.soberAt, level)
      }
    })
    if (changed) tellState(player)
  }

  private def tellState(player: Player): Unit = {
    broadcastToInstance(stateUpdate(player))
    if (player.getTcpChannel != null) sendStateToPlayer(player)
  }

  /** Drink wears off: whoever is less drunk than everyone was told is said again, and whoever is sober
    * forgotten. On the player tick (Vitals), every 200ms; nothing while nobody has drunk. */
  private[game] def wearOff(): Unit = {
    if (drinkers.isEmpty) return
    val now = GameClock.now()
    val it = drinkers.entrySet().iterator()
    while (it.hasNext) {
      val e = it.next()
      val d = e.getValue
      if (Tavern.levelOf(d.soberAt - now) != d.told) {
        val p = registry.get(e.getKey)
        if (p != null) tellDrunk(p) else drinkers.remove(e.getKey, d)
      }
    }
  }

  /** `id` has died: whatever was in them is gone (design/mmo.md, *Taverns*). Nothing is said: the next life's
    * first word on them (the respawn's) is sober. */
  private[game] def soberUp(id: UUID): Unit = if (!drinkers.isEmpty) drinkers.remove(id)

  /** `player` has arrived carrying `drunkMs` of drink in them (a gate, a door: Carried.drunkMs): in them here
    * as it was there, and everyone in sight told how drunk they are. */
  private[game] def drunkArrives(player: Player, drunkMs: Long): Unit = {
    if (!persistent || drunkMs <= 0L) return
    val ms = Math.min(drunkMs, Tavern.MostDrinks * Tavern.MsPerDrink)
    drinkers.put(player.getId, new Taverns.Drinking(GameClock.now() + ms, Tavern.Sober))
    tellDrunk(player)
  }

  /** `id` is out of this world (they left, or crossed out carrying their drink): forgotten here. */
  private[game] def forgetDrinksOf(id: UUID): Unit = if (!drinkers.isEmpty) drinkers.remove(id)

  /** Everyone's, as the world stops. */
  private[game] def forgetDrinks(): Unit = drinkers.clear()
}

object Taverns {
  /** Someone with drink in them: when they are sober again (GameClock), and the level everyone was last told
    * (Tavern's). Never changed: replaced. */
  private[game] final class Drinking(val soberAt: Long, val told: Int)

  /** How long someone is drunk for, as the wire carries it: a non-negative Int (a GOLD's [40-43]). */
  private[game] def onTheWire(ms: Long): Int = Math.max(0L, Math.min(Int.MaxValue.toLong, ms)).toInt
}
