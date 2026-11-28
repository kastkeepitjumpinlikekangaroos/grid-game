package com.gridgame.server.cluster

import com.gridgame.common.observability.Telemetry

/**
 * A match server's process (design/networking.md, *Match servers*; ops/kubernetes):
 *
 * {{{
 * match_server --central=host:port [--port=7777] [--public-host=addr] [--public-port=n] [--matches=n]
 *              [--zones=1] [--drain-seconds=n] [--status-seconds=30] [--central-identity=SHA256:...]
 *              [--no-show-ms=n]
 * }}}
 *
 * Each flag can be given by the environment instead: GRIDGAME_CENTRAL, GRIDGAME_MATCH_PORT,
 * GRIDGAME_PUBLIC_HOST, GRIDGAME_PUBLIC_PORT, GRIDGAME_MATCHES, GRIDGAME_ZONES, GRIDGAME_DRAIN_SECONDS,
 * GRIDGAME_STATUS_SECONDS, GRIDGAME_CENTRAL_IDENTITY, GRIDGAME_NO_SHOW_MS. The cluster's secret
 * only by the environment (GRIDGAME_CLUSTER_SECRET), never the command line, which anyone on the
 * machine can read.
 *
 * `--matches` is its capacity, in slots (an eight-player match is one: `MatchSpec.slotsFor`); beside
 * Agones' sidecar the capacity of the GameServer's `matches` counter is, unless the flag says
 * otherwise. `--zones` is how many zones of the MMO's world it may host at once (design/mmo.md), 0 for
 * none; beside Agones' sidecar the capacity of the GameServer's `zones` counter is, unless the flag says
 * otherwise, and one without either. `--matches=0` with room for a zone is a zone server, which plays no
 * match (ops/kubernetes: the zone servers' fleet). Told to stop (SIGTERM, as Kubernetes deletes its
 * pod), it takes no new match and plays the ones it has to their end, and has its zones moved to other
 * servers with everyone in them, for `--drain-seconds` at most (default 0: it stops at once), then
 * stops, whatever zone wasn't moved going with it. `--status-seconds` is how often it logs its status
 * line while it plays anything.
 */
object MatchServerMain {
  def main(args: Array[String]): Unit = {
    val flags = args.collect { case a if a.startsWith("--") =>
      val kv = a.drop(2).split("=", 2)
      kv(0) -> (if (kv.length > 1) kv(1) else "true")
    }.toMap
    def opt(flag: String, env: String): Option[String] =
      flags.get(flag).orElse(Option(System.getenv(env))).filter(_.nonEmpty)
    def int(flag: String, env: String): Option[Int] = opt(flag, env).map { v =>
      try v.toInt catch { case _: NumberFormatException => fail(s"--$flag=$v isn't a number") }
    }

    val secret = ControlLink.secretFromEnv()
    if (secret == null) fail("GRIDGAME_CLUSTER_SECRET isn't set: the match server and the central server must share one")
    val central = opt("central", "GRIDGAME_CENTRAL").getOrElse(fail("--central=host:port is missing (the central server's control port)"))
    val (centralHost, controlPort) = central.lastIndexOf(':') match {
      case i if i > 0 => (central.substring(0, i), central.substring(i + 1).toInt)
      case _ => fail(s"--central=$central isn't host:port")
    }
    val capacity = int("matches", "GRIDGAME_MATCHES")
    val zonesSaid = int("zones", "GRIDGAME_ZONES")
    if (zonesSaid.exists(_ < 0)) fail("--zones can't be less than 0")
    // Unsaid: its GameServer's zones counter's capacity, or one
    val zones = zonesSaid.getOrElse(MatchServer.ZonesFromAgones)
    if (capacity.exists(_ < (if (zones != 0) 0 else 1))) fail("--matches must be at least 1 (or 0, with room for a zone)")
    val drainMs = int("drain-seconds", "GRIDGAME_DRAIN_SECONDS").getOrElse(0).max(0) * 1000L
    val config = MatchServer.Config(
      gamePort = int("port", "GRIDGAME_MATCH_PORT").getOrElse(7777),
      centralHost = centralHost,
      controlPort = controlPort,
      secret = secret,
      publicHost = opt("public-host", "GRIDGAME_PUBLIC_HOST"),
      publicPort = int("public-port", "GRIDGAME_PUBLIC_PORT"),
      capacity = capacity,
      zones = zones,
      centralIdentity = opt("central-identity", "GRIDGAME_CENTRAL_IDENTITY"),
      agones = Agones.fromEnv(),
      noShowMs = opt("no-show-ms", "GRIDGAME_NO_SHOW_MS").map(_.toLong).getOrElse(30000L),
      statusEveryMs = int("status-seconds", "GRIDGAME_STATUS_SECONDS").getOrElse(30).max(1) * 1000L
    )

    Telemetry.init("grid-game-match-server")
    // The MMO's zones it hosts have bots of their own unless told GRIDGAME_WORLD_BOTS=off (design/mmo.md, *Bots*)
    com.gridgame.server.bots.WorldBots.enabled = com.gridgame.server.bots.WorldBots.fromEnvironment
    val server = new MatchServer(config)
    Runtime.getRuntime.addShutdownHook(new Thread(() => {
      server.drainThenStop(drainMs)
      Telemetry.shutdown()
    }))
    server.start()
    Thread.currentThread().join()
  }

  private def fail(why: String): Nothing = {
    System.err.println(s"Match server: $why")
    System.exit(2)
    throw new IllegalStateException(why)
  }
}
