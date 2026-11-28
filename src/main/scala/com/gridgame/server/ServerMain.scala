package com.gridgame.server

import com.gridgame.common.{Constants, WorldRegistry}
import com.gridgame.common.observability.Telemetry
import com.gridgame.server.cluster.ZoneDirector

object ServerMain {

  def main(args: Array[String]): Unit = {
    Telemetry.init("grid-game-server")

    var port = Constants.SERVER_PORT
    // Matches on match servers (design/networking.md, *Match servers*): their control port
    var controlPort = Option(System.getenv("GRIDGAME_CONTROL_PORT")).filter(_.nonEmpty).map(_.toInt).getOrElse(0)
    // A status line this often while it plays a match itself (the MMO's world among them); none by default
    var statusSeconds = Option(System.getenv("GRIDGAME_STATUS_SECONDS")).filter(_.nonEmpty).map(_.toInt).getOrElse(0)
    // Without a control port, where the zone server inside it listens for players (0: wherever the system says)
    var zonePort = GameServer.zonePortWanted()
    // What each copy of each of the MMO's zones seats, if not ZoneDirector.Seats ("700", "citadel=900", ...),
    // and the most the world takes at once (the central server's own cap), if not ZoneDirector.WorldSeats
    var zoneSeats = Option(System.getenv("GRIDGAME_ZONE_SEATS")).map(_.trim).filter(_.nonEmpty)
    var worldSeats = Option(System.getenv("GRIDGAME_WORLD_SEATS")).map(_.trim).filter(_.nonEmpty)
    val usage = "Usage: ServerMain [port] [--control-port=N] [--zone-port=N] [--status-seconds=N] [--zone-seats=N|zone=N,...] [--world-seats=N]"

    // Parse arguments: [port]
    println(s"Arguments received: ${args.mkString(", ")}")
    for (arg <- args) {
      println(s"Processing arg: '$arg'")
      if (arg.startsWith("--control-port=")) {
        controlPort = arg.stripPrefix("--control-port=").toInt
      } else if (arg.startsWith("--zone-port=")) {
        zonePort = arg.stripPrefix("--zone-port=").toInt
      } else if (arg.startsWith("--status-seconds=")) {
        statusSeconds = arg.stripPrefix("--status-seconds=").toInt
      } else if (arg.startsWith("--zone-seats=")) {
        zoneSeats = Some(arg.stripPrefix("--zone-seats="))
      } else if (arg.startsWith("--world-seats=")) {
        worldSeats = Some(arg.stripPrefix("--world-seats="))
      } else if (arg.startsWith("--world=")) {
        println(s"Note: --world argument is ignored in lobby mode. Maps are selected per-lobby.")
      } else {
        try {
          port = arg.toInt
        } catch {
          case _: NumberFormatException =>
            System.err.println(s"Invalid argument: $arg")
            System.err.println(usage)
            System.exit(1)
        }
      }
    }

    // A setting the operator got wrong stops the server, saying why, rather than seating what nobody asked for
    val seats = try zoneSeats.map(ZoneDirector.seatsFrom).getOrElse(ZoneDirector.seatsOf _) catch {
      case e: IllegalArgumentException =>
        System.err.println(s"The zones' seats (--zone-seats, GRIDGAME_ZONE_SEATS): ${e.getMessage}")
        System.err.println(usage)
        sys.exit(1)
    }
    val world = worldSeats.map(s => s.toIntOption.filter(_ >= 1).getOrElse {
      System.err.println(s"The world's seats (--world-seats, GRIDGAME_WORLD_SEATS): '$s' is no number of seats (one or more)")
      System.err.println(usage)
      sys.exit(1)
    }).getOrElse(ZoneDirector.WorldSeats)
    if (zoneSeats.isDefined || worldSeats.isDefined)
      println(s"The MMO's world: ${WorldRegistry.MmoAllZones.map(z => s"$z ${seats(z)}").mkString(", ")} seats a copy; " +
        s"the world $world at once")

    // The MMO's zones have bots of their own unless told GRIDGAME_WORLD_BOTS=off (design/mmo.md, *Bots*)
    com.gridgame.server.bots.WorldBots.enabled = com.gridgame.server.bots.WorldBots.fromEnvironment
    if (!com.gridgame.server.bots.WorldBots.enabled) println("The MMO's zones have no bots of their own (GRIDGAME_WORLD_BOTS=off)")
    val server = new GameServer(port, zonePort = zonePort, zoneSeats = seats, worldSeats = world)
    if (statusSeconds > 0) server.logStatusEvery(statusSeconds * 1000L)
    if (controlPort > 0) {
      val secret = com.gridgame.server.cluster.ControlLink.secretFromEnv()
      if (secret == null) {
        System.err.println("--control-port needs GRIDGAME_CLUSTER_SECRET: the secret the match servers prove they hold")
        System.exit(1)
      }
      server.enableMatchServers(controlPort, secret)
      println(s"Matches are played on match servers (control port $controlPort)")
    }

    Runtime.getRuntime.addShutdownHook(new Thread(new Runnable {
      def run(): Unit = {
        println("\nShutdown signal received...")
        server.stop()
        Telemetry.shutdown()
      }
    }))

    try {
      server.start()
    } catch {
      case e: Exception =>
        System.err.println(s"Failed to start server: ${e.getMessage}")
        System.exit(1)
    }
  }
}
