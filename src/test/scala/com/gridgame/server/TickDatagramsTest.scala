package com.gridgame.server

import com.gridgame.server.lobby.LobbyStatus
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import io.netty.channel.embedded.EmbeddedChannel
import io.netty.channel.socket.DatagramPacket
import org.junit.Assert._
import org.junit.Test

import java.util.UUID

/**
 * What a match says by UDP goes out at the end of its tick, one signed datagram a player
 * (UdpBatches, PacketBatch; design/networking.md, *One datagram a tick*): the steps it relays, the
 * shots it spawns and the tick's own moves, everything since the last tick, in the order it was
 * said. It used to be a datagram a packet a player, each signed and sent on its own: the cost that
 * grew with the square of the players.
 */
class TickDatagramsTest {
  private val m = new TestMatch()
  private val server = m.server
  private var seq = 0

  /** Put the match's players in a lobby that is in game, as a started match has them. */
  private def inGame(players: Player*): Unit = {
    val lobby = server.lobbyManager.createLobby(players.head.getId, "datagrams", 0, 5, 8)
    players.tail.foreach { p => lobby.addPlayer(p.getId); server.lobbyManager.setPlayerLobby(p.getId, lobby.id) }
    lobby.gameInstance = m.instance
    lobby.status = LobbyStatus.IN_GAME
  }

  /** A step arriving from the player's client over UDP, which the server relays to everyone else. */
  private def step(p: Player, x: Int, y: Int): Unit = {
    seq += 1
    Thread.sleep(2)
    server.handleIncomingPacket(new PlayerUpdatePacket(seq, p.getId, Packet.getCurrentTimestamp, new Position(x, y),
      p.getColorRGB, p.getHealth, 0, 0, p.getCharacterId, p.getTeamId, p.getServerMoves), null, p.getUdpAddress)
  }

  private def describe(p: Packet): String = p match {
    case u: PlayerUpdatePacket => s"UPDATE ${u.getPosition}"
    case pp: ProjectilePacket => s"PROJECTILE ${Seq("SPAWN", "MOVE", "HIT", "DESPAWN", "PIERCE", "BLOCKED")(pp.getAction)}"
    case other => other.getType.toString
  }

  @Test def nothingGoesByUdpBeforeTheTicksEnd(): Unit = {
    val shooter = m.join(CharacterId.Soldier, 10, 10)
    val watcher = m.join(CharacterId.Wizard, 30, 30)
    inGame(shooter, watcher)
    m.clearSent()
    m.launch(shooter, ProjectileType.BULLET, 1f, 0f)
    step(shooter, 10, 11)
    assertEquals("the shot and the step wait for the tick", Nil, m.datagramsSent(watcher))
    assertEquals(2, m.instance.datagrams.waiting(watcher.getId).size)
    m.tick()
    val datagrams = m.datagramsSent(watcher)
    assertEquals("one datagram", 1, datagrams.size)
    assertEquals("everything said since the last tick, in the order it was said",
      Seq("PROJECTILE SPAWN", "UPDATE Position(10, 11)", "PROJECTILE MOVE"), datagrams.head.map(describe))
    assertTrue("and nothing left waiting", m.instance.datagrams.isEmpty)
  }

  @Test def everyPlayerIsSentOneDatagramATick(): Unit = {
    val shooter = m.join(CharacterId.Soldier, 10, 10)
    val others = (1 to 4).map(i => m.join(CharacterId.Wizard, 20 + i, 30))
    m.launch(shooter, ProjectileType.BULLET, 1f, 0f)
    m.launch(shooter, ProjectileType.BULLET, 0f, 1f)
    m.clearSent()
    for (t <- 1 to 3) {
      m.tick()
      for (p <- shooter +: others) {
        val datagrams = m.datagramsSent(p)
        assertEquals(s"${p.getName} at tick $t", 1, datagrams.size)
        assertEquals("both shots' moves", 2, datagrams.head.count {
          case pp: ProjectilePacket => pp.getAction == ProjectileAction.MOVE
          case _ => false
        })
      }
    }
  }

  @Test def aTickWithMoreThanADatagramCarriesSendsAsFewAsCarryIt(): Unit = {
    val mover = m.join(CharacterId.Gladiator, 10, 10)
    val watcher = m.join(CharacterId.Wizard, 30, 30)
    m.clearSent()
    val n = 2 * PacketBatch.MaxPackets + 4
    for (_ <- 0 until n) m.instance.broadcastToInstance(m.instance.stateUpdate(mover))
    m.instance.sendDatagrams()
    val datagrams = m.datagramsSent(watcher)
    assertEquals(Seq(PacketBatch.MaxPackets, PacketBatch.MaxPackets, 4), datagrams.map(_.size))
    val numbers = datagrams.flatten.map(_.getSequenceNumber)
    assertEquals("all of them, in order", numbers.sorted, numbers)
    assertEquals(n, numbers.distinct.size)
  }

  @Test def whatGoesByTcpGoesAtOnce(): Unit = {
    val builder = m.join(CharacterId.Gladiator, 10, 10)
    val watcher = m.join(CharacterId.Wizard, 30, 30)
    m.clearSent()
    m.instance.broadcastTileUpdate(builder.getId, 12, 12, Tile.Fence.id)
    assertEquals("before any tick", 1, m.tcpSent(watcher).count(_.isInstanceOf[TileUpdatePacket]))
  }

  @Test def aPlayerWhoLeftIsSentNothingThatWasKeptForThem(): Unit = {
    val mover = m.join(CharacterId.Gladiator, 10, 10)
    val leaver = m.join(CharacterId.Wizard, 30, 30)
    m.clearSent()
    m.instance.broadcastToInstance(m.instance.stateUpdate(mover))
    assertEquals(1, m.instance.datagrams.waiting(leaver.getId).size)
    m.instance.registry.remove(leaver.getId)
    m.tick()
    assertEquals(Nil, m.datagramsSent(leaver))
    assertEquals("and nothing kept for them any more", Nil, m.instance.datagrams.waiting(leaver.getId))
  }

  @Test def aBotIsKeptNothing(): Unit = {
    // A bot has no client, no UDP address: nothing could reach it
    val bot = m.join(CharacterId.Gladiator, 10, 10, id = new UUID(0L, 7L), connected = false)
    val player = m.join(CharacterId.Wizard, 30, 30)
    m.instance.broadcastToInstance(m.instance.stateUpdate(player))
    assertEquals(Nil, m.instance.datagrams.waiting(bot.getId))
    assertEquals(1, m.instance.datagrams.waiting(player.getId).size)
  }

  @Test def eachPlayersDatagramIsSignedWithTheirOwnToken(): Unit = {
    val a = m.join(CharacterId.Gladiator, 10, 10)
    val b = m.join(CharacterId.Wizard, 30, 30)
    val tokens = Map(a.getId -> Array.fill[Byte](32)(1), b.getId -> Array.fill[Byte](32)(2))
    tokens.foreach { case (id, t) => server.sessions.sessionTokens.put(id, t) }
    try {
      m.clearSent()
      val wire = new EmbeddedChannel()
      server.outbox.attachUdpChannel(wire)
      m.instance.broadcastToInstance(m.instance.stateUpdate(a))
      m.instance.broadcastToInstance(m.instance.stateUpdate(b))
      m.tick()
      wire.runPendingTasks()
      val datagrams = Iterator.continually(wire.readOutbound[DatagramPacket]()).takeWhile(_ != null).toList
      assertEquals("one each", Set(a.getUdpAddress, b.getUdpAddress), datagrams.map(_.recipient()).toSet)
      assertEquals(2, datagrams.size)
      for (d <- datagrams) {
        val bytes = new Array[Byte](d.content().readableBytes())
        d.content().readBytes(bytes)
        d.release()
        val (mine, theirs) = if (d.recipient() == a.getUdpAddress) (a, b) else (b, a)
        val packets = PacketBatch.verify(bytes, bytes.length, tokens(mine.getId))
        assertNotNull(s"${mine.getName}'s signed with their token", packets)
        assertEquals("both updates, under one signature", 2, packets.length)
        assertNull("and not with anyone else's", PacketBatch.verify(bytes, bytes.length, tokens(theirs.getId)))
      }
    } finally tokens.keys.foreach(id => server.sessions.sessionTokens.remove(id))
  }

  @Test def withTooMuchWaitingOnTheSocketDatagramsAreDroppedNotKept(): Unit = {
    // A server saying more than its UDP thread sends: past Outbox.UdpBacklogBytes waiting on the
    // socket, what is said next is dropped and counted, where it used to be kept until the server
    // ran out of memory. Here the socket is never flushed, so everything written waits on it
    val a = m.join(CharacterId.Soldier, 10, 10)
    m.clearSent()
    val payload = m.instance.stateUpdate(a).serialize()
    val batch = Array.fill(18)(payload)
    val before = server.outbox.datagramsDropped
    var written = 0
    while (server.outbox.datagramsDropped == before && written < 100000) {
      server.outbox.sendBatch(a, batch, batch.length)
      written += 1
    }
    val size = com.gridgame.common.protocol.PacketBatch.sizeOf(18)
    // (About the mark's worth: the socket counts something for each datagram beside its bytes)
    val mark = com.gridgame.server.net.Outbox.UdpBacklogBytes.toLong
    assertTrue(s"$written datagrams of $size bytes were taken first", written.toLong * size > mark * 8 / 10 && written.toLong * size < mark * 12 / 10)
    server.outbox.sendBatch(a, batch, batch.length)
    assertEquals("each one after, dropped and counted", before + 2, server.outbox.datagramsDropped)
    // Sent on, the socket takes datagrams again
    server.outbox.flushUdp()
    m.datagramsSent(a)
    server.outbox.sendBatch(a, batch, batch.length)
    server.outbox.flushUdp()
    assertEquals(before + 2, server.outbox.datagramsDropped)
    assertEquals(1, m.datagramsSent(a).size)
  }

  @Test def aMatchThatHasStoppedSendsNothingMore(): Unit = {
    val mover = m.join(CharacterId.Gladiator, 10, 10)
    val watcher = m.join(CharacterId.Wizard, 30, 30)
    m.clearSent()
    m.instance.broadcastToInstance(m.instance.stateUpdate(mover))
    m.instance.stop()
    m.instance.sendDatagrams()
    assertEquals(Nil, m.datagramsSent(watcher))
  }
}
