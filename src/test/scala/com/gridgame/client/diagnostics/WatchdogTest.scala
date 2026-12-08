package com.gridgame.client.diagnostics

import org.junit.Assert._
import org.junit.Test

import java.util.concurrent.{CountDownLatch, Executors, TimeUnit}
import java.util.concurrent.atomic.{AtomicInteger, AtomicReference}
import scala.collection.mutable

/**
 * The watchdog on the thread that draws and runs the menus (client/diagnostics `Watchdog`; design/diagnostics.md,
 * *Freezes*), watching a thread of the test's own on short times of its own: a thread that answers is never a freeze;
 * one stuck past its stall is, once however long it stays stuck, with every thread's stack (the stuck one's among them,
 * where it is stuck); answering again is a thaw with how long it was out, and the next stall a freeze again; its tick
 * kept going whatever the watched thread does; a deadlock named as one; and stopped, nothing more.
 */
class WatchdogTest {
  private val watched = Executors.newSingleThreadExecutor(r => { val t = new Thread(r, "watched-thread"); t.setDaemon(true); t })
  private val freezes = new AtomicReference[Seq[(Long, String)]](Nil)
  private val thaws = new AtomicReference[Seq[Long]](Nil)
  private val ticks = new AtomicInteger()

  private def dog(stallMs: Long = 800L): Watchdog = new Watchdog(
    r => watched.execute(r),
    (ms, stacks) => freezes.updateAndGet(_ :+ ((ms, stacks))),
    ms => thaws.updateAndGet(_ :+ ms),
    () => ticks.incrementAndGet(),
    stallMs = stallMs, everyMs = 20L, tickMs = 100L)

  private def waitUntil(what: String, ms: Long = 5000L)(cond: => Boolean): Unit = {
    val end = System.nanoTime() + ms * 1000000L
    while (!cond) {
      if (System.nanoTime() > end) fail(s"timed out waiting for $what")
      Thread.sleep(10)
    }
  }

  /** The watched thread stuck until the latch is let go of. */
  private def stick(): CountDownLatch = {
    val release = new CountDownLatch(1)
    watched.execute(() => release.await(30, TimeUnit.SECONDS))
    release
  }

  @Test def aStallPastItsTimeIsAFreezeOnceAndAnsweringAgainAThaw(): Unit = {
    val d = dog()
    d.start()
    try {
      // Answering: a second of it is no freeze, and the tick goes on
      Thread.sleep(1000)
      assertTrue("a thread that answers never froze", freezes.get.isEmpty)
      waitUntil("its tick")(ticks.get >= 3)
      // Stuck: a freeze, once however long it stays stuck, with where every thread is
      val release = stick()
      waitUntil("the freeze")(freezes.get.nonEmpty)
      val (ms, stacks) = freezes.get.head
      assertTrue(s"stuck $ms ms, its stall 800", ms >= 800L)
      assertTrue("the stuck thread's stack, where it is stuck", stacks.contains("\"watched-thread\"") && stacks.contains("await"))
      val ticked = ticks.get
      Thread.sleep(800)
      assertEquals("once a freeze", 1, freezes.get.size)
      assertTrue("its tick kept going meanwhile", ticks.get > ticked)
      assertTrue(thaws.get.isEmpty)
      // Answering again: a thaw, with how long it was out
      release.countDown()
      waitUntil("the thaw")(thaws.get.nonEmpty)
      assertTrue(thaws.get.head >= ms)
      // And the next stall is a freeze of its own
      val again = stick()
      waitUntil("the second freeze")(freezes.get.size == 2)
      again.countDown()
      waitUntil("the second thaw")(thaws.get.size == 2)
    } finally d.stop()
  }

  @Test def stoppedItSaysNothingMore(): Unit = {
    val d = dog()
    d.start()
    d.stop()
    Thread.sleep(100)
    val release = stick()
    val ticked = ticks.get
    Thread.sleep(800)
    release.countDown()
    assertTrue(freezes.get.isEmpty)
    assertEquals(ticked, ticks.get)
  }

  @Test def aDeadlockIsNamedAsOne(): Unit = {
    val a = new Object
    val b = new Object
    val both = new CountDownLatch(2)
    def locker(first: AnyRef, second: AnyRef, name: String): Thread = {
      val t = new Thread(() => first.synchronized { both.countDown(); both.await(); second.synchronized(()) }, name)
      t.setDaemon(true)
      t.start()
      t
    }
    locker(a, b, "lock-one")
    locker(b, a, "lock-two")
    waitUntil("the two to deadlock")(Watchdog.allThreads().contains("DEADLOCK"))
    val stacks = Watchdog.allThreads()
    assertTrue(stacks.contains("\"lock-one\"") && stacks.contains("\"lock-two\""))
    assertTrue("who holds what the other waits on", stacks.contains("held by \"lock-two\"") || stacks.contains("held by \"lock-one\""))
  }
}
