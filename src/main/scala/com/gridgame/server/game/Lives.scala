package com.gridgame.server.game

import com.gridgame.common.Constants
import com.gridgame.common.model._
import com.gridgame.common.observability.Attrs
import com.gridgame.common.observability.Metrics
import com.gridgame.common.protocol._

import java.util.UUID
import java.util.concurrent.TimeUnit

/** A death scored, and the next life: where each team starts one, and a respawn with nothing carried
  * over from the last. */
trait Lives { this: GameInstance =>
  /**
   * Score a death: the kill (when the killer is known), the kill feed, and the victim's respawn.
   * Callers only get here for the blow that took the victim from alive to dead
   * (Player.damage), which is what keeps two hits, or a hit and a burn tick on another thread,
   * from scoring one death twice and scheduling two respawns.
   */
  private[game] def recordKill(blower: UUID, victimId: UUID, projectileType: Byte,
                         cause: io.opentelemetry.api.common.Attributes): Unit = {
    // A hireling's kill is their hirer's, as a traveller's is (Hires): on the tally, toward their quests
    val killerId = { val hirer = hireOwnerOf(blower); if (hirer != null) hirer else blower }
    val victim = registry.get(victimId)
    if (Mob.is(victimId)) {
      // A traveller walking with someone goes back to where they were picked up (Escorts); a hireling's hire is
      // over (Hires)
      if (Escort.is(victimId)) escortFell(killerId, victim)
      else if (Hireling.is(victimId)) hireFell(killerId, victim)
      else mobKilled(killerId, victim)
      return
    }
    if (victim != null) {
      val killer = if (killerId != null) registry.get(killerId) else null
      val how = Option(cause.get(Attrs.Cause)).getOrElse("unknown") match {
        case "projectile" | "aoe" => MatchJournal.projectileName(projectileType)
        case "trap" => "a trap"
        case "burn" => "a burn"
        case other => other
      }
      val pos = victim.getPosition
      journal.note(victim,
        (if (killer != null) s"killed by ${killer.getName} (${killer.getId.toString.substring(0, 8)}) with $how" else s"died of $how") +
          s", at (${pos.getX},${pos.getY})")
      // In a world with gold in it, whoever dies drops all they carry where they fell (Gold)
      spillGold(victim)
      // And whoever a town wanted has paid for it (Towns)
      pardon(victimId)
      // And whatever they had drunk is gone: the next life starts sober (Taverns)
      soberUp(victimId)
      // Whoever walks with them falls with them, to come back with them (Escorts, Hires)
      escortFallsWith(victimId)
      hireFallsWith(victimId)
    }
    if (killerId != null) {
      killTracker.recordKill(killerId, victimId)
      val killer = registry.get(killerId)
      Metrics.kills.add(1L, Attrs.killCombo(if (killer != null) killer.getCharacterId else 0, projectileType))
      Metrics.deaths.add(1L, cause)
      // With where the victim fell: the KILL goes by TCP at once, and overtakes the datagram with the
      // update the blow made (built before it) and the steps the victim took since the last tick,
      // which their clients then drop as older word. Without it the body lay where they last heard
      // of the victim, a step or a knockback short of where the server had it
      val fell = if (victim != null) victim.getPosition else null
      // And who the victim played, for a client that doesn't know them (GameEventPacket, rank)
      val victimCharacter: Byte = if (victim != null) victim.getCharacterId else registry.characterOf(victimId).getOrElse(-1.toByte)
      broadcastToInstance(new GameEventPacket(
        outbox.nextSeq(),
        killerId,
        GameEvent.KILL,
        gameId,
        getRemainingSeconds,
        killTracker.getKills(killerId).toShort,
        killTracker.getDeaths(killerId).toShort,
        victimId,
        (victimCharacter + 1).toByte,
        (if (fell != null) fell.getX else 0).toShort,
        (if (fell != null) fell.getY else 0).toShort
      ))
      // A shot left behind by someone no longer here (they crossed into another zone, or left the
      // world): the kill is theirs wherever they are now (design/mmo.md, *Crossing*)
      val z = zone
      if (z != null && !registry.contains(killerId)) z.killedFromAfar(killerId, victimId, victimCharacter)
    }
    scheduleRespawn(victimId)
  }

  /**
   * A mob has been killed (design/mmo.md, *Mobs*): nothing is scored for it, no kill for whoever did
   * it and no death anyone counts, and no respawn is booked, since its camp brings it back in its own
   * time (Mobs). Everyone who saw is told it died, and where, by the KILL a player's death is told by,
   * carrying its killer's tally as it stood: a client knows a mob by its character and makes nothing
   * of the kill but the death. Its gold falls where it did, for whoever takes it (Gold.dropGold),
   * and it is a kill toward its killer's quests (Quests.questKill). A guard of the zone's chest fallen
   * is one fewer guarding it, which whoever is in sight of the chest is told (Chests). One of an adventure's waves
   * (Waves) drops nothing and counts toward no quest: what an adventure pays is still to be made.
   */
  private def mobKilled(killerId: UUID, victim: Player): Unit = {
    val marcher = victim != null && isMarcher(victim.getId)
    if (victim != null && !marcher) {
      chestGuardChanged(victim)
      dropGold(victim)
    }
    if (killerId == null || victim == null) return
    // A traveller's last blow is the kill of whoever they walk with (Escorts)
    val owner = escortOwnerOf(killerId)
    if (!marcher) questKill(if (owner != null) owner else killerId, victim.getCharacterId)
    val fell = victim.getPosition
    broadcastToInstance(new GameEventPacket(
      outbox.nextSeq(),
      killerId,
      GameEvent.KILL,
      gameId,
      getRemainingSeconds,
      killTracker.getKills(killerId).toShort,
      killTracker.getDeaths(killerId).toShort,
      victim.getId,
      (victim.getCharacterId + 1).toByte,
      fell.getX.toShort,
      fell.getY.toShort
    ))
  }

  /** How long the dead wait for their next life: RESPAWN_DELAY_MS, and a second in practice. */
  private[server] def respawnDelayMs: Long = if (isPractice) 1000L else Constants.RESPAWN_DELAY_MS.toLong

  private def scheduleRespawn(playerId: UUID): Unit = {
    if (respawnExecutor == null || respawnExecutor.isShutdown) return
    respawnExecutor.schedule(new Runnable {
      def run(): Unit = respawn(playerId)
    }, respawnDelayMs, TimeUnit.MILLISECONDS)
  }

  /** Bring a dead player back at a spawn point, with nothing carried over from their last life (a
    * mob at its home: Mobs calls this when its time has come). */
  private[server] def respawn(playerId: UUID): Unit = {
    if (!running) return
    val player = registry.get(playerId)
    if (player == null) return
    val spawnPoint = spawnLock.synchronized {
      player.setDirection(Direction.Down)
      player.clearBurn()
      player.clearPoison()
      player.clearSlow()
      player.setRootedUntil(0)
      player.setFrozenUntil(0)
      player.setStunnedUntil(0)
      player.setAirborne(0, 0)
      player.setSpeedBoostUntil(0)
      // The client drops these on respawn too. Kept here, a shield or phase still running from
      // the last life made the new one briefly unhittable, and a gem boost doubled the speed
      // of shots the client fired as unboosted.
      player.setShieldUntil(0)
      player.setSafeUntil(0)
      player.setGemBoostUntil(0)
      player.setLifeStealUntil(0)
      player.setPhasedUntil(0)
      // Down, and ready: the client starts every life with its abilities off cooldown, and the
      // clocks the server holds them to are cleared with it (handler.resetAttacks below)
      player.setBarrierUntil(0)
      player.setBarrierRaisedAt(0)
      player.resetRegenAccumulator()
      // Clear inventory on respawn
      itemManager.clearInventory(playerId)
      // Where everyone alive stands, for a match's spawn (a world places by its own rule)
      def occupied: Set[(Int, Int)] = {
        val set = scala.collection.mutable.HashSet[(Int, Int)]()
        registry.forEachPlayer { p =>
          if (!p.isDead && !p.getId.equals(playerId)) {
            set += ((p.getPosition.getX, p.getPosition.getY))
          }
        }
        set.toSet
      }
      handler.resetAttacks(playerId)
      // A mob comes back where it lives, and so does one of a town's people, and a traveller beside whoever
      // they walk with. In a world that doesn't end, a player near where they fell: the region they fell
      // in, or the nearest
      val home = {
        val camp = mobHome(playerId)
        if (camp != null) camp
        else {
          val folk = folkHome(playerId)
          if (folk != null) folk else { val e = escortHomeFor(playerId); if (e != null) e else hireHomeFor(playerId) }
        }
      }
      val sp =
        if (home != null) home
        else if (persistent) worldSpawn(player.getPosition, playerId)
        else spawnFor(player.getTeamId, occupied)
      // Placed inside the lock, so a respawn at the same moment sees this spawn as taken. It is
      // a server move: anything the client sent from its last life is stale.
      placeByServer(player, sp)
      // (A life begun where a town or a camp is asleep: its people are told with it, not a look later)
      if (home == null && persistent) stirNear(sp.getX, sp.getY)
      // Alive only now, at the spawn and with nothing carried. The projectile tick hands items to
      // the living within reach of them (pickUpItemsInReach), and healed first, the player was
      // alive where they died until placed: an item lying there could go into the inventory just
      // cleared, or be taken before the clear and thrown away with it, gone from the ground.
      player.setHealth(player.getMaxHealth)
      sp
    }

    Metrics.respawns.add(1L, io.opentelemetry.api.common.Attributes.empty())
    journal.note(player, s"respawned at (${spawnPoint.getX},${spawnPoint.getY})")
    // Send respawn event
    val respawnPacket = new GameEventPacket(
      outbox.nextSeq(),
      playerId,
      GameEvent.RESPAWN,
      gameId,
      getRemainingSeconds,
      killTracker.getKills(playerId).toShort,
      killTracker.getDeaths(playerId).toShort,
      null,
      0.toByte,
      spawnPoint.getX.toShort,
      spawnPoint.getY.toShort
    )
    broadcastToInstance(respawnPacket)
    sendStateToPlayer(player)

    // Broadcast updated player state
    broadcastToInstance(stateUpdate(player))

    // Whoever fell with them is back beside them (Escorts, Hires)
    if (!Mob.is(playerId)) {
      escortBackWith(player)
      hireBackWith(player)
    }
  }

  /**
   * Where a player of this team starts a life. Each team keeps one half of the map for the whole
   * of a team match (TeamDivider), so a death puts them back with their team rather than wherever
   * there happened to be room.
   */
  private[server] def spawnFor(teamId: Byte, occupied: Set[(Int, Int)]): Position = {
    val side = if (gameMode == 1) TeamDivider.sideOfTeam(teamId) else 0
    if (side == 0) world.getValidSpawnPoint(occupied)
    else world.getValidSpawnPoint(occupied, (x, y) => TeamDivider.sideOf(world, x, y) == side)
  }
}
