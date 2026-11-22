package com.gridgame.e2e

import org.junit.Assert._
import org.junit.Test

import java.net.DatagramSocket

/**
 * The port a test starts a server on (FreePort): free for TCP and for UDP both. The system picks a
 * free TCP port, and under Bazel's parallel test JVMs a client's or another server's UDP socket may
 * hold the same number: that one is passed over. It used to be handed back, and the server's test
 * failed binding it (`BindException: Address already in use`) in a full run that passed alone.
 */
class FreePortTest {
  @Test def aNumberHeldForUdpIsPassedOver(): Unit = {
    val held = new DatagramSocket(0)
    try {
      val free = { val s = new DatagramSocket(0); try s.getLocalPort finally s.close() }
      val offered = Iterator(held.getLocalPort, held.getLocalPort, free)
      assertEquals("the first number UDP is free on too", free, FreePort.among(() => offered.next()))
    } finally held.close()
  }
}
