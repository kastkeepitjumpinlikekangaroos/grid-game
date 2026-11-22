package com.gridgame.e2e

import java.net.{BindException, DatagramSocket, ServerSocket}

/**
 * A port free for TCP and for UDP, for a test to start a server on: a server listens on both with
 * one number (server/net `ServerNetwork`), and has to be told it before it starts when the test's
 * clients are to find it. The system picks a free TCP port; under Bazel's parallel test JVMs some
 * other socket (a client's, another test's server) may hold that number for UDP, and then another
 * is picked. It used to take the first and throw (`BindException: Address already in use`), and a
 * test failed now and then in a full run that passed alone.
 *
 * What can bind port 0 itself and say which it took needs none of this: a match or zone server
 * (`MatchServer.Config(0, ...)`, `gamePort`), a control port (`MatchDirector.boundPort`), the
 * sockets alone (`ServerNetwork.boundPort`).
 */
object FreePort {
  def apply(): Int = among(() => { val s = new ServerSocket(0); try s.getLocalPort finally s.close() })

  /** The first number `tcp` offers that UDP is free on too (a few hundred offers at most). */
  private[e2e] def among(tcp: () => Int, tries: Int = 200): Int = {
    var left = tries
    while (true) {
      val port = tcp()
      try {
        new DatagramSocket(port).close()
        return port
      } catch {
        case e: BindException =>
          left -= 1
          if (left <= 0) throw e
      }
    }
    throw new IllegalStateException("unreachable")
  }
}
