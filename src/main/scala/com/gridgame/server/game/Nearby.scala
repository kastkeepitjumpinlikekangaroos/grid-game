package com.gridgame.server.game

import com.gridgame.common.GameClock
import com.gridgame.common.model._
import com.gridgame.common.protocol._

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.ConcurrentLinkedQueue

/**
 * Telling only who is near: what a world too big to tell everyone everything (the MMO's:
 * design/mmo.md, *Told only what is near*) has in place of a match's "everyone hears everything".
 * The world is cut into sight cells (common/model `Sight`); each player is told what happens within
 * `Sight.Reach` cells of the one the server has them in, and nothing of the rest.
 *
 * Everything said is kept, with where it happened ([[tell]], from any thread), and handed out as
 * the world's tick ends ([[pass]], the tick's thread), in the order it was said: by UDP into each
 * player's datagram of the tick, by TCP a frame each. Doing all of it in one place, in one order,
 * is what keeps a player's picture whole: what comes into their sight is read off the world and
 * sent before anything said since is, so nothing is told of a thing they were never shown, and
 * nothing shown is missed going.
 *
 * The pass, each tick:
 *
 *  1. Where everyone is: the sight cell each stands in, and for each player with a connection the
 *     cell the server has them in (which holds a little past its edge, `Sight.settle`).
 *  2. A player whose cell changed is told it (GameEvent.SIGHT, by TCP), then what it brought into
 *     sight: who stands there (who they are, and how: a join and their state, with the datagram;
 *     an arrival's first sight of the world by TCP), and the items, traps and changed tiles lying
 *     there (by TCP). Their client forgets by itself what the new cell no longer reaches.
 *  3. A player who stepped into another cell is made known to whoever is now in sight of them and
 *     wasn't (the same join and state), and whoever no longer is is told they are out of sight
 *     (GameEvent.OUT_OF_SIGHT).
 *  4. Everyone is said again to whoever is in sight every [[SayAgainMs]]: how they are, and every
 *     other time who they are. The joins, the states and the goings go in the tick's datagrams, so
 *     any of them may be lost; this is what mends it, and what tells of someone standing still.
 *  5. What was said since the last pass, each to whoever is in sight of where it happened: word
 *     of a player, of where they are as the tick ends; a kill or a respawn, by TCP to whom it
 *     concerns wherever they are.
 *
 * Nothing is kept of what any player knows: who is told of what is worked out from where each
 * stands, by a rule their client keeps to as well. A world of thousands costs what its crowds cost,
 * not the square of its players.
 *
 * And a step is told as a step ([[stepOrState]]): an update that changes nothing about a player
 * but where they are goes as eleven bytes (PlayerStepPacket), naming them by the short number the
 * world has for them ([[aliasOf]]), not as the 64 of their whole state. Steps are most of what a
 * world says.
 */
private[server] final class Nearby(instance: GameInstance) {
  import Nearby._

  private def outbox = instance.outbox

  /** Everyone the pass has found in the world, by id. */
  private val seats = new ConcurrentHashMap[UUID, Seat]()
  /** What has been said since the last pass, in the order it was. */
  private val said = new ConcurrentLinkedQueue[Said]()

  // The world's sight cells, in two tables (made at the first pass, when the world is known): who
  // with a connection the server has in each, and everyone standing in each
  private var cells: Cells = _
  private var listening: Array[Row] = _
  private var standing: Array[Row] = _

  // The short number each player of the world goes by in its steps (PlayerStepPacket), and whose
  // each is. Given as their state is first built, by whichever thread builds it
  private val aliases = new ConcurrentHashMap[UUID, Integer]()
  private val aliasOwners = new ConcurrentHashMap[Integer, UUID]()
  private val nextAlias = new java.util.concurrent.atomic.AtomicInteger()

  private var round = 0
  /** How often everyone is said again to whoever is in sight (a test may have it never). */
  private[server] var sayAgainEvery: Long = SayAgainMs
  // Scratch for a pass: whose cell changed, who stepped into another, who is due saying again, who
  // has been written to, and what lies on the ground
  private val turned = new java.util.ArrayList[Seat]()
  private val stepped = new java.util.ArrayList[Seat]()
  private val due = new java.util.ArrayList[Seat]()
  private val written = new java.util.ArrayList[Seat]()
  private val ground = new java.util.ArrayList[Lying]()

  /** How many packets have been said, and to how many players in all they went: what telling only
    * who is near saves is the gap between the second and the first times everyone. */
  @volatile var saidCount = 0L
  @volatile var toldCount = 0L
  /** Of those, how many went by TCP, a frame and a signature each; and how many updates went as
    * steps, eleven bytes for their 64. */
  @volatile var toldByTcp = 0L
  @volatile var stepsTold = 0L
  /** How many packets of each type went by TCP (by the type's id). */
  val tcpByType = new java.util.concurrent.atomic.AtomicLongArray(32)

  // ── Said, from any thread ────────────────────────────────────────────────

  /**
   * Something to tell whoever is near it. False for what has no place in the world (the clock, the
   * match's end): that is still everyone's.
   */
  def tell(packet: Packet, except: UUID): Boolean = packet match {
    case u: PlayerUpdatePacket =>
      // Wherever the player is as the tick ends, not where this says they were (see handOut)
      val at = u.getPosition
      say(u.serialize(), at.getX, at.getY, tcp = false, except, about = u.getPlayerId)
    case p: ProjectilePacket =>
      say(p.serialize(), Math.round(p.getX), Math.round(p.getY), tcp = false, except)
    case i: ItemPacket =>
      // Whoever picked it up hears so wherever they are by the tick's end: it is in their inventory
      say(i.serialize(), i.getX, i.getY, tcp = true, except, if (i.getAction == ItemAction.PICKUP) i.getPlayerId else null)
    case t: TrapPacket =>
      // Its owner hears of it wherever they are: their client counts the traps they have down, and
      // keeps them however far they walk from them
      say(t.serialize(), t.getX, t.getY, tcp = true, except, t.getPlayerId)
    case t: TileUpdatePacket =>
      say(t.serialize(), t.getTileX, t.getTileY, tcp = true, except)
    case e: GameEventPacket => e.getEventType match {
      // Where the victim fell. To the two it concerns by TCP, wherever they are: the victim, who is
      // dead by it, and whoever killed them, whose kill it is. To everyone else who saw it, with
      // the tick's datagram: a match tells everyone a death by TCP, but here a death in a crowd
      // was a frame and a signature to each of hundreds, most of what such a world sent that way.
      // One who loses the datagram hears the dead said again, dead, within Sight.SayAgainMs
      case GameEvent.KILL =>
        say(e.serialize(), e.getSpawnX, e.getSpawnY, tcp = false, except, e.getPlayerId, e.getTargetId, surely = true)
      // Where they come back, the same way: by TCP to the one it brings back
      case GameEvent.RESPAWN =>
        say(e.serialize(), e.getSpawnX, e.getSpawnY, tcp = false, except, e.getPlayerId, surely = true)
      case _ => false
    }
    // Who is in the world is the pass's to say, to whoever they come into sight of
    case _: PlayerJoinPacket => true
    case l: PlayerLeavePacket =>
      // To whoever knew them: where the last pass found them. Never found, nobody was told of them
      // Numbered by the server, whoever made it: it is the last word on them, and a client
      // takes nothing older after it
      say(new PlayerLeavePacket(outbox.nextSeq(), l.getPlayerId).serialize(), 0, 0, tcp = true, except, about = l.getPlayerId)
    case c: ChatMessagePacket =>
      // Heard by whoever is near the speaker
      val speaker = instance.registry.get(c.getPlayerId)
      if (speaker != null) {
        val at = speaker.getPosition
        say(c.serialize(), at.getX, at.getY, tcp = true, except)
      }
      true
    case _ => false
  }

  private def say(data: Array[Byte], x: Int, y: Int, tcp: Boolean, except: UUID,
                  also: UUID = null, also2: UUID = null, about: UUID = null, surely: Boolean = false): Boolean = {
    said.add(new Said(data, Sight.cellOf(x, y), tcp, except, also, also2, about, surely))
    true
  }

  /**
   * The short number the world has for this player, which their steps name them by. Theirs from
   * the first time it is asked for until they leave; numbers are handed out in turn, so one isn't
   * given again until 65,535 more have been.
   */
  def aliasOf(playerId: UUID): Int = {
    val has = aliases.get(playerId)
    if (has != null) return has.intValue
    aliases.computeIfAbsent(playerId, _ => {
      var alias = 0
      var tries = 0
      // (As many in the world as there are numbers: nobody new is named, and their steps go whole)
      while (alias == 0 && tries < PlayerStepPacket.MaxAlias) {
        val candidate = Math.floorMod(nextAlias.getAndIncrement(), PlayerStepPacket.MaxAlias) + 1
        if (aliasOwners.putIfAbsent(candidate, playerId) == null) alias = candidate
        tries += 1
      }
      alias
    }).intValue
  }

  /** Is anything said and not yet handed out? */
  def waiting: Boolean = !said.isEmpty

  /** Forget everything: the world is closed. */
  def clear(): Unit = synchronized {
    said.clear()
    seats.clear()
    aliases.clear()
    aliasOwners.clear()
    listening = null
    standing = null
    cells = null
  }

  // ── The pass, on the tick's thread ───────────────────────────────────────

  /** The tick's end: everyone placed, what came into anyone's sight and went out of it, and what
    * was said since the last, each player sent theirs. */
  def pass(): Unit = synchronized {
    val world = instance.world
    if (world == null) return
    if (cells == null) {
      cells = new Cells(world.width, world.height)
      listening = new Array[Row](cells.count)
      standing = new Array[Row](cells.count)
    }
    round += 1
    val now = GameClock.now()

    val found = place(now)
    val someoneLeft = found != seats.size()
    if (someoneLeft) standDownTheGone()
    var i = 0
    while (i < turned.size()) { showWhatCameIntoSight(turned.get(i)); i += 1 }
    i = 0
    while (i < stepped.size()) { makeKnown(stepped.get(i)); i += 1 }
    i = 0
    while (i < due.size()) { sayAgain(due.get(i), now); i += 1 }
    handOut()
    send()
    if (someoneLeft) forgetTheGone()

    turned.clear()
    stepped.clear()
    due.clear()
    ground.clear()
  }

  /** Step 1: where everyone is now. Returns how many are in the world. */
  private def place(now: Long): Int = {
    var found = 0
    val it = instance.registry.getPlayerValues.iterator()
    while (it.hasNext) {
      val p = it.next()
      found += 1
      var seat = seats.get(p.getId)
      if (seat == null || (seat.player ne p)) {
        // New here, or back as a new arrival: nobody knows them, and they know nothing
        if (seat != null) unseat(seat)
        seat = new Seat(p)
        seat.bornIn = round
        seat.alias = aliasOf(p.getId)
        // Said again a little apart from everyone else who arrived with them
        seat.saidAt = now - Math.floorMod(p.getId.hashCode, SayAgainMs)
        seats.put(p.getId, seat)
      }
      seat.round = round
      val pos = p.getPosition
      seat.x = pos.getX
      seat.y = pos.getY
      val here = Sight.cellOf(seat.x, seat.y)
      if (here != seat.here) {
        if (seat.here != Sight.Nowhere) rowOf(standing, seat.here).remove(seat, standingRow = true)
        seat.was = seat.here
        seat.here = here
        rowOf(standing, here).add(seat, standingRow = true)
        seat.steppedIn = round
        stepped.add(seat)
      }
      // Only someone with a connection is told anything: a bot stands in the world and hears nothing
      if (p.getTcpChannel != null) {
        val cell = Sight.settle(seat.cell, seat.x, seat.y)
        if (cell != seat.cell) {
          if (seat.cell != Sight.Nowhere) rowOf(listening, seat.cell).remove(seat, standingRow = false)
          seat.from = seat.cell
          seat.cell = cell
          rowOf(listening, cell).add(seat, standingRow = false)
          seat.turnedIn = round
          turned.add(seat)
        }
      }
      if (now - seat.saidAt >= sayAgainEvery) due.add(seat)
    }
    found
  }

  /**
   * Whoever has left the world since the last pass is out of the tables: shown to nobody, and told
   * nothing more. Their seat is kept until this pass has handed out what was said, for the cell
   * the last pass found them in: that is where whoever knew them is, and where their leaving goes.
   */
  private def standDownTheGone(): Unit = {
    val it = seats.values().iterator()
    while (it.hasNext) {
      val seat = it.next()
      if (seat.round != round) unseat(seat)
    }
  }

  private def forgetTheGone(): Unit = {
    val it = seats.values().iterator()
    while (it.hasNext) if (it.next().round != round) it.remove()
    // ...and their numbers are free to be given again, in their turn
    val named = aliases.entrySet().iterator()
    while (named.hasNext) {
      val e = named.next()
      if (!instance.registry.contains(e.getKey)) {
        aliasOwners.remove(e.getValue, e.getKey)
        named.remove()
      }
    }
  }

  /** Out of the tables. Where they stood (`here`) is left as it was. */
  private def unseat(seat: Seat): Unit = {
    if (seat.standingAt >= 0) rowOf(standing, seat.here).remove(seat, standingRow = true)
    if (seat.listeningAt >= 0) rowOf(listening, seat.cell).remove(seat, standingRow = false)
    seat.cell = Sight.Nowhere
  }

  /**
   * Step 2: a player whose cell changed. Their cell, then what it brought into sight: who stands
   * there, and what lies there. Arriving in the world, everyone in sight comes by TCP: the first
   * they see of it is whole. After that by datagram, a strip for a step into the next cell and
   * everyone for a respawn or a star: by TCP a respawn into a crowd was two frames a bystander, and
   * whoever a lost datagram hides is said again within moments (walking, their next whole update,
   * a few steps on; standing, within Sight.SayAgainMs).
   */
  private def showWhatCameIntoSight(seat: Seat): Unit = {
    val cell = seat.cell
    val from = seat.from
    val arriving = from == Sight.Nowhere
    writeTcp(seat, sightPacket(seat))

    val a0 = Sight.alongOf(cell)
    val d0 = Sight.downOf(cell)
    var a = a0 - Sight.Reach
    while (a <= a0 + Sight.Reach) {
      var d = d0 - Sight.Reach
      while (d <= d0 + Sight.Reach) {
        val there = Sight.cell(a, d)
        if (!Sight.sees(from, there)) {
          val row = cells.rowAt(standing, a, d)
          if (row != null) {
            var k = 0
            while (k < row.size) {
              val other = row.seats(k)
              // Whoever stepped there this pass is made known by their own step (makeKnown)
              if ((other ne seat) && other.steppedIn != round) {
                if (arriving) { writeTcp(seat, whoIs(other)); writeTcp(seat, howIs(other)) }
                else { keep(seat, whoIs(other)); keep(seat, howIs(other)) }
              }
              k += 1
            }
          }
        }
        d += 1
      }
      a += 1
    }

    lyingOnTheGround()
    var i = 0
    while (i < ground.size()) {
      val g = ground.get(i)
      if (Sight.sees(cell, g.cell) && !Sight.sees(from, g.cell)) writeTcp(seat, g.data)
      i += 1
    }
  }

  /** What lies on the ground, everywhere, read once a pass that needs it: each item, trap and
    * changed tile as its packet, with the cell it lies in. */
  private def lyingOnTheGround(): Unit = {
    if (groundRound == round) return
    groundRound = round
    val nobody = new UUID(0L, 0L)
    instance.itemManager.forEachItem { item =>
      ground.add(new Lying(Sight.cellOf(item.x, item.y),
        new ItemPacket(outbox.nextSeq(), nobody, item.x, item.y, item.itemType.id, item.id, ItemAction.SPAWN).serialize()))
    }
    instance.trapManager.forEachTrap { trap =>
      ground.add(new Lying(Sight.cellOf(trap.x, trap.y), instance.trapPacket(trap, TrapAction.SPAWN).serialize()))
    }
    instance.modifiedTiles.forEach { (at, tileId) =>
      ground.add(new Lying(Sight.cellOf(at._1, at._2),
        new TileUpdatePacket(outbox.nextSeq(), nobody, at._1, at._2, tileId).serialize()))
    }
  }
  private var groundRound = 0

  /**
   * Step 3: a player who stepped into another cell (or has just arrived). Whoever is in sight of
   * them now and wasn't is told who they are and how; whoever was and no longer is, that they are
   * out of sight. Their own step's update, said by whoever took it, follows in the same datagram.
   */
  private def makeKnown(seat: Seat): Unit = {
    val here = seat.here
    val was = seat.was
    // Whoever's cell reaches where they are and not where they were. (Only those cells are looked
    // in: a step into the next cell moves what reaches them by a strip, not by all of it.) One of
    // them whose own cell moved this pass may have known them from its last: its client forgot
    // them as it moved, their old place being out of its sight now, so it is told again
    forEachListenerSeeing(here, butNot = was) { other =>
      if (other ne seat) introduce(seat, other)
    }
    // ...and whoever's reaches both, having itself moved this pass from one that didn't reach them
    if (was != Sight.Nowhere) {
      var i = 0
      while (i < turned.size()) {
        val other = turned.get(i)
        if ((other ne seat) && Sight.sees(other.cell, here) && Sight.sees(other.cell, was) && !Sight.sees(other.from, was))
          introduce(seat, other)
        i += 1
      }
      var gone: Array[Byte] = null
      forEachListenerSeeing(was, butNot = here) { other =>
        if ((other ne seat) && (other.turnedIn != round || Sight.sees(other.from, was))) {
          if (gone == null) gone = new GameEventPacket(outbox.nextSeq(), seat.player.getId, GameEvent.OUT_OF_SIGHT,
            instance.gameId, 0, 0.toShort, 0.toShort, null, 0.toByte, 0.toShort, 0.toShort).serialize()
          keep(other, gone)
        }
      }
    }
  }

  private def introduce(seat: Seat, to: Seat): Unit = {
    keep(to, whoIs(seat))
    keep(to, howIs(seat))
  }

  /** Step 4: said again to whoever is in sight — how they are, and every other time who. */
  private def sayAgain(seat: Seat, now: Long): Unit = {
    seat.saidAt = now
    seat.saidTimes += 1
    val who = seat.saidTimes % 2 == 0
    forEachListenerNear(seat.here) { other =>
      if (other ne seat) {
        if (who) keep(other, whoIs(seat))
        keep(other, howIs(seat))
      }
    }
  }

  /**
   * Step 5: what was said since the last pass, each to whoever is in sight of where it happened
   * (and to the one or two it concerns wherever they are).
   *
   * What is said about a player — their steps, their state, their leaving — goes to whoever is in
   * sight of where the player is as the tick ends (for one who has left, where the last pass found
   * them), not of where each update says they were. Those are who know them: the pass has just made
   * them known to exactly whoever is in sight of that cell, and told whoever no longer is. Sent by
   * its own place, a step into someone's sight and out again within one tick left them standing on
   * that screen, where they were for a moment, with nobody to say they had gone. Nothing is said of
   * someone the pass never found: they came and went between two ticks.
   */
  private def handOut(): Unit = {
    var n = 0L
    var what = said.poll()
    while (what != null) {
      n += 1
      var where = what.cell
      var data = what.data
      if (what.about != null) {
        val subject = seats.get(what.about)
        // (Nor of someone this pass first found: it has just said who and how they are, and what
        // was said before it may be of whoever had their id last — gone, and back, within a tick)
        where = if (subject == null || subject.bornIn == round) Sight.Nowhere else subject.here
        if (where != Sight.Nowhere && !what.tcp && data(0) == UpdateType) data = stepOrState(subject, data)
      }
      // (Written out, not through forEachListenerNear: this is every packet of the world)
      val a0 = Sight.alongOf(where)
      val d0 = Sight.downOf(where)
      val except = what.except
      val tcp = what.tcp
      var a = if (where == Sight.Nowhere) Int.MaxValue else a0 - Sight.Reach
      while (a <= a0 + Sight.Reach) {
        var d = d0 - Sight.Reach
        while (d <= d0 + Sight.Reach) {
          val row = cells.rowAt(listening, a, d)
          if (row != null) {
            val in = row.seats
            var k = row.size - 1
            while (k >= 0) {
              val seat = in(k)
              if (except == null || !except.equals(seat.id)) {
                if (tcp) writeTcp(seat, data)
                // (Whoever it concerns has it by TCP, below)
                else if (!what.surely || !(seat.id.equals(what.also) || seat.id.equals(what.also2))) keep(seat, data)
              }
              k -= 1
            }
          }
          d += 1
        }
        a += 1
      }
      alsoTo(what, where, what.also)
      if (what.also2 != null && !what.also2.equals(what.also)) alsoTo(what, where, what.also2)
      what = said.poll()
    }
    saidCount += n
  }

  /**
   * An update about a player, as it is told: whole, or, if it changes nothing about them but where
   * they are, as a step — eleven bytes for its 64. It is only a step if everything else in it is
   * what their last whole update said (their health, what they hold, their count of server moves
   * and knockbacks) and nothing is on them at all: an effect's flag is a lease each whole update
   * renews (a shield, a gem, a phase), or comes with how long it has left, which a step can't say.
   * Every [[WholeEvery]]th in a row goes whole all the same: whoever lost the datagram with their
   * last state has it again within a few steps.
   */
  private def stepOrState(seat: Seat, update: Array[Byte]): Array[Byte] = {
    val last = seat.lastWhole
    if (seat.alias != 0 && last != null && seat.stepsSince < WholeEvery - 1 &&
        update(FlagsAt) == 0 && update(Flags2At) == 0 &&
        java.util.Arrays.equals(update, ColourAt, AliasAt, last, ColourAt, AliasAt) &&
        java.util.Arrays.equals(update, HealthAt, update.length, last, HealthAt, last.length)) {
      seat.stepsSince += 1
      stepsTold += 1
      val seq = ((update(1) & 0xFF) << 24) | ((update(2) & 0xFF) << 16) | ((update(3) & 0xFF) << 8) | (update(4) & 0xFF)
      val x = ((update(XAt) & 0xFF) << 24) | ((update(XAt + 1) & 0xFF) << 16) | ((update(XAt + 2) & 0xFF) << 8) | (update(XAt + 3) & 0xFF)
      val y = ((update(YAt) & 0xFF) << 24) | ((update(YAt + 1) & 0xFF) << 16) | ((update(YAt + 2) & 0xFF) << 8) | (update(YAt + 3) & 0xFF)
      if (x >= 0 && x <= PlayerStepPacket.MaxPlace && y >= 0 && y <= PlayerStepPacket.MaxPlace)
        return PlayerStepPacket.short(seq, seat.alias, x, y)
    }
    seat.lastWhole = update
    seat.stepsSince = 0
    update
  }

  private def alsoTo(what: Said, where: Int, id: UUID): Unit = {
    if (id == null) return
    val seat = seats.get(id)
    if (seat == null || seat.cell == Sight.Nowhere || (what.except != null && what.except.equals(id))) return
    // What must reach them goes by TCP, in sight of it or not; anything else only out of sight of
    // it (in sight, they have it already), as everyone else had it
    if (what.surely) writeTcp(seat, what.data)
    else if (!Sight.sees(seat.cell, where)) {
      if (what.tcp) writeTcp(seat, what.data) else keep(seat, what.data)
    }
  }

  /** Everyone with a connection the server has in a cell that reaches `cell` and not `butNot`. */
  private def forEachListenerSeeing(cell: Int, butNot: Int)(fn: Seat => Unit): Unit = {
    val a0 = Sight.alongOf(cell)
    val d0 = Sight.downOf(cell)
    var a = a0 - Sight.Reach
    while (a <= a0 + Sight.Reach) {
      var d = d0 - Sight.Reach
      while (d <= d0 + Sight.Reach) {
        if (!Sight.sees(butNot, Sight.cell(a, d))) {
          val row = cells.rowAt(listening, a, d)
          if (row != null) {
            var k = 0
            while (k < row.size) {
              fn(row.seats(k))
              k += 1
            }
          }
        }
        d += 1
      }
      a += 1
    }
  }

  /** Everyone with a connection the server has in a cell within reach of `cell`. */
  private def forEachListenerNear(cell: Int)(fn: Seat => Unit): Unit = {
    val a0 = Sight.alongOf(cell)
    val d0 = Sight.downOf(cell)
    var a = a0 - Sight.Reach
    while (a <= a0 + Sight.Reach) {
      var d = d0 - Sight.Reach
      while (d <= d0 + Sight.Reach) {
        val row = cells.rowAt(listening, a, d)
        if (row != null) {
          var k = 0
          while (k < row.size) {
            fn(row.seats(k))
            k += 1
          }
        }
        d += 1
      }
      a += 1
    }
  }

  // ── Sending ──────────────────────────────────────────────────────────────

  private def touched(seat: Seat): Unit =
    if (seat.writtenIn != round) {
      seat.writtenIn = round
      written.add(seat)
    }

  /** A packet for the player's datagram of this tick. */
  private def keep(seat: Seat, data: Array[Byte]): Unit = {
    touched(seat)
    if (seat.keptCount == seat.kept.length) seat.kept = java.util.Arrays.copyOf(seat.kept, seat.keptCount * 2)
    seat.kept(seat.keptCount) = data
    seat.keptCount += 1
    seat.keptBytes += data.length
  }

  /** A packet to the player by TCP, written now and flushed as the pass ends. */
  private def writeTcp(seat: Seat, data: Array[Byte]): Unit = {
    touched(seat)
    seat.wroteTcp = true
    toldCount += 1
    toldByTcp += 1
    tcpByType.incrementAndGet(data(0) & 0x1F)
    try outbox.sendRawBuffered(data, true, seat.player)
    catch { case _: Exception => } // a connection going as it is written to costs only itself
  }

  /** The pass's end: every player written to has their TCP flushed and their datagram sent. */
  private def send(): Unit = {
    var sentAny = false
    var i = 0
    while (i < written.size()) {
      val seat = written.get(i)
      try {
        if (seat.wroteTcp) {
          seat.wroteTcp = false
          outbox.flush(seat.player)
        }
        val n = seat.keptCount
        if (n > 0) {
          toldCount += n
          try outbox.sendBatch(seat.player, seat.kept, n, seat.keptBytes)
          finally {
            java.util.Arrays.fill(seat.kept.asInstanceOf[Array[AnyRef]], 0, n, null)
            seat.keptCount = 0
            seat.keptBytes = 0
          }
          sentAny = true
        }
      } catch { case _: Exception => }
      i += 1
    }
    written.clear()
    if (sentAny) outbox.flushUdp()
  }

  // ── What is said of a player ─────────────────────────────────────────────

  /** Who a player is, for whoever they come into sight of: a join, with their kills and deaths. */
  private def whoIs(seat: Seat): Array[Byte] = {
    if (seat.whoRound != round) {
      val p = seat.player
      val id = p.getId
      seat.who = PlayerJoinPacket.inWorld(outbox.nextSeq(), id, p.getPosition, p.getColorRGB, p.getName, p.getHealth,
        p.getCharacterId, p.getTeamId, instance.killTracker.getKills(id), instance.killTracker.getDeaths(id)).serialize()
      seat.whoRound = round
    }
    seat.who
  }

  /** How a player is: their state as the server has it. Built after their join, so numbered after it. */
  private def howIs(seat: Seat): Array[Byte] = {
    if (seat.howRound != round) {
      seat.how = instance.stateUpdate(seat.player).serialize()
      seat.howRound = round
      // Their whole state, said: what their steps are told against from here
      seat.lastWhole = seat.how
      seat.stepsSince = 0
    }
    seat.how
  }

  /** The cell the server has this player in, as they are told it. */
  private def sightPacket(seat: Seat): Array[Byte] =
    new GameEventPacket(outbox.nextSeq(), seat.player.getId, GameEvent.SIGHT, instance.gameId, 0,
      0.toShort, 0.toShort, null, 0.toByte, Sight.alongOf(seat.cell).toShort, Sight.downOf(seat.cell).toShort).serialize()

  private def rowOf(table: Array[Row], cell: Int): Row = {
    val i = cells.indexOf(Sight.alongOf(cell), Sight.downOf(cell))
    var row = table(i)
    if (row == null) {
      row = new Row
      table(i) = row
    }
    row
  }

  // ── For the tests and the bench ──────────────────────────────────────────

  /** The cell the server has this player in, or `Sight.Nowhere`. */
  private[server] def cellOf(playerId: UUID): Int = {
    val seat = seats.get(playerId)
    if (seat == null) Sight.Nowhere else seat.cell
  }
}

private[server] object Nearby {
  /** How often everyone is said again to whoever is in sight of them. */
  val SayAgainMs: Int = Sight.SayAgainMs

  /** How many updates about a walking player in a row, at most, before one goes whole. */
  val WholeEvery = 8

  // Where things are in a PLAYER_UPDATE's 64 bytes (common/protocol/CLAUDE.md)
  private val UpdateType: Byte = PacketType.PLAYER_UPDATE.id
  private val XAt = 21
  private val YAt = 25
  private val ColourAt = 29
  private val AliasAt = 33
  private val HealthAt = 37
  private val FlagsAt = 42
  private val Flags2At = 49

  /** Something said, and the cell it happened in. `also`, `also2`: who is told wherever they are;
    * with `surely`, by TCP, in sight of it or not (a kill's two, a respawn's one), everyone else by
    * the transport it names. `about`: the player it is word of, which goes where they are as the
    * tick ends instead. */
  private final class Said(val data: Array[Byte], val cell: Int, val tcp: Boolean, val except: UUID,
                           val also: UUID, val also2: UUID, val about: UUID, val surely: Boolean)

  /** Something lying on the ground, as the packet that says so, and the cell it lies in. */
  private final class Lying(val cell: Int, val data: Array[Byte])

  /** One player, as the pass keeps them. */
  private final class Seat(val player: Player) {
    val id: UUID = player.getId
    /** Where the pass last found them. */
    var x = 0
    var y = 0
    /** The cell they stand in, and the one they stood in before they last stepped out of one. */
    var here: Int = Sight.Nowhere
    var was: Int = Sight.Nowhere
    /** The cell the server has them in, as one told, and the one before it; Nowhere with no connection. */
    var cell: Int = Sight.Nowhere
    var from: Int = Sight.Nowhere
    /** The pass that first found them, last found them, last moved `here`, last moved `cell`, and
      * last wrote to them. */
    var bornIn = 0
    var round = 0
    var steppedIn = 0
    var turnedIn = 0
    var writtenIn = 0
    /** Where they are in their rows of the two tables. */
    var standingAt = -1
    var listeningAt = -1
    /** When they were last said again, and how many times. */
    var saidAt = 0L
    var saidTimes = 0
    /** Their join and their state, as built in the pass `whoRound` / `howRound`. */
    var who: Array[Byte] = _
    var whoRound = 0
    var how: Array[Byte] = _
    var howRound = 0
    /** The short number their steps name them by (0: none to give), their last whole update told,
      * and how many steps have been told as steps since. */
    var alias = 0
    var lastWhole: Array[Byte] = _
    var stepsSince = 0
    /** Their datagram of this tick, and what its packets come to. */
    var kept = new Array[Array[Byte]](16)
    var keptCount = 0
    var keptBytes = 0
    var wroteTcp = false
  }

  /** The seats of one cell of a table. A seat knows where in its row it is, so it leaves in one step. */
  private final class Row {
    var seats = new Array[Seat](4)
    var size = 0

    def add(seat: Seat, standingRow: Boolean): Unit = {
      if (size == seats.length) seats = java.util.Arrays.copyOf(seats, size * 2)
      seats(size) = seat
      if (standingRow) seat.standingAt = size else seat.listeningAt = size
      size += 1
    }

    def remove(seat: Seat, standingRow: Boolean): Unit = {
      val at = if (standingRow) seat.standingAt else seat.listeningAt
      if (at < 0 || at >= size || (seats(at) ne seat)) return
      size -= 1
      val last = seats(size)
      seats(at) = last
      seats(size) = null
      if (standingRow) { last.standingAt = at; seat.standingAt = -1 }
      else { last.listeningAt = at; seat.listeningAt = -1 }
    }
  }

  /** A world's sight cells laid out as one array: which index a cell has, and none for one off the
    * world (someone standing off it is kept in the nearest). */
  private final class Cells(width: Int, height: Int) {
    private val alongMin = Math.floorDiv(-(height - 1), Sight.CellSize)
    private val alongMax = Math.floorDiv(width - 1, Sight.CellSize)
    private val downMax = Math.floorDiv(width + height - 2, Sight.CellSize)
    private val across = alongMax - alongMin + 1
    val count: Int = across * (downMax + 1)

    def indexOf(along: Int, down: Int): Int = {
      val a = Math.max(alongMin, Math.min(alongMax, along)) - alongMin
      val d = Math.max(0, Math.min(downMax, down))
      d * across + a
    }

    /** The row of a cell in `table`, or null: nobody there, or no such cell. */
    def rowAt(table: Array[Row], along: Int, down: Int): Row =
      if (along < alongMin || along > alongMax || down < 0 || down > downMax) null
      else table((down * across) + (along - alongMin))
  }
}
