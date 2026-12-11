package com.gridgame.e2e

import org.junit.Assert._
import org.junit.Test

import java.net.{DatagramSocket, InetAddress, ServerSocket}

/**
 * The port a test starts a server on (FreePort): free for TCP and for UDP both. The system picks a
 * free TCP port, and under Bazel's parallel test JVMs a client's or another server's UDP socket may
 * hold the same number: that one is passed over. It used to be handed back, and the server's test
 * failed binding it (`BindException: Address already in use`) in a full run that passed alone.
 *
 * And free on the loopback address alone, where the test's clients dial it: a number something else
 * listens on there (Docker's, on this machine) is passed over too. Handed back, the server started
 * beside it on every address and its clients reached the other listener.
 */
class FreePortTest {
  private val loopback = InetAddress.getByAddress(Array[Byte](127, 0, 0, 1))

  /** A number nothing holds, as the system gives one. */
  private def freeNumber(): Int = { val s = new DatagramSocket(0); try s.getLocalPort finally s.close() }

  @Test def aNumberHeldForUdpIsPassedOver(): Unit = {
    val held = new DatagramSocket(0)
    try {
      val free = freeNumber()
      val offered = Iterator(held.getLocalPort, held.getLocalPort, free)
      assertEquals("the first number UDP is free on too", free, FreePort.among(() => offered.next()))
    } finally held.close()
  }

  @Test def aNumberSomethingListensOnAtLoopbackAloneIsPassedOver(): Unit = {
    // As Docker holds one: a listener on 127.0.0.1 and no other address. A socket on every address binds
    // beside it without complaint (what a test's server is), and a client dialing 127.0.0.1 reaches this
    val held = new ServerSocket(0, 50, loopback)
    try {
      val free = freeNumber()
      val offered = Iterator(held.getLocalPort, held.getLocalPort, free)
      assertEquals("the first number nothing listens on at loopback", free, FreePort.among(() => offered.next()))
    } finally held.close()
  }

  @Test def aNumberHeldForUdpAtLoopbackAloneIsPassedOver(): Unit = {
    val held = new DatagramSocket(0, loopback)
    try {
      val free = freeNumber()
      val offered = Iterator(held.getLocalPort, held.getLocalPort, free)
      assertEquals("the first number UDP is free on at loopback too", free, FreePort.among(() => offered.next()))
    } finally held.close()
  }

  @Test def whatItHandsOutCanBeListenedOnAtLoopback(): Unit = {
    val port = FreePort()
    new ServerSocket(port, 50, loopback).close()
    new DatagramSocket(port, loopback).close()
  }
}
