package com.gridgame.server.game

import com.gridgame.common.model.Player
import com.gridgame.common.model.TeamDivider
import com.gridgame.common.protocol._
import com.gridgame.server.GameServer
import com.gridgame.server.bots.BotController
import com.gridgame.server.lobby.Lobby
import io.netty.channel.Channel
import io.netty.channel.ChannelHandler

import java.net.InetSocketAddress
import java.util.UUID
import scala.jdk.CollectionConverters._

/**
 * What the end-to-end harness (com.gridgame.e2e) needs of the server's insides, which are
 * package-private: its network handlers, its matches' clocks, and a login that skips the password's
 * hash (bcrypt at cost 12 is a quarter of a second a login, and the roster sweep logs in a hundred).
 */
object E2EServer {
  def tcpHandler(s: GameServer): ChannelHandler = s.tcpHandler()
  def udpHandler(s: GameServer): ChannelHandler = s.udpHandler()

  /**
   * Every match this server launches from now on is begun but not started, its bots never started:
   * the harness runs its clocks (`tick`). `openingMs` says how long each one's opening lasts, if it
   * has one (the real thirty seconds are longer than a test), read as each match is launched.
   */
  def runMatchesByHand(s: GameServer, openingMs: () => Long): Unit = {
    s.launcher.startMatch = { gi =>
      gi.begin()
      shortenOpening(gi, openingMs())
    }
    s.launcher.startBots = _ => ()
  }

  /** Matches launched from now on run on their own clocks, as the real server's do, but for their
    * opening, which lasts `openingMs` (read as each is launched). */
  def runMatchesOnTheirOwn(s: GameServer, openingMs: () => Long): Unit = {
    s.launcher.startMatch = { gi =>
      gi.start()
      shortenOpening(gi, openingMs())
    }
    s.launcher.startBots = _.start()
  }

  /** The opening, if the match has one, ending `ms` from now: its wall too. Before the first tick,
    * which announces it. */
  def shortenOpening(gi: GameInstance, ms: Long): Unit =
    if (gi.openingEndsAt > 0L) {
      gi.openingEndsAt = System.currentTimeMillis() + ms
      val world = gi.world
      if (world != null && world.divider != null) world.divider = TeamDivider.raise(world, gi.openingEndsAt)
    }

  def instances(s: GameServer): Seq[GameInstance] = s.gameInstances.values().asScala.toSeq

  // A match's clocks, as GameInstance.start schedules them
  def tickProjectiles(gi: GameInstance): Unit = gi.tickProjectiles()
  def tickPlayers(gi: GameInstance): Unit = gi.tickPlayers()
  def respawn(gi: GameInstance, id: UUID): Unit = gi.respawn(id)
  def spawnItems(gi: GameInstance, count: Int): Unit = gi.spawnItemBatch(count)
  def tickBots(gi: GameInstance, now: Long): Unit = gi.botController match {
    case bc: BotController => bc.tick(now)
    case _ =>
  }
  def stepBots(gi: GameInstance, now: Long): Unit = gi.botController match {
    case bc: BotController => bc.stepTick(now)
    case _ =>
  }
  def isRunning(gi: GameInstance): Boolean = gi.running

  /** The mobs of the camp of a world's nearest (x, y), each as the match has it (design/mmo.md, *Mobs*). */
  def mobsNear(gi: GameInstance, x: Int, y: Int): Seq[com.gridgame.common.model.Player] =
    gi.mobCamps.minBy(c => Math.hypot(c.camp.x - x, c.camp.y - y)).mobs.map(_.player).toSeq

  /** A player's quests as their zone keeps them (design/mmo.md, *Quests*): each taken or handed in. */
  def quests(gi: GameInstance, id: UUID): Seq[com.gridgame.common.model.QuestLog.Entry] = gi.questLogOf(id).entries

  /** A quest of a player's set as the test wants it, on the server alone: their client hears nothing
    * of it until the zone next says their log (an arrival) or the quest changes. */
  def setQuest(gi: GameInstance, id: UUID, quest: Int, state: Byte, kills: Int): Unit = gi.questLogOf(id).set(quest, state, kills)

  /** A player's gold as their zone keeps it (design/mmo.md, *Gold*). */
  def gold(gi: GameInstance, id: UUID): Int = gi.goldOf(id)

  /** How drunk a player is as their zone keeps it (design/mmo.md, *Taverns*), and for how long yet. */
  def drunkLevel(gi: GameInstance, id: UUID): Int = gi.drunkLevel(id)
  def drunkMsLeft(gi: GameInstance, id: UUID): Long = gi.drunkMsLeft(id)

  /** The pets following a player as their zone keeps them (design/mmo.md, *Pets*): a pet's id a place, all empty for none. */
  def pets(gi: GameInstance, id: UUID): Seq[Byte] = Option(gi.petsOf(id)).map(_.toSeq).getOrElse(Seq.fill(3)(0.toByte))

  /** Gold a player earned, as if they had picked it up where they stand: into their purse, and their
    * client told. */
  def earn(gi: GameInstance, id: UUID, amount: Int): Unit = {
    val p = gi.registry.get(id)
    gi.earn(p, amount, com.gridgame.common.protocol.GoldSource.GROUND, p.getPosition.getX, p.getPosition.getY)
  }

  /** The gold lying on a world's ground: each pile's cell and how much. */
  def goldLying(gi: GameInstance): Seq[(com.gridgame.common.model.Position, Int)] =
    gi.goldLying.map(p => (new com.gridgame.common.model.Position(p.x, p.y), p.amount))

  /** The zone's chest as it stands (design/mmo.md, *The chest*): its number, its cell and what it
    * holds; None while the zone has none. */
  def chest(gi: GameInstance): Option[(Int, com.gridgame.common.model.Position, Int)] =
    Option(gi.chest).map(c => (c.id, new com.gridgame.common.model.Position(c.spot.x, c.spot.y), c.gold))

  /** Is the chest numbered `id` still standing in the zone? (A zone with the ground for it has a chest in each
    * of its lands at once, and `chest` is the first of them: design/mmo.md, *The chest*.) */
  def chestStands(gi: GameInstance, id: Int): Boolean = gi.chests.exists(_.id == id)

  /** The chest's guards, each as the match has it. */
  def chestGuards(gi: GameInstance): Seq[com.gridgame.common.model.Player] =
    Option(gi.chest).filter(_.guard != null).map(_.guard.mobs.map(_.player).toSeq).getOrElse(Nil)

  /** A player made able to take any number of blows, on the server: for a test that sends one in
    * among a camp's mobs and can't have them die of it. */
  def tough(gi: GameInstance, id: UUID): Unit = {
    val p = gi.registry.get(id)
    p.setMaxHealth(100000)
    p.setHealth(100000)
  }

  /** How many of a world's camps are awake: someone near enough to be told of their mobs. */
  def campsAwake(gi: GameInstance): Int = gi.campsAwake

  /** Put a player down somewhere else, as a star or a respawn does: a server move, told. */
  def putDown(gi: GameInstance, id: UUID, at: com.gridgame.common.model.Position): Unit = {
    val p = gi.registry.get(id)
    gi.moveByServer(p, at)
    gi.broadcastToInstance(gi.stateUpdate(p))
  }
  /** What the match has waiting for the player's datagram at its tick's end (UdpBatches). */
  def waiting(gi: GameInstance, id: UUID): Seq[Array[Byte]] = gi.datagrams.waiting(id)
  /** Has the match nothing waiting for anyone's datagram? */
  def nothingWaiting(gi: GameInstance): Boolean = gi.datagrams.isEmpty
  /** How many items `start` would spawn in a batch on this match's map. */
  def itemBatch(gi: GameInstance): Int = Math.max(3, Math.min(20, gi.world.width * gi.world.height / 2000))

  def checkRankedQueue(s: GameServer, now: Long): Unit = s.rankedQueue.checkQueue(now)
  def cleanup(s: GameServer, now: Long): Unit = s.cleanup(now)

  def lobbyOf(s: GameServer, playerId: UUID): Lobby = s.lobbyManager.getPlayerLobby(playerId)

  /** The zone server inside a server with no control port (GameServer.startOwnZoneServer), once started. */
  def ownZoneServer(s: GameServer): com.gridgame.server.cluster.MatchServer = s.ownZoneServer

  /** The taverns' pits' director (design/mmo.md, *The tavern's pit*), with its book open for `bettingMs` and a bout's
    * end shown for `resultMs`. */
  def arenas(s: GameServer, bettingMs: Long = -1L, resultMs: Long = -1L): com.gridgame.server.cluster.ArenaDirector = {
    val a = s.arenas
    if (a != null && bettingMs >= 0L) a.bettingMs = bettingMs
    if (a != null && resultMs >= 0L) a.resultMs = resultMs
    a
  }

  /** A match played on a match or zone server (a bout of a tavern's pit on the zone server inside a server started
    * alone), by a player in it: its instance, or null. */
  def matchOf(ms: com.gridgame.server.cluster.MatchServer, playerId: UUID): GameInstance = ms.instanceOf(playerId)

  /** The match a match or zone server plays for the lobby `lobbyId` over now, scored: as its time running out ends it. */
  def endMatch(ms: com.gridgame.server.cluster.MatchServer, lobbyId: Short): Unit = ms.endGame(lobbyId)

  /** The MMO's world on the zone server inside a server with no control port: its zone's match, or null
    * before anyone has gone in. */
  def world(s: GameServer): GameInstance = {
    val z = s.ownZoneServer
    if (z == null) null else z.zoneInstances.headOption.orNull
  }

  /** A match or zone server's side of a player's connection closed, as a network between them breaking
    * closes it. */
  def dropConnection(ms: com.gridgame.server.cluster.MatchServer, playerId: UUID): Unit =
    ms.sessions.channelToPlayer.asScala.collectFirst { case (ch, id) if id == playerId => ch }.foreach(_.close())

  /** The zones' director: which zone each player is in or on their way to. */
  def zoneOf(s: GameServer, playerId: UUID): Option[UUID] = Option(s.zones).flatMap(_.zoneOf(playerId))

  /** The zones' director: the name of the zone each player is in or on their way to. */
  def zoneNameOf(s: GameServer, playerId: UUID): Option[String] = Option(s.zones).flatMap(_.zoneNameOf(playerId))

  /** The world of the zone of this name a match or zone server hosts, or null. */
  def zoneNamed(ms: com.gridgame.server.cluster.MatchServer, name: String): GameInstance =
    ms.zoneInstances.find(_.worldInfoName == com.gridgame.common.WorldRegistry.mmoZoneFile(name)).orNull

  /** The player took or dealt damage just now, as far as the gates are concerned (Crossing.FightMs). */
  def fought(gi: GameInstance, id: UUID): Unit = gi.registry.get(id).fought()

  /** The traveller walking with `id` on an escort in `gi` (design/mmo.md, *Escorts*), or null. */
  def escortOf(gi: GameInstance, id: UUID): com.gridgame.common.model.Player = gi.escortOf(id)

  /** The hireling walking with `id` in `gi` (design/mmo.md, *Hirelings*), or null. */
  def hirelingOf(gi: GameInstance, id: UUID): com.gridgame.common.model.Player = gi.hirelingOf(id)

  /** The people of `gi`'s towns, alive, as they stand (design/mmo.md, *Townsfolk*). */
  def townsfolk(gi: GameInstance): Seq[com.gridgame.common.model.Player] =
    gi.townStates.toSeq.flatMap(_.folk).map(_.player).filter(!_.isDead)

  /** The player's kills and deaths, as the world keeps them. */
  def tally(gi: GameInstance, id: UUID): (Int, Int) = (gi.killTracker.getKills(id), gi.killTracker.getDeaths(id))
  def setTally(gi: GameInstance, id: UUID, kills: Int, deaths: Int): Unit = gi.killTracker.set(id, kills, deaths)

  /** An item of this kind in the player's inventory, and their client told. */
  def give(gi: GameInstance, id: UUID, itemType: com.gridgame.common.model.ItemType): Unit = {
    val item = gi.itemManager.carriedIn(id, itemType)
    gi.outbox.send(new ItemPacket(gi.outbox.nextSeq(), id, 0, 0, itemType.id, item.id, ItemAction.INVENTORY), gi.registry.get(id))
  }

  /** The item types the player carries. */
  def inventory(gi: GameInstance, id: UUID): Seq[Byte] = gi.itemManager.getInventory(id).map(_.itemType.id).toSeq.sorted

  /** How long ago (ms) each of the player's attacks was last cast, by AttackSlot (-1: never). */
  def castAgo(gi: GameInstance, id: UUID): Seq[Long] = gi.handler.validator.carryOut(id, com.gridgame.common.GameClock.now()).castAgoMs

  /** The player's health set (by nobody's hand: no fight), everyone told. */
  def setHealth(gi: GameInstance, id: UUID, health: Int): Unit = {
    val p = gi.registry.get(id)
    p.setHealth(health)
    gi.broadcastToInstance(gi.stateUpdate(p))
    gi.sendStateToPlayer(p)
  }

  /** The player slowed to `multiplier` of their pace for `ms`, everyone told. */
  def slow(gi: GameInstance, id: UUID, ms: Long, multiplier: Float): Unit = {
    val p = gi.registry.get(id)
    p.setSlowedUntil(com.gridgame.common.GameClock.now() + ms)
    p.setSlowMultiplier(multiplier)
    gi.broadcastToInstance(gi.stateUpdate(p))
    gi.sendStateToPlayer(p)
  }

  /** The player's attack in `slot` (AttackSlot) cast now, as the server holds them to it. */
  def castNow(gi: GameInstance, id: UUID, slot: Int, cooldownMs: Int): Boolean = gi.handler.validator.validateCast(id, slot, cooldownMs)

  /** Is the player still safe after arriving (Crossing.SafeMs)? */
  def isSafe(gi: GameInstance, id: UUID): Boolean = gi.registry.get(id).isSafe

  /** The player hurt by `amount` (by nobody), everyone told. */
  def hurt(gi: GameInstance, id: UUID, amount: Int): Unit = {
    val p = gi.registry.get(id)
    p.damage(amount)
    gi.broadcastToInstance(gi.stateUpdate(p))
  }

  /** The player killed by `by`: the kill and the death scored and their next life booked, as any. */
  def kill(gi: GameInstance, id: UUID, by: UUID): Unit = {
    val p = gi.registry.get(id)
    p.setSafeUntil(0L)
    if (p.damage(p.getHealth)) gi.recordKill(by, id, 0.toByte, io.opentelemetry.api.common.Attributes.empty())
    gi.broadcastToInstance(gi.stateUpdate(p))
  }

  /** A shot of `owner`'s of this type flying from (x, y) along (dx, dy), as if they had fired it: whether
    * or not they are still here. */
  def shoot(gi: GameInstance, owner: UUID, x: Int, y: Int, dx: Float, dy: Float, projectileType: Byte): Unit =
    gi.projectileManager.spawnProjectile(owner, x, y, dx, dy, 0, 0, projectileType)

  /**
   * Log the player on this connection in as AuthService does for a good password: their address and
   * name kept, a session, its token sent first and the answer after it. No refresh token: logging back
   * in by itself is no part of what this is for.
   */
  def logInWithoutPassword(s: GameServer, ch: Channel, id: UUID, name: String): Unit = {
    s.sessions.playerTcpAddresses.put(id, ch.remoteAddress().asInstanceOf[InetSocketAddress].getAddress)
    s.sessions.accountNames.put(id, name)
    val token = s.sessions.generateSessionToken(id, ch)
    s.outbox.sendVia(new SessionTokenPacket(s.outbox.nextSeq(), id, token), ch)
    s.outbox.sendVia(new AuthResponsePacket(s.outbox.nextSeq(), true, id, AuthRules.LoginSuccessful), ch)
  }

  def connectedPlayer(s: GameServer, id: UUID): Player = s.getConnectedPlayer(id)
}
