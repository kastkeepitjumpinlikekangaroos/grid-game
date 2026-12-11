package com.gridgame.server.game

import com.gridgame.common.GameClock
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import com.gridgame.server.net.Outbox

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.ConcurrentLinkedQueue
import java.util.concurrent.Executor
import java.util.concurrent.ExecutorService

/**
 * Telling only who is near: what a world too big to tell everyone everything (the MMO's:
 * design/mmo.md, *Told only what is near*) has in place of a match's "everyone hears everything".
 * The world is cut into sight cells (common/model `Sight`); each player is told what happens within
 * `Sight.Reach` cells of the one the server has them in, and nothing of the rest.
 *
 * Everything said is kept, with where it happened ([[tell]], from any thread), and handed out as
 * the world's tick ends ([[pass]], the tick's thread), in the order it was said: by UDP into each
 * player's datagram of the tick, by TCP a frame each. Doing all of it in one order is what keeps a
 * player's picture whole: what comes into their sight is read off the world and sent before anything
 * said since is, so nothing is told of a thing they were never shown, and nothing shown is missed going.
 *
 * The pass, each tick:
 *
 *  1. Where everyone is: the sight cell each stands in, and for each player with a connection the
 *     cell the server has them in (which holds a little past its edge, `Sight.settle`).
 *  2. A player whose cell changed is told it (GameEvent.SIGHT, by TCP), then what it brought into
 *     sight: who stands there (who they are, and how: a join and their state, with the datagram;
 *     an arrival's first sight of the world by TCP), and the items, traps, changed tiles and gold
 *     lying there, and the zone's chest if it stands there (by TCP). Their client forgets by itself what the new cell no longer reaches.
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
 * **The pass is cut in two** (plans/mmo-scale-2-relays.md, *The cut*). This half, the world's,
 * decides: it reads the world (who stands where, what lies there, who each player is and how), builds
 * every packet, and writes what each step says, in the order it says it, on the tick's [[Tape]]. The
 * listeners' half ([[Listeners]]) hands it out: one for each of the server's UDP sockets, each with the
 * players that socket sends to, playing the tick's tape on that socket's own thread (or, with
 * [[HandOut.Tick]], one on the tick's), so the tick's thread does none of the work that grows with how
 * many are told each thing. What a player is sent is byte for byte what one pass on the tick's thread
 * sent them: a packet the pass made only when someone was to be sent it (a join, a state, a going) is
 * still made only then — the world keeps who listens where, to know — and every packet is numbered
 * here, in the order it always was.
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

  /** Where the listeners' halves play each tick's tape: set before the world's first pass. */
  @volatile private[server] var handOutOn: HandOut = HandOut.wanted()
  // The listeners' halves (made at the first pass, from the sockets the server has then), where each
  // plays, the tape being written, and tapes played, to use again
  @volatile private var halves: Array[Listeners] = _
  private var runOn: Int => Executor = _
  private var tape: Tape = _
  private val tapes = new ConcurrentLinkedQueue[Tape]()

  // The short number each player of the world goes by in its steps (PlayerStepPacket), and whose
  // each is. Given as their state is first built, by whichever thread builds it
  private val aliases = new ConcurrentHashMap[UUID, Integer]()
  private val aliasOwners = new ConcurrentHashMap[Integer, UUID]()
  private val nextAlias = new java.util.concurrent.atomic.AtomicInteger()

  private var round = 0
  /** How often everyone is said again to whoever is in sight (a test may have it never). */
  private[server] var sayAgainEvery: Long = SayAgainMs
  /** How many ticks may wait on a listeners' half before it plays one behind (Listeners.MaxBehind; a
    * test whose world ticks as fast as it can may have it never). Set before the world's first pass. */
  private[server] var maxBehind: Int = Listeners.MaxBehind
  // Scratch for a pass: whose cell changed, who stepped into another, who is due saying again, and
  // what lies on the ground
  private val turned = new java.util.ArrayList[Seat]()
  private val stepped = new java.util.ArrayList[Seat]()
  private val due = new java.util.ArrayList[Seat]()
  private val ground = new java.util.ArrayList[Lying]()

  /** How many packets have been said, and to how many players in all they went: what telling only
    * who is near saves is the gap between the second and the first times everyone. */
  @volatile var saidCount = 0L
  def toldCount: Long = toldBefore + sumOf(_.told)
  /** Of those, how many went by TCP, a frame and a signature each; and how many updates went as
    * steps, eleven bytes for their 64. */
  def toldByTcp: Long = byTcpBefore + sumOf(_.toldByTcp)
  @volatile var stepsTold = 0L
  /** How many packets of each type went by TCP (by the type's id). */
  val tcpByType = new java.util.concurrent.atomic.AtomicLongArray(32)
  /** The tapes written: how many entries, and what they would come to on a link to relays, to every
    * relay and to one (Tape.toEvery, toOne): what plan 2's relays would be sent (the world bench says). */
  @volatile var tapeEntries = 0L
  @volatile var tapeToEvery = 0L
  @volatile var tapeToOne = 0L
  /** Ticks a listeners' half played behind, its datagrams dropped (Listeners.MaxBehind). */
  def ticksSkimmed: Long = skimmedBefore + sumOf(_.skimmed)
  /** How many tapes the world has made: a tape is written again once every half has played it, so a
    * world whose halves keep up makes a few, and one handing out nowhere one. */
  @volatile private[server] var tapesMade = 0
  // What halves let go of had counted
  @volatile private var toldBefore, byTcpBefore, skimmedBefore = 0L

  private def sumOf(count: Listeners => Long): Long = {
    val hs = halves
    var n = 0L
    if (hs != null) { var i = 0; while (i < hs.length) { n += count(hs(i)); i += 1 } }
    n
  }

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
    case g: GoldPacket => g.getAction match {
      // The zone's chest, to whoever is in sight of where it stands; its opening to whoever opened
      // it too, wherever the tick's end finds them. A purse is its player's own, and never said here
      case GoldAction.CHEST => say(g.serialize(), g.getX, g.getY, tcp = true, except)
      case GoldAction.OPENED => say(g.serialize(), g.getX, g.getY, tcp = true, except, g.getPlayerId)
      // Gold on the ground, as an item is told: where it lies as it falls, and its going to whoever
      // took it too, wherever the tick's end finds them
      case GoldAction.PILE => say(g.serialize(), g.getX, g.getY, tcp = true, except)
      case GoldAction.TAKEN => say(g.serialize(), g.getX, g.getY, tcp = true, except, g.getPlayerId)
      // A drink drunk (Taverns), to whoever is in sight of the drinker, and to the drinker wherever they are
      case GoldAction.DRANK => say(g.serialize(), g.getX, g.getY, tcp = true, except, g.getPlayerId)
      // The pets following someone, as they change (Pets): to whoever is in sight of them, and to them wherever
      // they are. Whoever they come into sight of later is told with their join (petsOf)
      case GoldAction.PETS => say(g.serialize(), g.getX, g.getY, tcp = true, except, g.getPlayerId)
      case _ => false
    }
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

  /** Is anything said and not yet handed out: waiting for the tick's end, or on a listeners' half? */
  def waiting: Boolean = !said.isEmpty || { val hs = halves; hs != null && hs.exists(_.busy) }

  /** Forget everything: the world is closed. Its halves hand out nothing more, played or waiting. */
  def clear(): Unit = synchronized {
    said.clear()
    seats.clear()
    aliases.clear()
    aliasOwners.clear()
    listening = null
    standing = null
    cells = null
    val hs = halves
    if (hs != null) {
      hs.foreach { h =>
        h.close()
        toldBefore += h.told
        byTcpBefore += h.toldByTcp
        skimmedBefore += h.skimmed
      }
      halves = null
    }
  }

  // ── The pass, on the tick's thread ───────────────────────────────────────

  /** The tick's end: everyone placed, what came into anyone's sight and went out of it, and what
    * was said since the last, written on the tick's tape and handed to the listeners' halves. */
  def pass(): Unit = synchronized {
    val world = instance.world
    if (world == null) return
    if (cells == null) {
      cells = new Cells(world.width, world.height)
      listening = new Array[Row](cells.count)
      standing = new Array[Row](cells.count)
      makeHalves()
    }
    round += 1
    val now = GameClock.now()
    val written = tapes.poll()
    tape = if (written != null) written else { tapesMade += 1; new Tape }
    tape.round = round

    var someoneLeft = false
    try {
      val found = place(now)
      someoneLeft = found != seats.size()
      if (someoneLeft) standDownTheGone()
      var i = 0
      while (i < turned.size()) { showWhatCameIntoSight(turned.get(i)); i += 1 }
      i = 0
      while (i < stepped.size()) { makeKnown(stepped.get(i)); i += 1 }
      i = 0
      while (i < due.size()) { sayAgain(due.get(i), now); i += 1 }
      handOut()
    } finally {
      // Whatever was written, even of a pass that went wrong: the halves' tables of who listens
      // where are kept by it, and must not part from the world's
      handOver()
      turned.clear()
      stepped.clear()
      due.clear()
      ground.clear()
    }
    if (someoneLeft) forgetTheGone()
  }

  /** The listeners' halves: one for each of the server's UDP sockets (one with HandOut.Tick), each
    * played where `handOutOn` says: on the hand-out thread of its socket (`Nearby.handOutThread`, the
    * process's, which every world shares), or on its socket's own loop, or on the tick's thread; or,
    * `Nowhere` (the world bench's), handed nothing. A socket that runs everything on its caller (a
    * test's EmbeddedChannel) has its half played in the tick, as it was before the pass was cut in two. */
  private def makeHalves(): Unit = {
    val n = if (handOutOn == HandOut.Tick) 1 else Math.max(1, outbox.udpSockets)
    val on = handOutOn
    runOn = i => on match {
      case HandOut.Tick | HandOut.Nowhere => null
      case _ =>
        val ch = outbox.udpChannelAt(i)
        if (ch != null && ch.eventLoop().inEventLoop) null
        else if (on == HandOut.Sockets) { if (ch == null) null else ch.eventLoop() }
        else handOutThread(i)
    }
    halves = Array.tabulate(n)(i => new Listeners(i, n, outbox, cells, tcpByType, runOn, maxBehind))
  }

  /** The tick's tape, to every half: each plays the whole of it where it plays, in its turn. */
  private def handOver(): Unit = {
    val t = tape
    tape = null
    val hs = halves
    if (t == null || hs == null) return
    tapeEntries += t.size
    tapeToEvery += t.toEvery
    tapeToOne += t.toOne
    if (handOutOn == HandOut.Nowhere) {
      // Played by nobody: let go of at once, back in the pool to be written again next tick
      t.handedTo(1, tapes)
      t.done()
      return
    }
    t.handedTo(hs.length, tapes)
    var i = 0
    while (i < hs.length) { hs(i).hand(t); i += 1 }
  }

  /** Step 1: where everyone is now. Returns how many are in the world. */
  private def place(now: Long): Int = {
    var found = 0
    // Those awake. A mob of a camp asleep, or one of a town asleep, has no seat: nobody is near enough to
    // be told of them (ClientRegistry.sleeps), and they are found again, as anyone arriving is, in the pass
    // after their camp wakes, which is long before anyone is in sight of them (Mob.WakeCells is Sight.Farthest
    // and as far as a mob chases). A zone four times as wide has 2,500 of them
    val it = instance.registry.getAwake.iterator()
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
        seat.half = Outbox.socketOf(p.getId, halves.length)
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
          tape.turned(seat.id, seat.half, p, seat.from, cell)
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

  /** Out of the tables, and a listener out of their half's. Where they stood (`here`) is left as it was. */
  private def unseat(seat: Seat): Unit = {
    if (seat.standingAt >= 0) rowOf(standing, seat.here).remove(seat, standingRow = true)
    if (seat.listeningAt >= 0) {
      rowOf(listening, seat.cell).remove(seat, standingRow = false)
      tape.left(seat.id, seat.half)
    }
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
    tape.toPlayer(seat.id, seat.half, sightPacket(seat), byTcp = true)

    val a0 = Sight.alongOf(cell)
    val d0 = Sight.downOf(cell)
    var a = a0 - Sight.Reach
    while (a <= a0 + Sight.Reach) {
      var d = d0 - Sight.Reach
      while (d <= d0 + Sight.Reach) {
        val there = Sight.cell(a, d)
        if (!Sight.sees(from, there)) {
          val row = rowAt(standing, a, d)
          if (row != null) {
            var k = 0
            while (k < row.size) {
              val other = row.seats(k)
              // Whoever stepped there this pass is made known by their own step (makeKnown)
              if ((other ne seat) && other.steppedIn != round) {
                tape.toPlayer(seat.id, seat.half, whoIs(other), byTcp = arriving)
                tape.toPlayer(seat.id, seat.half, howIs(other), byTcp = arriving)
                val pets = petsOf(other)
                if (pets != null) tape.toPlayer(seat.id, seat.half, pets, byTcp = arriving)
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
      if (Sight.sees(cell, g.cell) && !Sight.sees(from, g.cell)) tape.toPlayer(seat.id, seat.half, g.data, byTcp = true)
      i += 1
    }
  }

  /** What lies on the ground, everywhere, read once a pass that needs it: each item, trap and
    * changed tile, the zone's chest and each pile of gold, as its packet, with the cell it lies in. */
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
    // The zone's chests of gold, one a land that has one standing (Chests), and the gold lying about (Gold)
    instance.forEachChestOnTheGround(chest => ground.add(new Lying(Sight.cellOf(chest.getX, chest.getY), chest.serialize())))
    instance.forEachGoldPile(p => ground.add(new Lying(Sight.cellOf(p.x, p.y), instance.goldPilePacket(p).serialize())))
  }
  private var groundRound = 0

  /**
   * Step 3: a player who stepped into another cell (or has just arrived). Whoever is in sight of
   * them now and wasn't is told who they are and how; whoever was and no longer is, that they are
   * out of sight. Their own step's update, said by whoever took it, follows in the same datagram.
   *
   * Only whether anyone is to be told is worked out here, to make what they are told (as the pass
   * always made it, only for someone); the halves find who.
   */
  private def makeKnown(seat: Seat): Unit = {
    val here = seat.here
    val was = seat.was
    // Whoever's cell reaches where they are and not where they were. (Only those cells are looked
    // in: a step into the next cell moves what reaches them by a strip, not by all of it.) One of
    // them whose own cell moved this pass may have known them from its last: its client forgot
    // them as it moved, their old place being out of its sight now, so it is told again: whoever's
    // reaches both, having itself moved this pass from one that didn't reach them
    if (anyoneSeeing(here, butNot = was, seat) || (was != Sight.Nowhere && anyTurnedToMeet(seat, here, was)))
      tape.introduce(seat.id, here, was, whoIs(seat), howIs(seat), petsOf(seat))
    if (was != Sight.Nowhere && anyoneToTellGone(seat, was, here))
      tape.gone(seat.id, was, here, new GameEventPacket(outbox.nextSeq(), seat.player.getId, GameEvent.OUT_OF_SIGHT,
        instance.gameId, 0, 0.toShort, 0.toShort, null, 0.toByte, 0.toShort, 0.toShort).serialize())
  }

  /** Step 4: said again to whoever is in sight — how they are, and every other time who. */
  private def sayAgain(seat: Seat, now: Long): Unit = {
    seat.saidAt = now
    seat.saidTimes += 1
    val who = seat.saidTimes % 2 == 0
    if (anyoneSeeing(seat.here, butNot = Sight.Nowhere, seat)) {
      if (who) {
        tape.toCell(seat.here, whoIs(seat), byTcp = false, except = seat.id, null, null)
        // ...and the pets that follow them, with who they are
        val pets = petsOf(seat)
        if (pets != null) tape.toCell(seat.here, pets, byTcp = false, except = seat.id, null, null)
      }
      tape.toCell(seat.here, howIs(seat), byTcp = false, except = seat.id, null, null)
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
      // Whoever it concerns has it by TCP, below, and not by datagram as well
      if (where != Sight.Nowhere)
        tape.toCell(where, data, what.tcp, what.except, if (what.surely) what.also else null, if (what.surely) what.also2 else null)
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
    if (what.surely) tape.toPlayer(seat.id, seat.half, what.data, byTcp = true)
    else if (!Sight.sees(seat.cell, where)) tape.toPlayer(seat.id, seat.half, what.data, what.tcp)
  }

  // ── Whether anyone is to be told: the world's own table of who listens where ──

  /** Is anyone with a connection the server has, but `self`, in a cell that reaches `cell` and not
    * `butNot` (Nowhere: any that reaches it)? */
  private def anyoneSeeing(cell: Int, butNot: Int, self: Seat): Boolean = {
    val a0 = Sight.alongOf(cell)
    val d0 = Sight.downOf(cell)
    var a = a0 - Sight.Reach
    while (a <= a0 + Sight.Reach) {
      var d = d0 - Sight.Reach
      while (d <= d0 + Sight.Reach) {
        if (!Sight.sees(butNot, Sight.cell(a, d))) {
          val row = rowAt(listening, a, d)
          if (row != null && (row.size > 1 || (row.size == 1 && (row.seats(0) ne self)))) return true
        }
        d += 1
      }
      a += 1
    }
    false
  }

  /** Did anyone but `self` move this pass to a cell that reaches both `here` and `was`, from one that
    * didn't reach `was`? Their client forgot `self` as it moved. */
  private def anyTurnedToMeet(self: Seat, here: Int, was: Int): Boolean = {
    var i = 0
    while (i < turned.size()) {
      val other = turned.get(i)
      if ((other ne self) && Sight.sees(other.cell, here) && Sight.sees(other.cell, was) && !Sight.sees(other.from, was)) return true
      i += 1
    }
    false
  }

  /** Is anyone but `self` in a cell that reaches `was` and not `here`, who knew them there: not one
    * who moved this pass from a cell that didn't reach `was`? */
  private def anyoneToTellGone(self: Seat, was: Int, here: Int): Boolean = {
    val a0 = Sight.alongOf(was)
    val d0 = Sight.downOf(was)
    var a = a0 - Sight.Reach
    while (a <= a0 + Sight.Reach) {
      var d = d0 - Sight.Reach
      while (d <= d0 + Sight.Reach) {
        if (!Sight.sees(here, Sight.cell(a, d))) {
          val row = rowAt(listening, a, d)
          if (row != null) {
            var k = 0
            while (k < row.size) {
              val other = row.seats(k)
              if ((other ne self) && (other.turnedIn != round || Sight.sees(other.from, was))) return true
              k += 1
            }
          }
        }
        d += 1
      }
      a += 1
    }
    false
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

  /** The pets that follow a player (design/mmo.md, *Pets*), for whoever they come into sight of, beside who they are:
    * a GOLD PETS, or null for someone with none (nothing made). */
  private def petsOf(seat: Seat): Array[Byte] = {
    if (seat.petsRound != round) {
      seat.pets = instance.petsSaid(seat.player)
      seat.petsRound = round
    }
    seat.pets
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

  /** The row of a cell in `table`, or null: nobody there, or no such cell. */
  private def rowAt(table: Array[Row], along: Int, down: Int): Row = {
    val i = cells.at(along, down)
    if (i < 0) null else table(i)
  }

  // ── For the tests and the bench ──────────────────────────────────────────

  /** The cell the server has this player in, or `Sight.Nowhere`. */
  private[server] def cellOf(playerId: UUID): Int = {
    val seat = seats.get(playerId)
    if (seat == null) Sight.Nowhere else seat.cell
  }

  /** How many listeners' halves the world hands out by (0 before its first pass). */
  private[server] def halvesCount: Int = { val hs = halves; if (hs == null) 0 else hs.length }

  /** Where half `i` plays (null: in the tick), once the world has had its first pass: a test holds it
    * up, or waits on it. */
  private[server] def handOutExecutor(i: Int): Executor = { val on = runOn; if (on == null) null else on(i) }

  /** Wait until every half has played every tick handed to it (a test's, whose halves are on threads
    * of their own). False if they haven't within `timeoutMs`. */
  private[server] def awaitHandedOut(timeoutMs: Long = 10000L): Boolean = {
    val until = System.nanoTime() + timeoutMs * 1000000L
    while (true) {
      val hs = halves
      if (hs == null || !hs.exists(_.busy)) return true
      if (System.nanoTime() > until) return false
      java.util.concurrent.locks.LockSupport.parkNanos(200000L)
    }
    false
  }
}

private[server] object Nearby {
  /** How often everyone is said again to whoever is in sight of them. */
  val SayAgainMs: Int = Sight.SayAgainMs

  /** How many updates about a walking player in a row, at most, before one goes whole. */
  val WholeEvery = 8

  /**
   * Where a world's listener halves play each tick's tape (`GRIDGAME_HAND_OUT`, or the world bench's
   * `--hand-out`): [[HandOut.Sockets]] unless said otherwise. `Sockets` and `Beside` were measured
   * against each other in Linux (2026-11-22, plans/mmo-scale-2-relays.md, four UDP threads, each
   * scenario by UDP and handed in): within a step of each other everywhere, the sockets' a fifth more
   * in a crowd; so the one with no threads of its own.
   */
  sealed abstract class HandOut(val name: String)
  object HandOut {
    /** A half for each UDP socket, with that socket's players, each tick played as a task on the
      * socket's own event loop: a player's handing out, signing and writing on one thread (and what
      * arrives on that socket read after it): the server's. */
    case object Sockets extends HandOut("sockets")
    /** A half for each UDP socket, each on a thread beside the socket's own (`hand-out-N`, the
      * process's: `handOutThread`), noting its datagrams for the socket's thread to sign and write,
      * as the tick did. */
    case object Beside extends HandOut("beside")
    /** One half, on the tick's own thread, as the pass ran before it was cut in two. */
    case object Tick extends HandOut("tick")
    /** Nowhere: no half plays anything. Each tick's tape is written as ever and let go of at once, so
      * the pass hands nothing out and sends nothing: what the world's server costs alone, its telling
      * done elsewhere, as relays would do it (the world bench's `--hand-out=none`:
      * plans/mmo-scale-2-relays.md, *Before building anything*). Never a server's: `GRIDGAME_HAND_OUT`
      * doesn't take it. */
    case object Nowhere extends HandOut("none")

    /** Where a server may play them (`GRIDGAME_HAND_OUT`). */
    val all: Seq[HandOut] = Seq(Sockets, Beside, Tick)
    /** And where the world bench may: nowhere too. */
    val forBench: Seq[HandOut] = all :+ Nowhere

    def named(s: String, among: Seq[HandOut] = all): Option[HandOut] = among.find(_.name.equalsIgnoreCase(s.trim))

    def wanted(env: String => String = System.getenv): HandOut =
      Option(env("GRIDGAME_HAND_OUT")).flatMap(named(_)).getOrElse(Sockets)
  }

  /**
   * The thread the listeners' half for UDP socket `i` plays on (`hand-out-<i + 1>`): one for each
   * socket, the process's, made the first time it is asked for and shared by every world played here
   * (a zone server's zones too). A daemon: nothing waits on it to stop.
   */
  private val handOutThreads = new ConcurrentHashMap[Integer, ExecutorService]()
  private[server] def handOutThread(i: Int): Executor =
    handOutThreads.computeIfAbsent(i, _ => java.util.concurrent.Executors.newSingleThreadExecutor((r: Runnable) => {
      val t = new Thread(r, s"hand-out-${i + 1}")
      t.setDaemon(true)
      t
    }))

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

  /** One player, as the world keeps them: as someone spoken of, and where they listen (what they are
    * sent is their half's: Listeners). */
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
    /** The listeners' half that has them (theirs as a listener, by their UDP socket). */
    var half = 0
    /** The pass that first found them, last found them, last moved `here`, and last moved `cell`. */
    var bornIn = 0
    var round = 0
    var steppedIn = 0
    var turnedIn = 0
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
    /** The pets that follow them (a GOLD PETS; null for none), as built in the pass `petsRound`. */
    var pets: Array[Byte] = _
    var petsRound = 0
    /** The short number their steps name them by (0: none to give), their last whole update told,
      * and how many steps have been told as steps since. */
    var alias = 0
    var lastWhole: Array[Byte] = _
    var stepsSince = 0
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

  /** A world's sight cells laid out as one array, for a table of something per cell (the world's,
    * and each listeners' half's): which index a cell has, and none for one off the world (someone
    * standing off it is kept in the nearest). */
  private[game] final class Cells(width: Int, height: Int) {
    /** The cells along the world (`x - y`), the first and the last; down it (`x + y`) from 0. */
    val alongMin: Int = Math.floorDiv(-(height - 1), Sight.CellSize)
    val alongMax: Int = Math.floorDiv(width - 1, Sight.CellSize)
    val downMax: Int = Math.floorDiv(width + height - 2, Sight.CellSize)
    /** How many cells a row of the table has (a row: every cell along, at one down). */
    val across: Int = alongMax - alongMin + 1
    val count: Int = across * (downMax + 1)

    /** The index of the cell nearest (along, down) on the world: where someone standing there is kept. */
    def indexOf(along: Int, down: Int): Int = {
      val a = Math.max(alongMin, Math.min(alongMax, along)) - alongMin
      val d = Math.max(0, Math.min(downMax, down))
      d * across + a
    }

    /** The index of the cell (along, down), or -1: no such cell on the world. */
    def at(along: Int, down: Int): Int =
      if (along < alongMin || along > alongMax || down < 0 || down > downMax) -1
      else (down * across) + (along - alongMin)
  }
}
