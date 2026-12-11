package com.gridgame.server

import com.gridgame.server.game.GameInstance
import com.gridgame.server.lobby.{Lobby, LobbyStatus}
import com.gridgame.common.Constants
import com.gridgame.common.GameClock
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import io.netty.buffer.ByteBuf
import io.netty.buffer.Unpooled
import io.netty.channel.embedded.EmbeddedChannel
import io.netty.channel.socket.DatagramPacket

import java.net.InetAddress
import java.net.InetSocketAddress
import java.net.SocketAddress
import java.util.UUID
import java.util.concurrent.atomic.AtomicInteger
import scala.collection.mutable

object ServerTestKit {
  // Building a GameServer generates a TLS certificate and opens the auth database, so a test
  // class shares one. It is never started, so it holds no sockets.
  // (An empty zone of the MMO's world closes at once here: the tests of the linger say so)
  lazy val server = new GameServer(0, zoneLingerMs = 0L)

  private val nextGameId = new AtomicInteger(100)
  private val nextPort = new AtomicInteger(40000)

  def freshPort(): Int = nextPort.incrementAndGet()
  def freshGameId(): Short = nextGameId.incrementAndGet().toShort

  /** How many UDP sockets a TestMatch gives the server's Outbox: one, or what the JVM is told
    * (`-Dgridgame.test.udpSockets=4`: the suites run again with a socket a player is picked among,
    * as a server with several UDP threads has; server/BUILD.bazel's `*_4_sockets` targets). */
  val udpSockets: Int = Integer.getInteger("gridgame.test.udpSockets", 1).intValue

  /** Whether a TestMatch's UDP sockets are on threads of their own (`-Dgridgame.test.halvesOnThreads=true`):
    * a world told by range then hands each tick out off the tick's thread, its listeners' halves
    * played as on a server (game/Listeners: on the hand-out threads, or the sockets' own loops), and
    * the match waits for them, and for what they wrote to arrive, before anything it was sent is read
    * (server/BUILD.bazel's `nearby_test_3_halves`). Otherwise they are EmbeddedChannels, which run
    * everything on their caller: the halves are played inside the tick. */
  val halvesOnThreads: Boolean = java.lang.Boolean.getBoolean("gridgame.test.halvesOnThreads")

  /**
   * UDP sockets on threads of their own, for the server's Outbox: each a LocalChannel on an event loop
   * of its own, which signs and writes its players' datagrams as a server's socket does, and whose far
   * end keeps every datagram written to it. `settle` waits until everything written so far has arrived.
   */
  final class ThreadedUdp(count: Int) {
    private val arrived = new java.util.concurrent.ConcurrentLinkedQueue[DatagramPacket]()
    val channels: Seq[io.netty.channel.Channel] = (0 until count).map { i =>
      val address = new io.netty.channel.local.LocalAddress(s"test-udp-${ThreadedUdp.named.incrementAndGet()}")
      new io.netty.bootstrap.ServerBootstrap().group(ThreadedUdp.farEnd)
        .channel(classOf[io.netty.channel.local.LocalServerChannel])
        .childHandler(new io.netty.channel.ChannelInboundHandlerAdapter {
          override def channelRead(ctx: io.netty.channel.ChannelHandlerContext, msg: AnyRef): Unit = msg match {
            case d: DatagramPacket => arrived.add(d)
            case other => io.netty.util.ReferenceCountUtil.release(other)
          }
        }).bind(address).sync()
      new io.netty.bootstrap.Bootstrap().group(ThreadedUdp.loops(i % ThreadedUdp.loops.length))
        .channel(classOf[io.netty.channel.local.LocalChannel])
        .handler(new io.netty.channel.ChannelInboundHandlerAdapter).connect(address).sync().channel()
    }

    /** Everything written to the sockets so far has arrived at their far ends. */
    def settle(): Unit = {
      channels.foreach(ch => ch.eventLoop().submit(new Runnable { def run(): Unit = () }).sync())
      ThreadedUdp.farEnd.submit(new Runnable { def run(): Unit = () }).sync()
    }

    /** Each datagram that has arrived since the last call, in the order it did. */
    def drain(fn: DatagramPacket => Unit): Unit = {
      var d = arrived.poll()
      while (d != null) { fn(d); d = arrived.poll() }
    }
  }

  object ThreadedUdp {
    private val named = new AtomicInteger()
    // Shared by every match of the JVM (a thread each, made once): daemons, so a test never waits on them
    lazy val loops: Array[io.netty.channel.EventLoop] =
      Array.tabulate(4)(i => new io.netty.channel.DefaultEventLoop(new io.netty.util.concurrent.DefaultThreadFactory(s"test-udp-${i + 1}", true)))
    lazy val farEnd = new io.netty.channel.DefaultEventLoopGroup(1, new io.netty.util.concurrent.DefaultThreadFactory("test-udp-far", true))
  }

  /** Run `body` with what it prints to System.out thrown away: the server says something about
    * nearly everything it is sent, which a test sending it thousands of things doesn't want. */
  def quietly[T](body: => T): T = {
    // Scala's println writes to Console.out, which is taken from System.out once, as Console starts:
    // started inside, it would print nowhere for good, and swapping System.out alone misses it
    val old = Console.out
    val nothing = new java.io.PrintStream(java.io.OutputStream.nullOutputStream())
    System.setOut(nothing)
    try Console.withOut(nothing)(body) finally System.setOut(old)
  }

  /** Run `body` keeping what it prints to System.err, and return that: where the server reports
    * what it refuses, and what it caught and carried on from (a tick's error, a bot's). */
  def captureStderr(body: => Unit): String = {
    val old = Console.err
    val buf = new java.io.ByteArrayOutputStream()
    val kept = new java.io.PrintStream(buf, true)
    System.setErr(kept)
    try Console.withErr(kept)(body) finally System.setErr(old)
    buf.toString
  }

  /** Decode what the server wrote: 80 bytes, the payload first (unsigned, as no test player has
    * a session token). */
  def decode(buf: ByteBuf): Packet = {
    val bytes = new Array[Byte](Constants.PACKET_PAYLOAD_SIZE)
    buf.getBytes(buf.readerIndex(), bytes)
    buf.release()
    PacketSerializer.deserialize(bytes)
  }

  /** The packets of a datagram the server wrote: a batch (PacketBatch), its signature unchecked. A
    * datagram that isn't one fails the test. */
  def decodeDatagram(buf: ByteBuf): Seq[Packet] = {
    val bytes = new Array[Byte](buf.readableBytes())
    buf.getBytes(buf.readerIndex(), bytes)
    buf.release()
    val payloads = PacketBatch.payloadsOf(bytes, bytes.length)
    if (payloads == null) throw new AssertionError(s"a datagram of ${bytes.length} bytes that isn't a batch")
    payloads.toSeq.map(PacketSerializer.deserialize)
  }

  /** An EmbeddedChannel whose far end looks like a real TCP peer, for code that asks the channel
    * for the client's address.
    *
    * Safe to share with a real match's threads, which write to their players' channels as they
    * tick. An EmbeddedChannel is one thread's: its event loop runs every write on whoever calls
    * it, and writes from the ticks and the test at once broke its outbound buffer (null promises,
    * buffers released twice) and closed it. A real server's channels hand every write to their
    * own event loop. */
  class PeerChannel(host: String = "127.0.0.1") extends EmbeddedChannel() {
    private val peer = new InetSocketAddress(host, freshPort())
    override protected def remoteAddress0(): SocketAddress = peer

    override def writeAndFlush(msg: AnyRef): io.netty.channel.ChannelFuture = synchronized(super.writeAndFlush(msg))
    override def write(msg: AnyRef): io.netty.channel.ChannelFuture = synchronized(super.write(msg))
    override def flush(): io.netty.channel.Channel = synchronized(super.flush())
    override def writeInbound(msgs: AnyRef*): Boolean = synchronized(super.writeInbound(msgs: _*))
    override def readOutbound[T](): T = synchronized(super.readOutbound[T]())
    override def runPendingTasks(): Unit = synchronized(super.runPendingTasks())
  }

  /**
   * A client that has logged in: its TCP channel runs the server's real handler, and it holds a
   * session token and the address it logged in from, as a login leaves them. What it sends goes
   * in through that handler, signed and numbered as a real client's is. `server` is the shared one
   * unless a test brings its own.
   */
  class TestSession(val playerId: UUID = UUID.randomUUID(), val server: GameServer = ServerTestKit.server) {
    val channel = new PeerChannel()
    channel.pipeline().addLast(server.tcpHandler())
    val token: Array[Byte] = server.sessions.generateSessionToken(playerId, channel)
    server.sessions.playerTcpAddresses.put(playerId, InetAddress.getByName("127.0.0.1"))
    private var seq = 0

    def nextSeq(): Int = { seq += 1; seq }

    /** Send over TCP as the client does: its own count, signed with its token. */
    def send(make: Int => Packet): Unit = sendSigned(make(nextSeq()), token)

    def sendSigned(p: Packet, key: Array[Byte]): Unit =
      channel.writeInbound(Unpooled.wrappedBuffer(PacketSigner.sign(p.serialize(), key)))

    /** The join every client sends as soon as it has logged in. */
    def join(name: String = "p"): Unit =
      send(n => new PlayerJoinPacket(n, playerId, new Position(1, 1), 0xFF00FF00, name))

    def lobbyAction(action: Byte, lobbyId: Short = 0): Unit =
      send(n => new LobbyActionPacket(n, playerId, Packet.getCurrentTimestamp, action, lobbyId, 0.toByte,
        5.toByte, 0.toByte, 8.toByte, 0.toByte, "mine"))

    def createLobby(): Unit = lobbyAction(LobbyAction.CREATE)

    def queueRanked(mode: Byte, charId: Byte = 0): Unit =
      send(n => new RankedQueuePacket(n, playerId, RankedQueueAction.QUEUE_JOIN, charId, mode))

    /** What the server wrote to this client since the last call. */
    def received(): Seq[Packet] = channel.synchronized {
      channel.runPendingTasks()
      Iterator.continually(channel.readOutbound[ByteBuf]()).takeWhile(_ != null).map(decode).toSeq
    }

    def lobby: Lobby = server.lobbyManager.getPlayerLobby(playerId)
  }
}

/**
 * One match, driven by hand: nothing runs on its own, the test calls the ticks. Players get a TCP
 * channel and a UDP address of their own, and everything the server sends them is kept, per
 * player, to be read back with [[tcpSent]] and [[udpSent]]. What goes by UDP waits for the end of
 * the match's tick (one datagram a player a tick: UdpBatches); [[udpSent]] reads it as sent, the
 * tick's end sending whatever is still waiting, so a test of what players are told needn't tick
 * for it. [[datagramsSent]] is what went out by UDP, datagram by datagram, without that.
 *
 * `byRange` makes it a world told by range (design/mmo.md, *Told only what is near*): everything it
 * says, by either transport, waits for the tick's end, which [[udpSent]] runs. `persistent` makes it a
 * world that doesn't end, the MMO's: one whose map has camps has their mobs in it (*Mobs*).
 *
 * The match is under way: its opening — a wall down the middle of the map in Teams, holstered
 * abilities in a free-for-all ([[com.gridgame.common.model.MatchOpening]]) — is over unless the
 * test asks for it with `opening = true`.
 */
class TestMatch(val world: WorldData = WorldData.createEmpty(60, 60), gameMode: Byte = 0,
                opening: Boolean = false, practice: Boolean = false, minutes: Int = 5, byRange: Boolean = false,
                persistent: Boolean = false) {
  import ServerTestKit._

  val server: GameServer = ServerTestKit.server
  // The server's UDP sockets: each player's datagrams leave by one of them, always the same one; on
  // threads of their own if the JVM says so (ServerTestKit.halvesOnThreads), else run on their caller
  private val threaded = if (ServerTestKit.halvesOnThreads) new ServerTestKit.ThreadedUdp(ServerTestKit.udpSockets) else null
  private val udp: Seq[EmbeddedChannel] = if (threaded != null) Nil else Seq.fill(ServerTestKit.udpSockets)(new EmbeddedChannel())
  server.outbox.attachUdpChannels(if (threaded != null) threaded.channels else udp)

  val instance: GameInstance = {
    val gi = new GameInstance(freshGameId(), "", minutes, server)
    gi.world = world
    gi.gameMode = gameMode
    gi.isPractice = practice
    // A world that doesn't end, as the MMO's is: its map's mobs are in it from the first moment (Mobs)
    gi.persistent = persistent
    // A world told by range, as the MMO's is: each player hears only what is near them (Nearby)
    if (byRange) gi.tellOnlyWhoIsNear()
    gi.begin()
    if (!opening) gi.skipOpening()
    gi
  }

  private val tcp = mutable.Map[UUID, EmbeddedChannel]()
  // A datagram's packets at a time
  private val udpInbox = mutable.Map[InetSocketAddress, mutable.Buffer[Seq[Packet]]]()
  private var seq = 0

  /** A player at (x, y); a bot with a bot's id (`new UUID(0L, n)`, TeamAssignment.isBot). One not
    * `connected` has no channel and no address, as a real match's bots have none: nothing is sent
    * to it, so nothing sent to it piles up over a long match. */
  def join(character: CharacterId, x: Int, y: Int, team: Byte = 0, id: UUID = UUID.randomUUID(),
           connected: Boolean = true): Player = {
    val p = new Player(id, character.name, new Position(x, y), 0xFF336699)
    p.setCharacterId(character.id)
    p.setHealth(p.getMaxHealth)
    p.setTeamId(team)
    if (team != 0) instance.teamAssignments.put(p.getId, team)
    if (connected) {
      // (Written to from a socket's thread as well as this one when the halves are on threads)
      val ch = if (threaded != null) new PeerChannel() else new EmbeddedChannel()
      p.setTcpChannel(ch)
      tcp(p.getId) = ch
      val addr = new InetSocketAddress("127.0.0.1", freshPort())
      p.setUdpAddress(addr)
      udpInbox(addr) = mutable.Buffer.empty
    }
    instance.registry.add(p)
    instance.killTracker.registerPlayer(p.getId)
    p
  }

  /** A player arriving in this world as a zone of the MMO's takes them in (GameInstance.arrive): through
    * a gate, standing at `at`, with what they `carried`; or at its hub with nothing (both null). */
  def arrive(character: CharacterId, at: Position = null, carried: com.gridgame.server.game.Carried = null,
             id: UUID = UUID.randomUUID()): Player = {
    val connected = new Player(id, character.name, new Position(0, 0), 0xFF336699)
    val ch = if (threaded != null) new PeerChannel() else new EmbeddedChannel()
    connected.setTcpChannel(ch)
    tcp(id) = ch
    val addr = new InetSocketAddress("127.0.0.1", freshPort())
    connected.setUdpAddress(addr)
    udpInbox(addr) = mutable.Buffer.empty
    instance.arrive(connected, character.id, at, carried)
  }

  /** What the player was sent over TCP since the last call. */
  def tcpSent(p: Player): Seq[Packet] = {
    settle()
    val ch = tcp(p.getId)
    ch.runPendingTasks()
    Iterator.continually(ch.readOutbound[ByteBuf]()).takeWhile(_ != null).map(decode).toSeq
  }

  /** What the player was sent over UDP since the last call, with what was still waiting for the
    * tick's end sent now. */
  def udpSent(p: Player): Seq[Packet] = {
    instance.sendDatagrams()
    drainUdp()
    val inbox = udpInbox(p.getUdpAddress)
    val out = inbox.toList.flatten
    inbox.clear()
    out
  }

  /** What went to the player by UDP since the last call, as it went: a datagram (a batch of packets)
    * at a time. Nothing waiting for the tick's end is sent for it. */
  def datagramsSent(p: Player): Seq[Seq[Packet]] = {
    drainUdp()
    val inbox = udpInbox(p.getUdpAddress)
    val out = inbox.toList
    inbox.clear()
    out
  }

  private def drainUdp(): Unit = {
    settle()
    if (threaded != null) threaded.drain(arrived)
    else udp.foreach { ch =>
      ch.runPendingTasks()
      Iterator.continually(ch.readOutbound[DatagramPacket]()).takeWhile(_ != null).foreach(arrived)
    }
  }

  private def arrived(d: DatagramPacket): Unit = udpInbox.get(d.recipient()) match {
    case Some(inbox) => inbox += decodeDatagram(d.content())
    case None => d.release()
  }

  /** With the sockets on threads of their own: every tick the world handed out played by its halves,
    * and everything they wrote arrived. (On EmbeddedChannels it all happened in the tick.) */
  private def settle(): Unit = if (threaded != null) {
    val near = instance.nearby
    if (near != null && !near.awaitHandedOut()) throw new AssertionError("the listeners' halves never caught up")
    threaded.settle()
  }

  /** Forget everything sent so far, and everything waiting to be. */
  def clearSent(): Unit = {
    // The tick's end first: a world told by range sends by TCP then as well
    instance.sendDatagrams()
    tcp.keys.foreach(id => instance.registry.get(id) match { case null => case p => tcpSent(p) })
    drainUdp()
    udpInbox.values.foreach(_.clear())
  }

  /** Everything the player was sent, over either transport, since the last call, with what was
    * waiting for the tick's end sent now. */
  def sent(p: Player): Seq[Packet] = {
    instance.sendDatagrams()
    tcpSent(p) ++ udpSent(p)
  }

  def updatesAbout(packets: Seq[Packet], who: Player): Seq[PlayerUpdatePacket] =
    packets.collect { case u: PlayerUpdatePacket if u.getPlayerId == who.getId => u }

  def projectileEvents(packets: Seq[Packet], action: Byte): Seq[ProjectilePacket] =
    packets.collect { case pp: ProjectilePacket if pp.getAction == action => pp }

  /**
   * A projectile tick, by hand. No clock of the match's is running then, so nobody has looked round since the
   * test last put people where it wanted them: on a server the mobs' clock looks ten times a second (Mobs.think,
   * Towns.lookRound), and a camp or a town with someone newly beside it is awake long before anything of theirs
   * could reach it. Here it may still be taken for asleep, and the tick passes over whoever is asleep
   * (ClientRegistry.sleeps: a mob stood beside a player and shot at was not there to be hit). So for a tick by
   * hand nobody is asleep. A match played on by its own clocks (SimMatch.advance) wakes and rests them as a
   * server does.
   */
  def tick(n: Int = 1): Unit = for (_ <- 0 until n) {
    instance.registry.forEachPlayer(p => instance.registry.wakes(p))
    instance.tickProjectiles()
    settle()
  }

  /** Let `ms` pass before what comes next: a wait on the system's clock, and on a clock of the
    * test's own (SimMatch) that much of the match played. */
  protected def pause(ms: Long): Unit = Thread.sleep(ms)

  /** The next sequence number of the packets this match's players send it. */
  protected def nextSeq(): Int = { seq += 1; seq }

  /** A projectile of the player's, put straight into flight (no fire-rate check). */
  def launch(owner: Player, pType: Byte, dx: Float, dy: Float, from: (Int, Int) = null): Projectile = {
    val (x, y) = if (from != null) from else (owner.getPosition.getX, owner.getPosition.getY)
    val p = instance.projectileManager.spawnProjectile(owner.getId, x, y, dx, dy, owner.getColorRGB, 0, pType)
    instance.broadcastProjectileSpawn(p)
    p
  }

  /** Fly the projectile until it is gone (hit, stopped or out of range). */
  def tickUntilGone(p: Projectile, maxTicks: Int = 400): Unit = {
    var n = 0
    while (instance.projectileManager.getProjectile(p.id) != null && n < maxTicks) { tick(); n += 1 }
  }

  /** A position update from the player's client, as it would send it: the server moves it has
    * heard of by default. `flags2` and `aimAngle` are the second flag byte and the aim, in
    * radians (a barrier's bit and its facing). Returns whether the server accepted it. */
  def move(p: Player, x: Int, y: Int, serverMoves: Int = -1, flags: Int = 0, gapMs: Long = 2,
           flags2: Int = 0, aimAngle: Double = 0.0): Boolean = {
    if (gapMs > 0) pause(gapMs)
    seq += 1
    val moves = if (serverMoves >= 0) serverMoves else p.getServerMoves
    instance.handler.processPacket(
      new PlayerUpdatePacket(seq, p.getId, Packet.getCurrentTimestamp, new Position(x, y), p.getColorRGB,
        p.getHealth, 0, flags, p.getCharacterId, p.getTeamId, moves, flags2,
        PlayerUpdatePacket.encodeAimAngle(aimAngle)),
      null, p.getUdpAddress)
  }

  /** Spawn requests from the player's client for one press of an attack, one per heading, as the
    * wire carries them. Returns the projectiles the server spawned for them. */
  def fire(p: Player, slot: Int, pType: Byte, headings: Seq[(Float, Float)]): Seq[Projectile] = {
    val before = instance.projectileManager.getAll.map(_.id).toSet
    val pos = p.getPosition
    for ((dx, dy) <- headings) {
      seq += 1
      instance.handler.processPacket(
        PacketSerializer.deserialize(ProjectilePacket.spawnRequest(seq, p.getId, pos.getX.toFloat, pos.getY.toFloat,
          p.getColorRGB, dx, dy, 0.toByte, pType, slot).serialize()),
        null, null)
    }
    instance.projectileManager.getAll.filterNot(pr => before.contains(pr.id))
  }

  /** A trap placement from the player's client, as the wire carries it: the trap it put on the
    * ground, or null if the server refused it. */
  def placeTrap(p: Player, slot: Int, trapType: Byte, x: Int, y: Int): Trap = {
    val before = instance.trapManager.getAll.map(_.id).toSet
    seq += 1
    instance.handler.processPacket(
      PacketSerializer.deserialize(new TrapPacket(seq, p.getId, x, y, 0, TrapAction.PLACE, trapType,
        p.getTeamId, slot, null).serialize()),
      null, null)
    instance.trapManager.getAll.find(t => !before.contains(t.id)).orNull
  }

  /** A trap already on the ground and past its arming delay, without the wait or the checks. */
  def armedTrap(owner: Player, x: Int, y: Int, trapType: Byte): Trap = {
    val placed = instance.trapManager.place(owner.getId, owner.getTeamId, x, y, trapType,
      GameClock.now() - 5000)
    if (placed == null) null else placed.trap
  }

  /** A player's client rejoining a match already in progress. */
  def rejoin(p: Player): Unit = {
    seq += 1
    val pos = p.getPosition
    instance.handler.processPacket(
      new PlayerJoinPacket(seq, p.getId, Packet.getCurrentTimestamp, pos, p.getColorRGB, p.getName,
        p.getHealth, p.getCharacterId, p.getTeamId),
      tcp(p.getId), null)
  }

  /**
   * Put these logged-in players into this match, as starting a lobby does: members of an in-game
   * lobby (the first its host), each registered in the match on their own connection, at a cell of
   * their own. With `teams`, the lobby plays Teams and each is dealt the team given for them.
   */
  def seat(sessions: Seq[ServerTestKit.TestSession], teams: Seq[Byte] = Nil): Lobby = {
    val lobby = server.lobbyManager.createLobby(sessions.head.playerId, "match", 0, 5, 8)
    sessions.tail.foreach { s => lobby.addPlayer(s.playerId); server.lobbyManager.setPlayerLobby(s.playerId, lobby.id) }
    if (teams.nonEmpty) lobby.gameMode = 1
    lobby.gameInstance = instance
    lobby.status = LobbyStatus.IN_GAME
    sessions.zipWithIndex.foreach { case (s, i) =>
      val p = new Player(s.playerId, s"p$i", new Position(10 + 5 * i, 10), 0xFF00FF00)
      p.setCharacterId(CharacterId.Gladiator.id)
      p.setHealth(p.getMaxHealth)
      p.setTcpChannel(s.channel)
      if (teams.nonEmpty) {
        p.setTeamId(teams(i))
        instance.teamAssignments.put(s.playerId, teams(i))
      }
      instance.registry.add(p)
      instance.killTracker.registerPlayer(s.playerId)
    }
    lobby
  }

  def trapEvents(packets: Seq[Packet], action: Byte): Seq[TrapPacket] =
    packets.collect { case tp: TrapPacket if tp.getAction == action => tp }

  def useItem(p: Player, itemType: ItemType, x: Int = 0, y: Int = 0): Item = {
    seq += 1
    val item = new Item(10000 + seq, 0, 0, itemType)
    instance.itemManager.addToInventory(p.getId, item)
    instance.handler.processPacket(new ItemPacket(seq, p.getId, x, y, itemType.id, item.id, ItemAction.USE), null, null)
    item
  }

  def hasItem(p: Player, item: Item): Boolean = instance.itemManager.getInventory(p.getId).exists(_.id == item.id)

  def at(p: Player): (Int, Int) = (p.getPosition.getX, p.getPosition.getY)
}
