package com.gridgame.server.cluster

import com.gridgame.server.net.TlsProvider
import com.google.gson.JsonObject
import io.netty.bootstrap.{Bootstrap, ServerBootstrap}
import io.netty.channel.ChannelInitializer
import io.netty.channel.nio.NioEventLoopGroup
import io.netty.channel.socket.SocketChannel
import io.netty.channel.socket.nio.{NioServerSocketChannel, NioSocketChannel}
import org.junit.After
import org.junit.Assert._
import org.junit.Test

import java.nio.charset.StandardCharsets
import java.nio.file.Files
import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.{ConcurrentHashMap, CountDownLatch, TimeUnit}

/**
 * The link between the central server and a match or zone server (`ControlLink`), over real TLS on
 * loopback: every frame numbered and MAC'd in the order sent, and taken by the other end only in that
 * order. Sent at once from many threads, the link's own event loop among them (where a ping is sent
 * from, and the director's answer to what the other end said: a "left" answered with a "close"), every
 * frame must arrive and the link stay up. It didn't: a frame written on the loop itself went out at
 * once, ahead of one another thread had numbered before it and that Netty still held for the loop, and
 * the other end, finding a frame out of turn, closed the link (a crowd leaving the world at once closed
 * its zone server's link, on kind, 2026-11-22).
 */
class ControlLinkTest {
  private val secret = "a test's own cluster secret".getBytes(StandardCharsets.UTF_8)
  private val group = new NioEventLoopGroup(2)

  @After def shutDown(): Unit = group.shutdownGracefully()

  @Test def framesSentFromEveryThreadAtOnceAllArriveInTurnAndTheLinkStaysUp(): Unit = {
    val identity = TlsProvider.load(Files.createTempDirectory("control-link-test").resolve(TlsProvider.IdentityFileName))
    val heard = new ConcurrentHashMap[String, AtomicInteger]()
    val closed = new CountDownLatch(1)
    val listener = new ControlListener {
      def onMessage(l: ControlLink, msg: JsonObject): Unit =
        heard.computeIfAbsent(msg.get("from").getAsString, _ => new AtomicInteger()).incrementAndGet()
      def onClosed(l: ControlLink): Unit = closed.countDown()
    }
    val listening = new ServerBootstrap().group(group).channel(classOf[NioServerSocketChannel])
      .childHandler(new ChannelInitializer[SocketChannel] {
        override def initChannel(ch: SocketChannel): Unit =
          ControlLink.pipeline(ch, ControlLink.serverTls(identity.context, ch), central = true, secret, _ => listener)
      })
      .bind("127.0.0.1", 0).sync().channel()
    val port = listening.localAddress().asInstanceOf[java.net.InetSocketAddress].getPort
    @volatile var link: ControlLink = null
    val opened = new CountDownLatch(1)
    new Bootstrap().group(group).channel(classOf[NioSocketChannel])
      .handler(new ChannelInitializer[SocketChannel] {
        override def initChannel(ch: SocketChannel): Unit =
          ControlLink.pipeline(ch, ControlLink.clientTls(ch, null), central = false, secret, l => {
            link = l
            opened.countDown()
            new ControlListener {
              def onMessage(l: ControlLink, msg: JsonObject): Unit = ()
              def onClosed(l: ControlLink): Unit = ()
            }
          })
      })
      .connect("127.0.0.1", port).sync()
    assertTrue("the link opened", opened.await(5, TimeUnit.SECONDS))

    // Four threads of their own, and the link's own event loop, each sending as fast as it can
    val each = 3000
    def message(from: String, i: Int): JsonObject = {
      val m = ControlLink.message("note")
      m.addProperty("from", from)
      m.addProperty("i", i)
      m
    }
    val threads = (1 to 4).map { t =>
      new Thread(() => (1 to each).foreach(i => link.send(message(s"thread-$t", i))), s"sender-$t")
    }
    val loop = link.channel.eventLoop()
    threads.foreach(_.start())
    (1 to each).foreach(i => loop.execute(() => link.send(message("loop", i))))
    threads.foreach(_.join())

    val end = System.currentTimeMillis() + 15000
    def total: Int = { var n = 0; heard.values().forEach(c => n += c.get()); n }
    while (total < 5 * each && closed.getCount > 0 && System.currentTimeMillis() < end) Thread.sleep(10)
    assertEquals("the link stayed up", 1L, closed.getCount)
    assertEquals("every frame arrived", 5 * each, total)
    listening.close().sync()
  }
}
