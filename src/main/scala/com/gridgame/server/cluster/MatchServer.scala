package com.gridgame.server.cluster

import com.gridgame.common.{BuildInfo, Constants, GameClock}
import com.gridgame.common.model.{Player, Position}
import com.gridgame.common.observability.{Attrs, Metrics}
import com.gridgame.common.protocol._
import com.gridgame.server.game.{GameInstance, MatchScoring, ProcessStatus}
import com.gridgame.server.lobby.{Lobby, LobbyHost, MatchLauncher}
import com.gridgame.server.net._
import com.google.gson.JsonObject
import io.netty.bootstrap.Bootstrap
import io.netty.channel.{Channel, ChannelFuture, ChannelFutureListener, ChannelInitializer, ChannelOption}
import io.netty.channel.nio.NioEventLoopGroup
import io.netty.channel.socket.SocketChannel
import io.netty.channel.socket.nio.NioSocketChannel

import java.net.InetSocketAddress
import java.nio.file.{Files, Path}
import java.security.MessageDigest
import java.util.UUID
import java.util.concurrent.atomic.AtomicBoolean
import java.util.concurrent.{ConcurrentHashMap, Executors, TimeUnit}
import scala.jdk.CollectionConverters._

/**
 * A match server (design/networking.md, *Match servers*): it plays the matches the central server
 * hands it, as many at once as its capacity holds, for the players the central server sends to it.
 *
 * It dials the central server's control port and registers: where its players reach it (the
 * address and port, which Agones gives it in Kubernetes), the fingerprint of the TLS key it shows
 * them, made afresh at every start, and its capacity, in slots (a match takes `MatchSpec.slots`: an
 * eight-player match one, a bigger one more). Given a match ("start"), it makes a lobby of its own of
 * it and launches it as the central server would (MatchLauncher), its players seated but not yet
 * connected, and says "started"; one it has no room for, or that comes as it drains, it gives back
 * ("failed", to be tried elsewhere). Each player's client then connects here, logs in with its ticket
 * (AUTH_REQUEST MATCH_JOIN), which says which of its matches it is in, and is given a session of its
 * own (a token, signed packets, as on the central server) and sent the match (ClientHandler.admit).
 * From there it is a match as any other: the same handlers, validator, ticks and bots, each match on
 * its own executors; what a player sends goes to the match their session was admitted to.
 *
 * A player who leaves (or whose connection drops, or who never comes within `noShowMs`) is taken
 * out of their match and the central server told ("left"). At the end a match is scored here
 * (MatchScoring), its players sent the standings, and the outcome sent to the central server with
 * the match's journal ("ended"), which keeps the results and the ratings and says "recorded"; then
 * the players get SCORE_END, their connections are closed and its slots are free ("released").
 *
 * If the link to the central server goes, so does every match it was playing (the central server
 * takes them for lost): their players are let go, and it dials again. Draining (`drain`, as its pod
 * is deleted), it takes no new match but plays the ones it has to their end, and the zones it hosts
 * are moved to other servers with their players (ZoneHosting), and then it stops.
 *
 * It may also host zones of the MMO (`Config.zones` of them at once: ZoneHosting), which players
 * arrive in and leave while they run, each with a ticket; a server of no slots of matches and room for
 * a zone is a zone server, as the one the central server starts inside itself when it has no control
 * port of its own (GameServer).
 *
 * Every 30s while it plays anything it logs a status line: its matches, zones and players, how late
 * their ticks ran (TickStats), the CPU and heap it used; a zone server, its zones each by name with its
 * players and how its own ticks went.
 */
final class MatchServer(config: MatchServer.Config) extends PacketRouter with LobbyHost with ZoneHosting {
  import MatchServer._

  // A zone server is connected to anew at every crossing into one of its zones, a player's every few
  // seconds at most: its connections a minute from one address are a crossing's (CrossingsPerMinute)
  val rateLimiter = new RateLimiter(connectionsPerMinute =
    if (config.zones != 0) Math.max(RateLimiter.MAX_CONNECTIONS_PER_MINUTE, CrossingsPerMinute) else RateLimiter.MAX_CONNECTIONS_PER_MINUTE)
  val replayGuard = new ReplayGuard()
  val sessions = new Sessions(rateLimiter, replayGuard)
  val outbox = new Outbox(sessions)

  // A key of its own for each start: its players are told it by the central server, so nothing has
  // to be kept, and no two match servers share one
  private val identityDir: Path = Files.createTempDirectory("gridgame-match")
  val identity: TlsProvider.Identity = TlsProvider.load(identityDir.resolve(TlsProvider.IdentityFileName))

  private val network = new ServerNetwork(config.gamePort, identity.context,
    () => new TcpHandler(sessions, rateLimiter, replayGuard, this),
    () => new UdpHandler(sessions, rateLimiter, replayGuard, this), outbox)
  private[server] val launcher = new MatchLauncher(this)
  // How many of the MMO's zones it hosts at once: its flag's, or its GameServer's `zones` counter's
  // capacity (resolveFromAgones)
  @volatile private[cluster] var zoneCapacity: Int = if (config.zones >= 0) config.zones else 1
  // Starting, ending and letting go of matches, and opening, filling and closing zones, one at a time,
  // off the network's threads
  private[cluster] val lifecycle = Executors.newSingleThreadExecutor(r => daemon(r, "MatchServer-lifecycle"))
  private val timers = Executors.newSingleThreadScheduledExecutor(r => daemon(r, "MatchServer-timers"))
  // Agones' sidecar, by HTTP: never on the lifecycle's thread, where a slow answer would hold up a start
  private val agonesCalls = Executors.newSingleThreadExecutor(r => daemon(r, "MatchServer-agones"))
  private val controlGroup = new NioEventLoopGroup(1)

  @volatile private var link: ControlLink = _
  @volatile private var stopped = false
  @volatile private var draining = false
  // What Agones was last told: nothing yet, Ready or Allocated
  @volatile private var agonesState = "Scheduled"
  @volatile private var publicAddress: (String, Int) = _
  @volatile private var slotCapacity: Int = config.capacity.getOrElse(DefaultCapacity)
  @volatile private var agonesCounter = false
  // Whether its GameServer declares a `zones` counter (a zone server's fleet), which it keeps
  @volatile private var zonesCounter = false

  sessions.tellSessionEnded = (channel, playerId, reason) =>
    outbox.sendVia(new SessionEndPacket(outbox.nextSeq(), playerId, reason), channel)

  /** A match it plays: what the central server sent, and who of its players has come. */
  private final class Hosted(val spec: MatchSpec, val lobby: Lobby, val startedAt: Long) extends Place {
    @volatile var instance: GameInstance = _
    def over: Boolean = finishing
    // The players as the launcher seats them: no connection until their client comes
    val stubs: Map[UUID, Player] = spec.players.map { p =>
      p.id -> new Player(p.id, p.name, new Position(0, 0), p.colorRGB, Constants.MAX_HEALTH)
    }.toMap
    val admitted = ConcurrentHashMap.newKeySet[UUID]()
    val gone = ConcurrentHashMap.newKeySet[UUID]()
    // Each player's connection, as they were admitted on it
    val channels = new ConcurrentHashMap[UUID, Channel]()
    @volatile var finishing = false
    // The scoreboard follows "recorded", or the wait for it running out: whichever comes first
    val shownScoreboard = new AtomicBoolean(false)
    def id: UUID = spec.matchId
    // Its watchers (a bout of a tavern's pit: design/mmo.md, *The tavern's pit*): those it expects, by their ticket
    // and since when, and those who have come, each by their connection
    val expectedWatchers = new ConcurrentHashMap[UUID, MatchServer.ExpectedWatcher]()
    val watcherChannels = new ConcurrentHashMap[UUID, Channel]()
  }

  // Every match it holds, from its start until its players are let go, by its id
  private val matches = new ConcurrentHashMap[UUID, Hosted]()
  // The ones being played (not yet ending), by their lobby's id: what a match calls its host by.
  // The central server's lobby ids are unique among its live lobbies, and a lobby's id is used again
  // only after its match has ended
  private val playing = new ConcurrentHashMap[java.lang.Short, Hosted]()
  // Each player's newest match here, from its start: who the launcher seats
  private val seatedIn = new ConcurrentHashMap[UUID, Hosted]()
  // The match or zone each player's session was admitted to: where what they send goes
  private[cluster] val sessionIn = new ConcurrentHashMap[UUID, Place]()

  /** Listen for players, and dial the central server. */
  def start(): Unit = {
    network.bind()
    println(s"Match server ${BuildInfo.describe} on port $gamePort, identity ${identity.fingerprint}")
    // Healthy from the start: Agones restarts a GameServer that stays quiet past its health check
    config.agones.foreach(a => timers.scheduleAtFixedRate(() => guarded("health")(a.health()), 0, 2, TimeUnit.SECONDS))
    resolveFromAgones()
    println(s"Match server: players reach it at ${publicAddress._1}:${publicAddress._2}; room for $slotCapacity slots of " +
      s"matches${if (zoneCapacity > 0) s" and $zoneCapacity zone(s) of the MMO" else ""}")
    timers.scheduleAtFixedRate(() => guarded("cleanup")(cleanup()), 1, 1, TimeUnit.SECONDS)
    if (config.statusEveryMs > 0)
      timers.scheduleAtFixedRate(() => guarded("status")(logStatus()), config.statusEveryMs, config.statusEveryMs, TimeUnit.MILLISECONDS)
    processStatus.take()
    dial()
  }

  def stop(): Unit = {
    stopped = true
    matches.values().forEach(h => if (h.instance != null) h.instance.stop())
    closeAllZones("the server stopped")
    val l = link
    if (l != null) l.close()
    timers.shutdownNow()
    lifecycle.shutdownNow()
    agonesCalls.shutdownNow()
    controlGroup.shutdownGracefully()
    network.stop()
    try Files.walk(identityDir).sorted(java.util.Comparator.reverseOrder()).forEach(p => Files.deleteIfExists(p))
    catch { case _: Exception => }
  }

  /**
   * Take no new match (the central server is told) and play the ones it has to their end, and have the
   * zones it hosts moved to other servers with their players (the central server opens each again
   * elsewhere and has it say "move"), for `maxWaitMs` at most; then stop. What its process does as
   * Kubernetes deletes its pod. A zone not moved by then (no other server had room for it) goes with the
   * server: its players go back in at the hub, what they carried lost.
   */
  def drainThenStop(maxWaitMs: Long): Unit = {
    drain()
    val end = System.currentTimeMillis() + maxWaitMs
    // Zones are moved by the central server: without it, there is nothing to wait for
    def zonesToMove: Boolean = !zones.isEmpty && link != null
    if (!matches.isEmpty) println(s"Match server: draining: ${matches.size()} match(es) to finish, ${maxWaitMs / 1000}s at most")
    if (zonesToMove) println(s"Zone server: draining: ${zones.size()} zone(s), $zonePlayers players, to be moved to other servers, " +
      s"${maxWaitMs / 1000}s at most")
    while ((!matches.isEmpty || zonesToMove) && System.currentTimeMillis() < end) Thread.sleep(200)
    if (!matches.isEmpty) println(s"Match server: ${matches.size()} match(es) still playing; stopped")
    if (!zones.isEmpty) println(s"Zone server: ${zones.size()} zone(s) not moved, $zonePlayers players in them; stopped " +
      "(they go back in at the hub)")
    stop()
  }

  /** Take no new match: the central server hands it none, and one already on its way is given back. */
  def drain(): Unit = if (!draining) {
    draining = true
    tell(ControlLink.message("draining"))
  }

  /** Where its players connect: the port it listens on (the one the system chose, if it was given 0). */
  def gamePort: Int = network.boundPort

  /** How many slots of matches it plays at once. */
  def capacity: Int = slotCapacity

  /** The slots its matches take now (until each is let go). */
  def slotsUsed: Int = matches.values().asScala.iterator.map(_.spec.slots).sum

  /** Whether it is registered and could take a match now. */
  def isFree: Boolean = link != null && !draining && slotsUsed < slotCapacity

  /** Whether it is registered with the central server now. */
  def isRegistered: Boolean = link != null

  /** The matches it plays (not yet ending). */
  def instances: Seq[GameInstance] = playing.values().asScala.toSeq.flatMap(h => Option(h.instance))

  /** The match it plays, if it plays one; the first if more (for a test of one). */
  def currentInstance: GameInstance = instances.headOption.orNull

  /** The match or zone `playerId` was admitted to, or the match they are seated in, here. */
  def instanceOf(playerId: UUID): GameInstance = {
    val place: Place = Option(sessionIn.get(playerId)).getOrElse(seatedIn.get(playerId))
    if (place == null) null else place.instance
  }

  // ── The central server ─────────────────────────────────────────────────────

  /** Where players reach it and how many slots it has: what the config says, or Agones (its
    * address and port, set as the pod is scheduled, and the capacity of its `matches` counter). */
  private def resolveFromAgones(): Unit = {
    val status = config.agones.flatMap { a =>
      // Its address and port come as the pod is scheduled; wait a while for them
      (1 to 30).iterator.map { _ =>
        val got = a.status().filter(s => Agones.addressOf(s).isDefined)
        if (got.isEmpty) Thread.sleep(1000)
        got
      }.collectFirst { case Some(s) => s }
    }
    val fromAgones = status.flatMap(Agones.addressOf)
    val host = config.publicHost.orElse(fromAgones.map(_._1)).getOrElse("127.0.0.1")
    val port = config.publicPort.orElse(fromAgones.map(_._2)).getOrElse(gamePort)
    publicAddress = (host, port)
    // Its room for the MMO's zones: what `--zones` says, or its GameServer's `zones` counter's capacity (a
    // zone server's fleet declares one), or one. The counter put right to it, and kept at the zones it
    // hosts (syncAgones): what the zone servers' autoscaler keeps room on
    val zonesCounted = status.flatMap(s => Agones.capacityOf(s, Agones.ZonesCounter))
    zonesCounter = zonesCounted.isDefined
    zoneCapacity = math.max(0, if (config.zones >= 0) config.zones else zonesCounted.map(_.toInt).getOrElse(1))
    for (a <- config.agones; c <- zonesCounted if c != zoneCapacity) a.setCapacity(Agones.ZonesCounter, zoneCapacity)
    val counted = status.flatMap(s => Agones.capacityOf(s, Agones.MatchesCounter))
    agonesCounter = counted.isDefined
    // None at all is a zone server's (it hosts zones and plays no match)
    slotCapacity = math.max(if (zoneCapacity > 0) 0 else 1, config.capacity.orElse(counted.map(_.toInt)).getOrElse(DefaultCapacity))
    // Told otherwise by its own flag, it puts its counter right: the autoscaler counts by it
    for (a <- config.agones; c <- counted if c != slotCapacity) a.setCapacity(Agones.MatchesCounter, slotCapacity)
  }

  private def dial(): Unit = if (!stopped) {
    val future: ChannelFuture = new Bootstrap()
      .group(controlGroup)
      .channel(classOf[NioSocketChannel])
      .option[java.lang.Boolean](ChannelOption.TCP_NODELAY, true)
      .option[java.lang.Integer](ChannelOption.CONNECT_TIMEOUT_MILLIS, 5000)
      .handler(new ChannelInitializer[SocketChannel] {
        override def initChannel(ch: SocketChannel): Unit =
          ControlLink.pipeline(ch, ControlLink.clientTls(ch, config.centralIdentity.orNull), central = false,
            config.secret, l => { opened(l); listener })
      })
      .connect(config.centralHost, config.controlPort)
    future.addListener(new ChannelFutureListener {
      def operationComplete(f: ChannelFuture): Unit = if (!f.isSuccess) {
        System.err.println(s"Match server: can't reach the central server at ${config.centralHost}:${config.controlPort} " +
          s"(${f.cause().getMessage}); trying again in ${RedialMs}ms")
        redial()
      }
    })
  }

  private def redial(): Unit =
    if (!stopped) try timers.schedule(new Runnable { def run(): Unit = dial() }, RedialMs, TimeUnit.MILLISECONDS)
    catch { case _: java.util.concurrent.RejectedExecutionException => }

  private def opened(l: ControlLink): Unit = {
    link = l
    val m = ControlLink.message("register")
    m.addProperty("host", publicAddress._1)
    m.addProperty("port", publicAddress._2)
    m.addProperty("fingerprint", identity.fingerprint)
    m.addProperty("build", BuildInfo.describe)
    m.addProperty("capacity", slotCapacity)
    m.addProperty("zones", zoneCapacity)
    m.addProperty("draining", draining)
    l.send(m)
    println(s"Match server: registered with the central server at ${config.centralHost}:${config.controlPort}")
    syncAgones()
  }

  private val listener: ControlListener = new ControlListener {
    def onMessage(l: ControlLink, msg: JsonObject): Unit = guarded(ControlLink.kindOf(msg)) {
      val h = { val id = MatchSpec.matchIdOf(msg); if (id == null) null else matches.get(id) }
      // About one of the MMO's zones: one at a time on the lifecycle's thread, in the order sent
      if (msg.has("zone")) lifecycle.execute(() => guarded(s"zone ${ControlLink.kindOf(msg)}")(zoneMessage(msg)))
      else ControlLink.kindOf(msg) match {
        // Which ways into the MMO's zones are shut now: what every gate here reads at its pad
        case "ways" => waysMessage(msg)
        // Who has which of the MMO's travellers out with them: what every zone here holds a take to
        case "travellers" => travellersMessage(msg)
        // The parties of players in the MMO's world: one as it changes, or every one as this server registers
        case "party" => partyMessage(msg)
        case "parties" => partiesMessage(msg)
        case "start" =>
          val spec = MatchSpec.fromJson(msg)
          lifecycle.execute(() => guarded("start")(startMatch(spec)))
        case "remove" if h != null =>
          val pid = MatchSpec.playerIdOf(msg)
          if (pid != null) {
            val p = if (h.instance != null) h.instance.registry.get(pid) else null
            playerGone(h, pid, "left the lobby on the central server", tell = false)
            if (p != null && p.getTcpChannel != null) p.getTcpChannel.asInstanceOf[Channel].close()
          }
        case "end" if h != null => lifecycle.execute(() => guarded("end")(finish(h)))
        case "abandon" if h != null =>
          lifecycle.execute(() => guarded("abandon")(abandon(h, "everyone has left: the match is stopped without a result")))
        case "recorded" if h != null => lifecycle.execute(() => guarded("scoreboard")(showScoreboard(h, recorded = true)))
        // A watcher to expect (a bout of a tavern's pit), and one to let go
        case "watch" if h != null =>
          val pid = MatchSpec.playerIdOf(msg)
          if (pid != null && !h.finishing && msg.has("ticket")) {
            val ticket = java.util.Base64.getDecoder.decode(msg.get("ticket").getAsString)
            h.expectedWatchers.put(pid, MatchServer.ExpectedWatcher(
              if (msg.has("name")) msg.get("name").getAsString else "?", if (msg.has("color")) msg.get("color").getAsInt else 0,
              ticket, System.currentTimeMillis()))
            tell(MatchSpec.about("watching", h.id, pid))
          }
        case "unwatch" if h != null =>
          val pid = MatchSpec.playerIdOf(msg)
          if (pid != null) {
            h.expectedWatchers.remove(pid)
            val ch = h.watcherChannels.get(pid)
            watcherGone(h, pid, "let go by the central server", tell = false)
            if (ch != null) ch.close()
          }
        case kind => System.err.println(s"Match server: '$kind' from the central server, about no match it plays; ignored")
      }
    }

    def onClosed(l: ControlLink): Unit = {
      if (link eq l) link = null
      if (stopped) return
      System.err.println(s"Match server: lost the central server (${playing.size()} match(es) playing, ${zones.size()} zone(s))")
      playing.values().forEach { h =>
        lifecycle.execute(() => guarded("abandon")(abandon(h, "the central server went away: the match is stopped without a result")))
      }
      // Its zones too: the central server knows nothing of them once it is back
      lifecycle.execute(() => guarded("zones")(closeAllZones("the central server went away")))
      redial()
    }
  }

  private def failed(matchId: UUID, why: String, retry: Boolean): JsonObject = {
    val m = MatchSpec.about("failed", matchId)
    m.addProperty("why", why)
    m.addProperty("retry", retry)
    m
  }

  private[cluster] def tell(msg: JsonObject): Unit = { val l = link; if (l != null) l.send(msg) }

  // ── A match's life (on the lifecycle's thread) ─────────────────────────────

  private def startMatch(spec: MatchSpec): Unit = {
    if (stopped) return
    val used = slotsUsed
    // A match bigger than the whole capacity is played on its own rather than nowhere
    if (matches.containsKey(spec.matchId)) {
      System.err.println(s"Match server: match ${spec.matchId} handed over again; it plays it already")
      return
    }
    if (draining || (used > 0 && used + spec.slots > slotCapacity)) {
      val why = if (draining) "draining" else s"full ($used of $slotCapacity slots taken, it needs ${spec.slots})"
      System.err.println(s"Match server: gave match ${spec.matchId} back: $why")
      tell(failed(spec.matchId, why, retry = true))
      return
    }
    val h = new Hosted(spec, spec.toLobby, System.currentTimeMillis())
    matches.put(spec.matchId, h)
    playing.put(spec.lobbyId, h)
    spec.players.foreach(p => seatedIn.put(p.id, h))
    syncAgones()
    try {
      h.instance = launcher.launch(h.lobby, spec.withBots)
      println(s"Match server: match ${spec.matchId} started (lobby ${spec.lobbyId}, ${spec.players.size} players, " +
        s"${spec.bots.size} bots, ${spec.slots} slot(s); ${matches.size()} match(es), ${slotsUsed} of $slotCapacity slots)")
      tell(MatchSpec.about("started", spec.matchId))
    } catch {
      case e: Exception =>
        System.err.println(s"Match server: match ${spec.matchId} failed to start: $e")
        forget(h)
        tell(failed(spec.matchId, e.toString, retry = false))
    }
  }

  /** The match is over: scored here, its outcome to the central server, then (once it has kept
    * it) the scoreboard. */
  private def finish(h: Hosted): Unit = {
    if (h.finishing || h.instance == null) return
    h.finishing = true
    playing.remove(h.spec.lobbyId, h)
    val instance = h.instance
    val outcome = MatchScoring.finish(instance, h.spec.lobbyId)
    tell(MatchSpec.endedJson(outcome, instance.journal.render))
    println(s"Match server: match ${h.id} ended after ${outcome.playedSeconds}s")
    timers.schedule(new Runnable {
      def run(): Unit = lifecycle.execute(() => guarded("scoreboard")(showScoreboard(h, recorded = false)))
    }, config.recordWaitMs, TimeUnit.MILLISECONDS)
  }

  /** SCORE_END once the central server has kept the results (or the wait for it ran out). */
  private def showScoreboard(h: Hosted, recorded: Boolean): Unit =
    if (h.finishing && h.instance != null && h.shownScoreboard.compareAndSet(false, true)) {
      if (!recorded) System.err.println(s"Match server: the central server didn't say it had kept match ${h.id}'s results")
      MatchScoring.sendScoreEnd(h.instance, h.spec.lobbyId)
      release(h)
    }

  private def abandon(h: Hosted, why: String): Unit = {
    if (h.finishing) return
    h.finishing = true
    playing.remove(h.spec.lobbyId, h)
    if (h.instance != null) {
      h.instance.journal.note(why)
      h.instance.stop()
    }
    println(s"Match server: match ${h.id}: $why")
    release(h)
  }

  /** Let the match's players go (a moment later, for what was just sent to reach them), and its
    * slots with them. */
  private def release(h: Hosted): Unit =
    try timers.schedule(new Runnable {
      def run(): Unit = guarded("release") {
        // Its watchers too
        h.watcherChannels.keySet().asScala.toList.foreach { pid =>
          val ch = h.watcherChannels.remove(pid)
          if (sessionIn.remove(pid, h)) {
            if (ch != null) sessions.channelClosed(ch)
            sessions.endSession(pid)
          }
          if (ch != null) ch.close()
        }
        h.stubs.keys.foreach { pid =>
          val ch = h.channels.get(pid)
          // A player whose session is another match's by now (they left this one, and the central
          // server sent them to another here) keeps it: only this match's is ended
          if (sessionIn.remove(pid, h)) {
            if (ch != null) sessions.channelClosed(ch)
            sessions.endSession(pid)
          }
          if (ch != null) ch.close()
        }
        forget(h)
        tell(MatchSpec.about("released", h.id))
        if (draining && matches.isEmpty) println("Match server: drained")
      }
    }, ReleaseDelayMs, TimeUnit.MILLISECONDS)
    catch { case _: java.util.concurrent.RejectedExecutionException => }

  /** The match is gone from here, its slots free. */
  private def forget(h: Hosted): Unit = {
    matches.remove(h.id, h)
    playing.remove(h.spec.lobbyId, h)
    h.stubs.keys.foreach(pid => seatedIn.remove(pid, h))
    syncAgones()
  }

  /** Agones told what it plays: Allocated while it plays anything (a match, or a zone of the MMO, a
    * lingering one among them), so a fleet scaling down leaves it be; Ready while it plays nothing and
    * the central server has it (registered, not draining); its `matches` counter the slots taken (never
    * over the counter's capacity, which a match bigger than the whole of it would take it past), and its
    * `zones` counter the zones it hosts that take its room (not a building's inside: `zonesTakingRoom`). */
  private[cluster] def syncAgones(): Unit = config.agones.foreach { a =>
    try agonesCalls.execute(() => guarded("agones") {
      val used = slotsUsed
      if (agonesCounter) a.setCount(Agones.MatchesCounter, math.min(used, slotCapacity).toLong)
      // (Its room's count: a building's inside takes none of it, though it keeps the server Allocated as any zone)
      if (zonesCounter) a.setCount(Agones.ZonesCounter, math.min(zonesTakingRoom, zoneCapacity).toLong)
      if (used > 0 || !zones.isEmpty) { if (agonesState != "Allocated" && a.allocate()) agonesState = "Allocated" }
      else if (agonesState != "Ready" && link != null && !draining) { if (a.ready()) agonesState = "Ready" }
    }) catch { case _: java.util.concurrent.RejectedExecutionException => }
  }

  /** A player is out of the match, and (unless the central server said so) the central server told. */
  private def playerGone(h: Hosted, pid: UUID, why: String, tell: Boolean = true): Unit =
    if (!h.finishing && h.gone.add(pid)) {
      if (h.instance != null) h.instance.handler.removePlayer(pid, why)
      if (tell) this.tell(MatchSpec.about("left", h.id, pid))
    }

  /** A player is out of the match or zone their session was in, and the central server told. */
  private[cluster] def leavePlace(place: Place, pid: UUID, why: String): Unit = place match {
    case z: HostedZone => leftZone(z, pid, why, tell = true)
    case _ =>
      // A match of its own (Hosted, the only other kind): one of its players, or one of its watchers
      val h = place.asInstanceOf[Hosted]
      if (h.instance != null && h.instance.registry.contains(pid)) playerGone(h, pid, why)
      else watcherGone(h, pid, why, tell = true)
  }

  /** A watcher of the match is out of it (left, lost their connection, never came, let go), and (unless the central
    * server said so) the central server told, which sends them back to the tavern they came from. */
  private def watcherGone(h: Hosted, pid: UUID, why: String, tell: Boolean): Unit = {
    val was = h.expectedWatchers.remove(pid) != null
    val ch = h.watcherChannels.remove(pid)
    val w = if (h.instance != null) h.instance.unwatch(pid) else null
    if (ch != null) sessionIn.remove(pid, h)
    if ((was || ch != null || w != null) && tell && !h.finishing) {
      this.tell(MatchSpec.about("left", h.id, pid))
      println(s"Match server: watcher ${pid.toString.take(8)} out of match ${h.id}: $why")
    }
  }

  private[server] def cleanup(): Unit = {
    val now = System.currentTimeMillis()
    rateLimiter.cleanup()
    replayGuard.cleanupStale(sessionIn.keySet())
    // A session past its token's hour is renewed on its connection here, as the central server renews
    // its own (Sessions.renewTokens), or it ends: a match is shorter than the hour, but a zone's
    // players play on for hours, and the handlers drop a session whose token has run out
    sessions.renewTokens(now,
      pid => { val place = sessionIn.get(pid); if (place == null) null else place.channels.get(pid) },
      (pid, ch, token) => outbox.sendVia(new SessionTokenPacket(outbox.nextSeq(), pid, token), ch))
    cleanupZones(now, config.noShowMs)
    // Watchers expected who never came, and watchers gone quiet
    matches.values().forEach { h =>
      if (!h.finishing) {
        h.expectedWatchers.forEach { (pid, e) =>
          if (!h.watcherChannels.containsKey(pid) && now - e.since > config.noShowMs) watcherGone(h, pid, "never came to watch", tell = true)
        }
        val instance = h.instance
        if (instance != null) h.watcherChannels.forEach { (pid, ch) =>
          val w = instance.watcher(pid)
          if (w != null && GameClock.now() - w.getLastUpdateTime > Constants.CLIENT_TIMEOUT_MS) ch.close()
        }
      }
    }
    matches.values().forEach { h =>
      if (h.instance != null && !h.finishing) h.spec.players.foreach { sp =>
        if (!h.gone.contains(sp.id)) {
          if (!h.admitted.contains(sp.id)) {
            if (now - h.startedAt > config.noShowMs) playerGone(h, sp.id, "never connected to the match server")
          } else {
            val p = h.instance.registry.get(sp.id)
            // Gone quiet: its connection is closed, and the disconnect takes it out of the match
            // (on the clock the player's last word was noted on: Player.updateHeartbeat)
            if (p != null && GameClock.now() - p.getLastUpdateTime > Constants.CLIENT_TIMEOUT_MS && p.getTcpChannel != null)
              p.getTcpChannel.asInstanceOf[Channel].close()
          }
        }
      }
    }
  }

  // ── Its status, in its log ─────────────────────────────────────────────────

  private val processStatus = new ProcessStatus
  @volatile private var saidIdle = true

  /** Its matches, zones, players, ticks, CPU, garbage collections and heap since the last: every
    * `statusEveryMs` while it plays anything, and once as it stops. A zone server (no slots of matches)
    * says its zones and players, and the process's ticks, CPU, GC and heap; then each zone by name, its
    * players and how its own ticks went ("in citadel 100 players, its tick 1.2ms, p99 <=4ms late, worst
    * 6.1ms"), which tells zones apart on a server hosting several. */
  private def logStatus(): Unit = {
    val since = processStatus.take()
    val idle = matches.isEmpty && zones.isEmpty
    if (idle && saidIdle) return
    saidIdle = idle
    val players = playing.values().asScala.iterator.map(_.admitted.size).sum + zonePlayers
    val eachZone = zonesStatus.map("; " + _).mkString
    if (slotCapacity == 0) println(s"Zone server: status: ${zones.size()} zone(s), $players players; $since$eachZone")
    else println(s"Match server: status: ${playing.size()} match(es) playing, $slotsUsed of $slotCapacity slots, " +
      s"${zones.size()} zone(s), $players players; $since$eachZone")
  }

  // ── The players ────────────────────────────────────────────────────────────

  def handleIncomingPacket(packet: Packet, tcpCh: Channel, udpSender: InetSocketAddress): Unit = {
    Metrics.packetsReceived.add(1L, Attrs.packet(packet.getType))
    try {
      if (udpSender != null && packet.getType.tcp) {
        Metrics.packetsDropped.add(1L, Attrs.ReasonTcpOnlyOverUdp)
        return
      }
      // A TCP packet names the player its channel logged in as, or none at all
      if (packet.getType != PacketType.AUTH_REQUEST && tcpCh != null) {
        val authenticatedId = sessions.channelToPlayer.get(tcpCh)
        if (authenticatedId == null) { Metrics.packetsDropped.add(1L, Attrs.ReasonUnauthenticated); return }
        if (packet.getPlayerId != null && !authenticatedId.equals(packet.getPlayerId)) {
          Metrics.packetsDropped.add(1L, Attrs.ReasonUuidMismatch)
          return
        }
      }
      if (packet.getType == PacketType.AUTH_REQUEST) {
        handleMatchJoin(packet.asInstanceOf[AuthRequestPacket], tcpCh)
        return
      }

      // The match or zone the sender's session was admitted to (the handlers checked the session is theirs)
      val h = if (packet.getPlayerId == null) null else sessionIn.get(packet.getPlayerId)
      val instance = if (h == null) null else h.instance
      if (instance == null) return
      val p = instance.registry.get(packet.getPlayerId)
      if (p != null) p.updateHeartbeat()

      // A watcher of a bout (a tavern's pit): heard from, told where their datagrams go, out by ARENA LEAVE; their chat is
      // the match's; nothing else of theirs is anything
      if (p == null) {
        val w = instance.watcher(packet.getPlayerId)
        if (w != null) {
          w.updateHeartbeat()
          packet.getType match {
            case PacketType.HEARTBEAT =>
              if (udpSender != null) {
                val expected = sessions.playerTcpAddresses.get(w.getId)
                if (expected != null && udpSender.getAddress.equals(expected)) w.setUdpAddress(udpSender)
              }
              outbox.sendOverTcp(w)(new HeartbeatPacket(outbox.nextSeq(), w.getId))
            case PacketType.CHAT_MESSAGE => chat(packet.asInstanceOf[ChatMessagePacket], h, instance)
            case PacketType.ARENA if packet.asInstanceOf[ArenaPacket].getAction == ArenaAction.LEAVE =>
              leavePlace(h, packet.getPlayerId, "stopped watching")
            case PacketType.PLAYER_LEAVE => leavePlace(h, packet.getPlayerId, "stopped watching")
            case _ =>
          }
          return
        }
      }

      packet.getType match {
        case PacketType.HEARTBEAT =>
          if (p != null) {
            if (udpSender != null) {
              val expected = sessions.playerTcpAddresses.get(p.getId)
              if (expected != null && udpSender.getAddress.equals(expected)) p.setUdpAddress(udpSender)
            }
            outbox.sendOverTcp(p)(new HeartbeatPacket(outbox.nextSeq(), p.getId))
          }

        case PacketType.CHAT_MESSAGE => chat(packet.asInstanceOf[ChatMessagePacket], h, instance)

        case PacketType.PLAYER_LEAVE => leavePlace(h, packet.getPlayerId, "left: its client said so")

        // Out of a bout of a tavern's pit (its fighter forfeits it) and back to the tavern, which the central server
        // sends them to as it hears they left; in a zone, a request about the pit, the zone's to judge
        case PacketType.ARENA if !h.isInstanceOf[HostedZone] =>
          if (packet.asInstanceOf[ArenaPacket].getAction == ArenaAction.LEAVE) leavePlace(h, packet.getPlayerId, "left the bout")

        // The central server's: a client that sent one here is mistaken
        case PacketType.LOBBY_ACTION | PacketType.PLAYER_JOIN | PacketType.RANKED_QUEUE | PacketType.MATCH_HISTORY |
             PacketType.LEADERBOARD | PacketType.PROBLEM_REPORT =>

        case _ =>
          if (!h.over && p != null) {
            if (instance.handler.processPacket(packet, tcpCh, udpSender))
              instance.broadcastToInstanceExcluding(instance.relayed(packet), packet.getPlayerId)
          }
      }
    } catch {
      case e: IllegalArgumentException =>
        System.err.println(s"Match server: invalid packet: ${e.getMessage}")
        Metrics.packetsDropped.add(1L, Attrs.ReasonMalformed)
    }
  }

  /** A client logging in with its ticket: given a session, and sent its match, or put in its zone. */
  private def handleMatchJoin(request: AuthRequestPacket, ch: Channel): Unit = {
    if (ch == null) return
    val address = ch.remoteAddress() match {
      case a: InetSocketAddress => a.getAddress
      case _ => null
    }
    def refuse(why: String, failure: Boolean): Unit = {
      if (failure && address != null) rateLimiter.recordAuthFailure(address)
      outbox.sendVia(new AuthResponsePacket(outbox.nextSeq(), false, null, why), ch)
      ch.close()
    }
    if (request.getAction != AuthAction.MATCH_JOIN) return refuse("Not a central server", failure = false)
    if (address != null && !rateLimiter.allowAuthAttempt(address)) return refuse(AuthRules.TooManyAttempts, failure = false)

    val token = request.getRefreshToken
    val ticket = if (token == null) null else java.util.Arrays.copyOfRange(token, 0, MatchAssignPacket.TicketSize)
    // Every ticket of every match and every zone's arrivals compared, in constant time: which one
    // matched, if any, says nothing by its timing
    var found: (Hosted, SpecPlayer) = null
    if (ticket != null) matches.values().forEach { h =>
      h.spec.players.foreach(sp => if (MessageDigest.isEqual(sp.ticket, ticket)) found = (h, sp))
    }
    val inZone = if (ticket == null) null else zoneTicket(ticket)
    if (inZone != null) return arriveInZone(inZone._1, inZone._2, ch, address, refuse)
    // A watcher's (a bout of a tavern's pit)
    var watching: (Hosted, UUID, MatchServer.ExpectedWatcher) = null
    if (ticket != null) matches.values().forEach { h =>
      h.expectedWatchers.forEach((pid, e) => if (MessageDigest.isEqual(e.ticket, ticket)) watching = (h, pid, e))
    }
    if (watching != null) return admitWatcher(watching._1, watching._2, watching._3, ch, address, refuse)
    if (found == null) return refuse("Not in this match", failure = true)
    val (h, sp) = found
    val instance = h.instance
    val player = if (instance == null) null else instance.registry.get(sp.id)
    if (player == null || h.finishing || h.gone.contains(sp.id)) return refuse("Not in this match", failure = false)

    val p = player
    if (address != null) {
      sessions.playerTcpAddresses.put(p.getId, address)
      rateLimiter.clearAuthFailures(address)
    }
    sessions.accountNames.put(p.getId, p.getName)
    // Theirs from now: what they send goes to this match. A session of theirs here for another match
    // (one they left, if the close of its connection hasn't come through yet) is replaced by this one
    // and out of that match
    val before = sessionIn.put(p.getId, h)
    val sessionToken = sessions.generateSessionToken(p.getId, ch)
    if (before != null && (before ne h)) leavePlace(before, p.getId, "logged in to another match on this server")
    outbox.sendVia(new SessionTokenPacket(outbox.nextSeq(), p.getId, sessionToken), ch)
    outbox.sendVia(new AuthResponsePacket(outbox.nextSeq(), true, p.getId, "Joined the match"), ch)
    h.channels.put(p.getId, ch)
    h.admitted.add(p.getId)

    // The match is starting, as far as this client knows: then everything of it
    val lobby = h.lobby
    outbox.sendVia(new LobbyActionPacket(
      outbox.nextSeq(), lobby.hostId, LobbyAction.GAME_STARTING, lobby.id,
      lobby.mapIndex.toByte, lobby.durationMinutes.toByte,
      lobby.playerCount.toByte, lobby.maxPlayers.toByte,
      lobby.status, lobby.name
    ), ch)
    instance.handler.admit(p, ch)
    println(s"Match server: ${p.getId.toString.substring(0, 8)} ('${p.getName}') joined match ${h.id}")
  }

  /** A watcher of a bout logging in with their ticket (used up as it is taken): given a session, told the match is
    * starting as far as their client knows (it watches it in its match's window), and sent it as it stands. */
  private def admitWatcher(h: Hosted, pid: UUID, e: MatchServer.ExpectedWatcher, ch: Channel, address: java.net.InetAddress,
                           refuse: (String, Boolean) => Unit): Unit = {
    val instance = h.instance
    if (instance == null || h.finishing || !h.expectedWatchers.remove(pid, e)) return refuse("Not in this match", false)
    if (address != null) {
      sessions.playerTcpAddresses.put(pid, address)
      rateLimiter.clearAuthFailures(address)
    }
    sessions.accountNames.put(pid, e.name)
    val before = sessionIn.put(pid, h)
    val token = sessions.generateSessionToken(pid, ch)
    if (before != null && (before ne h)) leavePlace(before, pid, "logged in to watch another match on this server")
    outbox.sendVia(new SessionTokenPacket(outbox.nextSeq(), pid, token), ch)
    outbox.sendVia(new AuthResponsePacket(outbox.nextSeq(), true, pid, "Watching the match"), ch)
    h.watcherChannels.put(pid, ch)
    val lobby = h.lobby
    outbox.sendVia(new LobbyActionPacket(
      outbox.nextSeq(), lobby.hostId, LobbyAction.GAME_STARTING, lobby.id,
      lobby.mapIndex.toByte, lobby.durationMinutes.toByte,
      lobby.playerCount.toByte, lobby.maxPlayers.toByte,
      lobby.status, lobby.name
    ), ch)
    instance.admitWatcher(new Player(pid, e.name, new Position(0, 0), e.colorRGB, Constants.MAX_HEALTH), ch)
    println(s"Match server: ${pid.toString.take(8)} ('${e.name}') watches match ${h.id} (${h.watcherChannels.size()} watching)")
  }

  /** A match's chat (or a zone's, told by range there): to everyone in it, or to the sender's team. */
  private def chat(packet: ChatMessagePacket, h: Place, instance: GameInstance): Unit = {
    val pid = packet.getPlayerId
    if (!rateLimiter.allowChat(pid)) { Metrics.rateLimitTriggered.add(1L, Attrs.RlChat); return }
    val text = packet.getMessage.filter(c => c >= 32 && c < 127).trim
    if (text.isEmpty) return
    val out = new ChatMessagePacket(outbox.nextSeq(), pid, Packet.getCurrentTimestamp, packet.getScope, text)
    packet.getScope match {
      case ChatScope.GAME =>
        Metrics.chatMessages.add(1L, Attrs.ChatGame)
        instance.broadcastToInstance(out)
      case ChatScope.TEAM if h.lobby.gameMode == 1 =>
        Metrics.chatMessages.add(1L, Attrs.ChatTeam)
        val team: java.lang.Byte = instance.teamAssignments.get(pid)
        if (team != null) {
          val data = out.serialize()
          instance.registry.getAll.asScala.foreach { p =>
            val t: java.lang.Byte = instance.teamAssignments.get(p.getId)
            if (t != null && t.byteValue() == team.byteValue()) outbox.sendRaw(data, true, p)
          }
        }
      case _ =>
    }
  }

  def handleDisconnect(channel: Channel): Unit = {
    // A crosser's old connection, closed by their client now it is in the zone across
    departed.remove(channel)
    // A channel that was the player's session's (one replaced or let go is forgotten before it closes)
    val pid = sessions.channelClosed(channel)
    if (pid == null) return
    sessions.endSession(pid)
    sessionIn.remove(pid) match {
      case null =>
      case z: HostedZone => leftZone(z, pid, "lost its connection to the zone server, and is out of the world", tell = true)
      case place => leavePlace(place, pid, "lost its connection to the match server, and is out of the match")
    }
  }

  // ── What the launcher needs (LobbyHost) ────────────────────────────────────

  def getConnectedPlayer(playerId: UUID): Player = {
    val h = seatedIn.get(playerId)
    if (h == null) null else h.stubs.getOrElse(playerId, null)
  }

  def registerGameInstance(lobbyId: Short, instance: GameInstance): Unit = {
    val h = playing.get(lobbyId)
    if (h != null) h.instance = instance
  }

  def unregisterGameInstance(lobbyId: Short): Unit = ()

  /** A match's time is up (its own timer), or practice was ended. */
  def endGame(lobbyId: Short): Unit = {
    val h = playing.get(lobbyId)
    if (h != null) lifecycle.execute(() => guarded("end")(finish(h)))
  }

  private def guarded(what: String)(body: => Unit): Unit =
    try body catch { case e: Throwable => System.err.println(s"Match server: $what failed: $e"); e.printStackTrace() }
}

object MatchServer {
  /** A watcher a match expects (a bout of a tavern's pit): their name and colour, their ticket, and since when. */
  final case class ExpectedWatcher(name: String, colorRGB: Int, ticket: Array[Byte], since: Long)

  private val RedialMs = 2000L
  private val ReleaseDelayMs = 2000L

  /** New connections a minute a zone server takes from one address: every crossing into one of its zones
    * is a connection (a TLS handshake and a ticket's login), and a player can walk out of a zone and
    * back through the same gate every few seconds. A central server's five (RateLimiter) would refuse
    * the sixth crossing of a minute; one a second, from one address, is more than walking makes. */
  val CrossingsPerMinute = 60

  /** `Config.zones` when nothing said how many zones it may host: its GameServer's `zones` counter's
    * capacity, beside Agones' sidecar (a zone server's fleet declares one), and otherwise one. */
  val ZonesFromAgones: Int = -1

  /** How many slots of matches a match server plays at once when neither its flag nor Agones says:
    * what the load test found a pod of the fleet's size plays without its ticks running late
    * (ops/kubernetes/CLAUDE.md, *How many matches a match server plays*). */
  val DefaultCapacity = 16

  /** The address a server inside the central server's own process tells its players (`publicHost`):
    * 0.0.0.0, which a client reads as "the server you are logged in to" (MatchAssignPacket), so it
    * goes on reaching it however it reached the central server. */
  val SameHostAsCentral = "0.0.0.0"

  /**
   * @param gamePort        where players connect (TCP and UDP; 0: wherever the system says)
   * @param centralHost     the central server's control port: where to dial
   * @param secret          the cluster's secret (GRIDGAME_CLUSTER_SECRET)
   * @param publicHost      the address players are told, if not Agones' (or 127.0.0.1;
   *                        SameHostAsCentral: the server they are logged in to)
   * @param publicPort      the port players are told, if not Agones' (or the one it listens on)
   * @param capacity        how many slots of matches it plays at once, if not Agones' counter's
   *                        capacity (or DefaultCapacity); 0 only with room for a zone
   * @param zones           how many zones of the MMO it may host at once (ZoneHosting); ZonesFromAgones:
   *                        its GameServer's `zones` counter's capacity, or one
   * @param centralIdentity the central server's key, if it is to be held to one
   * @param noShowMs        how long a player has to connect before they are taken out
   * @param recordWaitMs    how long the scoreboard waits for the central server to keep the results
   * @param statusEveryMs   how often it logs its status while it plays anything (0: never)
   */
  final case class Config(gamePort: Int, centralHost: String, controlPort: Int, secret: Array[Byte],
                          publicHost: Option[String] = None, publicPort: Option[Int] = None,
                          capacity: Option[Int] = None, zones: Int = 1, centralIdentity: Option[String] = None,
                          agones: Option[Agones] = None, noShowMs: Long = 30000L, recordWaitMs: Long = 10000L,
                          statusEveryMs: Long = 30000L)

  private def daemon(r: Runnable, name: String): Thread = {
    val t = new Thread(r, name)
    t.setDaemon(true)
    t
  }
}
