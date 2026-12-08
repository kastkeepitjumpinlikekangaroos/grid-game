package com.gridgame.server.game

import com.gridgame.common.GameClock
import com.gridgame.common.model.{Player, TeamAssignment, WorldBot, Gold => Coin}
import com.gridgame.common.protocol.{GoldPacket, GoldSource}

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.atomic.AtomicInteger

/** Gold lying on the ground of a world: its number there, the cell it lies on, how much, and when
  * it fell (GameClock). */
private[server] final class GoldPile(val id: Int, val x: Int, val y: Int, val amount: Int, val fellAt: Long)

/**
 * The gold of a world that doesn't end (the MMO's zones: design/mmo.md, *Gold*). Each player of the
 * world has a purse here from their arrival until they go: empty at the hub, or what they carried
 * through a gate (`Carried.gold`). It is spent at a town's shop (`Shops`: design/mmo.md, *Shops*), and is
 * gone with the visit.
 *
 *  - **A mob drops its gold on the ground as it dies**, where it fell (`Lives.mobKilled` ->
 *    `dropGold`): what its kind is worth (common/model `Gold.droppedBy`: more the harder it is to
 *    kill), whoever killed it and however.
 *  - **Whoever dies drops all they carry**, where they fell (`Lives.recordKill` -> `spillGold`):
 *    their purse is empty, and they are told so. The world's own bots too (WorldBot: they carry a
 *    purse as a player does); no lobby's bot or mob carries one.
 *  - **Gold on the ground is whoever's walks over it first** (`tickGold`, as the projectile tick
 *    ends): the nearest living player within `Gold.PickupCells` of it, once it has lain
 *    `Gold.SettleMs`, the world's own bots among them. Nobody's mob and no lobby's bot takes any. It
 *    is gone, taken by nobody, once it has lain `Gold.LiesMs`, or when `Gold.MostPiles` lie in the
 *    zone and more falls.
 *  - **A quest pays as it is handed in** (`Quests.questRequest`: `QuestDef.reward`), and **the
 *    zone's chest holds a hoard** for whoever opens it (`Chests`): both straight into the purse.
 *  - **It is spent at a town's shop** (`Shops`, through `pay`): what is bought given and the gold taken
 *    as one step under the purse's lock.
 *
 * A purse is told to its player alone, by TCP (GOLD PURSE: all they have, what was just earned or
 * dropped, from what and where), and an arrival what they have, so a client's count is the server's.
 * It changes and is said under its own lock, the tick's thread and a request's alike, so what a
 * player is sent about their gold is in the order things happened. Gold on the ground is told to
 * whoever is in sight of it, as an item is (GOLD PILE as it falls and as it comes into sight, TAKEN
 * as it goes: `Nearby`).
 */
trait Gold { this: GameInstance =>
  // Each player's gold, while they are in this world: made as they arrive or first earn any
  private val purses = new ConcurrentHashMap[UUID, Gold.Purse]()
  // The gold lying on the ground, by its number
  private val piles = new ConcurrentHashMap[Integer, GoldPile]()
  private val nextPile = new AtomicInteger(1)

  private def purseOf(playerId: UUID): Gold.Purse = {
    var purse = purses.get(playerId)
    if (purse == null) {
      val made = new Gold.Purse
      val had = purses.putIfAbsent(playerId, made)
      purse = if (had != null) had else made
    }
    purse
  }

  /** How much gold `playerId` has in this world. */
  def goldOf(playerId: UUID): Int = {
    val purse = purses.get(playerId)
    if (purse == null) 0 else purse.synchronized(purse.gold)
  }

  /** Does `id` carry gold: a player, or one of the world's own bots (WorldBot), and no mob or lobby's
    * bot? Allocates nothing: the tick asks it of whoever is nearest a pile. */
  private def carriesGold(id: UUID): Boolean = !TeamAssignment.isBot(id) || WorldBot.is(id)

  /** One of the world's own bots has earned `amount` (a quest it acted out, handed in where (x, y) is,
    * or what it came into the world carrying): into its purse, as a player's pay is (`earn`), for
    * whoever kills it to find on the ground (server/bots WorldBots). */
  private[server] def botEarns(bot: Player, amount: Int, x: Int, y: Int): Unit =
    if (bot != null && WorldBot.is(bot.getId)) earn(bot, amount, GoldSource.QUEST, x, y)

  /** What `playerId` takes of gold through a gate: all of it. */
  private[game] def goldCarried(playerId: UUID): Int = goldOf(playerId)

  /** `player` has arrived: their gold is what they `carried` (none, at the hub afresh), and their
    * client is told so. */
  private[game] def goldArrives(player: Player, carried: Int): Unit = {
    val purse = purseOf(player.getId)
    purse.synchronized {
      purse.gold = Math.max(0, Math.min(Coin.Most, carried))
      val at = player.getPosition
      tellPurse(player, purse.gold, 0, GoldSource.SYNC, at.getX, at.getY)
    }
  }

  /** `playerId` is out of this world (they left, or crossed out carrying their gold): forgotten here. */
  private[game] def forgetGoldOf(playerId: UUID): Unit = purses.remove(playerId)

  /** Everyone's, and what lay on the ground, as the world stops. */
  private[game] def forgetGold(): Unit = {
    purses.clear()
    piles.clear()
  }

  private def tellPurse(player: Player, total: Int, amount: Int, source: Byte, x: Int, y: Int): Unit =
    try outbox.sendRaw(GoldPacket.purse(outbox.nextSeq(), player.getId, total, amount, source, x, y).serialize(), true, player)
    catch { case _: Exception => }

  /**
   * `player` has earned `amount` of gold from `source` (GoldSource) at (x, y), where the gold lay,
   * the quest's giver stands or the chest stood: into their purse, and their client told. Only in a
   * world that doesn't end, and only for someone in it.
   */
  private[game] def earn(player: Player, amount: Int, source: Byte, x: Int, y: Int): Unit = {
    if (!persistent || player == null || amount <= 0) return
    val purse = purseOf(player.getId)
    // The change and its word under the purse's own lock: told outside it, gold picked up on the
    // tick's thread between a quest's payment and its word could be said first, and the client
    // left showing the smaller sum
    purse.synchronized {
      purse.gold = Coin.plus(purse.gold, amount)
      tellPurse(player, purse.gold, amount, source, x, y)
    }
  }

  /**
   * `player` pays `price` for what `give` hands them (an item into their inventory: true, or false with no
   * room for it), bought from whoever sells it standing at (x, y) (`item`, its ItemType id, is what the
   * word says was bought: design/mmo.md, *Shops*). Under the purse's own lock, so whether the gold is
   * there, the giving and the taking of it are one step, and the word to the player (a PURSE that SPENT)
   * goes in its order with every other change of their purse. What came of it: [[Gold.Paid]],
   * [[Gold.Poor]] (not enough gold: nothing given) or [[Gold.NoRoom]] (`give` gave nothing: nothing
   * taken). Only in a world that doesn't end.
   */
  private[game] def pay(player: Player, price: Int, item: Byte, x: Int, y: Int)(give: => Boolean): Byte =
    payFor(player, price, give)(left => GoldPacket.spent(outbox.nextSeq(), player.getId, left, price, item, x, y))

  /**
   * [[pay]]'s step, whatever is paid for: `give` asked once the gold is there, and if it gave, the price
   * taken and the player told the PURSE `word` makes of all they have left (a drink's, which says how drunk it
   * left them: `Taverns`). The same lock, the same answers.
   */
  private[game] def payFor(player: Player, price: Int, give: => Boolean)(word: Int => GoldPacket): Byte = {
    if (!persistent || player == null || price < 0) return Gold.Poor
    val purse = purseOf(player.getId)
    purse.synchronized {
      if (purse.gold < price) Gold.Poor
      else if (!give) Gold.NoRoom
      else {
        purse.gold -= price
        try outbox.sendRaw(word(purse.gold).serialize(), true, player)
        catch { case _: Exception => }
        Gold.Paid
      }
    }
  }

  // ── Gold on the ground ─────────────────────────────────────────────────

  /** The gold lying on the ground, as it stands (the tests', and what an arrival is sent). */
  private[server] def goldLying: Seq[GoldPile] = {
    val out = Seq.newBuilder[GoldPile]
    val it = piles.values().iterator()
    while (it.hasNext) out += it.next()
    out.result().sortBy(_.id)
  }

  /** Visit every pile on the ground without building a collection (Nearby, and the world's own bots
    * looking for what lies near them: server/bots WorldBots). */
  private[server] def forEachGoldPile(fn: GoldPile => Unit): Unit = {
    if (piles.isEmpty) return
    val it = piles.values().iterator()
    while (it.hasNext) fn(it.next())
  }

  private def pilePacket(p: GoldPile, now: Long): GoldPacket =
    GoldPacket.pile(outbox.nextSeq(), p.id, p.x, p.y, p.amount, now - p.fellAt)

  /** A pile as whoever comes into sight of it is told it (Nearby). */
  private[game] def goldPilePacket(p: GoldPile): GoldPacket = pilePacket(p, GameClock.now())

  /** What lies on the ground, to a player of a world where everyone is told everything (a rejoin). */
  private[game] def sendGoldLyingTo(player: Player): Unit = {
    val now = GameClock.now()
    forEachGoldPile(p => try outbox.sendRaw(pilePacket(p, now).serialize(), true, player) catch { case _: Exception => })
  }

  /** The mob `mob` has died: what its kind drops lies where it fell, for whoever takes it. */
  private[game] def dropGold(mob: Player): Unit = {
    if (!persistent || mob == null) return
    val worth = Coin.droppedBy(mob.getCharacterId)
    if (worth <= 0) return
    val fell = mob.getPosition
    layGold(fell.getX, fell.getY, worth)
  }

  /**
   * `victim` has died: all the gold they carried lies where they fell, their purse is empty, and
   * their client is told what they dropped. Nothing for someone who carried none.
   */
  private[game] def spillGold(victim: Player): Unit = {
    if (!persistent || victim == null || !carriesGold(victim.getId)) return
    // Killed on their way out through a gate or a door (a shot landing in the moment between the step onto its pad
    // and their going): their purse went with them as they stepped onto it, and spilled here as well it was twice
    if (victim.isCrossing) return
    val purse = purses.get(victim.getId)
    if (purse == null) return
    val fell = victim.getPosition
    val dropped = purse.synchronized {
      val had = purse.gold
      if (had > 0) {
        purse.gold = 0
        tellPurse(victim, 0, had, GoldSource.DROPPED, fell.getX, fell.getY)
      }
      had
    }
    if (dropped > 0) {
      val pile = layGold(fell.getX, fell.getY, dropped)
      journal.note(victim, s"dropped $dropped gold at (${pile.x},${pile.y})")
    }
  }

  /**
   * `amount` of gold on the ground at (x, y), or on the open cell nearest it: told to whoever is in
   * sight, and only then there to be taken (as an item's SPAWN goes out before it can be picked up:
   * ItemManager). One more than `Gold.MostPiles`, and the pile that has lain longest goes.
   */
  private[server] def layGold(x: Int, y: Int, amount: Int): GoldPile = {
    val at = openNear(x, y)
    val now = GameClock.now()
    val pile = new GoldPile(nextPile.getAndIncrement() & 0x7FFFFFFF, at._1, at._2, amount, now)
    broadcastToInstance(pilePacket(pile, now))
    piles.put(pile.id, pile)
    if (piles.size() > Coin.MostPiles) {
      var oldest: GoldPile = null
      val it = piles.values().iterator()
      while (it.hasNext) { val p = it.next(); if (oldest == null || p.fellAt < oldest.fellAt || (p.fellAt == oldest.fellAt && p.id < oldest.id)) oldest = p }
      if (oldest != null && (oldest ne pile)) goldGone(oldest, null)
    }
    pile
  }

  /** (x, y), or the cell nearest it anyone can stand on (whoever dropped it may have died over water, a
    * dash's length from the bank): within three cells, else where it fell. */
  private def openNear(x: Int, y: Int): (Int, Int) = {
    val w = world
    if (w == null || w.isWalkable(x, y)) return (x, y)
    var r = 1
    while (r <= 3) {
      var dy = -r
      while (dy <= r) {
        var dx = -r
        while (dx <= r) {
          if (Math.max(Math.abs(dx), Math.abs(dy)) == r && w.isWalkable(x + dx, y + dy)) return (x + dx, y + dy)
          dx += 1
        }
        dy += 1
      }
      r += 1
    }
    (x, y)
  }

  /** A pile is off the ground, taken by `by` (null: by nobody, it lay too long): whether it was
    * still there to go. Everyone in sight is told, and whoever took it has it. */
  private def goldGone(pile: GoldPile, by: Player): Boolean = {
    if (!piles.remove(Integer.valueOf(pile.id), pile)) return false
    broadcastToInstance(GoldPacket.taken(outbox.nextSeq(), if (by != null) by.getId else null, pile.id, pile.x, pile.y, pile.amount))
    if (by != null) earn(by, pile.amount, GoldSource.GROUND, pile.x, pile.y)
    true
  }

  // Who is nearest the pile being looked at, among those who may take it: one object for every
  // pile of every tick, so the look allocates nothing
  private object nearest extends (Player => Unit) {
    var x = 0
    var y = 0
    var best: Player = _
    var bestSq = 0
    def apply(p: Player): Unit = {
      // Nobody's mob and no lobby's bot takes gold, nor the dead (the tick's grid has only the living);
      // the world's own bots do, as the players they stand in for
      // Nor whoever is on their way out through a gate or a door: their purse is carried as they step onto the pad,
      // and what came into it after was lost with the purse left behind
      if (p.isDead || p.isCrossing || !carriesGold(p.getId)) return
      val pos = p.getPosition
      val dx = pos.getX - x
      val dy = pos.getY - y
      val sq = dx * dx + dy * dy
      if (sq <= bestSq) { bestSq = sq; best = p }
    }
  }

  /**
   * The projectile tick's look at the gold on the ground, on its thread (it reads the tick's grid
   * of players: PlayerGrid): each pile that has lain `Gold.SettleMs` goes to the nearest living
   * player within `Gold.PickupCells` of it, and one that has lain `Gold.LiesMs` is gone. What it
   * costs goes with how much gold lies about, never with how many are in the zone.
   */
  private[game] def tickGold(): Unit = {
    if (piles.isEmpty) return
    val now = GameClock.now()
    val reachSq = Coin.PickupCells * Coin.PickupCells
    val it = piles.values().iterator()
    while (it.hasNext) {
      val pile = it.next()
      val lain = now - pile.fellAt
      if (lain >= Coin.LiesMs) goldGone(pile, null)
      else if (lain >= Coin.SettleMs) {
        nearest.x = pile.x; nearest.y = pile.y
        nearest.best = null; nearest.bestSq = reachSq
        projectileManager.forEachNearbyPlayer(pile.x.toFloat, pile.y.toFloat, Coin.PickupCells.toFloat)(nearest)
        val taker = nearest.best
        nearest.best = null
        if (taker != null) goldGone(pile, taker)
      }
    }
  }
}

object Gold {
  /** A player's gold in a world: read and changed under its own lock. */
  private[game] final class Purse { var gold = 0 }

  // What came of paying for something (`pay`)
  private[game] final val Paid: Byte = 0
  private[game] final val Poor: Byte = 1
  private[game] final val NoRoom: Byte = 2
}
