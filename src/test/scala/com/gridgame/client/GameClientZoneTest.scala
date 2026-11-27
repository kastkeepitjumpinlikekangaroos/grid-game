package com.gridgame.client

import com.gridgame.client.game.{ZoneChange, ZoneChangeState}
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import java.util.concurrent.atomic.AtomicInteger

/**
 * Crossing a gate from one zone of the MMO's world into the next, as the client does it (design/mmo.md,
 * *Crossing*; client/game ZoneChange, MatchConnection): the zone it leaves says so (the cut), everything
 * of that zone is forgotten and our own life kept, input held until the next zone's join echo places us;
 * nothing of the old zone taken after the cut, nor sent to it; what the next zone says before the cut
 * held for it; the next zone's inventory in place of ours; a refusal said, and the pad a wall while we
 * know it won't let us through; the zone across loaded ahead near its gate; a crossing that comes to
 * nothing gone in again at the hub; and the frame's fade through the zone's name.
 */
class GameClientZoneTest {
  // A zone of the world: 60 cells square, a gate north into the Wildwood
  private val gate = Gate("north", "wildwood", "south", padX = 20, padY = 0, padWidth = 7, padHeight = 6, arriveX = 23, arriveY = 10)
  private val zoneMap: WorldData = {
    val base = WorldData.createEmpty(60, 60)
    new WorldData("The Citadel", 60, 60, base.tiles, base.spawnPoints, "sky",
      Seq(Region("The Citadel", "sky", 30, 30, 20, hub = true)), Seq(gate))
  }
  private val t = new TestClient(zoneMap)
  private val c = t.client
  private val other = UUID.randomUUID()
  // The two zone servers' connections, as the client names them
  private val zoneA = new Object
  private val zoneB = new Object
  private var seq = 50000

  private def nextSeq(): Int = { seq += 1; seq }

  /** In the world, in the hub's zone, at (23, 10), our connection to it `zoneA`. */
  private def inTheWorld(): Unit = {
    c.joinMmo()
    t.lobby(LobbyAction.JOINED, lobbyId = 40, status = 1)
    t.startMatch(spawn = (gate.arriveX, gate.arriveY))
    c.inZoneOn(zoneA)
    t.clearSent()
  }

  private def crossing(word: Byte = CrossingWord.GOING, zone: String = "wildwood"): GameEventPacket =
    new GameEventPacket(nextSeq(), t.id, GameEvent.CROSSING, 40.toShort, 0, 0.toShort, 0.toShort, null, word,
      0.toShort, 0.toShort, WorldRegistry.mmoZoneIndex(zone).toByte)

  /** `p` heard on connection `conn`, and the packet thread's queue played. */
  private def heard(conn: AnyRef, p: Packet): Unit = { c.heardFromServer(conn, p); c.processQueued() }

  private def ownJoin(x: Int, y: Int, health: Int): Packet =
    new PlayerJoinPacket(nextSeq(), t.id, Packet.getCurrentTimestamp, new Position(x, y), 0xFF00AA00, "me", health,
      c.selectedCharacterId, 0.toByte)

  @Test def theCutForgetsTheZoneAndKeepsOurOwnLife(): Unit = {
    inTheWorld()
    // What there is: someone else, an item lying there, a trap, ours and theirs tallies, a kill of ours
    // in the feed and a run of one; our inventory, our health, a slow on us, Q cast, R's minute running
    t.join(other, 25, 12)
    t.item(ItemAction.SPAWN, 7, ItemType.Heart, x = 25, y = 14)
    t.trap(TrapAction.SPAWN, 9, who = other, x = 22, y = 14)
    t.gameEvent(GameEvent.KILL, who = t.id, target = other, kills = 2, deaths = 1)
    t.item(ItemAction.INVENTORY, 31, ItemType.Gem)
    t.item(ItemAction.INVENTORY, 32, ItemType.Shield)
    t.update(t.id, gate.arriveX, gate.arriveY, health = 70, flags = 0x80, slowPercent = 50, slowedMs = 4000)
    assertTrue(c.shootAbility(0))
    val qLeft = c.getQCooldownRemaining
    val rLeft = c.getResetCooldownRemaining
    assertEquals(1, c.getPlayers.size)
    assertEquals(1, c.getItems.size)
    assertTrue(c.killsOf(other) == 0 && c.deathsOf(other) == 1)

    heard(zoneA, crossing())
    val z = c.zoneChange
    assertNotNull("crossing", z)
    assertEquals("wildwood", z.zone)
    assertEquals("The Wildwood", z.title)
    // The last zone's: gone
    assertTrue("nobody", c.getPlayers.isEmpty)
    assertTrue("nothing on the ground", c.getItems.isEmpty)
    assertTrue("no trap", c.getTraps.isEmpty)
    assertEquals("their tallies", 0, c.deathsOf(other))
    assertFalse("no world told by range until the next says", c.toldByRange)
    // Ours: kept
    assertEquals(1, c.getItemCount(ItemType.Gem.id))
    assertEquals(1, c.getItemCount(ItemType.Shield.id))
    assertEquals(70, c.getLocalHealth)
    assertTrue("still slowed", c.isSlowed)
    assertTrue("Q still cooling down", c.getQCooldownRemaining > 0 && c.getQCooldownRemaining <= qLeft)
    assertEquals("R's minute runs on", rLeft, c.getResetCooldownRemaining, 0.2)
    assertEquals("our tally", 2, c.killsOf(t.id))
    assertEquals(1, c.killFeed.size)
    assertEquals("our run", 1, c.killStreak)
    // Held: nothing walks, fires, casts or is used, and nothing is sent
    assertTrue(c.inNeitherZone)
    assertFalse(c.isPlaced)
    assertTrue(c.attacksLocked)
    t.clearSent()
    val before = c.getLocalPosition
    c.movePlayer(0, -1)
    c.pressPrimary()
    c.releasePrimary()
    c.useItem(ItemType.Gem.id)
    assertEquals(before, c.getLocalPosition)
    assertTrue(s"nothing sent: ${t.sent.map(_.getType)}", t.sent.isEmpty)
    assertEquals(1, c.getItemCount(ItemType.Gem.id))
  }

  @Test def nothingOfTheZoneLeftIsTakenAfterTheCutNorSentToIt(): Unit = {
    inTheWorld()
    heard(zoneA, crossing())
    // The zone left, after its cut: someone it says is there, their update, a chat line
    heard(zoneA, new PlayerJoinPacket(nextSeq(), other, Packet.getCurrentTimestamp, new Position(25, 12), 0xFF00AA00, "them", 100, 0.toByte, 0.toByte))
    heard(zoneA, new PlayerUpdatePacket(nextSeq(), other, 0, new Position(25, 13), 0xFF00AA00, 100, 0, 0, 0.toByte, 0.toByte,
      0, 0, 0, 0, 0, 0, 0, 0, 0, 0))
    heard(new Object, new PlayerJoinPacket(nextSeq(), other, Packet.getCurrentTimestamp, new Position(25, 12), 0xFF00AA00, "x", 100, 0.toByte, 0.toByte))
    assertTrue("nothing of it taken", c.getPlayers.isEmpty && c.findPlayer(other) == null)
    // Nothing about the zone goes anywhere between the two
    t.clearSent()
    c.sendChatMessage("anyone there?", ChatScope.GAME)
    assertTrue(t.sent.isEmpty)

    // The next zone lets us in: its connection is the zone's now, and what it says is taken
    c.arrivingOn(zoneB)
    heard(zoneB, new AuthResponsePacket(nextSeq(), true, t.id, "Joined the world"))
    assertTrue(c.isZoneConnection(zoneB))
    heard(zoneB, new WorldInfoPacket(nextSeq(), WorldRegistry.mmoZoneFile("wildwood")))
    heard(zoneB, ownJoin(156, 319, 70))
    assertTrue(c.isPlaced)
    heard(zoneB, new PlayerJoinPacket(nextSeq(), other, Packet.getCurrentTimestamp, new Position(158, 317), 0xFF00AA00, "them", 100, 0.toByte, 0.toByte))
    assertTrue("the next zone's", c.getPlayers.containsKey(other))
    // ...and the old one's nothing at all
    val stale = UUID.randomUUID()
    heard(zoneA, new PlayerJoinPacket(nextSeq(), stale, Packet.getCurrentTimestamp, new Position(5, 5), 0xFF00AA00, "old", 100, 0.toByte, 0.toByte))
    assertNull(c.findPlayer(stale))
  }

  @Test def whatTheNextZoneSaysBeforeTheCutWaitsForIt(): Unit = {
    inTheWorld()
    t.join(other, 25, 12)
    // The next zone's connection logs in, and its world arrives, before the zone we are in has said we
    // are crossing (another connection, another way across the network)
    c.arrivingOn(zoneB)
    heard(zoneB, new AuthResponsePacket(nextSeq(), true, t.id, "Joined the world"))
    heard(zoneB, ownJoin(156, 319, 88))
    assertTrue("still in the zone we are in", c.isZoneConnection(zoneA))
    assertEquals("nothing of the next taken yet", (gate.arriveX, gate.arriveY), t.at)
    assertTrue(c.getPlayers.containsKey(other))
    // The cut: the last zone forgotten, then the next's taken
    heard(zoneA, crossing())
    assertTrue(c.isZoneConnection(zoneB))
    assertFalse(c.getPlayers.containsKey(other))
    assertTrue(c.isPlaced)
    assertEquals((156, 319), t.at)
    assertEquals(88, c.getLocalHealth)
  }

  @Test def theJoinEchoInTheNextZonePlacesUsAndItsInventoryIsOurs(): Unit = {
    inTheWorld()
    t.item(ItemAction.INVENTORY, 31, ItemType.Gem)
    t.item(ItemAction.INVENTORY, 32, ItemType.Gem)
    val crossed = new java.util.concurrent.atomic.AtomicReference[(String, Double)]()
    c.crossedListener = (zone, ms) => crossed.set((zone, ms))
    heard(zoneA, crossing())
    Thread.sleep(30)
    c.arrivingOn(zoneB)
    heard(zoneB, new AuthResponsePacket(nextSeq(), true, t.id, "Joined the world"))
    heard(zoneB, ownJoin(156, 319, 64))
    // Placed: where we stand, our health, input back, the crossing timed
    assertTrue(c.isPlaced)
    assertFalse(c.inNeitherZone)
    assertFalse(c.attacksLocked)
    assertEquals((156, 319), t.at)
    assertEquals(64, c.getLocalHealth)
    assertTrue(c.zoneChange.placedNs != 0L)
    assertEquals("wildwood", crossed.get._1)
    assertTrue(s"${crossed.get._2}ms in neither zone", crossed.get._2 >= 25 && crossed.get._2 < 5000)
    // What we carry is what it sends: ours went with the join echo, its numbers in their place
    assertEquals(0, c.getItemCount(ItemType.Gem.id))
    heard(zoneB, new ItemPacket(nextSeq(), t.id, 0, 0, ItemType.Gem.id, 3, ItemAction.INVENTORY))
    heard(zoneB, new ItemPacket(nextSeq(), t.id, 0, 0, ItemType.Gem.id, 4, ItemAction.INVENTORY))
    assertEquals(2, c.getItemCount(ItemType.Gem.id))
    // And we walk there
    t.clearSent()
    c.setWorld(zoneMap)
    c.movePlayer(0, 1)
    assertEquals(1, t.sentUpdates.size)
  }

  @Test def aRefusalIsSaidAndThePadIsAWallWhileWeKnowItWontLetUsThrough(): Unit = {
    inTheWorld()
    // By the pad's edge (one step off it)
    t.update(t.id, 23, 6, serverMoves = 1)
    assertEquals((23, 6), t.at)
    // Hurt just now: a fight, and the pad a wall to us, the HUD saying why
    t.update(t.id, 23, 6, health = 60, serverMoves = 1)
    t.clearSent()
    c.movePlayer(0, -1)
    assertEquals("not onto the pad", (23, 6), t.at)
    assertTrue(t.sentUpdates.isEmpty)
    assertEquals(CrossingWord.IN_A_FIGHT, c.crossingNotice.word)
    // Three seconds on (as our clock has it), it lets us step onto it
    c.lastFoughtAt = System.currentTimeMillis() - Crossing.FightMs
    c.movePlayer(0, -1)
    assertEquals((23, 5), t.at)
    assertEquals(1, t.sentUpdates.size)
    // The server refuses (the Wildwood full), and puts us back: said, and a wall a while
    t.update(t.id, 23, 6, serverMoves = 2)
    heard(zoneA, crossing(CrossingWord.FULL))
    assertEquals(CrossingWord.FULL, c.crossingNotice.word)
    assertEquals("wildwood", c.crossingNotice.zone)
    assertEquals("The Wildwood is full", c.crossingNotice.text)
    assertNull("not crossing", c.zoneChange)
    assertTrue(c.isPlaced)
    t.clearSent()
    c.movePlayer(0, -1)
    assertEquals((23, 6), t.at)
    assertTrue(t.sentUpdates.isEmpty)
    // Along the pad's edge is ground like any other
    c.movePlayer(1, 0)
    assertEquals((24, 6), t.at)
  }

  @Test def theZoneAcrossIsLoadedAheadOnceWeAreNearItsGate(): Unit = {
    inTheWorld()
    val loads = new AtomicInteger()
    val wildwood = WorldData.createEmpty(30, 30)
    c.zoneMapLoader = file => { loads.incrementAndGet(); assertEquals(WorldRegistry.mmoZoneFile("wildwood"), file); wildwood }
    // Far from it: nothing
    t.update(t.id, 23, 55, serverMoves = 1)
    c.movePlayer(0, -1)
    assertFalse(c.loadingAheadOf(WorldRegistry.mmoZoneFile("wildwood")))
    // Within forty cells of its pad: once, on a thread of its own
    t.update(t.id, 23, 46, serverMoves = 2)
    c.movePlayer(0, -1)
    c.movePlayer(0, -1)
    assertTrue(c.loadingAheadOf(WorldRegistry.mmoZoneFile("wildwood")))
    assertSame("taken as its WORLD_INFO comes", wildwood, c.preloadedWorld(WorldRegistry.mmoZoneFile("wildwood")))
    assertEquals(1, loads.get)
    assertNull("once", c.preloadedWorld(WorldRegistry.mmoZoneFile("wildwood")))
  }

  @Test def aCrossingThatComesToNothingGoesInAgainAtTheHub(): Unit = {
    inTheWorld()
    c.crossingTimeoutMs = 150L
    heard(zoneA, crossing())
    t.clearSent()
    // Nothing comes of it in time
    val deadline = System.currentTimeMillis() + 3000
    while (t.sentLobbyActions.isEmpty && System.currentTimeMillis() < deadline) Thread.sleep(10)
    assertEquals("asked to go in again", Seq(LobbyAction.MMO_JOIN), t.sentLobbyActions.map(_.getAction))
    // In again, at the hub, the chat saying why
    t.startMatch(spawn = (30, 30))
    assertNull(c.zoneChange)
    val lines = c.chatMessages.toArray.toSeq.map(_.asInstanceOf[Array[AnyRef]](2).asInstanceOf[String])
    assertEquals(Seq("The way through the gate failed: back at the hub"), lines)
  }

  @Test def aKillMadeInAZoneWeLeftIsNamedByWhomTheyPlayed(): Unit = {
    inTheWorld()
    heard(zoneA, crossing())
    c.arrivingOn(zoneB)
    heard(zoneB, new AuthResponsePacket(nextSeq(), true, t.id, "Joined the world"))
    heard(zoneB, ownJoin(156, 319, 100))
    // A shot we left behind killed someone there: its KILL names who they played (rank: the character + 1)
    val victim = UUID.randomUUID()
    heard(zoneB, new GameEventPacket(nextSeq(), t.id, GameEvent.KILL, 40.toShort, 0, 1.toShort, 0.toShort, victim,
      (CharacterId.Vampire.id + 1).toByte, 0.toShort, 0.toShort))
    assertEquals(1, c.killCount)
    val entry = c.killFeed.get(c.killFeed.size - 1)
    assertTrue(entry.byUs)
    assertEquals(com.gridgame.client.i18n.I18n.characterName(CharacterDef.get(CharacterId.Vampire.id)), entry.victimName)
    assertEquals(CharacterId.Vampire.id, entry.victimCharacter)
  }

  @Test def throughABuildingsDoorTheCutNamesItsInside(): Unit = {
    // design/mmo.md, *Buildings*: a door is a gate, and the CROSSING names the inside by its number,
    // which comes after the nine zones'
    inTheWorld()
    t.join(other, 25, 12)
    heard(zoneA, crossing(zone = "citadel_tavern"))
    assertTrue(c.inNeitherZone)
    assertEquals("citadel_tavern", c.zoneChange.zone)
    assertEquals("faded through the building's own name", "The Crown and Tankard", c.zoneChange.title)
    assertTrue("the town left behind", c.getPlayers.isEmpty)
    // Every building's inside is called by its own name through the fade
    assertEquals("The Sandstone Treasury", new ZoneChangeState("dunes_bank", 0L).title)
  }

  @Test def theFrameFadesThroughTheZonesName(): Unit = {
    val ms = 1000000L
    val z = new ZoneChangeState("tundra", 0L)
    assertEquals("The Tundra", z.title)
    assertEquals(0f, z.darkness(0L), 0.001f)
    assertEquals("dark in", 0.5f, z.darkness(80 * ms), 0.01f)
    assertEquals(1f, z.darkness(160 * ms), 0.001f)
    assertEquals("held while in neither zone", 1f, z.darkness(5000 * ms), 0.001f)
    assertEquals(1f, z.titleAlpha(5000 * ms), 0.001f)
    assertFalse(z.done(5000 * ms))
    // Placed: light again over FadeInMs, the name a moment longer
    z.placedNs = 6000 * ms
    assertEquals(1f, z.darkness(6000 * ms), 0.001f)
    assertEquals(0.5f, z.darkness((6000 + 225) * ms), 0.01f)
    assertEquals(0f, z.darkness((6000 + 450) * ms), 0.001f)
    assertEquals("the name held", 1f, z.titleAlpha((6000 + 450) * ms), 0.001f)
    assertEquals(0f, z.titleAlpha((6000 + 500 + 450) * ms), 0.001f)
    assertTrue(z.done((6000 + 1000) * ms))
    // A crossing quicker than the dark: wholly dark from the moment the next zone's world is set (never
    // that zone drawn half dark), then light from when the dark would have been whole
    val quick = new ZoneChangeState("dunes", 0L)
    assertEquals(0.125f, quick.darkness(20 * ms), 0.01f)
    quick.switchedNs = 30 * ms
    assertEquals("the next zone's world set", 1f, quick.darkness(30 * ms), 0.001f)
    quick.placedNs = 40 * ms
    assertEquals(1f, quick.darkness(40 * ms), 0.001f)
    assertEquals(1f, quick.darkness(160 * ms), 0.001f)
    assertEquals(0.5f, quick.darkness((160 + 225) * ms), 0.01f)
    assertEquals(0f, quick.darkness((160 + 450) * ms), 0.001f)
    // The next zone's world given to the client, a crossing under way, is that moment
    inTheWorld()
    heard(zoneA, crossing())
    assertEquals(0L, c.zoneChange.switchedNs)
    assertEquals(0f, c.zoneChange.darkness(c.zoneChange.startedNs), 0.001f)
    c.setWorld(WorldData.createEmpty(50, 50))
    assertTrue(c.zoneChange.switchedNs != 0L)
    assertEquals(1f, c.zoneChange.darkness(c.zoneChange.startedNs), 0.001f)
    // A refusal's words, for the HUD
    assertEquals("No way through a gate in a fight", new ZoneChange.Notice(CrossingWord.IN_A_FIGHT, "dunes", 0L).text)
    assertEquals("No server has room to open The Dunes", new ZoneChange.Notice(CrossingWord.NO_ROOM, "dunes", 0L).text)
  }
}
