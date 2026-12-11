package com.gridgame.e2e

import java.net.{BindException, DatagramSocket, InetAddress, InetSocketAddress, ServerSocket}

/**
 * A port free for TCP and for UDP, for a test to start a server on: a server listens on both with
 * one number (server/net `ServerNetwork`), and has to be told it before it starts when the test's
 * clients are to find it. The system picks a free TCP port; under Bazel's parallel test JVMs some
 * other socket (a client's, another test's server) may hold that number for UDP, and then another
 * is picked. It used to take the first and throw (`BindException: Address already in use`), and a
 * test failed now and then in a full run that passed alone.
 *
 * **And free on the loopback address by itself**, which is where the test's clients dial it
 * (`127.0.0.1`). The system picks the number for a socket on every address at once, and a Mac hands
 * that one a number something else listens on at `127.0.0.1` alone: the two don't clash, the server
 * starts, and its clients reach the other listener. So it went on 2026-12-11: Docker held
 * `127.0.0.1:62393` (a kind cluster's API server), a test's central server was given 62393, and its
 * client met Docker's TLS, "timed out waiting for a sign-up". A number that can't be bound there too,
 * for TCP and for UDP, is passed over.
 *
 * **Whatever a suite's own clients or servers then dial at `127.0.0.1` takes its number from here**, the
 * ports a server could pick for itself among them: the central server's control port, which its match and
 * zone servers dial, and a match or zone server's own, which its players do (`MatchServerTest`,
 * `ZoneServerTest`). Bound at port 0 they said which they took (`MatchDirector.boundPort`,
 * `MatchServer.gamePort`) and were thought to need none of this; but the number the system picks for a
 * socket on every address is just as free to be one another process holds at loopback, and a control port
 * given 49210, which another session's own local server held there, had its zone server answered "HTTP/1.1
 * 400 Bad Request" and never registered (2026-12-11). The server's own suites that start a real control
 * port and dial it at loopback take theirs from here too (`MatchDirectorTest`, `ZoneDirectorTest`,
 * `ZoneServerAgonesTest` and its sidecar: this file is a library by itself for them, `:free_port`). A socket
 * nobody dials by loopback's name can still bind 0 (`ServerNetwork.boundPort`), and so can one bound at
 * `127.0.0.1` itself, whose number is then free where it is dialed (`ControlLinkTest`).
 */
object FreePort {
  def apply(): Int = among(() => { val s = new ServerSocket(0); try s.getLocalPort finally s.close() })

  /** The first number `tcp` offers that UDP is free on too, and that nothing holds on the loopback
    * address alone for either (a few hundred offers at most). */
  private[e2e] def among(tcp: () => Int, tries: Int = 200): Int = {
    var left = tries
    while (true) {
      val port = tcp()
      try {
        new DatagramSocket(port).close()
        boundOnLoopback(port)
        return port
      } catch {
        case e: BindException =>
          left -= 1
          if (left <= 0) throw e
      }
    }
    throw new IllegalStateException("unreachable")
  }

  /** Bind `port` on the loopback address alone, TCP then UDP, and let go: a `BindException` if anything
    * holds it there. Neither socket may share an address in use (a ServerSocket's default on a Mac or
    * Linux is that it may, which is what lets a listener on every address sit beside one on loopback). */
  private def boundOnLoopback(port: Int): Unit = {
    val at = new InetSocketAddress(InetAddress.getByAddress(Array[Byte](127, 0, 0, 1)), port)
    val tcp = new ServerSocket()
    try { tcp.setReuseAddress(false); tcp.bind(at) } finally tcp.close()
    val udp = new DatagramSocket(null: java.net.SocketAddress)
    try { udp.setReuseAddress(false); udp.bind(at) } finally udp.close()
  }
}
