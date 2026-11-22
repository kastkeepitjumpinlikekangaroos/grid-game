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
}

/**
 * The central server's side of the MMO's zones (design/mmo.md, *Going in, and leaving*, *Crossing*;
 * plans/mmo-scale-3-regions.md): which server hosts which zone, and who is in each or on their way to it.
 * It works on the servers registered on the control port (MatchDirector, which hands it every message
 * about a zone and tells it as servers register and go).
 *
 * Going in: the hub's zone (the Citadel's, WorldRegistry.MmoHubZone) is opened when its first player is
 * on the way, on the registered server with the most room for zones ("open"), and each player is expected
 * there ("expect": who, a ticket, which arrival of theirs this is, where they come in). Only once the
 * zone's server says it expects them ("expecting") is the player told where to go (MATCH_ASSIGN: the
 * server's address, the ticket, the key it will show), so nobody arrives before their server knows them.
 * The client logs in there with the ticket, once, and is in; the server says so ("arrived"). A full hub
 * (its seats, `Seats`) refuses going in.
 *
 * Crossing: a zone's server says a player went through one of its gates ("crossing": the gate, the zone
 * and gate across, what they carry). They are a new arrival, expected in the zone across (opened if it
 * isn't, as the hub's is) at that gate, carrying it, and sent there as anyone going in is. Should no
 * server have room for that zone after all, they go to the hub instead, carrying what they had, and are
 * told so (CROSSING TO_THE_HUB). Every gate refuses at its pad while the way through it is shut, which the
 * director tells every zone server as it changes ("ways"): a zone at its seats (FULL), or one not open
 * that no server has room to open (NO_ROOM). A kill made by a shot someone left in a zone behind them
 * ("credit") goes on to wherever they are now.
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
 *   *A zone server drained*): each opened again on the server with the most room, and once that copy is
 *   open, the draining server told to send everyone there ("move"). Each comes back "moving" with what
 *   they carry and the cell they stood on, and is a new arrival in the copy, there, as a crossing is at
 *   its gate; the zone left closes as its last has gone, at once. Nothing new goes to a zone being moved.
 *   With no server with room, it waits for one; the draining server stops in its own time, and whoever is
 *   still in the zone then is lost with it, as with any server going away.
 *
 * Messages to a zone server: open, expect, remove, credit, move, close; ways. From one: opened, failed,
 * expecting, arrived, left, crossing, moving, credit, closed (ZoneSpec).
 */
final class ZoneDirector(servers: () => Iterable[RegisteredServer], host: ZoneHost,
                         waitMs: Long = ZoneDirector.WaitMs, lingerMs: Long = ZoneDirector.LingerMs,
                         seatsOf: String => Int = ZoneDirector.seatsOf)
    extends WorldZones {
  import ZoneDirector._

  /** A zone opened, or being opened, on a server: who is in it or on their way to it. */
  private final class Zone(val spec: ZoneSpec, val server: RegisteredServer) {
    def id: UUID = spec.zone
    def name: String = spec.name
    val since: Long = System.currentTimeMillis()
    var opened = false
    // By player: the arrival they are in it by, or on their way to it by
    val members = new java.util.HashMap[UUID, Arrival]()
    // When its last member went (0: somebody is in it, or it never had anyone): closed lingerMs after
    var emptySince = 0L
    // Its server is draining: moved to a copy on another server, closed as its last has gone; and
    // whether that server has been told to send them ("move"), which it is once the copy is open
    var moving = false
    var moveSent = false
    override def toString: String = s"${spec.name} ${id.toString.take(8)} on $server"
  }

  /** A player sent into the world: which arrival of theirs, the ticket for it, where they are going (the
    * zone's name, and the gate they come in by, or the hub), what they carry (null: going in afresh;
    * ZoneSpec.carriedJson's, which a kill made behind them adds to while they are on their way), and how
    * far it has got. */
  private final class Arrival(val playerId: UUID, val number: Long, val name: String, val colorRGB: Int,
                              val characterId: Byte, val lobbyId: Short, var zoneName: String, var at: String,
                              val carried: JsonObject) {
    val ticket: Array[Byte] = { val t = new Array[Byte](MatchAssignPacket.TicketSize); random.nextBytes(t); t }
    val since: Long = System.currentTimeMillis()
    // The zone it goes to (null: waiting for a server with room)
    var zone: Zone = _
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
  private var numbers = 0L
  private val random = new SecureRandom()
  private val timer = Executors.newSingleThreadScheduledExecutor { r =>
    val t = new Thread(r, "ZoneDirector")
    t.setDaemon(true)
    t
  }
  timer.scheduleAtFixedRate(() => try tick() catch { case e: Throwable => System.err.println(s"Zones: $e") },
    TickMs, TickMs, TimeUnit.MILLISECONDS)

  def stop(): Unit = timer.shutdownNow()

  /** Zones open, or opening. */
  def zonesOpen: Int = lock.synchronized(zones.size())

  /** Players in the world or on their way into it. */
  def inTheWorld: Int = lock.synchronized(arrivals.size())

  /** Arrivals waiting for a server with room for a zone. */
  def queued: Int = lock.synchronized(waiting.size())

  /** Crossings from one zone into the next it has sent on, since it began. */
  def crossings: Long = crossingsSent.get()
  private val crossingsSent = new java.util.concurrent.atomic.AtomicLong()

  /** Players moved with their zone from a draining server to its copy, since it began. */
  def moves: Long = movesSent.get()
  private val movesSent = new java.util.concurrent.atomic.AtomicLong()

  /** The zone `playerId` is in or on their way to, if any. */
  def zoneOf(playerId: UUID): Option[UUID] = lock.synchronized {
    Option(arrivals.get(playerId)).flatMap(a => Option(a.zone)).map(_.id)
  }

  /** The name of the zone `playerId` is in or on their way to, if any. */
  def zoneNameOf(playerId: UUID): Option[String] = lock.synchronized {
    Option(arrivals.get(playerId)).map(_.zoneName)
  }

  /** Players in the zone of this name, or on their way to it. */
  def membersOf(zoneName: String): Int = lock.synchronized {
    zones.values().asScala.iterator.filter(_.name == zoneName).map(_.members.size()).sum
  }

  def isInTheWorld(playerId: UUID): Boolean = lock.synchronized(arrivals.containsKey(playerId))

  /** What the whole world seats: its zones' seats summed. */
  def worldSeats: Int = WorldRegistry.MmoZones.map(seatsOf).sum

  /** What is to be told to the central server once the lock is let go. */
  private type Later = mutable.Buffer[() => Unit]

  private def locked(body: Later => Unit): Unit = {
    val later: Later = mutable.Buffer.empty
    lock.synchronized {
      val hadZones = !zones.isEmpty
      body(later)
      tellWays()
      if (hadZones && zones.isEmpty) later += (() => host.zonesAllClosed())
    }
    later.foreach(f => try f() catch { case e: Exception => System.err.println(s"Zones: telling the server: $e") })
  }

  private def who(playerId: UUID): String = playerId.toString.take(8)

  // ── The central server's side ──────────────────────────────────────────────

  /** Why `playerId` can't go into the world now (a LobbyFailure: the hub at its seats), or 0. Someone in
    * it already (going in again) is let in whatever the hub holds: they had a seat. */
  def refusal(playerId: UUID): Byte = lock.synchronized {
    if (arrivals.containsKey(playerId)) 0.toByte
    else if (members(HubZone) >= seatsOf(HubZone)) LobbyFailure.HUB_FULL
    else 0.toByte
  }

  def enter(lobby: Lobby, player: Player, charId: Byte): Unit = locked { later =>
    val pid = player.getId
    numbers += 1
    val a = new Arrival(pid, numbers, player.getName, player.getColorRGB, charId, lobby.id, HubZone, ZoneSpec.AtHub, null)
    val before = arrivals.put(pid, a)
    // Out of where they were first ("remove" goes before the new "expect" on the same link), the zone
    // they leave settled only once the new arrival is placed: the hub's, when it is the one they leave
    val left = if (before != null) depart(before) else null
    send(a)
    if (left != null) settle(left)
  }

  def leave(playerId: UUID): Unit = locked { later =>
    val a = arrivals.remove(playerId)
    if (a != null) {
      val z = depart(a)
      if (z != null) settle(z)
    }
  }

  // ── The servers' side (MatchDirector hands it these) ───────────────────────

  private[cluster] def registered(server: RegisteredServer): Unit = locked { _ =>
    dispatch()
    // What every gate there is to refuse: with every other server if that changed, else on its own
    if (!tellWays() && server.zones > 0) server.link.send(waysJson(toldWays))
  }

  private[cluster] def gone(server: RegisteredServer): Unit = locked { later =>
    refusing.remove(server)
    zones.values().asScala.filter(_.server eq server).toList.foreach(z => lost(z, "its server went away", later))
  }

  /**
   * `server` is draining (MatchDirector: its pod deleted, a rollout or a node drained): it is offered no
   * zone, and each it hosts is moved. One nobody is in (lingering) closes now; one not open yet closes,
   * whoever is on their way to it waiting for it elsewhere; the rest are moved, each to a copy opened on
   * the server with the most room, its server told "move" as that is open, each of its players a new
   * arrival there ("moving").
   */
  private[cluster] def draining(server: RegisteredServer): Unit = locked { _ =>
    zones.values().asScala.filter(_.server eq server).toList.foreach { z =>
      if (!z.opened) {
        zones.remove(z.id)
        server.link.send(ZoneSpec.about("close", z.id))
        println(s"Zones: $z not opened after all: its server is draining")
        requeue(z)
      } else if (z.members.isEmpty) close(z)
      else if (!z.moving) {
        z.moving = true
        println(s"Zones: moving $z, its server draining: ${z.members.size()} in it or on their way")
        moveIfOpen(z)
      }
    }
    dispatch()
  }

  private[cluster] def onMessage(server: RegisteredServer, msg: JsonObject): Unit = locked { later =>
    val kind = ControlLink.kindOf(msg)
    val id = ZoneSpec.zoneOf(msg)
    val z = if (id == null) null else zones.get(id)
    if (kind == "credit") credit(msg)
    else if (z == null || (z.server ne server)) {
      // About a zone closed or lost here already, which crossed the close on the link: its "closed",
      // a "left", a "crossing" or an "arrived" from as it closed
      if (kind != "closed" && kind != "left")
        println(s"Zones: '$kind' from $server about no zone of its here (closed already); ignored")
    } else kind match {
      case "opened" =>
        z.opened = true
        println(s"Zones: $z open (${z.members.size()} on their way)")
        z.members.values().asScala.toList.foreach(a => if (!a.expectSent) expect(a, z))
        // A copy of a zone being moved: its draining server sends everyone here now
        zones.values().asScala.toList.foreach(m => if (m.moving && m.name == z.name) moveIfOpen(m))

      case "failed" =>
        // It couldn't open it: whoever was on their way waits for another server, and this one is
        // offered no zone for a while
        System.err.println(s"Zones: $z failed to open: ${if (msg.has("why")) msg.get("why").getAsString else "?"}")
        refusing.put(server, System.currentTimeMillis() + RefusedForMs)
        zones.remove(z.id)
        requeue(z)
        dispatch()

      case "expecting" =>
        val a = current(z, msg)
        if (a != null && !a.assigned) assign(a, z)

      case "arrived" =>
        val a = current(z, msg)
        if (a != null) a.arrived = true

      case "left" =>
        val a = current(z, msg)
        if (a != null) {
          arrivals.remove(a.playerId, a)
          z.members.remove(a.playerId, a)
          settle(z)
          later += (() => host.leftTheWorld(a.playerId))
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
   * A player went through a gate of `z` ("crossing"): out of it, and a new arrival in the zone across, at
   * the gate across, carrying what they carried. Their way through was open when they stepped onto the
   * pad (the zone's server refuses it while it is shut), so a zone that filled meanwhile takes them all
   * the same: a seat or two over, for a moment, is better than a player turned back in neither zone.
   */
  private def crossed(z: Zone, msg: JsonObject): Unit = {
    val a = current(z, msg)
    if (a == null) return
    val to = if (msg.has("to")) msg.get("to").getAsString else null
    val toGate = if (msg.has("toGate")) msg.get("toGate").getAsString else null
    val carried = if (msg.has("carried") && msg.get("carried").isJsonObject) msg.getAsJsonObject("carried") else null
    if (to == null || toGate == null || carried == null || !WorldRegistry.MmoZones.contains(to)) {
      System.err.println(s"Zones: ${who(a.playerId)} crossed out of $z into '$to', which is no zone; they go in again at the hub")
      return
    }
    z.members.remove(a.playerId, a)
    numbers += 1
    crossingsSent.incrementAndGet()
    val character = if (carried.has("character")) carried.get("character").getAsByte else a.characterId
    val next = new Arrival(a.playerId, numbers, a.name, a.colorRGB, character, a.lobbyId, to, toGate, carried)
    arrivals.put(a.playerId, next)
    println(s"Zones: ${who(a.playerId)} crossed out of $z by its ${if (msg.has("gate")) msg.get("gate").getAsString else "?"} " +
      s"gate, into $to")
    send(next)
    settle(z)
  }

  // ── A zone moved off a draining server ─────────────────────────────────────

  /** `z` (being moved) told to send everyone to its copy, once that is open; the copy opened on the
    * server with the most room if there is none yet (none with room: tried again every tick). */
  private def moveIfOpen(z: Zone): Unit = if (z.moving && !z.moveSent && (zones.get(z.id) eq z)) {
    val copy = zoneFor(z.name, z.spec.lobbyId)
    if (copy != null && copy.opened) {
      z.moveSent = true
      z.server.link.send(ZoneSpec.about("move", z.id))
      println(s"Zones: $z moves to $copy")
    }
  }

  /**
   * A player of `z`, a zone being moved, sent out of it by its server ("moving"): a new arrival in its
   * copy, carrying what they carried, on the cell they stood on, sent there as anyone is (or, should the
   * copy be gone and no server have room for another, to the hub, told so, as a crossing would be).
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
    println(s"Zones: ${who(a.playerId)} moved out of $z, to its copy at $at")
    send(next)
    settle(z)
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

  // ── Placing and leaving ────────────────────────────────────────────────────

  /** The zone of `name`, open or opening (but one being moved off a draining server: its copy), or one
    * opened now on the server with the most room for zones (all else equal, the one with the fewest slots
    * of matches taken, then the first registered). Null if no server has room. */
  private def zoneFor(name: String, lobbyId: Short): Zone = {
    val open = zones.values().asScala.find(z => z.name == name && !z.moving)
    if (open.isDefined) return open.get
    val s = serverWithRoom()
    if (s == null) return null
    val z = new Zone(ZoneSpec(UUID.randomUUID(), name, WorldRegistry.mmoZoneFile(name), lobbyId, seatsOf(name)), s)
    zones.put(z.id, z)
    s.link.send(z.spec.toJson)
    println(s"Zones: opening $z")
    z
  }

  /** The registered server a zone would be opened on now, or null if none has room. */
  private def serverWithRoom(): RegisteredServer = {
    val now = System.currentTimeMillis()
    def room(s: RegisteredServer): Int = s.zones - zones.values().asScala.count(_.server eq s)
    val candidates = servers().filter { s =>
      val until = refusing.get(s)
      s.link.isOpen && !s.draining && room(s) > 0 && (until == null || now >= until.longValue)
    }
    if (candidates.isEmpty) null else candidates.maxBy(s => (room(s), -s.used, -s.order))
  }

  /** `a` to its zone (opened if need be), or, crossing into one no server has room for, to the hub
    * instead (told so); else it waits for a server with room. */
  private def send(a: Arrival): Unit = {
    val target = zoneFor(a.zoneName, a.lobbyId)
    if (target != null) place(a, target)
    else if (a.crossing && a.zoneName != HubZone) {
      println(s"Zones: no server has room for ${a.zoneName}: ${who(a.playerId)} goes to the hub instead")
      val p = host.getConnectedPlayer(a.playerId)
      if (p != null) host.outbox.send(new GameEventPacket(host.outbox.nextSeq(), a.playerId, GameEvent.CROSSING, a.lobbyId,
        0, 0.toShort, 0.toShort, null, CrossingWord.TO_THE_HUB, 0.toShort, 0.toShort,
        WorldRegistry.MmoZones.indexOf(HubZone).toByte), p)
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
      a.at, if (a.carried != null) a.carried else new JsonObject).toJson)
  }

  /** `a` is no longer on its way anywhere, nor in its zone (whose server is told, if it was told of it).
    * Its zone, to settle once whatever else is to be placed has been. */
  private def depart(a: Arrival): Zone = {
    waiting.remove(a)
    val z = a.zone
    if (z != null) {
      z.members.remove(a.playerId, a)
      if (a.expectSent && zones.get(z.id) == z) z.server.link.send(ZoneSpec.about("remove", z.id, a.playerId, a.number))
    }
    z
  }

  /** A zone nobody is in or on their way to closes, `lingerMs` on (one moved off a draining server, at
    * once: its copy is the zone now). */
  private def settle(z: Zone): Unit =
    if ((zones.get(z.id) eq z) && z.members.isEmpty) {
      if (lingerMs <= 0L || z.moving) close(z)
      else if (z.emptySince == 0L) z.emptySince = System.currentTimeMillis()
    }

  private def close(z: Zone): Unit = {
    zones.remove(z.id)
    z.server.link.send(ZoneSpec.about("close", z.id))
    println(s"Zones: closing $z: ${if (z.moving) "moved, nobody is left in it" else "nobody is in it"}")
    settleCopies(z)
  }

  /** A zone moved off a draining server, gone: its copy, opened for its players, is a zone as any, and
    * closes (or lingers) like one if nobody went to it after all (they left the world first, say). */
  private def settleCopies(moved: Zone): Unit =
    if (moved.moving) zones.values().asScala.toList.foreach(c => if (c.name == moved.name && !c.moving) settle(c))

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
    println(s"Zones: $z lost ($why), ${z.members.size()} in it or on their way")
    z.members.values().asScala.toList.foreach { a =>
      if (a.assigned) {
        z.members.remove(a.playerId, a)
        if (arrivals.remove(a.playerId, a)) later += (() => host.leftTheWorld(a.playerId))
      }
    }
    requeue(z)
    dispatch()
    settleCopies(z)
  }

  /** Arrivals waiting, oldest first, to their zone while there is one to go to (or, crossing, to the
    * hub's instead). */
  private def dispatch(): Unit = {
    var going = true
    while (going && !waiting.isEmpty) {
      val a = waiting.peekFirst()
      val z = zoneFor(a.zoneName, a.lobbyId)
      if (z != null) {
        waiting.pollFirst()
        place(a, z)
      } else if (a.crossing && a.zoneName != HubZone) {
        waiting.pollFirst()
        send(a)
      } else going = false
    }
  }

  /** Players in the zone of this name, or on their way to it. */
  private def members(name: String): Int = zones.values().asScala.iterator.filter(_.name == name).map(_.members.size()).sum

  /** The ways into zones that are shut now, and why: a zone at its seats, or one not open (or being
    * moved, with no copy yet) that no server has room to open. */
  private def shutWays(): Map[String, Byte] = {
    val withRoom = serverWithRoom() != null
    WorldRegistry.MmoZones.iterator.flatMap { name =>
      val open = zones.values().asScala.exists(z => z.name == name && !z.moving)
      if (open && members(name) >= seatsOf(name)) Some(name -> CrossingWord.FULL)
      else if (!open && !withRoom) Some(name -> CrossingWord.NO_ROOM)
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

  /** Every TickMs: arrivals that waited too long refused, zones never opened given up on, empty zones
    * closed after their linger, and anyone waiting placed if a server has room now. */
  private def tick(): Unit = locked { later =>
    val now = System.currentTimeMillis()
    arrivals.values().asScala.toList.foreach { a =>
      if (!a.assigned && now - a.since > waitMs) {
        arrivals.remove(a.playerId, a)
        val z = depart(a)
        if (z != null) settle(z)
        System.err.println(s"Zones: ${who(a.playerId)} couldn't be taken into the world in ${waitMs}ms " +
          s"(${if (z == null) s"no server with room for a zone, ${servers().size} registered" else s"$z didn't answer"})")
        later += (() => host.entryFailed(a.playerId, LobbyFailure.SERVER_FULL))
      }
    }
    zones.values().asScala.toList.foreach { z =>
      if (!z.opened && now - z.since > waitMs) {
        // Its server never answered: closed in case it opens it after all, and offered none for a while
        System.err.println(s"Zones: $z never opened in ${waitMs}ms; trying elsewhere")
        refusing.put(z.server, now + RefusedForMs)
        zones.remove(z.id)
        z.server.link.send(ZoneSpec.about("close", z.id))
        requeue(z)
      } else if (z.opened && z.emptySince > 0L && now - z.emptySince >= lingerMs) close(z)
    }
    // Zones being moved whose copy couldn't be had yet: a server with room may have registered since
    zones.values().asScala.toList.foreach(z => if (z.moving && !z.moveSent) moveIfOpen(z))
    dispatch()
  }
}

object ZoneDirector {
  /** The zone everyone going into the world comes into: the Citadel's (WorldRegistry.MmoHubZone). */
  val HubZone: String = WorldRegistry.MmoHubZone

  /**
   * What each zone of the world seats (WorldRegistry.MmoZones; design/mmo.md, *A zone's seats*):
   * three fifths of what one zone server was measured to hold of a zone with its players where they
   * gather, over its region's spawn points or all in its region (`spread`, `crowd`), coming in by UDP,
   * in Linux on four CPUs, four UDP threads and a node's own receive buffers (world_bench
   * --map=realm/<zone>.json; plans/mmo-scale-3-regions.md, phase 2): the lower of the two zones
   * measured, the Tundra's 1,000 (the Citadel held 1,100), the same for all nine, since every region
   * is about the size and shape of those two and they differed by less than the edge moves between
   * runs. The two fifths kept back are for a cloud's cores (slower than the M4's the bench ran on), its
   * network (a zone's crowd of a thousand sends over two gigabits a second) and that edge.
   *
   * Held at the door (a full hub refuses going in) and at every gate (one into a full zone refuses at
   * its pad), and carried to the zone's server in "open" (ZoneSpec.seats, its lobby's seats there).
   */
  val Seats: Map[String, Int] = WorldRegistry.MmoZones.map(_ -> 600).toMap

  /** What the zone of this name seats. */
  def seatsOf(zone: String): Int = Seats.getOrElse(zone, 600)

  /** How long someone waits to be taken into the world: for a server with room for a zone (an
    * autoscaler adding one, the zone server inside the central server registering as it starts), and
    * for its answers. As long as a match waits for a match server. */
  val WaitMs: Long = MatchDirector.WaitMs
  /** How long a zone stays open with nobody in it: five minutes (the owner's default,
    * plans/mmo-scale-0-overview.md, *Decisions*, 4), so a zone walked out of and back into, or one a
    * crowd passes through, isn't closed and opened again, its items, traps and fences lost each time. */
  val LingerMs: Long = 5L * 60 * 1000
  /** How long a server that failed to open a zone, or never answered, is offered none. */
  private val RefusedForMs = 10000L
  private val TickMs = 200L
}
