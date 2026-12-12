package com.gridgame.server.cluster

import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.Player
import com.gridgame.common.protocol.{CrossingWord, GameEvent, GameEventPacket, LobbyFailure, MatchAssignPacket}
import com.gridgame.server.lobby.{Lobby, WorldZones}
import com.gridgame.server.net.Outbox
import com.google.gson.JsonObject

import java.security.SecureRandom
import java.util.UUID
import java.util.concurrent.{Executors, TimeUnit}
import scala.collection.mutable
import scala.jdk.CollectionConverters._

/** What the zones' director needs of the central server: its players, and what to do as one can't be
  * taken into the world, or is out of it. */
trait ZoneHost {
  def outbox: Outbox
  def getConnectedPlayer(playerId: UUID): Player
  /** `playerId` couldn't be taken into the world (no zone server had room, or none answered in time):
    * told why (a LobbyFailure), and out of the MMO. */
  def entryFailed(playerId: UUID, reason: Byte): Unit
  /** `playerId` is out of the world: out of their zone (they left it, lost their connection to its
    * server, never came), or its server went away. Out of the MMO; their client asks to go in again
    * if it still wants to (design/mmo.md, *Going in, and leaving*). */
  def leftTheWorld(playerId: UUID): Unit
  /** The last zone open has closed: the world's lobby may go, once nobody is in it (it stays while any
    * zone lingers: its id is the one every zone's players are told). */
  def zonesAllClosed(): Unit = ()
  /** A copy of the zone `name` has opened on its server, as `zone` (a tavern's is told its pit: ArenaDirector). */
  def zoneOpened(name: String, zone: UUID): Unit = ()
  /** `playerId` has arrived in a zone, `name` (whatever the pits had to tell them while they were on their way, now). */
  def arrivedInZone(playerId: UUID, name: String): Unit = ()
}

/**
 * The central server's side of the MMO's zones (design/mmo.md, *Going in, and leaving*, *Crossing*,
 * *Copies of a zone*; plans/mmo-scale-3-regions.md): which server hosts which zone, and who is in each or
 * on their way to it. It works on the servers registered on the control port (MatchDirector, which hands
 * it every message about a zone and tells it as servers register and go).
 *
 * Copies: a zone may be open more than once at a time, each **copy** on a server of its own choosing, a
 * world of its own with its own players and seats (`seatsOf`), nothing of one seen or heard in another.
 * Whoever goes into a zone (going in, at the hub; through a gate; back in after their zone's server was
 * lost) is sent to the fullest copy of it with a seat, so copies fill one at a time and the emptiest is
 * left to empty; with none, to one opened for them. While every copy anyone is in has passed nine tenths
 * of its seats, one more is kept open with nobody in it yet, ahead of need (copy two as copy one passes
 * nine tenths). A copy nobody is in closes its linger after it emptied, as any zone does, but not while it
 * is the one kept ahead. A death changes nothing here: a player is brought back in the copy they died in.
 * A copy a fellow of their party is in comes before the fullest (*Parties*, below).
 *
 * Going in: the hub's zone (the Citadel's, WorldRegistry.MmoHubZone) is opened when its first player is
 * on the way, on the registered server with the most room for zones ("open"), and each player is expected
 * there ("expect": who, a ticket, which arrival of theirs this is, where they come in). Only once the
 * zone's server says it expects them ("expecting") is the player told where to go (MATCH_ASSIGN: the
 * server's address, the ticket, the key it will show), so nobody arrives before their server knows them.
 * The client logs in there with the ticket, once, and is in; the server says so ("arrived"). A full hub
 * refuses going in (`refusal`) only when every copy of it is at its seats and no server has room for
 * another.
 *
 * Crossing: a zone's server says a player went through one of its gates ("crossing": the gate, the zone
 * and gate across, what they carry). They are a new arrival, expected in a copy of the zone across
 * (opened if there is none, as the hub's is) at that gate, carrying it, and sent there as anyone going in
 * is. Should no server have room for that zone after all, they go to the hub instead, carrying what they
 * had, and are told so (CROSSING TO_THE_HUB). Every gate refuses at its pad while the way through it is
 * shut, which the director tells every zone server as it changes ("ways"): a zone every copy of which is
 * at its seats with no server with room for another (FULL), or one not open that no server has room to
 * open (NO_ROOM). A kill made by a shot someone left in a zone behind them ("credit") goes on to wherever
 * they are now.
 *
 * Escorts (design/mmo.md, *Escorts*): one player in the whole world has each traveller at a time,
 * whichever zone, or copy of one, the two are in. A zone says as one of its players takes a traveller
 * and as an escort of one ends there ("escort": failed, brought home, given up); the director keeps who
 * has whom (`travellers`), and tells every zone server as that changes ("travellers"), which each holds
 * a take to. A take of a traveller someone else has (two copies of one zone taking them in the moment
 * before either was told) is called off where the taker is now ("untaken"). A player out of the world, or
 * going in afresh, lets theirs go: nobody is told an escort of theirs ended, and none needs to be.
 *
 * Parties (design/mmo.md, *Parties*: PartyDirector keeps them): whoever goes into a zone with a fellow of their party
 * in a copy of it with a seat goes to that copy, the fellows' copy before the fullest, so a party isn't split between
 * two copies of one zone (`fellowsOf`, which the parties' keeper sets: read without its lock). A player out of the world
 * is out of their party (`onOutOfTheWorld`, told once this lock is let go), and one arriving in a zone has it told
 * where they are (ZoneHost.arrivedInZone).
 *
 * Every arrival has a number of its own, which each answer about it carries: an answer about an arrival
 * since replaced (the player went in again, or crossed on) is known for what it is and changes nothing.
 *
 * - One already in the world who asks to go in again (their client lost its zone's server, or a crossing
 *   of theirs went nowhere) is taken out of the zone they were in ("remove") and in at the hub.
 * - Nobody expected within `waitMs` (no server with room registered, or the zone's server never
 *   answered "open" or "expect") is told they couldn't be taken in, and the zone's server to forget them.
 * - A zone empty `lingerMs` closes ("close"), as its last player went five minutes ago by default (the
 *   owner's, plans/mmo-scale-0-overview.md, *Decisions*, 4): one gone into again within that is as it
 *   was, its items, traps and fences with it.
 * - A zone server going away, or closing a zone of its own accord, loses its zones: whoever had been
 *   sent there is out of the world (their clients ask to go in again, and arrive at the hub on another
 *   server), and whoever was still on their way is sent to another.
 * - A zone server draining (its pod deleted: a rollout, a node drained) has its zones moved (design/mmo.md,
 *   *A zone server drained*): each zone's players are moved to another copy of it, its **destination**
 *   (the fullest other copy with room for them all, or one opened for them on the server with the most
 *   room), and once that is open the draining server is told to send them there ("move"). Each comes back
 *   "moving" with what they carry and the cell they stood on, and is a new arrival there, on that cell, as
 *   a crossing is at its gate; the zone left closes as its last has gone, at once. Nothing new goes to a
 *   zone being moved. With no server with room, it waits for one; the draining server stops in its own
 *   time, and whoever is still in the zone then is lost with it, as with any server going away.
 *
 * Messages to a zone server: open, expect, remove, credit, move, close; ways. From one: opened, failed,
 * expecting, arrived, left, crossing, moving, credit, closed (ZoneSpec).
 *
 * @param worldSeats the most players the world takes at once (the world's lobby's seats, `Lobby.Mmo`): the
 *                   central server's own cap, which every login, crossing and heartbeat goes through
 *                   (design/mmo.md, *How many it holds*), not the zones' (each copy seats its own)
 */
final class ZoneDirector(servers: () => Iterable[RegisteredServer], host: ZoneHost,
                         waitMs: Long = ZoneDirector.WaitMs, lingerMs: Long = ZoneDirector.LingerMs,
                         seatsOf: String => Int = ZoneDirector.seatsOf,
                         val worldSeats: Int = ZoneDirector.WorldSeats,
                         val entryZone: String = ZoneDirector.EntryZone)
    extends WorldZones with ArenaZones with PartyZones {
  import ZoneDirector._

  /** The clock everything here is timed on (an arrival's wait, a zone's opening and linger, a server refused a while,
    * someone away at a bout): the system's wall clock, or a test's (ZoneDirectorTest moves it on past a quarter of an
    * hour rather than wait one). */
  @volatile private[cluster] var clock: () => Long = () => System.currentTimeMillis()

  /** A copy of a zone opened, or being opened, on a server: who is in it or on their way to it. */
  private final class Zone(val spec: ZoneSpec, val server: RegisteredServer, val order: Long) {
    def id: UUID = spec.zone
    def name: String = spec.name
    def seats: Int = spec.seats
    val since: Long = clock()
    var opened = false
    // By player: the arrival they are in it by, or on their way to it by
    val members = new java.util.HashMap[UUID, Arrival]()
    // When its last member went (0: somebody is in it, or it is the copy kept ahead): closed lingerMs after
    var emptySince = 0L
    // Its server is draining: its players moved to another copy of it (`destination`), and it closed as
    // its last has gone; whether that server has been told to send them ("move"), which it is once the
    // destination is open
    var moving = false
    var moveSent = false
    var destination: Zone = _
    override def toString: String = s"${spec.label} ${id.toString.take(8)} on $server"
  }

  /** A player sent into the world: which arrival of theirs, the ticket for it, where they are going (the
    * zone's name, and the gate they come in by, or the hub), what they carry (null: going in afresh;
    * ZoneSpec.carriedJson's, which a kill made behind them adds to while they are on their way), and how
    * far it has got. */
  private final class Arrival(val playerId: UUID, val number: Long, val name: String, val colorRGB: Int,
                              val characterId: Byte, val lobbyId: Short, var zoneName: String, var at: String,
                              val carried: JsonObject) {
    val ticket: Array[Byte] = { val t = new Array[Byte](MatchAssignPacket.TicketSize); random.nextBytes(t); t }
    val since: Long = clock()
    // The copy it goes to (null: waiting for a server with room)
    var zone: Zone = _
    // The server of the zone it crossed out of: a building's inside is played there (`buildingFor`)
    var near: RegisteredServer = _
    // Away at a bout of a tavern's pit (design/mmo.md, *The tavern's pit*), to fight it or watch it (Arenas.Fighter,
    // Watcher), what they carry held here until it is over for them: -1, not away
    var away: Byte = -1
    // Back from a bout: their client starts the world afresh (GAME_STARTING), carrying what they had
    var fresh = false
    // Its zone's server was told to expect it
    var expectSent = false
    // The player was told where to go (MATCH_ASSIGN): from then on it is for them to come
    var assigned = false
    var arrived = false
    def crossing: Boolean = !ZoneSpec.AtHub.equals(at)
  }

  // Everything here is guarded by `lock`; what the central server is told (its lobbies) is told
  // after it is let go, as those take the world's lock, which is taken before this one
  private val lock = new Object
  private val zones = new java.util.HashMap[UUID, Zone]()
  // Each player in the world or on their way into it: their newest arrival
  private val arrivals = new java.util.HashMap[UUID, Arrival]()
  // Arrivals no server had room for yet, the oldest first
  private val waiting = new java.util.ArrayDeque[Arrival]()
  // A server that failed to open a zone (or never answered): none for it until then
  private val refusing = new java.util.HashMap[RegisteredServer, java.lang.Long]()
  // The ways into zones the zone servers were last told are shut, and why
  private var toldWays: Map[String, Byte] = Map.empty
  // Who has each traveller out with them (an escort's giver, by the name the code knows them by), and
  // who the zone servers were last told has
  private val travellers = new java.util.HashMap[String, UUID]()
  private var toldTravellers: Map[String, UUID] = Map.empty
  private var numbers = 0L
  // Zones opened since it began: which of a zone's copies is the oldest
  private var opening = 0L
  private val random = new SecureRandom()
  private val timer = Executors.newSingleThreadScheduledExecutor { r =>
    val t = new Thread(r, "ZoneDirector")
    t.setDaemon(true)
    t
  }
  timer.scheduleAtFixedRate(() => try tick() catch { case e: Throwable => System.err.println(s"Zones: $e") },
    TickMs, TickMs, TimeUnit.MILLISECONDS)

  def stop(): Unit = timer.shutdownNow()

  /** Zones open, or opening: every copy of every zone. */
  def zonesOpen: Int = lock.synchronized(zones.size())

  /** Copies of the zone of this name open, or opening, that players may be sent to (but one being moved
    * off a draining server). */
  def copiesOf(zoneName: String): Int = lock.synchronized(copies(zoneName).size)

  /** Players in the world or on their way into it. */
  def inTheWorld: Int = lock.synchronized(arrivals.size())

  /** Arrivals waiting for a server with room for a zone. */
  def queued: Int = lock.synchronized(waiting.size())

  /** Crossings from one zone into the next it has sent on, since it began. */
  def crossings: Long = crossingsSent.get()
  private val crossingsSent = new java.util.concurrent.atomic.AtomicLong()

  /** Players moved with their zone from a draining server to another copy of it, since it began. */
  def moves: Long = movesSent.get()
  private val movesSent = new java.util.concurrent.atomic.AtomicLong()

  /** The copy of a zone `playerId` is in or on their way to, if any. */
  def zoneOf(playerId: UUID): Option[UUID] = lock.synchronized {
    Option(arrivals.get(playerId)).flatMap(a => Option(a.zone)).map(_.id)
  }

  /** The name of the zone `playerId` is in or on their way to, if any. */
  def zoneNameOf(playerId: UUID): Option[String] = lock.synchronized {
    Option(arrivals.get(playerId)).map(_.zoneName)
  }

  /** Players in the zone of this name (every copy of it), or on their way to it. */
  def membersOf(zoneName: String): Int = lock.synchronized {
    zones.values().asScala.iterator.filter(_.name == zoneName).map(_.members.size()).sum
  }

  def isInTheWorld(playerId: UUID): Boolean = lock.synchronized(arrivals.containsKey(playerId))

  /** Who has the traveller `npc` out with them now, if anyone. */
  def travellerOutWith(npc: String): Option[UUID] = lock.synchronized(Option(travellers.get(npc)))

  /** The fellows of a player's party of players (PartyDirector, which sets it): read under this lock, without theirs. */
  @volatile var fellowsOf: UUID => Seq[UUID] = _ => Nil

  /** Told, once this lock is let go, of each player out of the world (PartyDirector: out of their party). */
  @volatile var onOutOfTheWorld: UUID => Unit = _ => ()

  /** Who `playerId` is in the world: their name, the character they play and the zone they are in or on their way to
    * (its place in `WorldRegistry.MmoAllZones`); null if they aren't in it. */
  def profileOf(playerId: UUID): ZoneDirector.Profile = lock.synchronized {
    val a = arrivals.get(playerId)
    if (a == null) null else ZoneDirector.Profile(a.name, a.characterId, WorldRegistry.mmoZoneIndex(a.zoneName))
  }

  /** `m` (made of the copy of the zone and the arrival) to the server of the zone `playerId` is in, if they are in one
    * there and not away at a bout: whether it went. */
  def sendToPlayer(playerId: UUID)(m: (UUID, Long) => JsonObject): Boolean = lock.synchronized {
    val a = arrivals.get(playerId)
    if (a != null && a.away < 0 && a.zone != null && a.expectSent && (zones.get(a.zone.id) eq a.zone) && a.zone.server.link.isOpen) {
      a.zone.server.link.send(m(a.zone.id, a.number))
      true
    } else false
  }

  /** What is to be told to the central server once the lock is let go. */
  private type Later = mutable.Buffer[() => Unit]

  /** `body` under the lock, then the copies of every zone put as the rules want them (`review`: one kept
    * ahead, the empty closed) and the zone servers told of any way that opened or shut, and of who has
    * which traveller if that changed; what the central server is to be told, after the lock is let go. */
  private def locked(body: Later => Unit): Unit = lockedTo[Unit](body)

  /** [[locked]], with what `body` says. */
  private def lockedTo[T](body: Later => T): T = {
    val later: Later = mutable.Buffer.empty
    val said = lock.synchronized {
      val hadZones = !zones.isEmpty
      val t = body(later)
      review(clock())
      tellWays()
      tellTravellers()
      if (hadZones && zones.isEmpty) later += (() => host.zonesAllClosed())
      t
    }
    later.foreach(f => try f() catch { case e: Exception => System.err.println(s"Zones: telling the server: $e") })
    said
  }

  private def who(playerId: UUID): String = playerId.toString.take(8)

  // ── The central server's side ──────────────────────────────────────────────

  /** Why `playerId` can't go into the world now (a LobbyFailure: every copy of the hub at its seats and no
    * server with room for another), or 0. Someone in it already (going in again) is let in whatever the hub
    * holds: they had a seat. */
  def refusal(playerId: UUID): Byte = lock.synchronized {
    if (arrivals.containsKey(playerId)) 0.toByte
    else {
      val hub = copies(HubZone)
      if (hub.nonEmpty && !hub.exists(hasSeat) && serverWithRoom() == null) LobbyFailure.HUB_FULL else 0.toByte
    }
  }

  def enter(lobby: Lobby, player: Player, charId: Byte): Unit = locked { later =>
    val pid = player.getId
    numbers += 1
    // (into the hub's zone, at its town; or the zone a dev tool asked for, at its: GRIDGAME_ENTRY_ZONE)
    val a = new Arrival(pid, numbers, player.getName, player.getColorRGB, charId, lobby.id, entryZone, ZoneSpec.AtHub, null)
    val before = arrivals.put(pid, a)
    // Out of where they were first ("remove" goes before the new "expect" on the same link); the zone they
    // leave is looked at only once the new arrival is placed (`locked`'s review): the hub's, when it is
    // the one they leave, isn't closed and opened again under them. Afresh, they carry nothing: whoever
    // walked with them is free
    if (before != null) {
      depart(before)
      letTravellersGo(pid)
    }
    send(a)
  }

  def leave(playerId: UUID): Unit = locked { later =>
    val a = arrivals.remove(playerId)
    if (a != null) {
      depart(a)
      later += (() => onOutOfTheWorld(playerId))
    }
  }

  // ── The servers' side (MatchDirector hands it these) ───────────────────────

  private[cluster] def registered(server: RegisteredServer): Unit = locked { _ =>
    dispatch()
    // A zone being moved waiting for room: there may be some now
    zones.values().asScala.toList.foreach(z => if (z.moving && !z.moveSent) moveIfOpen(z))
    // What every gate there is to refuse: with every other server if that changed, else on its own
    review(clock())
    if (!tellWays() && server.zones > 0) server.link.send(waysJson(toldWays))
    if (!tellTravellers() && server.zones > 0) server.link.send(travellersJson(toldTravellers))
  }

  private[cluster] def gone(server: RegisteredServer): Unit = locked { later =>
    refusing.remove(server)
    zones.values().asScala.filter(_.server eq server).toList.foreach(z => lost(z, "its server went away", later))
  }

  /**
   * `server` is draining (MatchDirector: its pod deleted, a rollout or a node drained): it is offered no
   * zone, and each it hosts is moved. One nobody is in (lingering, or a copy kept ahead) closes now; one not
   * open yet closes, whoever is on their way to it waiting for it elsewhere; the rest are moved, each to its
   * destination (the fullest other copy of it with room for everyone in it, or one opened for them on the
   * server with the most room), its server told "move" as that is open, each of its players a new arrival
   * there ("moving").
   */
  private[cluster] def draining(server: RegisteredServer): Unit = locked { _ =>
    val there = zones.values().asScala.filter(_.server eq server).toList
    there.foreach { z =>
      if (!z.opened) {
        zones.remove(z.id)
        forget(z)
        server.link.send(ZoneSpec.about("close", z.id))
        println(s"Zones: $z not opened after all: its server is draining")
        requeue(z)
      } else if (z.members.isEmpty) close(z)
      else if (!z.moving) {
        z.moving = true
        println(s"Zones: moving $z, its server draining: ${z.members.size()} in it or on their way")
      }
    }
    // Every one of them marked first, so none is chosen as another's destination
    there.foreach(moveIfOpen)
    dispatch()
  }

  private[cluster] def onMessage(server: RegisteredServer, msg: JsonObject): Unit = locked { later =>
    val kind = ControlLink.kindOf(msg)
    val id = ZoneSpec.zoneOf(msg)
    val z = if (id == null) null else zones.get(id)
    if (kind == "credit") credit(msg)
    // Whoever's it is now, wherever they are: not the zone's to say
    else if (kind == "escort") escort(msg)
    else if (z == null || (z.server ne server)) {
      // About a zone closed or lost here already, which crossed the close on the link: its "closed",
      // a "left", a "crossing" or an "arrived" from as it closed
      if (kind != "closed" && kind != "left")
        println(s"Zones: '$kind' from $server about no zone of its here (closed already); ignored")
    } else kind match {
      case "opened" =>
        z.opened = true
        println(s"Zones: $z open (${z.members.size()} on their way)")
        later += (() => host.zoneOpened(z.name, z.id))
        z.members.values().asScala.toList.foreach(a => if (!a.expectSent) expect(a, z))
        // The destination of a zone being moved: its draining server sends everyone here now
        zones.values().asScala.toList.foreach(m => if (m.moving && (m.destination eq z)) moveIfOpen(m))

      case "failed" =>
        // It couldn't open it: whoever was on their way waits for another server, and this one is
        // offered no zone for a while
        System.err.println(s"Zones: $z failed to open: ${if (msg.has("why")) msg.get("why").getAsString else "?"}")
        refusing.put(server, clock() + RefusedForMs)
        zones.remove(z.id)
        forget(z)
        requeue(z)
        dispatch()

      case "expecting" =>
        val a = current(z, msg)
        if (a != null && !a.assigned) assign(a, z)

      case "arrived" =>
        val a = current(z, msg)
        if (a != null) {
          a.arrived = true
          later += (() => host.arrivedInZone(a.playerId, z.name))
        }

      case "left" =>
        val a = current(z, msg)
        if (a != null) {
          arrivals.remove(a.playerId, a)
          z.members.remove(a.playerId, a)
          later += (() => host.leftTheWorld(a.playerId))
          later += (() => onOutOfTheWorld(a.playerId))
        }

      case "crossing" => crossed(z, msg)

      case "moving" => moved(z, msg)

      case "closed" =>
        // Closed by its server, unasked (its world failed): lost, as if the server had gone
        lost(z, "its server closed it", later)

      case other => System.err.println(s"Zones: '$other' from $server, ignored")
    }
  }

  /** The player sent where to go: the zone's server, their ticket, the key it will show. Told here,
    * under the lock: a leave can't come between the decision and the telling. */
  private def assign(a: Arrival, z: Zone): Unit = {
    a.assigned = true
    val p = host.getConnectedPlayer(a.playerId)
    if (p != null) {
      host.outbox.send(MatchAssignPacket.address(host.outbox.nextSeq(), a.playerId, z.server.address,
        z.server.port, a.ticket), p)
      host.outbox.send(MatchAssignPacket.identity(host.outbox.nextSeq(), a.playerId, z.server.keyHash), p)
    }
  }

  /** The arrival a message is about, if it is still the player's newest and in that zone. */
  private def current(z: Zone, msg: JsonObject): Arrival = {
    val pid = ZoneSpec.playerOf(msg)
    val a = if (pid == null) null else arrivals.get(pid)
    if (a != null && (a.zone eq z) && a.number == ZoneSpec.arrivalOf(msg)) a else null
  }

  // ── Crossing ───────────────────────────────────────────────────────────────

  /**
   * A player went through a gate of `z` ("crossing"): out of it, and a new arrival in a copy of the zone
   * across (the fullest with a seat, or one opened for them), at the gate across, carrying what they
   * carried. Their way through was open when they stepped onto the pad (the zone's server refuses it while
   * it is shut), so a zone that filled meanwhile takes them all the same: a seat or two over, for a moment,
   * is better than a player turned back in neither zone.
   */
  private def crossed(z: Zone, msg: JsonObject): Unit = {
    val a = current(z, msg)
    if (a == null) return
    val to = if (msg.has("to")) msg.get("to").getAsString else null
    val toGate = if (msg.has("toGate")) msg.get("toGate").getAsString else null
    val carried = if (msg.has("carried") && msg.get("carried").isJsonObject) msg.getAsJsonObject("carried") else null
    if (to == null || toGate == null || carried == null || !WorldRegistry.MmoAllZones.contains(to)) {
      System.err.println(s"Zones: ${who(a.playerId)} crossed out of $z into '$to', which is no zone; they go in again at the hub")
      return
    }
    z.members.remove(a.playerId, a)
    numbers += 1
    crossingsSent.incrementAndGet()
    val character = if (carried.has("character")) carried.get("character").getAsByte else a.characterId
    val next = new Arrival(a.playerId, numbers, a.name, a.colorRGB, character, a.lobbyId, to, toGate, carried)
    next.near = z.server
    arrivals.put(a.playerId, next)
    println(s"Zones: ${who(a.playerId)} crossed out of $z by its ${if (msg.has("gate")) msg.get("gate").getAsString else "?"} " +
      s"gate, into $to")
    send(next)
  }

  // ── A zone moved off a draining server ─────────────────────────────────────

  /** `z` (being moved) given its destination, if it has none (or lost it): the fullest other copy of its
    * zone with room for everyone in it, or one opened for them on the server with the most room (none with
    * room: tried again every tick); and its server told to send them there ("move") once that is open. */
  private def moveIfOpen(z: Zone): Unit = if (z.moving && !z.moveSent && (zones.get(z.id) eq z)) {
    val d0 = z.destination
    if (d0 == null || !(zones.get(d0.id) eq d0) || d0.moving) {
      // Not counted against any copy while one is chosen for them
      z.destination = null
      val coming = z.members.size()
      val room = copies(z.name).filter(c => load(c) + coming <= c.seats)
      z.destination = if (room.nonEmpty) room.maxBy(c => (load(c), -c.order)) else openCopy(z.name, z.spec.lobbyId)
      if (z.destination != null) println(s"Zones: $z to be moved to ${z.destination} ($coming in it or on their way)")
    }
    val d = z.destination
    if (d != null && d.opened) {
      z.moveSent = true
      z.server.link.send(ZoneSpec.about("move", z.id))
      println(s"Zones: $z moves to $d")
    }
  }

  /**
   * A player of `z`, a zone being moved, sent out of it by its server ("moving"): a new arrival in its
   * destination, carrying what they carried, on the cell they stood on, sent there as anyone is (or, should
   * that be gone, wherever anyone going into the zone would go; with nowhere, to the hub, told so, as a
   * crossing would be).
   */
  private def moved(z: Zone, msg: JsonObject): Unit = {
    val a = current(z, msg)
    if (a == null) return
    val carried = if (msg.has("carried") && msg.get("carried").isJsonObject) msg.getAsJsonObject("carried") else null
    if (carried == null || !msg.has("x") || !msg.has("y")) {
      System.err.println(s"Zones: ${who(a.playerId)} moved out of $z with nothing to say where or what they carry; ignored")
      return
    }
    z.members.remove(a.playerId, a)
    numbers += 1
    movesSent.incrementAndGet()
    val character = if (carried.has("character")) carried.get("character").getAsByte else a.characterId
    val at = ZoneSpec.atCell(msg.get("x").getAsInt, msg.get("y").getAsInt)
    val next = new Arrival(a.playerId, numbers, a.name, a.colorRGB, character, a.lobbyId, z.name, at, carried)
    arrivals.put(a.playerId, next)
    println(s"Zones: ${who(a.playerId)} moved out of $z, to ${Option(z.destination).getOrElse("another copy")} at $at")
    send(next, z.destination)
  }

  /** A kill by a shot `killer` left in a zone behind them ("credit"): theirs wherever they are now. */
  private def credit(msg: JsonObject): Unit = {
    val killer = ZoneSpec.playerOf(msg)
    val a = if (killer == null) null else arrivals.get(killer)
    if (a == null) return
    val z = a.zone
    if (z != null && a.expectSent) {
      val m = ZoneSpec.about("credit", z.id, killer, a.number)
      if (msg.has("victim")) m.add("victim", msg.get("victim"))
      if (msg.has("character")) m.add("character", msg.get("character"))
      z.server.link.send(m)
    } else if (a.carried != null) ZoneSpec.creditCarried(a.carried)
  }

  /**
   * A zone's word on an escort ("escort"): `player` there took the traveller `npc` (taken), or is done with
   * them (not: failed, brought home, given up, called off). One player in the world at a time: a take of
   * one someone else in the world has is called off where the taker is now ("untaken"), and the traveller
   * stays theirs; a take of one whose holder is out of the world is the taker's.
   */
  private def escort(msg: JsonObject): Unit = {
    val pid = ZoneSpec.playerOf(msg)
    val npc = if (msg.has("npc")) msg.get("npc").getAsString else null
    if (pid == null || npc == null) return
    val holder = travellers.get(npc)
    if (!(msg.has("taken") && msg.get("taken").getAsBoolean)) {
      if (pid.equals(holder)) travellers.remove(npc)
    } else if (holder == null || holder.equals(pid) || !arrivals.containsKey(holder)) {
      if (arrivals.containsKey(pid)) travellers.put(npc, pid)
    } else {
      val a = arrivals.get(pid)
      println(s"Zones: ${who(pid)} took $npc, whom ${who(holder)} has: called off")
      if (a != null && a.zone != null && a.expectSent && zones.get(a.zone.id) == a.zone) {
        val m = ZoneSpec.about("untaken", a.zone.id, pid, a.number)
        m.addProperty("npc", npc)
        a.zone.server.link.send(m)
      }
    }
  }

  /** Whoever walked with `playerId` free: they carry nothing now. */
  private def letTravellersGo(playerId: UUID): Unit =
    travellers.values().removeIf(h => h.equals(playerId))

  /** Every zone server told who has which traveller, when that changed since they were last told (a
    * holder out of the world letting theirs go here). Whether it had. */
  private def tellTravellers(): Boolean = {
    travellers.values().removeIf(h => !arrivals.containsKey(h))
    val out = travellers.asScala.toMap
    if (out == toldTravellers) false
    else {
      toldTravellers = out
      val m = travellersJson(out)
      servers().foreach(s => if (s.zones > 0 && s.link.isOpen) s.link.send(m))
      println(s"Zones: travellers out: ${if (out.isEmpty) "none" else out.toSeq.sortBy(_._1).map { case (n, h) => s"$n with ${who(h)}" }.mkString(", ")}")
      true
    }
  }

  private def travellersJson(out: Map[String, UUID]): JsonObject = {
    val m = ControlLink.message("travellers")
    val o = new JsonObject
    out.foreach { case (npc, holder) => o.addProperty(npc, holder.toString) }
    m.add("out", o)
    m
  }

  // ── A tavern's pit (ArenaDirector: design/mmo.md, *The tavern's pit*) ─────

  /** Where `playerId` is, for a tavern's pit: the zone they are in, on their way to, or away at a bout from, and
    * whether they have arrived there and whether they are away; null if they aren't in the world. */
  def whereabouts(playerId: UUID): ZoneDirector.Whereabouts = lock.synchronized {
    val a = arrivals.get(playerId)
    if (a == null) null
    else ZoneDirector.Whereabouts(a.zoneName, a.away < 0 && a.arrived && a.zone != null && (zones.get(a.zone.id) eq a.zone),
      a.away >= 0)
  }

  /** Take `playerId` out of the tavern `tavern`, which they are in, to a bout of its pit (`role`: Arenas.Fighter,
    * Watcher): its zone's server told ("arena-out"), which takes them out as through a door and says so ("arena-gone").
    * Whether they are there to be taken: arrived in that tavern, not on their way anywhere. */
  def sendToArena(playerId: UUID, tavern: String, role: Byte): Boolean = lock.synchronized {
    val a = arrivals.get(playerId)
    if (a == null || a.away >= 0 || !a.arrived || a.zone == null || a.zone.name != tavern || !(zones.get(a.zone.id) eq a.zone)) false
    else { a.zone.server.link.send(ArenaSpec.outJson(a.zone.id, playerId, a.number, role)); true }
  }

  /** Nobody is to go from where `playerId` is to a bout after all (one they were to fight was called off as they
    * waited, dead, to go). */
  def calledOffArena(playerId: UUID): Unit = lock.synchronized {
    val a = arrivals.get(playerId)
    if (a != null && a.away < 0 && a.zone != null && (zones.get(a.zone.id) eq a.zone))
      a.zone.server.link.send(ZoneSpec.about("arena-calledoff", a.zone.id, playerId, a.number))
  }

  /**
   * A player a tavern's zone took out to a bout of its pit ("arena-gone"): out of that zone, and **away** until the
   * bout is over for them, what they carry held here (an arrival of their own, in no zone, never given up on for
   * waiting; `backFromArena` sends them back into the tavern with it). Their id, if the message is about their newest
   * arrival in that zone; else null.
   */
  def wentToArena(server: RegisteredServer, msg: JsonObject): UUID = lockedTo { _ =>
    val id = ZoneSpec.zoneOf(msg)
    val z = if (id == null) null else zones.get(id)
    val a = if (z == null || (z.server ne server)) null else current(z, msg)
    val carried = if (msg.has("carried") && msg.get("carried").isJsonObject) msg.getAsJsonObject("carried") else null
    if (a == null || carried == null) null
    else {
      z.members.remove(a.playerId, a)
      numbers += 1
      val character = if (carried.has("character")) carried.get("character").getAsByte else a.characterId
      val away = new Arrival(a.playerId, numbers, a.name, a.colorRGB, character, a.lobbyId, z.name, ZoneSpec.FromArena, carried)
      away.near = z.server
      away.away = ArenaSpec.roleOf(msg)
      // Never given up on for not coming: they are where they are meant to be
      away.assigned = true
      arrivals.put(a.playerId, away)
      println(s"Zones: ${who(a.playerId)} went out of $z to a bout of its pit")
      a.playerId
    }
  }

  /** `playerId`, away at a bout, back into the tavern they went to it from: whether they were away. */
  def backFromArena(playerId: UUID): Boolean = lockedTo { _ =>
    val a = arrivals.get(playerId)
    if (a == null || a.away < 0) false else { back(a); true }
  }

  /** An arrival away at a bout, back into its tavern: told so (CROSSING FROM_THE_ARENA, on their session here), and a
    * new arrival there (a copy of the tavern beside its town, as a door's), carrying what they had, their client
    * starting the world afresh. */
  private def back(a: Arrival): Unit = {
    numbers += 1
    val next = new Arrival(a.playerId, numbers, a.name, a.colorRGB, a.characterId, a.lobbyId, a.zoneName, ZoneSpec.FromArena,
      a.carried)
    next.near = a.near
    next.fresh = true
    arrivals.put(a.playerId, next)
    val p = host.getConnectedPlayer(a.playerId)
    val index = WorldRegistry.mmoZoneIndex(a.zoneName)
    if (p != null) host.outbox.send(new GameEventPacket(host.outbox.nextSeq(), a.playerId, GameEvent.CROSSING, a.lobbyId,
      0, 0.toShort, 0.toShort, null, CrossingWord.FROM_THE_ARENA, 0.toShort, 0.toShort,
      (if (index >= 0) index else 0).toByte), p)
    println(s"Zones: ${who(a.playerId)} back from a bout, into ${a.zoneName}")
    send(next)
  }

  /**
   * The book of a tavern's pit has a word for `playerId`, and gold for their purse (`w.pay`), wherever they are: their
   * zone's server told ("arena-word"), which pays them and tells them, or says it couldn't ("arena-unpaid", and this
   * is asked again); on their way somewhere, or away at a bout, the gold put in what they carry and the word kept
   * by whoever asked, for when they have arrived. Not if `notArrival` is the arrival they are still by (it was
   * there, and they weren't). Where it went: [[ZoneDirector.Told]], [[ZoneDirector.Carried]] (the word not
   * yet), or [[ZoneDirector.Nowhere]] (someone out of the world, or going in afresh).
   */
  def tellPlayer(playerId: UUID, w: ArenaSpec.Word, notArrival: Long): Int = lock.synchronized {
    val a = arrivals.get(playerId)
    if (a == null || a.number == notArrival) ZoneDirector.Nowhere
    else if (a.away < 0 && a.zone != null && a.expectSent && (zones.get(a.zone.id) eq a.zone)) {
      a.zone.server.link.send(ArenaSpec.wordJson("arena-word", a.zone.id, playerId, a.number, w))
      ZoneDirector.Told
    } else if (w.pay <= 0 || ZoneSpec.goldCarried(a.carried, w.pay)) ZoneDirector.Carried
    else ZoneDirector.Nowhere
  }

  /** Every open copy of the zone `name` (a tavern's, told its pit) sent `m` of its id. */
  def tellCopies(name: String, m: UUID => JsonObject): Unit = lock.synchronized {
    zones.values().asScala.foreach(z => if (z.name == name && z.opened && z.server.link.isOpen) z.server.link.send(m(z.id)))
  }

  /** The copy of a zone `zone` is, if it is open: its name. */
  def nameOfZone(zone: UUID): String = lock.synchronized { val z = zones.get(zone); if (z == null) null else z.name }

  // ── Copies, placing and leaving ────────────────────────────────────────────

  /** The copies of the zone `name` open or opening that players may be sent to (every one but those being
    * moved off a draining server), the oldest first. */
  private def copies(name: String): Seq[Zone] =
    zones.values().asScala.iterator.filter(z => z.name == name && !z.moving).toSeq.sortBy(_.order)

  /** Who `z` has, or is to have: its members (in it, or on their way to it), and the players of any zone
    * being moved to it who haven't come yet. What its seats are held against. */
  private def load(z: Zone): Int = {
    var n = z.members.size()
    zones.values().forEach(m => if (m.moving && (m.destination eq z)) n += m.members.size())
    n
  }

  private def hasSeat(z: Zone): Boolean = load(z) < z.seats

  /** Past nine tenths of its seats: while every copy of a zone anyone is in is, one more is kept ahead. */
  private def pastNineTenths(z: Zone): Boolean = load(z).toLong * 10 > z.seats.toLong * 9

  /**
   * The copy of the zone `name` an arrival goes to: the fullest open or opening with a seat for them (the
   * oldest of equals), so copies fill one at a time and the emptiest is left to empty; with none, one opened
   * on the server with the most room for zones (all else equal, the one with the fewest slots of matches
   * taken, then the first registered); with no server with room either, the emptiest there is, a seat over
   * (their way in was open when they took it: better a seat or two over for a moment than a player turned
   * back in neither zone). Null if it has no copy and no server has room for one.
   */
  private def zoneFor(name: String, lobbyId: Short, near: RegisteredServer = null, playerId: UUID = null): Zone = {
    if (WorldRegistry.isMmoInterior(name)) return buildingFor(name, lobbyId, near, playerId)
    if (WorldRegistry.isMmoAdventure(name)) return adventureFor(name, lobbyId, near, playerId)
    val open = copies(name)
    val withSeat = open.filter(hasSeat)
    val fellows = fellowsCopy(playerId, withSeat)
    if (fellows != null) fellows
    else if (withSeat.nonEmpty) withSeat.maxBy(c => (load(c), -c.order))
    else {
      val made = openCopy(name, lobbyId)
      if (made != null) made
      else if (open.nonEmpty) open.minBy(c => (load(c), c.order))
      else null
    }
  }

  /**
   * The copy of a building's inside an arrival goes to (design/mmo.md, *Buildings*): one on `near`, the
   * server of the zone they crossed out of (the copy of the town whose door they went in by), the fullest
   * there with a seat, or one opened there for them whatever its room; with `near` gone or draining, the
   * fullest copy anywhere with a seat, or one opened on another server (`buildingServer`). A building's
   * inside takes no room for zones: whoever goes in has left the town, so the server hosting both plays
   * the same players it did, in two worlds instead of one, and the zone servers' room (a pod of three cores
   * a zone, on Kubernetes) goes on what it measures, a zone's crowd. So a door never refuses for want of a
   * seat or of room. Null only if no zone server will do at all.
   */
  private def buildingFor(name: String, lobbyId: Short, near: RegisteredServer, playerId: UUID = null): Zone = {
    val open = copies(name)
    if (usable(near)) {
      val there = open.filter(c => (c.server eq near) && hasSeat(c))
      val fellows = fellowsCopy(playerId, there)
      if (fellows != null) fellows
      else if (there.nonEmpty) there.maxBy(c => (load(c), -c.order)) else openCopy(name, lobbyId, near)
    } else {
      val withSeat = open.filter(hasSeat)
      val fellows = fellowsCopy(playerId, withSeat)
      if (fellows != null) fellows
      else if (withSeat.nonEmpty) withSeat.maxBy(c => (load(c), -c.order))
      else openCopy(name, lobbyId)
    }
  }

  /**
   * The copy of an adventure an arrival goes to (design/mmo.md, *Adventures*): **a copy a party**, never a stranger's.
   * The one their party (of players: Parties) is in or on their way to, if it has a seat; else, on `near` (the server of
   * the zone they crossed out of, as a building's inside is: `buildingFor`) or, with that gone or draining, anywhere, a
   * copy nobody is in or on their way to (one lingering since its last left: its waves begin again from the first with
   * nobody in it, server/game `Waves`), or one opened for them there whatever its room. Coming back up through its door
   * goes where any crossing into its zone goes. Null only if no zone server will do at all.
   */
  private def adventureFor(name: String, lobbyId: Short, near: RegisteredServer, playerId: UUID = null): Zone = {
    val open = copies(name)
    val fellows = if (playerId == null) Nil else fellowsOf(playerId)
    if (fellows.nonEmpty) {
      val theirs = open.filter(c => hasSeat(c) && fellows.exists(f => c.members.containsKey(f)))
      if (theirs.nonEmpty) return theirs.maxBy(c => (fellows.count(f => c.members.containsKey(f)), -c.order))
    }
    val here = usable(near)
    val empty = open.filter(c => load(c) == 0 && (!here || (c.server eq near)))
    if (empty.nonEmpty) empty.minBy(_.order)
    else if (here) openCopy(name, lobbyId, near)
    else openCopy(name, lobbyId)
  }

  /** Of `candidates` (copies of one zone, each with a seat), the one most of `playerId`'s party is in or on their way
    * to, the fullest of equals; null if none of their fellows is in any (or there is only one to go to anyway). */
  private def fellowsCopy(playerId: UUID, candidates: Seq[Zone]): Zone = {
    if (playerId == null || candidates.size < 2) return null
    val fellows = fellowsOf(playerId)
    if (fellows.isEmpty) return null
    val withFellows = candidates.map(c => c -> fellows.count(f => c.members.containsKey(f))).filter(_._2 > 0)
    if (withFellows.isEmpty) null else withFellows.maxBy { case (c, n) => (n, load(c), -c.order) }._1
  }

  /** Can a zone be opened on `s` (whatever its room): registered, its link up, hosting zones at all, not
    * draining, and not one that failed to open one a moment ago. */
  private def usable(s: RegisteredServer): Boolean = s != null && s.zones > 0 && s.link.isOpen && !s.draining && {
    val until = refusing.get(s)
    until == null || clock() >= until.longValue
  }

  /** Where a copy of the building `name` (or the adventure: `adventureFor`) is opened when nobody is coming from a
    * server to open it on (a draining server's copy moved, a crosser whose server went): a server playing a copy of its
    * town (an adventure's zone), the one with the most players there; else the one with the most room for zones; else
    * any that will do. */
  private def buildingServer(name: String): RegisteredServer = {
    val town = WorldRegistry.mmoTownOf(name)
    val towns = copies(town).filter(c => usable(c.server))
    if (towns.nonEmpty) towns.maxBy(c => (load(c), -c.order)).server
    else {
      val roomy = serverWithRoom()
      if (roomy != null) roomy
      else servers().filter(usable).toSeq.sortBy(_.order).headOption.orNull
    }
  }

  /** A new copy of the zone `name` opened on `on`, or on the server with the most room for zones (a
    * building's inside where `buildingServer` says), numbered the lowest none of its others open has; null
    * if no server has room. */
  private def openCopy(name: String, lobbyId: Short, on: RegisteredServer = null): Zone = {
    val s = if (on != null) on else if (WorldRegistry.isMmoBeyondADoor(name)) buildingServer(name) else serverWithRoom()
    if (s == null) return null
    val taken = zones.values().asScala.iterator.filter(_.name == name).map(_.spec.copy).toSet
    val copy = Iterator.from(1).find(n => !taken.contains(n)).get
    opening += 1
    val z = new Zone(ZoneSpec(UUID.randomUUID(), name, WorldRegistry.mmoZoneFile(name), lobbyId, seatsOf(name), copy), s, opening)
    zones.put(z.id, z)
    s.link.send(z.spec.toJson)
    println(s"Zones: opening $z${if (copy > 1) s" (${copies(name).size} copies of $name open or opening)" else ""}")
    z
  }

  /** The registered server a zone would be opened on now, or null if none has room. Its room is for zones
    * of the nine: a building's inside takes none of it (`buildingFor`), nor does an adventure (`adventureFor`). */
  private def serverWithRoom(): RegisteredServer = {
    val now = clock()
    def room(s: RegisteredServer): Int =
      s.zones - zones.values().asScala.count(z => (z.server eq s) && !WorldRegistry.isMmoBeyondADoor(z.name))
    val candidates = servers().filter { s =>
      val until = refusing.get(s)
      s.link.isOpen && !s.draining && room(s) > 0 && (until == null || now >= until.longValue)
    }
    if (candidates.isEmpty) null else candidates.maxBy(s => (room(s), -s.used, -s.order))
  }

  /** `a` to `into` (the destination of the zone they were moved out of), if it is still there to go to,
    * else to the copy of its zone anyone would go to (opened if need be); or, crossing into a zone no server
    * has room for, to the hub instead (told so); else it waits for a server with room. */
  private def send(a: Arrival, into: Zone = null): Unit = {
    val target = if (into != null && (zones.get(into.id) eq into) && !into.moving) into else zoneFor(a.zoneName, a.lobbyId, a.near, a.playerId)
    if (target != null) place(a, target)
    else if (a.crossing && a.zoneName != HubZone) {
      println(s"Zones: no server has room for ${a.zoneName}: ${who(a.playerId)} goes to the hub instead")
      val p = host.getConnectedPlayer(a.playerId)
      if (p != null) host.outbox.send(new GameEventPacket(host.outbox.nextSeq(), a.playerId, GameEvent.CROSSING, a.lobbyId,
        0, 0.toShort, 0.toShort, null, CrossingWord.TO_THE_HUB, 0.toShort, 0.toShort,
        WorldRegistry.mmoZoneIndex(HubZone).toByte), p)
      a.zoneName = HubZone
      a.at = ZoneSpec.AtHub
      send(a)
    } else {
      waiting.add(a)
      println(s"Zones: ${who(a.playerId)} waits for a server with room for ${a.zoneName} (${servers().size} registered)")
    }
  }

  private def place(a: Arrival, z: Zone): Unit = {
    a.zone = z
    z.members.put(a.playerId, a)
    z.emptySince = 0L
    if (z.opened) expect(a, z)
  }

  private def expect(a: Arrival, z: Zone): Unit = {
    a.expectSent = true
    z.server.link.send(new ZoneArrival(z.id, a.playerId, a.number, a.name, a.colorRGB, a.characterId, a.ticket,
      a.at, if (a.carried != null) a.carried else new JsonObject, a.fresh).toJson)
  }

  /** `a` is no longer on its way anywhere, nor in its zone (whose server is told, if it was told of it). */
  private def depart(a: Arrival): Unit = {
    waiting.remove(a)
    val z = a.zone
    if (z != null) {
      z.members.remove(a.playerId, a)
      if (a.expectSent && zones.get(z.id) == z) z.server.link.send(ZoneSpec.about("remove", z.id, a.playerId, a.number))
    }
  }

  /**
   * Every zone's copies as the rules want them, after anything that changed who is where or which servers
   * have room (and every tick, for lingers):
   * - a zone being moved closes once nobody is left in it or on their way to it, at once: its destination
   *   is the zone now;
   * - while every copy of a zone that anyone is in (or on their way to) is past nine tenths of its seats,
   *   one more is kept open with nobody in it yet (opened on the server with the most room if there is
   *   none, and if one has room): copy two as copy one passes nine tenths, three as two does. The next to
   *   come finds it open, rather than waiting for a world to load, or for a server the autoscaler adds;
   * - every other copy nobody is in closes `lingerMs` after it emptied, at once with no linger: a second
   *   copy as the first does. One gone into again within its linger is as it was, and a crowd swelling and
   *   ebbing about the mark has its copy opened and closed once a linger at most, not at every step.
   */
  private def review(now: Long): Unit = {
    zones.values().asScala.toList.foreach(z => if (z.moving && z.members.isEmpty && (zones.get(z.id) eq z)) close(z))
    val named = zones.values().asScala.iterator.filter(!_.moving).map(z => z.name -> z.spec.lobbyId).toMap
    named.foreach { case (name, lobbyId) =>
      val all = copies(name)
      val (empty, busy) = all.partition(load(_) == 0)
      val ahead =
        // (none for a building's inside or an adventure: a copy of it opens on the server its comer is on, as they come)
        if (WorldRegistry.isMmoBeyondADoor(name) || busy.isEmpty || !busy.forall(pastNineTenths)) null
        else if (empty.nonEmpty) empty.head
        else openCopy(name, lobbyId)
      empty.foreach { z =>
        if (z eq ahead) z.emptySince = 0L
        else {
          if (z.emptySince == 0L) z.emptySince = now
          if (lingerMs <= 0L || (z.opened && now - z.emptySince >= lingerMs)) close(z)
        }
      }
    }
  }

  private def close(z: Zone): Unit = {
    zones.remove(z.id)
    forget(z)
    z.server.link.send(ZoneSpec.about("close", z.id))
    println(s"Zones: closing $z: ${if (z.moving) "moved, nobody is left in it" else "nobody is in it"}")
  }

  /** `z` is gone: a zone that was being moved there chooses its destination again (or its players, coming
    * already, go wherever anyone would). */
  private def forget(z: Zone): Unit =
    zones.values().forEach(m => if (m.destination eq z) m.destination = null)

  /** Its members who were still on their way, waiting again for a zone. */
  private def requeue(z: Zone): Unit =
    z.members.values().asScala.toList.foreach { a =>
      z.members.remove(a.playerId, a)
      if (arrivals.get(a.playerId) eq a) {
        a.zone = null
        a.expectSent = false
        waiting.add(a)
      }
    }

  /** A zone gone with its server (or closed by it): whoever had been sent there is out of the world,
    * and whoever was still on their way waits for another. */
  private def lost(z: Zone, why: String, later: Later): Unit = {
    zones.remove(z.id)
    forget(z)
    println(s"Zones: $z lost ($why), ${z.members.size()} in it or on their way")
    z.members.values().asScala.toList.foreach { a =>
      if (a.assigned) {
        z.members.remove(a.playerId, a)
        if (arrivals.remove(a.playerId, a)) {
          later += (() => host.leftTheWorld(a.playerId))
          later += (() => onOutOfTheWorld(a.playerId))
        }
      }
    }
    requeue(z)
    dispatch()
  }

  /** Arrivals waiting, oldest first, to their zone while there is one to go to (or, crossing, to the
    * hub's instead). */
  private def dispatch(): Unit = {
    var going = true
    while (going && !waiting.isEmpty) {
      val a = waiting.peekFirst()
      val z = zoneFor(a.zoneName, a.lobbyId, a.near, a.playerId)
      if (z != null) {
        waiting.pollFirst()
        place(a, z)
      } else if (a.crossing && a.zoneName != HubZone) {
        waiting.pollFirst()
        send(a)
      } else going = false
    }
  }

  /** The ways into zones that are shut now, and why: a zone every copy of which is at its seats, with no
    * server with room for another (FULL); one not open (or being moved, with nowhere to move to yet) that
    * no server has room to open (NO_ROOM). */
  private def shutWays(): Map[String, Byte] = {
    val withRoom = serverWithRoom() != null
    // (Not a building's inside or an adventure: its door never refuses for want of a seat or of room, `buildingFor`,
    // `adventureFor`)
    WorldRegistry.MmoZones.iterator.flatMap { name =>
      val open = copies(name)
      if (open.isEmpty) { if (withRoom) None else Some(name -> CrossingWord.NO_ROOM) }
      else if (!withRoom && !open.exists(hasSeat)) Some(name -> CrossingWord.FULL)
      else None
    }.toMap
  }

  /** Every zone server told which ways are shut, when that has changed since they were last told.
    * Whether it had. */
  private def tellWays(): Boolean = {
    val ways = shutWays()
    if (ways == toldWays) false
    else {
      toldWays = ways
      val m = waysJson(ways)
      servers().foreach(s => if (s.zones > 0 && s.link.isOpen) s.link.send(m))
      println(s"Zones: ways shut: ${if (ways.isEmpty) "none" else ways.map { case (z, w) => s"$z (${CrossingWord.nameOf(w)})" }.mkString(", ")}")
      true
    }
  }

  private def waysJson(ways: Map[String, Byte]): JsonObject = {
    val m = ControlLink.message("ways")
    val shut = new JsonObject
    ways.foreach { case (zone, why) => shut.addProperty(zone, why) }
    m.add("shut", shut)
    m
  }

  /** Every TickMs: arrivals that waited too long refused, zones never opened given up on, zones being moved
    * given somewhere to go if there is room now, anyone waiting placed if a server has room now; then (as
    * after anything, `locked`) the copies kept as the rules want them, empty ones closed after their linger. */
  private def tick(): Unit = locked { later =>
    val now = clock()
    arrivals.values().asScala.toList.foreach { a =>
      // Away at a bout of a tavern's pit far longer than any bout lasts: back, whatever became of it
      if (a.away >= 0 && now - a.since > com.gridgame.common.model.Arena.MostAwayMs) {
        System.err.println(s"Zones: ${who(a.playerId)} has been away at a bout for ${(now - a.since) / 1000}s: back to ${a.zoneName}")
        back(a)
      } else if (a.away < 0 && !a.assigned && now - a.since > waitMs) {
        arrivals.remove(a.playerId, a)
        val z = a.zone
        depart(a)
        System.err.println(s"Zones: ${who(a.playerId)} couldn't be taken into the world in ${waitMs}ms " +
          s"(${if (z == null) s"no server with room for a zone, ${servers().size} registered" else s"$z didn't answer"})")
        later += (() => host.entryFailed(a.playerId, LobbyFailure.SERVER_FULL))
        later += (() => onOutOfTheWorld(a.playerId))
      }
    }
    zones.values().asScala.toList.foreach { z =>
      if (!z.opened && now - z.since > waitMs) {
        // Its server never answered: closed in case it opens it after all, and offered none for a while
        System.err.println(s"Zones: $z never opened in ${waitMs}ms; trying elsewhere")
        refusing.put(z.server, now + RefusedForMs)
        zones.remove(z.id)
        forget(z)
        z.server.link.send(ZoneSpec.about("close", z.id))
        requeue(z)
      }
    }
    // Zones being moved whose destination couldn't be had yet: a server with room may have registered since
    zones.values().asScala.toList.foreach(z => if (z.moving && !z.moveSent) moveIfOpen(z))
    dispatch()
  }
}

object ZoneDirector {
  /** The zone everyone going into the world comes into: the Citadel's (WorldRegistry.MmoHubZone). */
  val HubZone: String = WorldRegistry.MmoHubZone

  /** The zone going into the world comes into, at its town: the hub's, unless `GRIDGAME_ENTRY_ZONE` names another
    * zone of the world (a dev tool's: the live bench played in each of the fourteen from its own town, design/mmo.md,
    * *How many it holds*; a building's inside or a hall is no way in). Nothing else of the hub moves with it: a
    * crossing that comes to nothing and a lost zone server still go to the hub. */
  val EntryZone: String = entryFrom(System.getenv("GRIDGAME_ENTRY_ZONE"))

  /** The zone a setting of the way in names, or the hub's for none or one that is no zone of the world. */
  def entryFrom(setting: String): String =
    if (setting != null && WorldRegistry.MmoZones.contains(setting.trim.toLowerCase(java.util.Locale.ROOT)))
      setting.trim.toLowerCase(java.util.Locale.ROOT)
    else {
      if (setting != null && setting.trim.nonEmpty) System.err.println(s"Zones: GRIDGAME_ENTRY_ZONE '$setting' is no zone of the world: in at the hub")
      HubZone
    }

  /** Where a player is, as a tavern's pit asks (`whereabouts`): the zone they are in, on their way to, or away at a bout
    * from; whether they have arrived in it (and are there now); whether they are away at a bout. */
  final case class Whereabouts(zone: String, arrived: Boolean, away: Boolean)

  /** Who a player is in the world, for their party (PartyDirector): their name, the character they play, and the zone
    * they are in or on their way to, as its place in `WorldRegistry.MmoAllZones`. */
  final case class Profile(name: String, character: Byte, zone: Int)

  /** Where the book's word went (`tellPlayer`): to the zone the player is in; into what they carry, the word itself
    * to be told once they have arrived; nowhere. */
  final val Nowhere = 0
  final val Told = 1
  final val Carried = 2

  /**
   * What each copy of each zone of the world seats (WorldRegistry.MmoAllZones; design/mmo.md, *A zone's
   * seats*): three fifths of what one zone server was measured to hold of a zone with its players where
   * they gather, over its region's spawn points or all in its region (`spread`, `crowd`), coming in by
   * UDP, in Linux on four CPUs, four UDP threads and a node's own receive buffers (world_bench
   * --map=realm/<zone>.json; plans/mmo-scale-3-regions.md, phase 2): the lower of the two zones
   * measured, the Tundra's 1,000 (the Citadel held 1,100), the same for all nine, since every region
   * is about the size and shape of those two and they differed by less than the edge moves between
   * runs. The two fifths kept back are for a cloud's cores (slower than the M4's the bench ran on), its
   * network (a zone's crowd of a thousand sends over two gigabits a second) and that edge. It reckons
   * with everyone gathered where its spawn points are: spread evenly over a zone, one server held four to
   * five thousand. `GRIDGAME_ZONE_SEATS` (ServerMain's `--zone-seats`) says otherwise (`seatsFrom`).
   *
   * Held at the door (going in comes to a copy of the hub with a seat, or one opened for it), at every
   * gate (one into a zone every copy of which is full, with no server with room for another, refuses at
   * its pad), and carried to the copy's server in "open" (ZoneSpec.seats, its lobby's seats there).
   *
   * The inside of a town's building (WorldRegistry.MmoInteriors: design/mmo.md, *Buildings*) seats
   * [[BuildingSeats]], a room's worth: a full one has a copy opened beside it as any zone does. An adventure
   * (WorldRegistry.MmoAdventures: *Adventures*) seats [[AdventureSeats]], a party: a copy is a party's own.
   */
  val Seats: Map[String, Int] =
    (WorldRegistry.MmoZones.map(_ -> 600) ++ WorldRegistry.MmoInteriors.map(_ -> BuildingSeats) ++
      WorldRegistry.MmoAdventures.map(_ -> AdventureSeats)).toMap

  /** What a copy of a building's inside seats: a hundred, which is a crowd in a room of six hundred to
    * twelve hundred cells of floor, where a zone's 600 have a region and its wilds (my call, unmeasured: a
    * room is a thousand cells or so against a zone's quarter of a million, and what a server pays is its
    * players, not its ground). */
  def BuildingSeats: Int = 100

  /** What a copy of an adventure seats: a party of players, the most there is (Parties.MostPlayers), each with their
    * hirelings, who take no seat. Nobody else ever goes into a party's copy (`adventureFor`). */
  def AdventureSeats: Int = com.gridgame.common.model.Parties.MostPlayers

  /** What a copy of the zone of this name seats. */
  def seatsOf(zone: String): Int = Seats.getOrElse(zone, 600)

  /**
   * Seats from a setting (`GRIDGAME_ZONE_SEATS`, `--zone-seats`): entries apart by commas, a number alone
   * for every zone and `<zone>=<number>` for one ("800", "citadel=900", "700,citadel=900"), the rest as
   * `Seats` has them. Throws IllegalArgumentException, saying why, for anything else: a zone the world
   * hasn't, or seats under one.
   */
  def seatsFrom(setting: String): String => Int = {
    var every: Option[Int] = None
    val each = mutable.Map[String, Int]()
    def number(s: String, what: String): Int = s.trim.toIntOption.filter(_ >= 1)
      .getOrElse(throw new IllegalArgumentException(s"$what: '$s' is no number of seats (one or more)"))
    setting.split(",").map(_.trim).filter(_.nonEmpty).foreach { entry =>
      entry.split("=", 2) match {
        case Array(n) => every = Some(number(n, "every zone"))
        case Array(zone, n) =>
          val z = zone.trim
          if (!WorldRegistry.MmoAllZones.contains(z))
            throw new IllegalArgumentException(s"'$z' is no zone of the world (${WorldRegistry.MmoAllZones.mkString(", ")})")
          each(z) = number(n, z)
      }
    }
    // (A number for every zone is every zone of the nine's: a building's inside and an adventure keep their own unless
    // named)
    val seats = WorldRegistry.MmoAllZones.map { z =>
      z -> each.getOrElse(z, if (WorldRegistry.isMmoBeyondADoor(z)) seatsOf(z) else every.getOrElse(seatsOf(z)))
    }.toMap
    zone => seats.getOrElse(zone, every.getOrElse(seatsOf(zone)))
  }

  /**
   * The most players the world takes at once by default (the world's lobby's seats: `worldSeats`), a cap
   * of the central server's own, which every login, crossing and heartbeat of every player in the world
   * goes through and which keeps every player's session: set from what it was measured to cost a player
   * (design/mmo.md, *How many it holds*, *The central server*). The zones don't cap it: each copy of a zone
   * seats its own, and there are as many copies as the zone servers have room for. `GRIDGAME_WORLD_SEATS`
   * (ServerMain's `--world-seats`) says otherwise.
   */
  val WorldSeats: Int = 10000

  /** How long someone waits to be taken into the world: for a server with room for a zone (an
    * autoscaler adding one, the zone server inside the central server registering as it starts), and
    * for its answers. As long as a match waits for a match server. */
  val WaitMs: Long = MatchDirector.WaitMs
  /** How long a zone (a copy of one) stays open with nobody in it: five minutes (the owner's default,
    * plans/mmo-scale-0-overview.md, *Decisions*, 4), so a zone walked out of and back into, or one a crowd
    * passes through, isn't closed and opened again, its items, traps and fences lost each time. A second
    * copy lingers as the first: the crowd that filled it ebbs and swells, and a copy closed at once would
    * be opened again (a world loaded, a server's room taken) as often as the crowd crossed its mark. */
  val LingerMs: Long = 5L * 60 * 1000
  /** How long a server that failed to open a zone, or never answered, is offered none. */
  private val RefusedForMs = 10000L
  private val TickMs = 200L
}
