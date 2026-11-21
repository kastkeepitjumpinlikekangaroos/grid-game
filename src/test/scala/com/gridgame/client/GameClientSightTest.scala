package com.gridgame.client

import com.gridgame.common.GameClock
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import org.junit.After
import org.junit.Assert._
import org.junit.Test

import java.util.UUID

/**
 * A world told by range as the client keeps it (design/mmo.md, *Told only what is near*;
 * client/game `InSight`): the server's word on which sight cell it has us in, and what that makes us
 * forget; who is in sight being exactly who the renderer is given; a join saying who someone is,
 * again and again, and changing nothing else; players going out of sight by the server's word, by
 * our own cell moving and by silence, and coming back as themselves with the next newer word;
 * leavers; and items, traps and fences forgotten with the cell that showed them.
 */
class GameClientSightTest {
  private val t = new TestClient(WorldData.createEmpty(600, 600))
  private val c = t.client
  private val clock = new GameClock.Manual()
  GameClock.use(clock)
  @After def systemClock(): Unit = GameClock.useSystem()

  private val ann = UUID.randomUUID()
  private val bob = UUID.randomUUID()

  /** In the world at (300, 300), the server having said so. */
  private def inTheWorld(): Unit = {
    c.joinMmo()
    t.startMatch(spawn = (300, 300))
    t.sight(300, 300)
  }
  private def inSight: Set[UUID] = { val s = Set.newBuilder[UUID]; c.getPlayers.keySet().forEach(id => s += id); s.result() }

  @Test def aMatchTellsEveryoneEverything(): Unit = {
    // No word of a sight cell: a match, where a join is a join and nobody is ever out of sight
    t.startMatch(spawn = (10, 10), others = Seq(ann -> (500, 500)))
    assertFalse(c.toldByRange)
    assertEquals(Sight.Nowhere, c.getSightCell)
    assertTrue("everywhere is in sight", c.inSight(599, 0))
    clock.advance(60000)
    t.update(bob, 400, 400)
    assertEquals("nobody goes for being far or silent", Set(ann, bob), inSight)
  }

  @Test def theServersWordOnOurCellMakesItAWorldToldByRange(): Unit = {
    c.joinMmo()
    t.startMatch(spawn = (300, 300))
    assertFalse("not before the server says", c.toldByRange)
    t.sight(300, 300)
    assertTrue(c.toldByRange)
    assertEquals(Sight.cellOf(300, 300), c.getSightCell)
    assertTrue(c.inSight(310, 290))
    assertFalse(c.inSight(100, 100))
    // ...until we are back in the lobby browser
    c.returnToLobbyBrowser()
    assertFalse(c.toldByRange)
  }

  @Test def aJoinSaysWhoSomeoneIsAndShowsThem(): Unit = {
    inTheWorld()
    t.who(ann, 310, 300, name = "Ann", charId = CharacterId.Vampire.id, health = 80, kills = 7, deaths = 2)
    val p = c.getPlayers.get(ann)
    assertNotNull("in sight", p)
    assertEquals("Ann", p.getName)
    assertEquals(CharacterId.Vampire.id, p.getCharacterId)
    assertEquals((310, 300), (p.getPosition.getX, p.getPosition.getY))
    assertEquals(80, p.getHealth)
    assertEquals("their kills, as the server counts them", 7, c.killsOf(ann))
    assertEquals(2, c.deathsOf(ann))
  }

  @Test def saidAgainAJoinChangesNothingButWhoTheyAre(): Unit = {
    inTheWorld()
    t.who(ann, 310, 300, name = "Ann", charId = CharacterId.Vampire.id)
    t.update(ann, 312, 300, health = 55, flags = 0x10) // burning, walked on
    val before = c.getPlayers.get(ann)
    t.who(ann, 312, 300, name = "Ann", charId = CharacterId.Vampire.id, health = 55, kills = 3)
    val after = c.getPlayers.get(ann)
    assertSame("the same player, not a new one in their place", before, after)
    assertTrue("still burning", after.isBurning)
    assertEquals(55, after.getHealth)
    assertEquals(3, c.killsOf(ann))
    assertTrue("no blink drawn for it", c.getTeleportAnimations.isEmpty)
  }

  @Test def anUpdateBeforeTheirJoinShowsThemAndTheJoinNamesThem(): Unit = {
    // The join comes in the same datagram, or the next: either may be lost, and both come again
    inTheWorld()
    t.update(ann, 310, 300, charId = CharacterId.Gladiator.id)
    assertEquals(Set(ann), inSight)
    assertEquals("as the character they play", CharacterId.Gladiator.id, c.getPlayers.get(ann).getCharacterId)
    t.who(ann, 310, 300, name = "Ann", charId = CharacterId.Gladiator.id)
    assertEquals("Ann", c.getPlayers.get(ann).getName)
  }

  @Test def aStepMovesSomeoneInSightAndChangesNothingElse(): Unit = {
    inTheWorld()
    t.who(ann, 310, 300, name = "Ann", charId = CharacterId.Vampire.id)
    t.state(ann, alias = 7, x = 310, y = 300, health = 64)
    t.step(7, 311, 300)
    val p = c.getPlayers.get(ann)
    assertEquals((311, 300), (p.getPosition.getX, p.getPosition.getY))
    assertEquals("her health as her state said", 64, p.getHealth)
    assertEquals("turned the way she stepped", Direction.Right, p.getDirection)
    assertTrue("a step is no blink", c.getTeleportAnimations.isEmpty)
    // One that a newer word overtook says nothing
    val stale = t.peekSeq
    t.state(ann, alias = 7, x = 315, y = 300, health = 64, seq = stale + 1)
    t.step(7, 312, 300, seq = stale)
    assertEquals(315, c.getPlayers.get(ann).getPosition.getX)
    // A jump no step makes is still drawn as a blink, told this way or whole
    t.step(7, 330, 300)
    assertEquals(1, c.getTeleportAnimations.size())
  }

  @Test def aStepWeCannotPlaceIsDropped(): Unit = {
    inTheWorld()
    // About a number nobody has been named by: the state that names them was lost, and comes again
    t.step(9, 311, 300)
    assertTrue(inSight.isEmpty)
    // Named, a step counts as word of them: they aren't taken for gone while they walk
    t.state(ann, alias = 9, x = 310, y = 300)
    var waited = 0
    while (waited < 2 * Sight.SilentMs) {
      clock.advance(500); waited += 500
      t.step(9, 310 + (waited / 500) % 2, 300)
    }
    assertEquals(Set(ann), inSight)
    // Nothing of ourselves is taken from one
    t.state(t.id, alias = 3, x = 300, y = 300)
    t.step(3, 280, 280)
    assertEquals((300, 300), t.at)
  }

  @Test def aStepBringsBackSomeoneWeHaveMet(): Unit = {
    // Out of our sight by our own cell's move, their state lost on the way back in: their steps
    // show them all the same, with nothing on them, since only then is a step told as a step
    inTheWorld()
    t.who(ann, 340, 300, name = "Ann", charId = CharacterId.Vampire.id)
    t.state(ann, alias = 5, x = 340, y = 300, health = 30, flags = 0x10)
    assertTrue(c.getPlayers.get(ann).isBurning)
    t.gameEvent(GameEvent.OUT_OF_SIGHT, who = ann)
    assertTrue(inSight.isEmpty)
    t.step(5, 335, 300)
    val p = c.getPlayers.get(ann)
    assertNotNull("back in sight", p)
    assertEquals("Ann", p.getName)
    assertEquals((335, 300), (p.getPosition.getX, p.getPosition.getY))
    assertFalse("nothing on her", p.isBurning)
    assertTrue(c.getTeleportAnimations.isEmpty)
    // Someone never met stays unseen until their state comes
    t.gameEvent(GameEvent.OUT_OF_SIGHT, who = bob)
    t.step(6, 320, 300)
    assertEquals(Set(ann), inSight)
  }

  @Test def theServersWordTakesSomeoneOutOfSightAndANewerOneBringsThemBack(): Unit = {
    inTheWorld()
    t.who(ann, 340, 300, name = "Ann", charId = CharacterId.Vampire.id)
    val stale = t.peekSeq
    t.update(ann, 341, 300)
    t.update(ann, 342, 300)
    t.gameEvent(GameEvent.OUT_OF_SIGHT, who = ann)
    assertTrue("off the screen", inSight.isEmpty)
    assertEquals("still someone we have met", "Ann", c.findPlayer(ann).getName)
    // A datagram that overtook it says nothing new: she is not stood back up where she was
    t.update(ann, 341, 300, seq = stale)
    assertTrue(inSight.isEmpty)

    // She walks back in from somewhere else: there at once, herself, with no blink and no death drawn
    c.getTeleportAnimations.clear()
    t.update(ann, 330, 310, health = 40)
    assertEquals(Set(ann), inSight)
    val p = c.getPlayers.get(ann)
    assertEquals("Ann", p.getName)
    assertEquals(CharacterId.Vampire.id, p.getCharacterId)
    assertEquals((330, 310), (p.getPosition.getX, p.getPosition.getY))
    assertEquals(40, p.getHealth)
    assertTrue("not a teleport", c.getTeleportAnimations.isEmpty)
    assertTrue(c.getDeathAnimations.isEmpty)
  }

  @Test def someoneWhoDiedOutOfSightComesBackDeadWithoutDyingAgain(): Unit = {
    inTheWorld()
    t.who(ann, 340, 300)
    t.gameEvent(GameEvent.OUT_OF_SIGHT, who = ann)
    t.update(ann, 335, 300, health = 0)
    assertTrue(c.getPlayers.get(ann).isDead)
    assertTrue("no death drawn where we first see the body", c.getDeathAnimations.isEmpty)
  }

  @Test def ourOwnCellMovingTakesOutOfSightWhoeverItNoLongerReaches(): Unit = {
    inTheWorld()
    t.who(ann, 250, 300)   // behind us as we go east
    t.who(bob, 340, 300)   // ahead
    assertEquals(Set(ann, bob), inSight)
    t.sight(350, 300)
    assertEquals(Sight.cellOf(350, 300), c.getSightCell)
    assertFalse(Sight.sees(c.getSightCell, Sight.cellOf(250, 300)))
    assertEquals("only who the new cell reaches", Set(bob), inSight)
    assertNotNull("Ann is remembered", c.findPlayer(ann))
  }

  @Test def silenceTakesSomeoneOutOfSight(): Unit = {
    // Their going is said by datagram, and may be lost. Everyone in sight is said again every
    // SayAgainMs, so someone nothing is heard of for SilentMs is gone
    inTheWorld()
    t.who(ann, 310, 300)
    t.who(bob, 315, 300)
    var waited = 0
    while (waited < Sight.SilentMs + 1000) {
      clock.advance(500)
      waited += 500
      t.update(bob, 315, 300) // Bob is still said
      if (waited <= Sight.SilentMs) assertEquals(s"after ${waited}ms", Set(ann, bob), inSight)
    }
    assertEquals("Ann, of whom nothing came, is out of sight", Set(bob), inSight)
    assertNotNull(c.findPlayer(ann))
    // ...and the dead stay for as long as the server goes on saying them
    t.update(bob, 315, 300, health = 0)
    for (_ <- 0 until 6) { clock.advance(Sight.SayAgainMs); t.update(bob, 315, 300, health = 0) }
    assertEquals(Set(bob), inSight)
  }

  @Test def aLeaverIsGoneAndNothingOlderBringsThemBack(): Unit = {
    inTheWorld()
    t.who(ann, 310, 300, name = "Ann")
    val before = t.peekSeq
    t.update(ann, 311, 300)
    t.update(ann, 312, 300)
    t.leave(ann)
    assertTrue(inSight.isEmpty)
    assertNull("forgotten", c.findPlayer(ann))
    t.update(ann, 311, 300, seq = before)
    t.who(ann, 311, 300, name = "Ann", seq = before + 1)
    assertTrue("an update and a join from before they left", inSight.isEmpty)
    // Back in the world later, they are shown again
    t.who(ann, 305, 300, name = "Ann")
    assertEquals(Set(ann), inSight)
    // ...and a leave that the join overtook takes nobody away
    val p = c.getPlayers.get(ann)
    t.leave(ann, seq = before + 2)
    assertSame(p, c.getPlayers.get(ann))
  }

  @Test def whatLiesOutOfSightIsForgottenAsOurCellMoves(): Unit = {
    inTheWorld()
    t.item(ItemAction.SPAWN, 1, ItemType.Heart, who = new UUID(0, 0), x = 250, y = 300)
    t.item(ItemAction.SPAWN, 2, ItemType.Heart, who = new UUID(0, 0), x = 340, y = 300)
    t.trap(TrapAction.SPAWN, 11, who = ann, x = 250, y = 305)
    t.trap(TrapAction.SPAWN, 12, who = ann, x = 340, y = 305)
    t.trap(TrapAction.SPAWN, 13, who = t.id, x = 250, y = 295) // ours
    t.sight(350, 300)
    assertFalse("the item behind us", c.getItems.containsKey(1))
    assertTrue("the one ahead", c.getItems.containsKey(2))
    assertFalse(c.getTraps.containsKey(11))
    assertTrue(c.getTraps.containsKey(12))
    assertTrue("our own trap, wherever it lies: the server tells us of its end", c.getTraps.containsKey(13))
    assertEquals(1, c.myTrapCount)
    // Said again as it comes back into sight, it is there again
    t.sight(300, 300)
    t.item(ItemAction.SPAWN, 1, ItemType.Heart, who = new UUID(0, 0), x = 250, y = 300)
    assertTrue(c.getItems.containsKey(1))
  }

  @Test def aFenceOutOfSightIsTakenDownUntilTheServerSaysItAgain(): Unit = {
    inTheWorld()
    val world = c.getWorld
    val was = world.getTile(250, 300)
    val ahead = world.getTile(340, 300)
    t.receive(new TileUpdatePacket(5000, ann, 250, 300, Tile.Fence.id))
    t.receive(new TileUpdatePacket(5001, ann, 340, 300, Tile.Fence.id))
    assertEquals(Tile.Fence, world.getTile(250, 300))
    t.sight(350, 300)
    assertEquals("out of sight, what stood there before: it may come down unseen", was, world.getTile(250, 300))
    assertEquals("in sight, still up", Tile.Fence, world.getTile(340, 300))
    // Leaving the world puts back the rest: the world's map may be kept for the next visit
    c.returnToLobbyBrowser()
    assertEquals(ahead, world.getTile(340, 300))
  }

  @Test def theKillFeedNamesSomeoneOutOfSight(): Unit = {
    inTheWorld()
    t.who(ann, 340, 300, name = "Ann", charId = CharacterId.Vampire.id)
    t.gameEvent(GameEvent.OUT_OF_SIGHT, who = ann)
    // She kills us from out of sight (a burn's last bite): the feed and the death screen know her
    t.gameEvent(GameEvent.KILL, who = ann, target = t.id, kills = 4, deaths = 1, spawn = (300, 300))
    assertTrue(c.getIsDead)
    assertEquals(CharacterId.Vampire.id, c.lastKillerCharacter)
    val entry = c.killFeed.get(c.killFeed.size() - 1)
    assertEquals(CharacterId.Vampire.id, entry.killerCharacter)
  }

  @Test def aNewWorldRemembersNothingOfTheLast(): Unit = {
    inTheWorld()
    t.who(ann, 310, 300)
    t.who(bob, 340, 300)
    t.gameEvent(GameEvent.OUT_OF_SIGHT, who = bob)
    c.returnToLobbyBrowser()
    assertNull(c.findPlayer(ann))
    assertNull(c.findPlayer(bob))
    c.joinMmo()
    t.startMatch(spawn = (100, 100))
    assertFalse("until the server says where it has us", c.toldByRange)
    assertTrue(inSight.isEmpty)
  }
}
