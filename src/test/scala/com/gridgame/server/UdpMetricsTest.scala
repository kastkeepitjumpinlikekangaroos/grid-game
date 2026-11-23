package com.gridgame.server

import com.gridgame.common.model.{Player, Position}
import com.gridgame.common.observability.Telemetry
import com.gridgame.common.protocol._
import com.gridgame.server.net.{Outbox, RateLimiter, ReplayGuard, ServerNetwork, Sessions}
import io.opentelemetry.sdk.OpenTelemetrySdk
import io.opentelemetry.sdk.common.CompletableResultCode
import io.opentelemetry.sdk.metrics.{InstrumentType, SdkMeterProvider}
import io.opentelemetry.sdk.metrics.data.{AggregationTemporality, MetricData}
import io.opentelemetry.sdk.metrics.export.{CollectionRegistration, MetricReader}
import io.netty.channel.{Channel, ChannelInboundHandlerAdapter, EventLoopGroup}
import org.junit.Assert._
import org.junit.{After, Test}

import java.net.{DatagramSocket, InetAddress, InetSocketAddress, SocketTimeoutException}
import java.util.UUID
import java.util.concurrent.TimeUnit
import scala.collection.mutable
import scala.jdk.CollectionConverters._

/**
 * What the server counts of what it sends by UDP (common/observability: `gridgame.packets.sent` by type,
 * `gridgame.datagrams.sent`, `gridgame.bandwidth.bytes` out), read back from the real OpenTelemetry SDK: every
 * packet, datagram and byte a socket's thread sends of a tick is counted, though it tells the metrics once
 * a slab it sends, not a datagram at a time (Outbox). A target of its own: the metrics' instruments are
 * made once, from whatever telemetry is when they are first asked for, so the SDK is put in first.
 */
class UdpMetricsTest {
  private val loopback = InetAddress.getLoopbackAddress
  private var group: EventLoopGroup = _
  private val clients = mutable.Buffer[DatagramSocket]()

  @After def close(): Unit = {
    clients.foreach(_.close())
    if (group != null) group.shutdownGracefully(0, 1, TimeUnit.SECONDS).sync()
  }

  @Test def everyPacketDatagramAndByteASocketsThreadSendsIsCounted(): Unit = {
    val reader = new UdpMetricsTest.Reader
    Telemetry.useForTest(OpenTelemetrySdk.builder()
      .setMeterProvider(SdkMeterProvider.builder().registerMetricReader(reader).build()).build())
    val sessions = new Sessions(new RateLimiter(), new ReplayGuard())
    group = ServerNetwork.udpLoops(2)
    val channels: Seq[Channel] = ServerNetwork.bindUdpSockets(group, 0, 2, () => new ChannelInboundHandlerAdapter())
    val outbox = new Outbox(sessions)
    outbox.attachUdpChannels(channels)
    var seq = 0
    val players = (0 until 8).map { i =>
      val client = new DatagramSocket(0, loopback)
      client.setSoTimeout(500)
      clients += client
      val p = new Player(new UUID(9L, i.toLong), s"p$i", new Position(10, 10), 0, 100, 100)
      p.setUdpAddress(new InetSocketAddress(loopback, client.getLocalPort))
      sessions.sessionTokens.put(p.getId, Array.fill[Byte](32)(i.toByte))
      (p, client)
    }
    // Three ticks: whole updates and a world's eleven-byte steps, a datagram's worth and more for some
    var updates, steps = 0L
    for (tick <- 0 until 3) {
      for (((p, _), i) <- players.zipWithIndex) {
        val whole = Array.fill(2 + 5 * i) {
          seq += 1
          new PlayerUpdatePacket(seq, p.getId, Packet.getCurrentTimestamp, new Position(10, 10), 0, 100, 0, 0, 0.toByte, 0.toByte, 0).serialize()
        }
        val short = Array.fill(7 * i + tick) { seq += 1; PlayerStepPacket.short(seq, 1 + i, 10, 10) }
        val all = whole ++ short
        updates += whole.length
        steps += short.length
        outbox.sendBatch(p, all, all.length, all.map(_.length).sum)
      }
      outbox.flushUdp()
    }
    var datagrams, bytes = 0L
    val buf = new Array[Byte](2048)
    for ((_, client) <- players) {
      try while (true) {
        val d = new java.net.DatagramPacket(buf, buf.length)
        client.receive(d)
        datagrams += 1
        bytes += d.getLength
      } catch { case _: SocketTimeoutException => }
    }
    assertTrue(s"more datagrams than players a tick ($datagrams)", datagrams > 3 * players.size)
    val metrics = reader.collect()
    def sum(name: String, where: Map[String, String] = Map.empty): Long =
      metrics.filter(_.getName == name).flatMap(_.getLongSumData.getPoints.asScala)
        .filter(pt => where.forall { case (k, v) => pt.getAttributes.asMap.asScala.exists { case (key, value) => key.getKey == k && value == v } })
        .map(_.getValue).sum
    assertEquals("every datagram", datagrams, sum("gridgame.datagrams.sent"))
    assertEquals("every byte of them", bytes, sum("gridgame.bandwidth.bytes", Map("direction" -> "out")))
    assertEquals("every whole update, by its type", updates, sum("gridgame.packets.sent", Map("type" -> "PLAYER_UPDATE")))
    assertEquals("every step", steps, sum("gridgame.packets.sent", Map("type" -> "PLAYER_STEP")))
  }
}

object UdpMetricsTest {
  /** The SDK's metrics, read when asked. */
  final class Reader extends MetricReader {
    @volatile private var registration: CollectionRegistration = _
    def register(r: CollectionRegistration): Unit = registration = r
    def forceFlush(): CompletableResultCode = CompletableResultCode.ofSuccess()
    def shutdown(): CompletableResultCode = CompletableResultCode.ofSuccess()
    def getAggregationTemporality(t: InstrumentType): AggregationTemporality = AggregationTemporality.CUMULATIVE
    def collect(): Seq[MetricData] = registration.collectAllMetrics().asScala.toSeq
  }
}
