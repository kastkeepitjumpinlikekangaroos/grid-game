package com.gridgame.server.game

import com.gridgame.common.GameClock
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import io.netty.channel.Channel

import java.util.UUID

/**
 * A world that doesn't end, the MMO's (design/mmo.md): a match in play from its first player's
 * arrival until its last has left, that players arrive in while it runs. An arrival is put in the
 * hub, as the character they picked, or, through a gate from another zone, at its arrival point with
 * everything they carried (design/mmo.md, *Crossing*), sent the world as it stands as a rejoiner is sent
 * a match (JoinRequests.admit), and everyone else told they are there; safe for Crossing.SafeMs or until
 * they act. A death brings a player back in the
 * region they fell in, or in the wilderness the region nearest where they fell (worldSpawn).
 */
trait Arrivals { this: GameInstance =>
  /**
   * `connected`, the server's player for a session (its name, colour and connections), arrives as
   * character `charId`: at the hub, a life afresh; or, crossing into a zone of the MMO's world through
   * a gate (design/mmo.md, *Crossing*), standing `at` its arrival point with what they `carried` (their
   * character, health and effects, items, attack clocks, tally, quests and gold: Carried). Either way safe a moment
   * (Crossing.SafeMs): nothing strikes them until it is over or they act. Returns them as the match has them.
   */
  def arrive(connected: Player, charId: Byte, at: Position = null, carried: Carried = null): Player = {
    val id = connected.getId
    val character = if (carried != null) carried.character else charId
    val charDef = CharacterDef.get(character)
    val now = GameClock.now()
    // What they carry is theirs before anyone can see them: their items, and their attacks' clocks
    if (carried != null) {
      itemManager.clearInventory(id)
      carried.items.foreach(t => itemManager.carriedIn(id, ItemType.fromId(t)))
      handler.validator.carryIn(id, carried.clocks, now)
    }
    val player = spawnLock.synchronized {
      val spot = if (at != null) at else worldSpawn(null, id)
      val p = new Player(id, connected.getName, spot, connected.getColorRGB, charDef.maxHealth, charDef.maxHealth)
      p.setCharacterId(character)
      p.setTcpChannel(connected.getTcpChannel)
      if (connected.getUdpAddress != null) p.setUdpAddress(connected.getUdpAddress)
      if (carried != null) Carried.restore(carried, p, now)
      p.setSafeUntil(now + Crossing.SafeMs)
      registry.add(p)
      // Whoever is asleep where they arrive is among those the ticks walk at once, so the world's next pass
      // tells them of who stands in their sight with everything else there, as it always did (Mobs.stirNear)
      stirNear(spot.getX, spot.getY)
      // Their own tally, whatever this world kept of them from a visit before: what they carried, or none
      if (carried != null) killTracker.set(id, carried.kills, carried.deaths) else killTracker.set(id, 0, 0)
      p
    }
    // Whoever walks with them on an escort comes with them, beside them, before anyone sees either (Escorts), and
    // whoever walks with them for hire, every one of their party (Hires)
    escortArrives(player, carried)
    hireArrives(player, carried)
    // ...and the pets that follow them, theirs before anyone is told who they are (Pets)
    if (carried != null) petsArrive(player, carried.pets)
    val spot = player.getPosition
    journal.note(player, s"arrived in the world as ${MatchJournal.characterName(character)}, at (${spot.getX},${spot.getY})" +
      (if (carried != null) s", carrying $carried" else ""))
    // The world as it stands, as a player coming back to a match is sent it: which match, the map,
    // their own join (where they were put), everyone else, the items, traps and tiles
    val channel = connected.getTcpChannel.asInstanceOf[Channel]
    if (channel != null) handler.admit(player, channel)
    // Their quests: what they carried, or none, and their client's log made the same (Quests)
    questsArrive(player, if (carried != null) carried.quests else Nil)
    // ...and their gold, the same way (Gold)
    goldArrives(player, if (carried != null) carried.gold else 0)
    // ...and their hirelings, by the id each goes by here (Hires)
    tellHireOnArrival(player, carried)
    // ...and their pets, whatever came across with them (Pets)
    if (carried != null) tellPetsOnArrival(player)
    // ...and a tavern's pit as it stands, in a tavern (Arenas)
    arenaArrives(player)
    // ...and their party, as the central server last said (Fellows)
    partyArrives(player)
    // ...and, in an adventure's hall, how its waves stand (Waves)
    waveArrives(player)
    // and everyone else told where they are, as a match's start tells everyone
    broadcastToInstanceExcluding(new PlayerJoinPacket(outbox.nextSeq(), id, spot, player.getColorRGB, player.getName,
      player.getHealth, character, player.getTeamId), id)
    // ...and how drunk they came in, still swaying, if they had drunk anything (Taverns)
    if (carried != null) drunkArrives(player, carried.drunkMs)
    player
  }

  /**
   * Where a life in a world that doesn't end starts: arriving (`near` null), at a spawn point of
   * its hub; after a death, at one of the region the player fell in, or of the region nearest where
   * they fell. Of those, one with nobody alive within ArrivalApartCells of it, picked at random, if
   * there is one; else the one furthest from anyone. A world without regions spawns anywhere.
   */
  private[server] def worldSpawn(near: Position, self: UUID): Position = {
    val region = if (near == null) world.hub else world.nearestRegion(near.getX, near.getY)
    val candidates = spawnPointsOf(region)
    if (candidates.isEmpty) return world.getValidSpawnPoint()

    // Everyone alive who could be near one of them: in a world of thousands, most are regions
    // away. Each spawn point used to be measured against everyone in the world, a list made for
    // it: with two thousand in it, placing the dead took more of the server than its tick did
    var x0 = Int.MaxValue; var y0 = Int.MaxValue; var x1 = Int.MinValue; var y1 = Int.MinValue
    var i = 0
    while (i < candidates.length) {
      val s = candidates(i)
      x0 = Math.min(x0, s.getX); x1 = Math.max(x1, s.getX)
      y0 = Math.min(y0, s.getY); y1 = Math.max(y1, s.getY)
      i += 1
    }
    val reach = Math.ceil(Arrivals.ApartCells).toInt
    var n = 0
    // (Those awake: a mob asleep is at home in its camp, which the map keeps 45 cells from every spawn point)
    val it = registry.getAwake.iterator()
    while (it.hasNext) {
      val p = it.next()
      // (Not a town's people, who walk its streets and are no threat to an arrival: Towns)
      if (!p.isDead && !p.getId.equals(self) && !Townsfolk.is(p.getId)) {
        val at = p.getPosition
        if (at.getX >= x0 - reach && at.getX <= x1 + reach && at.getY >= y0 - reach && at.getY <= y1 + reach) {
          if (n == nearX.length) { nearX = java.util.Arrays.copyOf(nearX, n * 2); nearY = java.util.Arrays.copyOf(nearY, n * 2) }
          nearX(n) = at.getX; nearY(n) = at.getY
          n += 1
        }
      }
    }

    // One with nobody within ApartCells, picked at random among them; else the one furthest from
    // anyone (nobody that near any of them: the first)
    val apartSq = Arrivals.ApartCells * Arrivals.ApartCells
    var clear = 0
    var furthest: Position = candidates(0)
    var furthestSq = -1.0
    i = 0
    while (i < candidates.length) {
      val s = candidates(i)
      var nearestSq = Double.MaxValue
      var k = 0
      while (k < n) {
        val dx = (nearX(k) - s.getX).toDouble
        val dy = (nearY(k) - s.getY).toDouble
        val d = dx * dx + dy * dy
        if (d < nearestSq) nearestSq = d
        k += 1
      }
      if (nearestSq >= apartSq && world.isWalkable(s)) {
        // Kept at the front of the scratch, to pick from
        if (clear == open.length) open = java.util.Arrays.copyOf(open, clear * 2)
        open(clear) = s
        clear += 1
      }
      if (nearestSq > furthestSq) { furthestSq = nearestSq; furthest = s }
      i += 1
    }
    if (clear > 0) open(scala.util.Random.nextInt(clear)) else furthest
  }

  // worldSpawn's scratch: it runs under spawnLock, one placing at a time
  private var nearX = new Array[Int](64)
  private var nearY = new Array[Int](64)
  private var open = new Array[Position](64)
  // Each region's spawn points, found once (null: a world without regions, every spawn point)
  private val regionSpawns = new java.util.concurrent.ConcurrentHashMap[String, Array[Position]]()

  private def spawnPointsOf(region: Region): Array[Position] = {
    val key = if (region == null) "" else region.name
    var points = regionSpawns.get(key)
    if (points == null) {
      val inRegion = if (region == null) Nil else world.spawnPoints.filter(p => region.contains(p.getX, p.getY))
      points = (if (inRegion.nonEmpty) inRegion else world.spawnPoints).toArray
      regionSpawns.put(key, points)
    }
    points
  }
}

object Arrivals {
  /** How far from anyone alive a life in the world starts, when a spawn point that far is free. */
  val ApartCells = 12.0
}
