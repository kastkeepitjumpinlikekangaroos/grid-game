package com.gridgame.server.cluster

import com.gridgame.common.{Constants, GameClock, WorldRegistry}
import com.gridgame.common.model.{Gate, Parties, Player, Position}
import com.gridgame.common.protocol._
import com.gridgame.server.game.{ArenaAsk, Carried, GameInstance, ZoneRules}
import com.gridgame.server.lobby.{Lobby, LobbyStatus}
import com.google.gson.JsonObject
import io.netty.channel.Channel

import java.net.InetAddress
import java.util.UUID
import java.util.concurrent.ConcurrentHashMap
import scala.jdk.CollectionConverters._

/** What a player's session on a match server is in: one of its matches, or one of its zones. What
  * they send goes there. */
private[cluster] trait Place {
  def instance: GameInstance
  def lobby: Lobby
  /** Ending, or closing: nothing its players send is taken any more. */
  def over: Boolean
  /** Each player's connection, as they were admitted on it. */
  def channels: ConcurrentHashMap[UUID, Channel]
}

/** Someone a zone expects: who, by which arrival, the ticket they come with (once), since when. A kill of
  * theirs heard of while they are on their way is added to what they carry (`arrival.carried`), under
  * this object's lock, as their arrival reads it. */
private[cluster] final class Expected(val arrival: ZoneArrival, val since: Long)

/** A zone of the MMO a server hosts (design/mmo.md): a world that doesn't end, which players arrive in
  * and leave while it runs, each by a ticket the central server sent them. */
private[cluster] final class HostedZone(val spec: ZoneSpec, val lobby: Lobby) extends Place {
  def id: UUID = spec.zone
  @volatile var instance: GameInstance = _
  @volatile var closing = false
  // Its server is draining, and the central server has another copy of the zone open on another server to
  // move its players to: everyone in it is sent there as they can go (ZoneHosting.moveEveryone)
  @volatile var moving = false
  def over: Boolean = closing
  // Who it expects, by player
  val expected = new ConcurrentHashMap[UUID, Expected]()
  // Who is in it, by player: the arrival they came by
  val arrivals = new ConcurrentHashMap[UUID, java.lang.Long]()
  // Each one's connection
  val channels = new ConcurrentHashMap[UUID, Channel]()
  override def toString: String = s"zone ${spec.label} ${id.toString.take(8)}"
}

/**
 * A match server hosting the MMO's zones: a zone server (design/networking.md, *Match servers*; plans/
 * mmo-scale-3-regions.md). The central server's zones' director (ZoneDirector) has it open a zone
 * ("open": its world opened as the central server once opened it, MatchLauncher.openWorld, on this
 * server's own sockets and clocks), then expect each arrival ("expect"), forget one ("remove") and close
 * it once nobody is in it ("close"). It answers each (opened or failed, expecting, closed), and says as
 * each arrival comes in ("arrived") and goes ("left": they left, lost their connection, went quiet, or
 * never came within `noShowMs`).
 *
 * A ticket is the only way in, and it is good once: the client logs in with it (AUTH_REQUEST
 * MATCH_JOIN), is given a session of this server's own and sent the zone as an arrival is sent the
 * world (MatchLauncher.arrive: GAME_STARTING, then which match, the map, their own join and the rest;
 * through a gate, at its arrival point with what they carry and no GAME_STARTING). The same ticket
 * again finds nothing, and a ticket nobody gave counts as a failed login of its address. A server hosts
 * as many zones as it registered room for (`Config.zones`), each by its id.
 *
 * Crossing (design/mmo.md, *Crossing*): each zone's world is given its `ZoneRules` (`rulesOf`): a gate
 * into a zone the director last said is shut ("ways") refuses at its pad; a player through a gate is out
 * of the zone here and the director told what they carry ("crossing"), their old connection left for
 * their client to close once it is in the zone across (`departed`: closed here `noShowMs` on if not);
 * and a kill by a shot of someone no longer here goes to the director ("credit"), which sends one on
 * to the zone they are in ("credit" back: counted there, or added to what they carry on their way).
 *
 * Escorts (design/mmo.md, *Escorts*): one player in the world has each traveller at a time, which the
 * director keeps. A zone here taking one, or done with one, says so ("escort": `escortTaken`,
 * `escortEnded`), and this server takes it as said at once; the director tells every zone server who has
 * whom as that changes ("travellers": `travellersOut`, which a take is held to), and calls off a take
 * that lost a race with one in another copy of the zone ("untaken").
 *
 * Drained (its pod deleted: design/mmo.md, *A zone server drained*), it takes no new zone, and for each it
 * hosts the director has another copy of that zone on another server to move its players to (one open
 * with room for them all, or one opened for them), then says "move": everyone in it is sent there
 * carrying what they carry, standing where they stood (`moveEveryone`, each as they can go: the dead once
 * they are back), as through a gate but by none, and the zone is closed once nobody is left in it. The
 * server stops once it hosts nothing (MatchServer.drainThenStop).
 *
 * Copies of one zone (design/mmo.md, *Copies of a zone*) are zones as any other here, each by its own id,
 * with its own world and players: a server may host two of one zone, which its log and status lines tell
 * apart by the copy's number (ZoneSpec.label: "citadel#2").
 *
 * Zone messages come off the control link in order and are handled one at a time on the lifecycle's
 * thread, so a zone is open before anyone is expected in it, and a "remove" for one arrival is done
 * before the "expect" of the next.
 */
private[cluster] trait ZoneHosting { this: MatchServer =>
  /** The zones it hosts, by their ids. */
  private[cluster] val zones = new ConcurrentHashMap[UUID, HostedZone]()

  /** The ways into zones that are shut now, by the zone's name, and why (CrossingWord: FULL, NO_ROOM), as
    * the central server last said ("ways"): a gate into one of them refuses at its pad. */
  @volatile private[cluster] var shutWays: Map[String, Byte] = Map.empty

  /** Who has each of the MMO's travellers out with them, by the name the code knows each by, as the
    * central server last said ("travellers"), with what this server's zones have said since (taken here,
    * done with here: the director's word on it follows). */
  @volatile private[cluster] var travellersOut: Map[String, UUID] = Map.empty
  private val travellersLock = new Object

  /** The parties of players in the MMO's world (design/mmo.md, *Parties*), as the central server last said ("party",
    * "parties"): each player's, by their id, which every blow in a zone here asks of (`ZoneRules.partyOf`), and each by
    * its number. Changed under `partiesLock`, read by anyone. */
  private[cluster] val partyByPlayer = new ConcurrentHashMap[UUID, Parties.Shown]()
  private val partyByNumber = new ConcurrentHashMap[java.lang.Long, Parties.Shown]()
  @volatile private var partiesAny = false
  private val partiesLock = new Object

  /** The connections of players who have crossed out of a zone here, by when: their client closes each
    * once it is in the zone across; one still open `noShowMs` on is closed here (cleanupZones). */
  private[cluster] val departed = new ConcurrentHashMap[Channel, java.lang.Long]()

  /** The worlds of the zones it hosts. */
  def zoneInstances: Seq[GameInstance] = zones.values().asScala.toSeq.flatMap(z => Option(z.instance))

  /** Zones it hosts now. */
  def zonesHosted: Int = zones.size()

  /** Zones it hosts now that take its room for zones: all but the insides of the towns' buildings and the adventures,
    * which are played beside the zone they are entered from and take none of it (design/mmo.md, *Buildings*,
    * *Adventures*: whoever is in one has left the zone, so a server hosting both carries no more players than it did). */
  def zonesTakingRoom: Int = zones.values().asScala.count(z => !WorldRegistry.isMmoBeyondADoor(z.spec.name))

  /** Players in its zones now. */
  def zonePlayers: Int = zones.values().asScala.iterator.map(_.arrivals.size).sum

  /** Each zone it hosts, for a status line, its tick's window begun afresh: "in citadel 100 players, its
    * tick 1.2ms, p99 <=4ms late, worst 6.1ms" (GameInstance.ticks; "no ticks" before it has run any), a
    * second copy of a zone as "citadel#2". */
  def zonesStatus: Seq[String] = zones.values().asScala.toSeq.sortBy(z => (z.spec.name, z.spec.copy)).map { z =>
    val instance = z.instance
    s"in ${z.spec.label} ${z.arrivals.size} players${if (z.moving) " (moving)" else ""}, " +
      (if (instance == null) "not open" else instance.ticks.take().describeShort)
  }

  /** A message about a zone from the central server, on the lifecycle's thread, in the order sent. */
  private[cluster] def zoneMessage(msg: JsonObject): Unit = ControlLink.kindOf(msg) match {
    case "open" => openZone(ZoneSpec.fromJson(msg))
    case "expect" => expect(ZoneSpec.arrivalFromJson(msg))
    case "remove" =>
      val z = zones.get(ZoneSpec.zoneOf(msg))
      val pid = ZoneSpec.playerOf(msg)
      if (z != null && pid != null) removeFromZone(z, pid, ZoneSpec.arrivalOf(msg))
    case "close" =>
      val id = ZoneSpec.zoneOf(msg)
      if (id != null) closeZone(id, "nobody is in it")
    case "move" =>
      val id = ZoneSpec.zoneOf(msg)
      val z = if (id == null) null else zones.get(id)
      if (z != null && !z.moving && !z.closing) {
        z.moving = true
        println(s"Zone server: $z moves to another copy of it on another server (this one is draining): ${z.arrivals.size()} to send there")
        moveEveryone(z)
      }
    case "credit" =>
      val z = zones.get(ZoneSpec.zoneOf(msg))
      val pid = ZoneSpec.playerOf(msg)
      if (z != null && pid != null) creditKill(z, pid, ZoneSpec.arrivalOf(msg), MatchSpec.uuidOf(msg, "victim"),
        if (msg.has("character")) msg.get("character").getAsByte else -1.toByte)
    case "untaken" =>
      // A take of a traveller here lost a race with one elsewhere in the world: called off, if they are
      // still here by that arrival
      val z = zones.get(ZoneSpec.zoneOf(msg))
      val pid = ZoneSpec.playerOf(msg)
      if (z != null && pid != null && msg.has("npc")) {
        val in = z.arrivals.get(pid)
        val instance = z.instance
        if (in != null && in.longValue == ZoneSpec.arrivalOf(msg) && instance != null)
          instance.escortCalledOff(pid, msg.get("npc").getAsString)
      }
    // A tavern's pit (design/mmo.md, *The tavern's pit*), which the central server keeps: the pit as it stands, to
    // tell everyone in this copy of the tavern; the book's word to one player, with what it pays them; a player to
    // take out to a bout
    case "arena-state" =>
      val z = zones.get(ZoneSpec.zoneOf(msg))
      val instance = if (z == null) null else z.instance
      if (instance != null && !z.closing) instance.tellArena(ArenaSpec.viewFrom(msg))
    case "arena-word" =>
      val z = zones.get(ZoneSpec.zoneOf(msg))
      val pid = ZoneSpec.playerOf(msg)
      val w = ArenaSpec.wordFrom(msg)
      val arrival = ZoneSpec.arrivalOf(msg)
      val in = if (z == null || pid == null) null else z.arrivals.get(pid)
      val instance = if (z == null) null else z.instance
      val told = in != null && in.longValue == arrival && instance != null && !z.closing &&
        instance.arenaWord(pid, wordPacket(pid, w), w.pay)
      // Not here by that arrival (gone on as it crossed the link): the central server sends it on to where they are now
      if (!told && pid != null) tell(ArenaSpec.wordJson("arena-unpaid", ZoneSpec.zoneOf(msg), pid, arrival, w))
    case "arena-out" =>
      val z = zones.get(ZoneSpec.zoneOf(msg))
      val pid = ZoneSpec.playerOf(msg)
      val arrival = ZoneSpec.arrivalOf(msg)
      val in = if (z == null || pid == null) null else z.arrivals.get(pid)
      val instance = if (z == null) null else z.instance
      val went =
        if (in == null || in.longValue != arrival || instance == null || z.closing) com.gridgame.server.game.Arenas.NotHere
        else instance.toArena(pid, ArenaSpec.roleOf(msg))
      if (went == com.gridgame.server.game.Arenas.NotHere && pid != null) tell(ZoneSpec.about("arena-stay", ZoneSpec.zoneOf(msg), pid, arrival))
    // A party's word to one of its players (design/mmo.md, *Parties*): a notice, if they are here (lost if they went on)
    case "party-word" =>
      val z = zones.get(ZoneSpec.zoneOf(msg))
      val pid = ZoneSpec.playerOf(msg)
      val instance = if (z == null) null else z.instance
      if (instance != null && pid != null && !z.closing) {
        val w = PartySpec.wordFrom(msg)
        instance.partyWord(pid, w.word, w.about, w.name, w.why, w.character)
      }
    case "arena-calledoff" =>
      val z = zones.get(ZoneSpec.zoneOf(msg))
      val pid = ZoneSpec.playerOf(msg)
      if (z != null && z.instance != null && pid != null) z.instance.arenaCalledOff(pid)
    case kind => System.err.println(s"Zone server: '$kind' about a zone from the central server; ignored")
  }

  /** The book's word to `pid`, as the packet their client is sent (an ARENA WORD). */
  private def wordPacket(pid: UUID, w: ArenaSpec.Word): ArenaPacket =
    ArenaPacket.word(outbox.nextSeq(), pid, w.word, w.why, w.side, w.odds, w.gold, w.net, w.name)

  /** The central server's word on which ways into zones are shut ("ways": by zone, why). */
  private[cluster] def waysMessage(msg: JsonObject): Unit = {
    val ways = if (msg.has("shut") && msg.get("shut").isJsonObject) msg.getAsJsonObject("shut") else new JsonObject
    shutWays = ways.entrySet().asScala.iterator.map(e => e.getKey -> e.getValue.getAsByte).toMap
  }

  /** The central server's word on one party ("party"): as it stands now (no members: no more), and whoever left it.
    * The table changed first, then everyone of it in a zone here told it as it stands (an arrival in between reads
    * the new table, or is told after it is in the world: never left with the old). */
  private[cluster] def partyMessage(msg: JsonObject): Unit = {
    val (party, gone) = PartySpec.partyFrom(msg)
    val told = partiesLock.synchronized {
      val was = partyByNumber.get(java.lang.Long.valueOf(party.number))
      val out = (gone ++ (if (was == null) Nil else was.members.map(_.id))).filterNot(party.has).distinct
      out.foreach(id => partyByPlayer.computeIfPresent(id, (_, p) => if (p.number == party.number) null else p))
      if (party.isEmpty) partyByNumber.remove(java.lang.Long.valueOf(party.number))
      else {
        partyByNumber.put(java.lang.Long.valueOf(party.number), party)
        party.members.foreach(m => partyByPlayer.put(m.id, party))
      }
      partiesAny = !partyByPlayer.isEmpty
      out ++ party.members.map(_.id)
    }
    tellPartiesHere(told)
  }

  /** The central server's word on every party there is ("parties", as this server registers): the table as it says. */
  private[cluster] def partiesMessage(msg: JsonObject): Unit = {
    val all = PartySpec.partiesFrom(msg)
    val told = partiesLock.synchronized {
      val before = partyByPlayer.keySet().asScala.toList
      partyByPlayer.clear()
      partyByNumber.clear()
      all.filterNot(_.isEmpty).foreach { p =>
        partyByNumber.put(java.lang.Long.valueOf(p.number), p)
        p.members.foreach(m => partyByPlayer.put(m.id, p))
      }
      partiesAny = !partyByPlayer.isEmpty
      (before ++ partyByPlayer.keySet().asScala).distinct
    }
    tellPartiesHere(told)
  }

  /** Each of `ids` who is in a zone here told their party as it stands now. */
  private def tellPartiesHere(ids: Seq[UUID]): Unit =
    if (ids.nonEmpty) zones.values().asScala.foreach { z =>
      val instance = z.instance
      if (instance != null && !z.closing) ids.foreach(id => instance.tellParty(id))
    }

  /** The central server's word on who has which traveller out with them ("travellers": by the name the
    * code knows each by, whom with). */
  private[cluster] def travellersMessage(msg: JsonObject): Unit = travellersLock.synchronized {
    val out = if (msg.has("out") && msg.get("out").isJsonObject) msg.getAsJsonObject("out") else new JsonObject
    travellersOut = out.entrySet().asScala.iterator.flatMap { e =>
      val holder = try UUID.fromString(e.getValue.getAsString) catch { case _: Exception => null }
      if (holder == null) None else Some(e.getKey -> holder)
    }.toMap
  }

  /** A kill of `pid`'s, by a shot they left in a zone they crossed out of: theirs here if they are in `z`
    * by this arrival, or added to what they carry if `z` expects them by it. */
  private def creditKill(z: HostedZone, pid: UUID, arrival: Long, victim: UUID, victimCharacter: Byte): Unit = {
    val in = z.arrivals.get(pid)
    val instance = z.instance
    if (in != null && in.longValue == arrival && instance != null) instance.creditKill(pid, victim, victimCharacter)
    else {
      val e = z.expected.get(pid)
      if (e != null && e.arrival.arrival == arrival) e.synchronized(ZoneSpec.creditCarried(e.arrival.carried))
    }
  }

  /** What a zone's world is told of the rest of the world: whether the way through each of its gates is
    * open, and whom to tell as a player leaves through one, is moved out of it, or as a shot one of them
    * left kills. */
  private def rulesOf(z: HostedZone): ZoneRules = new ZoneRules {
    def shut(zone: String): Byte = shutWays.getOrElse(zone, 0.toByte)

    def crossed(player: Player, gate: Gate, carried: Carried): Unit = {
      val arrival = goneOut(z, player.getId)
      if (arrival != null) {
        val m = ZoneSpec.about("crossing", z.id, player.getId, arrival.longValue)
        m.addProperty("gate", gate.name)
        m.addProperty("to", gate.to)
        m.addProperty("toGate", gate.toGate)
        m.add("carried", ZoneSpec.carriedJson(carried))
        tell(m)
        println(s"Zone server: ${player.getId.toString.take(8)} crossed out of $z by its ${gate.name} gate, into ${gate.to} " +
          s"(${z.arrivals.size()} in it)")
      }
    }

    def moved(player: Player, carried: Carried): Unit = {
      val arrival = goneOut(z, player.getId)
      if (arrival != null) {
        val at = player.getPosition
        val m = ZoneSpec.about("moving", z.id, player.getId, arrival.longValue)
        m.addProperty("x", at.getX)
        m.addProperty("y", at.getY)
        m.add("carried", ZoneSpec.carriedJson(carried))
        tell(m)
        println(s"Zone server: ${player.getId.toString.take(8)} moved out of $z, to another copy of it elsewhere (${z.arrivals.size()} in it)")
      }
    }

    def killedFromAfar(killerId: UUID, victimId: UUID, victimCharacter: Byte): Unit = {
      val m = ZoneSpec.about("credit", z.id, killerId)
      m.addProperty("victim", victimId.toString)
      m.addProperty("character", victimCharacter)
      tell(m)
    }

    override def travellerOutWith(npc: String): UUID = travellersOut.getOrElse(npc, null)

    override def escortTaken(npc: String, player: UUID): Unit = {
      travellersLock.synchronized { travellersOut = travellersOut.updated(npc, player) }
      tell(escortJson(z, npc, player, taken = true))
    }

    override def escortEnded(npc: String, player: UUID): Unit = {
      travellersLock.synchronized { if (travellersOut.get(npc).contains(player)) travellersOut = travellersOut - npc }
      tell(escortJson(z, npc, player, taken = false))
    }

    override def zoneName: String = z.spec.name

    // A tavern's pit is the central server's: a request goes there, by the arrival the player is here by
    override def arena(player: Player, tavern: String, ask: ArenaAsk): Boolean = {
      val arrival = z.arrivals.get(player.getId)
      if (arrival == null || !isRegistered) false
      else { tell(ArenaSpec.requestJson(z.id, player, arrival.longValue, tavern, ask)); true }
    }

    // The parties are the central server's: what it last said of them, and a request goes there
    override def anyParty: Boolean = partiesAny

    override def partyOf(playerId: UUID): Parties.Shown = if (playerId == null) null else partyByPlayer.get(playerId)

    override def party(player: Player, action: Byte, whom: UUID, yes: Boolean): Boolean = {
      val arrival = z.arrivals.get(player.getId)
      if (arrival == null || !isRegistered) false
      else { tell(PartySpec.askJson(z.id, player.getId, arrival.longValue, action, whom, yes)); true }
    }

    override def arenaGone(player: Player, carried: Carried, role: Byte): Unit = {
      val arrival = goneOut(z, player.getId)
      if (arrival != null) {
        tell(ArenaSpec.goneJson(z.id, player.getId, arrival.longValue, carried, role))
        println(s"Zone server: ${player.getId.toString.take(8)} went out of $z to a bout of its pit " +
          s"(${if (role == com.gridgame.server.game.Arenas.Watcher) "to watch" else "to fight"}; ${z.arrivals.size()} in it)")
      }
    }
  }

  private def escortJson(z: HostedZone, npc: String, player: UUID, taken: Boolean): JsonObject = {
    val m = ZoneSpec.about("escort", z.id, player)
    m.addProperty("npc", npc)
    m.addProperty("taken", taken)
    m
  }

  /** `pid` is out of `z` on their way elsewhere, through a gate or moved with it: no longer in its lobby,
    * their session here nowhere (what their client still sends here goes nowhere), their connection left
    * for their client to close once it is in the next. The arrival they were in it by, or null if they
    * weren't. */
  private def goneOut(z: HostedZone, pid: UUID): java.lang.Long = {
    val arrival = z.arrivals.remove(pid)
    val ch = z.channels.remove(pid)
    z.lobby.players.remove(pid)
    sessionIn.remove(pid, z)
    if (ch != null) departed.put(ch, java.lang.Long.valueOf(System.currentTimeMillis()))
    arrival
  }

  /** Everyone in `z` who can go now sent to the copy of it on another server the director moves it to (its
    * server drains): each alive and not on their way out already. The dead go once they are back, at the
    * next sweep (every second, cleanupZones), as does anyone who arrives here meanwhile. */
  private def moveEveryone(z: HostedZone): Unit = {
    val instance = z.instance
    if (instance == null || z.closing) return
    z.arrivals.keySet().asScala.toList.foreach { pid =>
      val p = instance.registry.get(pid)
      if (p != null && !p.isDead) instance.moveOut(p, z.spec.name)
    }
  }

  private def openZone(spec: ZoneSpec): Unit = {
    if (zones.containsKey(spec.zone)) {
      System.err.println(s"Zone server: zone ${spec.zone} opened again; it hosts it already")
      return
    }
    if (!WorldRegistry.isMmoBeyondADoor(spec.name) && zonesTakingRoom >= zoneCapacity) {
      tell(failedZone(spec.zone, s"no room: it hosts ${zonesTakingRoom} zone(s) of $zoneCapacity"))
      return
    }
    // A lobby of its own for it, as the central server's world lobby was (its id what its players are
    // told the match is in), and its match the zone's id
    val lobby = new Lobby(spec.lobbyId, new UUID(0L, 0L), spec.name, 0, 0, spec.seats)
    lobby.matchType = Lobby.Mmo
    lobby.status = LobbyStatus.IN_GAME
    lobby.matchId = spec.zone
    val z = new HostedZone(spec, lobby)
    try {
      z.instance = launcher.openWorld(lobby, spec.map)
      z.instance.zone = rulesOf(z)
      zones.put(spec.zone, z)
      syncAgones()
      println(s"Zone server: $z open (${spec.map}, ${spec.seats} seats; ${zones.size()} zone(s) here)")
      tell(ZoneSpec.about("opened", spec.zone))
    } catch {
      case e: Exception =>
        System.err.println(s"Zone server: $z failed to open: $e")
        tell(failedZone(spec.zone, e.toString))
    }
  }

  private def failedZone(zone: UUID, why: String): JsonObject = {
    val m = ZoneSpec.about("failed", zone)
    m.addProperty("why", why)
    m
  }

  private def expect(a: ZoneArrival): Unit = {
    val z = zones.get(a.zone)
    // Not here (it failed to open, or closed as this crossed the link): the central server learns of
    // that by the zone's own answer, and gives up on the arrival if it never hears "expecting"
    if (z == null || z.closing) {
      System.err.println(s"Zone server: $a, in no zone here; ignored")
      return
    }
    z.expected.put(a.playerId, new Expected(a, System.currentTimeMillis()))
    tell(ZoneSpec.about("expecting", a.zone, a.playerId, a.arrival))
  }

  /** The central server says `playerId` is out of the world (or going in again elsewhere): their
    * arrival forgotten, or they are taken out and their connection closed. */
  private def removeFromZone(z: HostedZone, pid: UUID, arrival: Long): Unit = {
    val e = z.expected.get(pid)
    if (e != null && e.arrival.arrival == arrival) z.expected.remove(pid, e)
    val in = z.arrivals.get(pid)
    if (in != null && in.longValue == arrival) {
      val ch = z.channels.get(pid)
      leftZone(z, pid, "left the world on the central server", tell = false)
      if (ch != null) ch.close()
    }
  }

  /** Nobody in it: its world stops, anyone still connected to it is let go, and the central server is
    * told it is closed. */
  private[cluster] def closeZone(id: UUID, why: String, tellCentral: Boolean = true): Unit = {
    val z = zones.remove(id)
    if (z == null) return
    z.closing = true
    z.channels.values().forEach(ch => ch.close())
    if (z.instance != null) {
      z.instance.journal.note(s"the zone closed: $why")
      z.instance.stop()
    }
    syncAgones()
    println(s"Zone server: $z closed ($why; ${zones.size()} zone(s) here)")
    if (tellCentral) tell(ZoneSpec.about("closed", id))
  }

  /** Every zone closed, telling nobody: the central server is gone, or this server is stopping. */
  private[cluster] def closeAllZones(why: String): Unit =
    zones.keySet().asScala.toList.foreach(id => closeZone(id, why, tellCentral = false))

  /**
   * A ticket among those the zones expect, compared with every one of them in constant time (which
   * matched, if any, says nothing by its timing): the zone and the expectation, or null.
   */
  private[cluster] def zoneTicket(ticket: Array[Byte]): (HostedZone, Expected) = {
    var found: (HostedZone, Expected) = null
    zones.values().forEach { z =>
      z.expected.values().forEach(e => if (java.security.MessageDigest.isEqual(e.arrival.ticket, ticket)) found = (z, e))
    }
    found
  }

  /**
   * A client logging in with a zone's ticket: given a session, and put in the zone at the hub. The
   * ticket is used up here, whoever gets to it first: a second login with it finds nothing.
   */
  private[cluster] def arriveInZone(z: HostedZone, e: Expected, ch: Channel, address: InetAddress,
                                    refuse: (String, Boolean) => Unit): Unit = {
    val a = e.arrival
    val pid = a.playerId
    val instance = z.instance
    if (z.closing || instance == null || !z.expected.remove(pid, e)) {
      refuse("Not in this world", false)
      return
    }
    if (address != null) {
      sessions.playerTcpAddresses.put(pid, address)
      rateLimiter.clearAuthFailures(address)
    }
    sessions.accountNames.put(pid, a.name)
    // Theirs from now: what they send goes to this zone. A session of theirs here in another match or
    // zone is replaced by this one, and they are out of that
    val before = sessionIn.put(pid, z)
    val token = sessions.generateSessionToken(pid, ch)
    if (before != null && (before ne z)) leavePlace(before, pid, "logged in to another match or zone on this server")
    outbox.sendVia(new SessionTokenPacket(outbox.nextSeq(), pid, token), ch)
    outbox.sendVia(new AuthResponsePacket(outbox.nextSeq(), true, pid, "Joined the world"), ch)
    // In it already by an arrival before, whose connection hasn't been seen to close: that one goes
    if (instance.registry.contains(pid)) instance.handler.removePlayer(pid, "arrived again")
    z.arrivals.put(pid, a.arrival)
    z.channels.put(pid, ch)
    z.lobby.players.addIfAbsent(pid)
    z.lobby.setCharacter(pid, a.characterId)
    val connected = new Player(pid, a.name, new Position(0, 0), a.colorRGB, Constants.MAX_HEALTH)
    connected.setTcpChannel(ch)
    // Through a gate, with what they carry, standing where an arrival through it stands; at the hub, as
    // the central server once put them in the world (GAME_STARTING, then the world as it stands), or
    // carrying what they had if a way across couldn't be had and they were sent there instead
    val carried = e.synchronized(ZoneSpec.carriedFrom(a.carried))
    // Through a gate, at its arrival point; moved with the zone from a server that drained, on the cell
    // they stood on (or the hub's, if that is no ground here: a map changed between the two); back from a bout of a
    // tavern's pit, at one of the tavern's spawn points, as the hub's are
    val world = instance.world
    val cell = ZoneSpec.cellOf(a.at)
    val fromArena = ZoneSpec.FromArena.equals(a.at)
    val gate = if (ZoneSpec.AtHub.equals(a.at) || fromArena || cell != null || world == null) null else world.gate(a.at)
    val at =
      if (gate != null) new Position(gate.arriveX, gate.arriveY)
      else if (cell != null && world != null && world.isWalkable(cell._1, cell._2)) new Position(cell._1, cell._2)
      else null
    if (at == null && !ZoneSpec.AtHub.equals(a.at) && !fromArena)
      System.err.println(s"Zone server: $a: $z has no gate or ground '${a.at}'; at the hub")
    // Back from a bout, their client starts the world afresh (GAME_STARTING), though they carry what they had
    launcher.arrive(z.lobby, connected, at, carried, starting = carried == null || a.fresh)
    tell(ZoneSpec.about("arrived", z.id, pid, a.arrival))
    println(s"Zone server: ${pid.toString.take(8)} ('${a.name}') arrived in $z (${z.arrivals.size()} in it)")
  }

  /** `pid` is out of the zone: out of its world, and (unless the central server said so) the central
    * server told. */
  private[cluster] def leftZone(z: HostedZone, pid: UUID, why: String, tell: Boolean): Unit = {
    val arrival = z.arrivals.remove(pid)
    if (arrival != null) {
      z.channels.remove(pid)
      z.lobby.players.remove(pid)
      if (z.instance != null) z.instance.handler.removePlayer(pid, why)
      if (tell) this.tell(leftJson(z.id, pid, arrival.longValue, why))
      println(s"Zone server: ${pid.toString.take(8)} out of $z: $why (${z.arrivals.size()} in it)")
    }
  }

  private def leftJson(zone: UUID, pid: UUID, arrival: Long, why: String): JsonObject = {
    val m = ZoneSpec.about("left", zone, pid, arrival)
    m.addProperty("why", why)
    m
  }

  /** The cleanup loop's part: arrivals never come within `noShowMs` given up on (the central server
    * told), players gone quiet let go (their connection closed: its disconnect takes them out), and in
    * a zone being moved, whoever couldn't go before sent on. */
  private[cluster] def cleanupZones(now: Long, noShowMs: Long): Unit = {
    // A crosser's old connection their client never closed
    departed.forEach { (ch, since) =>
      if (now - since.longValue > noShowMs && departed.remove(ch, since) && ch.isOpen) ch.close()
    }
    zones.values().forEach { z =>
      // Being moved: whoever couldn't go yet (dead then, or arrived since)
      if (z.moving) moveEveryone(z)
      // A tavern's: whoever was to go to a bout of its pit and was dead then
      if (!z.closing && z.instance != null) z.instance.arenaSweep()
      if (!z.closing) {
        z.expected.values().forEach { e =>
          if (now - e.since > noShowMs && z.expected.remove(e.arrival.playerId, e))
            tell(leftJson(z.id, e.arrival.playerId, e.arrival.arrival, "never came"))
        }
        val instance = z.instance
        if (instance != null) z.arrivals.keySet().forEach { pid =>
          val p = instance.registry.get(pid)
          val ch = z.channels.get(pid)
          if (p != null && ch != null && GameClock.now() - p.getLastUpdateTime > Constants.CLIENT_TIMEOUT_MS) ch.close()
        }
      }
    }
  }
}
