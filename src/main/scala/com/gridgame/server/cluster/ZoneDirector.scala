package com.gridgame.server.cluster

import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.Player
import com.gridgame.common.protocol.{LobbyFailure, MatchAssignPacket}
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
}

/**
 * The central server's side of the MMO's zones (design/mmo.md, *Going in, and leaving*; plans/
 * mmo-scale-3-regions.md): which server hosts which zone, and who is in each or on their way to it.
 * It works on the servers registered on the control port (MatchDirector, which hands it every message
 * about a zone and tells it as servers register and go).
 *
 * Going in: the hub's zone (the whole Realm, for now: one zone, the world) is opened when its first
 * player is on the way, on the registered server with the most room for zones ("open"), and each
 * player is expected there ("expect": who, a ticket, which arrival of theirs this is, where they come
 * in). Only once the zone's server says it expects them ("expecting") is the player told where to go
 * (MATCH_ASSIGN: the server's address, the ticket, the key it will show), so nobody arrives before
 * their server knows them. The client logs in there with the ticket, once, and is in; the server says
 * so ("arrived").
 *
 * Every arrival has a number of its own, which each answer about it carries: an answer about an arrival
 * since replaced (the player went in again) is known for what it is and changes nothing.
 *
 * - One already in the world who asks to go in again (their client lost its zone's server) is taken
 *   out of the zone they were in ("remove") and in at the hub, as anyone arriving.
 * - Nobody expected within `waitMs` (no server with room registered, or the zone's server never
 *   answered "open" or "expect") is told they couldn't be taken in, and the zone's server to forget them.
 * - A zone empty `lingerMs` closes ("close"). 0, for now: the last to leave the world closes it, as when
 *   it was played on the central server itself.
 * - A zone server going away, or closing a zone of its own accord, loses its zones: whoever had been
 *   sent there is out of the world (their clients ask to go in again, and arrive at the hub on another
 *   server), and whoever was still on their way is sent to another.
 *
 * Messages to a zone server: open, expect, remove, close. From one: opened, failed, expecting, arrived,
 * left, closed (ZoneSpec).
 */
final class ZoneDirector(servers: () => Iterable[RegisteredServer], host: ZoneHost,
                         waitMs: Long = ZoneDirector.WaitMs, lingerMs: Long = ZoneDirector.LingerMs)
    extends WorldZones {
  import ZoneDirector._

  /** A zone opened, or being opened, on a server: who is in it or on their way to it. */
  private final class Zone(val spec: ZoneSpec, val server: RegisteredServer) {
    def id: UUID = spec.zone
    val since: Long = System.currentTimeMillis()
    var opened = false
    // By player: the arrival they are in it by, or on their way to it by
    val members = new java.util.HashMap[UUID, Arrival]()
    // When its last member went (0: somebody is in it, or it never had anyone): closed lingerMs after
    var emptySince = 0L
    override def toString: String = s"${spec.name} ${id.toString.take(8)} on $server"
  }

  /** A player sent into the world: which arrival of theirs, the ticket for it, and how far it has got. */
  private final class Arrival(val playerId: UUID, val number: Long, val name: String, val colorRGB: Int,
                              val characterId: Byte, val lobbyId: Short, val seats: Int) {
    val ticket: Array[Byte] = { val t = new Array[Byte](MatchAssignPacket.TicketSize); random.nextBytes(t); t }
    val since: Long = System.currentTimeMillis()
    // The zone it goes to (null: waiting for a server with room)
    var zone: Zone = _
    // Its zone's server was told to expect it
    var expectSent = false
    // The player was told where to go (MATCH_ASSIGN): from then on it is for them to come
    var assigned = false
    var arrived = false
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

  /** The zone `playerId` is in or on their way to, if any. */
  def zoneOf(playerId: UUID): Option[UUID] = lock.synchronized {
    Option(arrivals.get(playerId)).flatMap(a => Option(a.zone)).map(_.id)
  }

  def isInTheWorld(playerId: UUID): Boolean = lock.synchronized(arrivals.containsKey(playerId))

  /** What is to be told to the central server once the lock is let go. */
  private type Later = mutable.Buffer[() => Unit]

  private def locked(body: Later => Unit): Unit = {
    val later: Later = mutable.Buffer.empty
    lock.synchronized(body(later))
    later.foreach(f => try f() catch { case e: Exception => System.err.println(s"Zones: telling the server: $e") })
  }

  private def who(playerId: UUID): String = playerId.toString.take(8)

  // ── The central server's side ──────────────────────────────────────────────

  def enter(lobby: Lobby, player: Player, charId: Byte): Unit = locked { later =>
    val pid = player.getId
    numbers += 1
    val a = new Arrival(pid, numbers, player.getName, player.getColorRGB, charId, lobby.id, lobby.maxPlayers)
    val before = arrivals.put(pid, a)
    // Out of where they were first ("remove" goes before the new "expect" on the same link), the zone
    // they leave settled only once the new arrival is placed: the hub's, when it is the one they leave
    val left = if (before != null) depart(before) else null
    val target = hubZone(a)
    if (target == null) {
      waiting.add(a)
      println(s"Zones: ${who(pid)} waits for a server with room for a zone (${servers().size} registered)")
    } else place(a, target)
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

  private[cluster] def registered(server: RegisteredServer): Unit = locked(_ => dispatch())

  private[cluster] def gone(server: RegisteredServer): Unit = locked { later =>
    refusing.remove(server)
    zones.values().asScala.filter(_.server eq server).toList.foreach(z => lost(z, "its server went away", later))
  }

  private[cluster] def onMessage(server: RegisteredServer, msg: JsonObject): Unit = locked { later =>
    val kind = ControlLink.kindOf(msg)
    val id = ZoneSpec.zoneOf(msg)
    val z = if (id == null) null else zones.get(id)
    if (z == null || (z.server ne server)) {
      // About a zone closed or lost here already, which crossed the close on the link: its "closed",
      // a "left" or an "arrived" from as it closed
      if (kind != "closed" && kind != "left")
        println(s"Zones: '$kind' from $server about no zone of its here (closed already); ignored")
    } else kind match {
      case "opened" =>
        z.opened = true
        println(s"Zones: $z open (${z.members.size()} on their way)")
        z.members.values().asScala.toList.foreach(a => if (!a.expectSent) expect(a, z))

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

  // ── Placing and leaving ────────────────────────────────────────────────────

  /**
   * The hub's zone, open or opening; or one opened now on the server with the most room for zones (all
   * else equal, the one with the fewest slots of matches taken, then the first registered). Null if
   * no server has room.
   */
  private def hubZone(a: Arrival): Zone = {
    val open = zones.values().asScala.find(_.spec.name == HubZone)
    if (open.isDefined) return open.get
    val now = System.currentTimeMillis()
    def room(s: RegisteredServer): Int = s.zones - zones.values().asScala.count(_.server eq s)
    val candidates = servers().filter { s =>
      val until = refusing.get(s)
      s.link.isOpen && !s.draining && room(s) > 0 && (until == null || now >= until.longValue)
    }
    if (candidates.isEmpty) return null
    val s = candidates.maxBy(s => (room(s), -s.used, -s.order))
    val z = new Zone(ZoneSpec(UUID.randomUUID(), HubZone, WorldRegistry.MmoWorld, a.lobbyId, seatsOf(HubZone, a.seats)), s)
    zones.put(z.id, z)
    s.link.send(z.spec.toJson)
    println(s"Zones: opening $z")
    z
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
      ZoneSpec.AtHub, new JsonObject).toJson)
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

  /** A zone nobody is in or on their way to closes, `lingerMs` on. */
  private def settle(z: Zone): Unit =
    if ((zones.get(z.id) eq z) && z.members.isEmpty) {
      if (lingerMs <= 0L) close(z)
      else if (z.emptySince == 0L) z.emptySince = System.currentTimeMillis()
    }

  private def close(z: Zone): Unit = {
    zones.remove(z.id)
    z.server.link.send(ZoneSpec.about("close", z.id))
    println(s"Zones: closing $z: nobody is in it")
  }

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
  }

  /** Arrivals waiting, oldest first, to the hub's zone while there is one to go to. */
  private def dispatch(): Unit = {
    var going = true
    while (going && !waiting.isEmpty) {
      val a = waiting.peekFirst()
      val z = hubZone(a)
      if (z == null) going = false
      else {
        waiting.pollFirst()
        place(a, z)
      }
    }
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
    dispatch()
  }
}

object ZoneDirector {
  /** The zone everyone arrives in: for now the only one, the whole Realm. */
  val HubZone = "realm"

  /**
   * What each zone of the world as cut seats (WorldRegistry.MmoZones; design/mmo.md, *A zone's seats*):
   * three fifths of what one zone server was measured to hold of a zone with its players where they
   * gather, over its region's spawn points or all in its region (`spread`, `crowd`), coming in by UDP,
   * in Linux on four CPUs, four UDP threads and a node's own receive buffers (world_bench
   * --map=realm/<zone>.json; plans/mmo-scale-3-regions.md, phase 2): the lower of the two zones
   * measured, the Tundra's 1,000 (the Citadel held 1,100), the same for all nine, since every region
   * is about the size and shape of those two and they differed by less than the edge moves between
   * runs. The two fifths kept back are for a cloud's cores (slower than the M4's the bench ran on), its
   * network (a zone's crowd of a thousand sends over two gigabits a second) and that edge.
   *
   * Carried to the zone's server in "open" (ZoneSpec.seats, its lobby's seats there) and not enforced
   * yet: a zone of these is opened by crossing, which isn't built (phase 3). A zone not listed, the
   * whole Realm played until then, seats what the world's lobby does (Lobby.Mmo: LobbyHandler.worldSeats).
   */
  val Seats: Map[String, Int] = WorldRegistry.MmoZones.map(_ -> 600).toMap

  /** What the zone of this name seats: its own (`Seats`), or the world's lobby's (`world`) for one
    * not listed. */
  def seatsOf(zone: String, world: Int): Int = Seats.getOrElse(zone, world)
  /** How long someone waits to be taken into the world: for a server with room for a zone (an
    * autoscaler adding one, the zone server inside the central server registering as it starts), and
    * for its answers. As long as a match waits for a match server. */
  val WaitMs: Long = MatchDirector.WaitMs
  /** How long a zone stays open with nobody in it: none, for now, as the world closed when its last
    * player left while the central server played it (the owner's default once there are zones: five
    * minutes, plans/mmo-scale-0-overview.md, *Decisions*). */
  val LingerMs = 0L
  /** How long a server that failed to open a zone, or never answered, is offered none. */
  private val RefusedForMs = 10000L
  private val TickMs = 200L
}
