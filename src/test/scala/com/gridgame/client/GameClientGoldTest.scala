package com.gridgame.client

import com.gridgame.client.audio.AudioManager
import com.gridgame.client.game.{Gold, GoldLog}
import com.gridgame.client.input.GLKeyboardHandler
import com.gridgame.client.render.{MatchMenu, QuestPanel}
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import org.junit.Assert._
import org.junit.{After, Test}
import org.lwjgl.glfw.GLFW._

import java.util.UUID
import scala.collection.mutable

/**
 * The MMO's gold as the client keeps it (design/mmo.md, *Gold*, *The chest*; client/game `Gold`), and
 * the key that opens the zone's chest, through the real keyboard handler (headless): our purse is
 * what our zone's server says and nothing else, each gain kept for the renderer and heard, a purse
 * only told again taken quietly, emptied when we die and the HUD saying what we dropped; gold lies on
 * the ground in our sight while the server says so, gone when anyone takes it, each going kept for
 * the renderer; the chest is in our sight while the server says so, with its guards'
 * count, gone when it is opened or out of our sight; F opens the one we stand by, asking the zone's
 * server and changing nothing here, says why not while it is guarded, and talks instead when someone
 * is there to talk to; a refusal the player can mend is said; our gold survives a gate, the chest
 * doesn't, and neither a new match.
 */
class GameClientGoldTest {
  private val gate = Gate("north", "wildwood", "south", padX = 20, padY = 0, padWidth = 7, padHeight = 6, arriveX = 23, arriveY = 10)
  private val giver = Npc("aldric", 30, 30)
  private val zone: WorldData = {
    val base = WorldData.createEmpty(300, 300)
    new WorldData("The Citadel", 300, 300, base.tiles, base.spawnPoints, "sky",
      Seq(Region("The Citadel", "sky", 30, 30, 20, hub = true)), Seq(gate), null, Nil, Seq(giver))
  }
  private val t = new TestClient(zone)
  private val c = t.client
  private val menu = new MatchMenu()
  private val panel = new QuestPanel(c.questLog)
  private val keys = new GLKeyboardHandler(c, menu, panel)
  private var seq = 80000
  private val heard = mutable.Buffer[String]()
  AudioManager.heardBy = name => heard.synchronized(heard += name)

  @After def quiet(): Unit = AudioManager.heardBy = null

  private def nextSeq(): Int = { seq += 1; seq }
  // Where the chest stands, out of the giver's reach
  private val Cx = 120
  private val Cy = 90

  /** In the world, in the hub's zone, standing at (x, y). */
  private def inTheWorld(x: Int = Cx + 2, y: Int = Cy + 1): Unit = {
    c.joinMmo()
    t.lobby(LobbyAction.JOINED, lobbyId = 40, status = 1)
    t.startMatch(spawn = (x, y))
    t.clearSent()
    heard.clear()
  }

  private def purse(total: Int, earned: Int, source: Byte, at: (Int, Int) = (Cx, Cy), who: UUID = t.id): Unit =
    t.receive(GoldPacket.purse(nextSeq(), who, total, earned, source, at._1, at._2))
  private def chestStands(id: Int = 1, guards: Int = 0, at: (Int, Int) = (Cx, Cy)): Unit =
    t.receive(GoldPacket.chest(nextSeq(), id, at._1, at._2, guards))
  private def asked: Seq[Int] = t.sent.collect { case g: GoldPacket if g.getAction == GoldAction.OPEN => g.getChest }
  private def press(key: Int): Unit = keys.invoke(0L, key, 0, GLFW_PRESS, 0)
  private var moves = 0
  /** The server putting us on (x, y): a server move, one more than the last. */
  private def standAt(x: Int, y: Int): Unit = {
    moves += 1
    t.receive(new PlayerUpdatePacket(nextSeq(), t.id, Packet.getCurrentTimestamp, new Position(x, y), 0xFF00AA00,
      characterId = c.selectedCharacterId, serverMoves = moves))
  }

  // ── The purse ──

  @Test def ourGoldIsWhatTheZonesServerSays(): Unit = {
    inTheWorld()
    assertEquals(0, c.gold)
    // Arriving: what we have, earned nothing, taken quietly
    purse(120, 0, GoldSource.SYNC)
    assertEquals(120, c.gold)
    assertEquals("nothing to show rising", 0L, c.goldLog.heard)
    assertEquals("nor to hear", Nil, heard.toList)
    // Picked up off the ground, where it lay
    purse(127, 7, GoldSource.GROUND, at = (130, 95))
    assertEquals(127, c.gold)
    assertEquals(1L, c.goldLog.heard)
    assertEquals((7, GoldSource.GROUND, 130, 95), (c.goldLog.amount(0), c.goldLog.source(0), c.goldLog.x(0), c.goldLog.y(0)))
    assertTrue(c.goldLog.time(0) > 0L)
    assertEquals("a few coins", List("coins"), heard.toList)
    assertNull("too small a thing for a notice", c.goldNotice)
    // A quest's pay, and a chest's hoard: a great deal at once
    purse(547, 420, GoldSource.QUEST, at = (30, 30))
    purse(1289, 742, GoldSource.CHEST)
    assertEquals(1289, c.gold)
    assertEquals(3L, c.goldLog.heard)
    assertEquals(Seq(420, 742), Seq(c.goldLog.amount(1), c.goldLog.amount(2)))
    assertEquals(List("coins", "treasure", "treasure"), heard.toList)
    assertEquals("the chest's is said", Gold.Opened, c.goldNotice.kind)
    assertEquals("Chest opened: +742 gold", c.goldNotice.text)
    assertFalse(c.goldNotice.refusal)
  }

  @Test def wordOfSomeoneElsesPurseOrOfNothingIsNothing(): Unit = {
    inTheWorld()
    purse(50, 0, GoldSource.SYNC)
    purse(9999, 9000, GoldSource.CHEST, who = UUID.randomUUID())
    assertEquals(50, c.gold)
    assertEquals(0L, c.goldLog.heard)
    // A source there isn't (9 was one until the taverns' pits made it the book's): the sum is taken, and nothing
    // shown of it
    purse(60, 10, 99.toByte)
    assertEquals(60, c.gold)
    assertEquals(0L, c.goldLog.heard)
    // and what only a client says
    t.receive(GoldPacket.open(nextSeq(), t.id, 1))
    assertNull(c.chest)
    assertNull(c.goldNotice)
    assertEquals(Nil, heard.toList)
  }

  @Test def theGainsAreKeptInOrderForTheRenderer(): Unit = {
    inTheWorld()
    for (i <- 1 to GoldLog.Size + 5) purse(i * 7, 7, GoldSource.GROUND, at = (i, i + 1))
    val log = c.goldLog
    assertEquals(GoldLog.Size + 5L, log.heard)
    assertEquals("the oldest gone, as many kept as it holds", 5L, log.oldest)
    for (n <- log.oldest until log.heard) assertEquals(((n + 1).toInt, (n + 2).toInt), (log.x(n), log.y(n)))
  }

  @Test def dyingEmptiesOurPurseAndTheHudSaysWhatWeDropped(): Unit = {
    inTheWorld()
    purse(341, 0, GoldSource.SYNC)
    heard.clear()
    // The server's word as we die: nothing left, and how much fell
    purse(0, 341, GoldSource.DROPPED, at = (Cx + 2, Cy + 1))
    assertEquals(0, c.gold)
    assertEquals(Gold.Dropped, c.goldNotice.kind)
    assertEquals("You dropped 341 gold", c.goldNotice.text)
    assertTrue("said as a loss", c.goldNotice.refusal)
    assertEquals("no gain to show rising", 0L, c.goldLog.heard)
    assertEquals("and nothing to hear of it", Nil, heard.toList)
    // Someone else's is nothing of ours
    purse(50, 0, GoldSource.SYNC)
    c.goldNotice = null
    purse(0, 50, GoldSource.DROPPED, who = UUID.randomUUID())
    assertEquals(50, c.gold)
    assertNull(c.goldNotice)
  }

  // ── Gold on the ground ──

  private def pileFalls(id: Int, at: (Int, Int), amount: Int, agoMs: Long = 0L): Unit =
    t.receive(GoldPacket.pile(nextSeq(), id, at._1, at._2, amount, agoMs))
  private def pileTaken(id: Int, by: UUID, at: (Int, Int) = (0, 0), amount: Int = 0): Unit =
    t.receive(GoldPacket.taken(nextSeq(), by, id, at._1, at._2, amount))

  @Test def goldLiesOnTheGroundWhileTheServerSaysSo(): Unit = {
    inTheWorld()
    assertTrue(c.goldPiles.isEmpty)
    val before = System.currentTimeMillis()
    pileFalls(11, (Cx + 5, Cy), 7)
    pileFalls(12, (Cx - 3, Cy + 4), 1254, agoMs = 9000L)
    assertEquals(2, c.goldPiles.size())
    val small = c.goldPiles.get(11)
    assertEquals((Cx + 5, Cy, 7), (small.x, small.y, small.amount))
    assertTrue("fallen just now", small.fellAtMs >= before && small.fellAtMs <= System.currentTimeMillis())
    assertNull("too little to write the sum of", small.label)
    val big = c.goldPiles.get(12)
    assertTrue(s"fallen nine seconds ago, by the server's word", big.fellAtMs <= System.currentTimeMillis() - 9000L && big.fellAtMs >= before - 9000L)
    assertEquals("a fortune has its sum over it", "1,254", big.label)
    assertEquals("lying there is nothing in our purse", 0, c.gold)
    // Said again (walked back into sight of): the same pile, not another
    pileFalls(11, (Cx + 5, Cy), 7, agoMs = 4000L)
    assertEquals(2, c.goldPiles.size())
    // Someone else takes one: gone, and its going kept for the renderer
    val them = UUID.randomUUID()
    pileTaken(12, them)
    assertNull(c.goldPiles.get(12))
    assertEquals(1L, c.goldGone.heard)
    assertEquals("what it was and where it lay, as we had it", (1254, Gold.TakenByAnother, Cx - 3, Cy + 4),
      (c.goldGone.amount(0), c.goldGone.source(0), c.goldGone.x(0), c.goldGone.y(0)))
    assertEquals("none of it ours", 0, c.gold)
    // We take the other: the pile goes by its word, the sum comes by the purse's
    pileTaken(11, t.id)
    assertTrue(c.goldPiles.isEmpty)
    assertEquals(Gold.TakenByUs, c.goldGone.source(1))
    assertEquals(0, c.gold)
    purse(7, 7, GoldSource.GROUND, at = (Cx + 5, Cy))
    assertEquals(7, c.gold)
    // One that lay too long, and one we never had in sight
    pileFalls(13, (Cx, Cy + 6), 30)
    pileTaken(13, new UUID(0L, 0L))
    assertEquals(Gold.TakenByNobody, c.goldGone.source(2))
    pileTaken(99, them)
    assertEquals("nothing seen to go that we never saw", 3L, c.goldGone.heard)
    // A pile of nothing is no pile
    pileFalls(14, (Cx, Cy), 0)
    assertTrue(c.goldPiles.isEmpty)
  }

  @Test def goldOutOfOurSightIsForgottenAndTheNextZonesIsItsOwn(): Unit = {
    inTheWorld()
    t.sight(Cx + 2, Cy + 1)
    pileFalls(1, (Cx + 4, Cy), 30)
    pileFalls(2, (Cx + 2 + Mob.WakeCells, Cy), 30)
    assertEquals("the server only tells of what is in sight; said of further off, it is kept until we move", 2, c.goldPiles.size())
    t.sight(Cx + 3, Cy + 1)
    assertEquals(Seq(1), c.goldPiles.keySet().toArray.toSeq)
    t.sight(Cx + 2 + Mob.WakeCells, Cy + 1)
    assertTrue("walked away from, forgotten", c.goldPiles.isEmpty)
    assertEquals("and not seen to go", 0L, c.goldGone.heard)
    // Through a gate: the zone's gold is forgotten with it
    t.sight(Cx + 2, Cy + 1)
    pileFalls(1, (Cx + 4, Cy), 30)
    t.receive(new GameEventPacket(nextSeq(), t.id, GameEvent.CROSSING, 40.toShort, 0, 0.toShort, 0.toShort, null, CrossingWord.GOING,
      0.toShort, 0.toShort, WorldRegistry.MmoZones.indexOf("wildwood").toByte))
    assertTrue(c.goldPiles.isEmpty)
    // and a new match has none of the last one's
    pileFalls(5, (10, 10), 3)
    t.lobby(LobbyAction.GAME_STARTING)
    assertTrue(c.goldPiles.isEmpty)
  }

  // ── The chest ──

  @Test def aChestInEachLandInSightIsKeptAndTheNearestIsTheOneWeAreShown(): Unit = {
    // A zone has a chest standing in each of its lands at once (design/mmo.md, *The chest*): two can be in our
    // sight together, though never on a screen together, and each is its own
    inTheWorld()
    chestStands(id = 1, guards = 4, at = (Cx + 50, Cy))
    chestStands(id = 2, guards = 3, at = (Cx - 40, Cy))
    assertEquals("both kept", Set(1, 2), c.chests.map(_.id).toSet)
    assertEquals("the nearer is the one drawn and asked about", 2, c.chest.id)
    // Word of one changes that one alone
    chestStands(id = 1, guards = 2, at = (Cx + 50, Cy))
    assertEquals(Map(1 -> 2, 2 -> 3), c.chests.map(ch => ch.id -> ch.guards).toMap)
    // The newer one opened: the older stands on (a zone's chests are not one after another any more)
    t.receive(GoldPacket.opened(nextSeq(), UUID.randomUUID(), 2, Cx - 40, Cy, 600))
    assertEquals(Seq(1), c.chests.map(_.id).toSeq)
    assertEquals(1, c.chest.id)
    // Older word of the one opened stays nothing; the other's is taken as ever
    chestStands(id = 2, guards = 0, at = (Cx - 40, Cy))
    assertEquals(Seq(1), c.chests.map(_.id).toSeq)
    chestStands(id = 1, guards = 0, at = (Cx + 50, Cy))
    assertEquals(0, c.chest.guards)
    // Its land's next, numbered on, while the first still stands
    chestStands(id = 3, guards = 4, at = (Cx - 45, Cy + 20))
    assertEquals(Set(1, 3), c.chests.map(_.id).toSet)
    // The one opened as we asked (someone else's hand first): that one gone, the other kept
    t.receive(GoldPacket.refused(nextSeq(), t.id, 3, ChestRefusal.GONE))
    assertEquals(Seq(1), c.chests.map(_.id).toSeq)
    // In reach of one of two: that one, whichever was said first
    chestStands(id = 4, guards = 0, at = (Cx + 1, Cy))
    assertEquals(4, c.chestInReach.id)
    assertEquals(4, c.chest.id)
    // A crossing's cut forgets them all, and the next zone numbers its own from one
    t.receive(GoldPacket.opened(nextSeq(), UUID.randomUUID(), 4, Cx + 1, Cy, 600))
    t.receive(new GameEventPacket(nextSeq(), t.id, GameEvent.CROSSING, 40.toShort, 0, 0.toShort, 0.toShort, null, CrossingWord.GOING,
      0.toShort, 0.toShort, WorldRegistry.MmoZones.indexOf("wildwood").toByte))
    assertEquals(0, c.chests.length)
    chestStands(id = 4, guards = 2, at = (Cx + 1, Cy))
    assertEquals("the next zone's fourth is no chest we saw opened", 4, c.chest.id)
  }

  @Test def theChestIsInSightWhileTheServerSaysSo(): Unit = {
    inTheWorld()
    assertNull(c.chest)
    chestStands(id = 1, guards = 4)
    assertEquals((1, Cx, Cy, 4), (c.chest.id, c.chest.x, c.chest.y, c.chest.guards))
    // A guard falls: said again, one fewer
    chestStands(id = 1, guards = 3)
    assertEquals(3, c.chest.guards)
    // Opened by someone we can name
    val them = UUID.randomUUID()
    t.join(them, Cx + 1, Cy, name = "Rowan")
    t.receive(GoldPacket.opened(nextSeq(), them, 1, Cx, Cy, 640))
    assertNull("gone", c.chest)
    assertEquals((1, Cx, Cy, false), (c.chestOpened.id, c.chestOpened.x, c.chestOpened.y, c.chestOpened.ours))
    assertEquals(Gold.OpenedByOther, c.goldNotice.kind)
    assertEquals("Rowan opened the chest", c.goldNotice.text)
    assertEquals("none of it ours", 0, c.gold)
    // Older word of it, said after: it stays gone. The zone's next chest is another
    chestStands(id = 1, guards = 0)
    assertNull(c.chest)
    chestStands(id = 2, guards = 4, at = (Cx + 30, Cy))
    assertEquals((2, Cx + 30), (c.chest.id, c.chest.x))
    // Opened by someone we never met
    t.receive(GoldPacket.opened(nextSeq(), UUID.randomUUID(), 2, Cx + 30, Cy, 700))
    assertEquals("The chest has been opened", c.goldNotice.text)
    // By us: the purse's word says how much, the opening only that it was ours
    chestStands(id = 3)
    c.goldNotice = null
    t.receive(GoldPacket.opened(nextSeq(), t.id, 3, Cx, Cy, 800))
    assertNull(c.chest)
    assertTrue(c.chestOpened.ours)
    assertNull("said by the purse, not twice", c.goldNotice)
  }

  @Test def aChestOutOfOurSightIsForgotten(): Unit = {
    inTheWorld()
    t.sight(Cx + 2, Cy + 1)
    assertTrue(c.toldByRange)
    chestStands(guards = 2)
    assertNotNull(c.chest)
    // The server has us in a cell that no longer reaches it: nothing more will be said of it
    t.sight(Cx + 2 + Mob.WakeCells, Cy + 1)
    assertNull(c.chest)
    // Walked back, it is said again
    t.sight(Cx + 2, Cy + 1)
    chestStands(guards = 2)
    assertNotNull(c.chest)
  }

  // ── Opening it ──

  @Test def fOpensTheChestWeStandByAndChangesNothingHere(): Unit = {
    val reach = Chest.OpenCells.toInt
    inTheWorld(Cx + reach, Cy)
    assertNull("no chest, nothing in reach", c.chestInReach)
    press(GLFW_KEY_F)
    assertEquals(Nil, asked)
    chestStands(id = 5)
    assertSame(c.chest, c.chestInReach)
    press(GLFW_KEY_F)
    assertEquals("asked of the zone's server, by its number", Seq(5), asked)
    assertTrue("as a shot goes", t.sent.collect { case g: GoldPacket => g }.forall(game.MatchConnection.goesToMatch))
    assertNotNull("nothing is taken here ahead of its word", c.chest)
    assertEquals(0, c.gold)
    assertFalse("and no card comes up", panel.isOpen)
    // A cell further off: nothing to open
    t.clearSent()
    standAt(Cx + reach + 1, Cy)
    assertNull(c.chestInReach)
    press(GLFW_KEY_F)
    assertEquals(Nil, asked)
    assertFalse(c.openChest())
  }

  @Test def aGuardedChestIsNotAskedForAndTheHudSaysWhy(): Unit = {
    inTheWorld()
    chestStands(guards = 2)
    assertNotNull("it is in reach all the same: the prompt says it is guarded", c.chestInReach)
    press(GLFW_KEY_F)
    assertEquals("nothing sent: the server would only say the same", Nil, asked)
    assertEquals(Gold.Guarded, c.goldNotice.kind)
    assertTrue(c.goldNotice.refusal)
    assertEquals("The chest is guarded: defeat its guards first", c.goldNotice.text)
    // Its last guard down: now it is asked
    chestStands(guards = 0)
    press(GLFW_KEY_F)
    assertEquals(Seq(1), asked)
  }

  @Test def fTalksWhenSomeoneIsThereToTalkTo(): Unit = {
    // A chest right beside the zone's giver (no map has one there): the talk comes first
    inTheWorld(giver.x + 1, giver.y)
    chestStands(at = (giver.x + 2, giver.y + 1))
    assertNotNull(c.npcInReach)
    assertNotNull(c.chestInReach)
    press(GLFW_KEY_F)
    assertTrue(panel.isTalk)
    assertEquals(Nil, asked)
  }

  @Test def theDeadOpenNothingAndNothingIsOpenedOutsideTheWorld(): Unit = {
    inTheWorld()
    chestStands()
    t.receive(new PlayerUpdatePacket(nextSeq(), t.id, Packet.getCurrentTimestamp, new Position(Cx + 2, Cy + 1), 0xFF00AA00,
      health = 0, characterId = c.selectedCharacterId))
    assertTrue(c.getIsDead)
    assertNull(c.chestInReach)
    assertFalse(c.openChest())
    // A match on any map: no chest, whatever anyone says
    c.returnToLobbyBrowser()
    t.startMatch(spawn = (Cx + 2, Cy + 1))
    chestStands()
    assertNull(c.chestInReach)
    press(GLFW_KEY_F)
    assertEquals(Nil, asked)
  }

  @Test def aRefusalThePlayerCanMendIsSaid(): Unit = {
    inTheWorld()
    chestStands(id = 4)
    t.receive(GoldPacket.refused(nextSeq(), t.id, 4, ChestRefusal.GUARDED))
    assertEquals(Gold.Guarded, c.goldNotice.kind)
    t.receive(GoldPacket.refused(nextSeq(), t.id, 4, ChestRefusal.TOO_FAR))
    assertEquals(Gold.TooFar, c.goldNotice.kind)
    assertEquals("Too far from the chest", c.goldNotice.text)
    assertNotNull("still there", c.chest)
    // Dead, or someone else's refusal: nothing to tell anyone
    c.goldNotice = null
    t.receive(GoldPacket.refused(nextSeq(), t.id, 4, ChestRefusal.DEAD))
    t.receive(GoldPacket.refused(nextSeq(), UUID.randomUUID(), 4, ChestRefusal.GUARDED))
    assertNull(c.goldNotice)
    // Gone: someone opened it as we asked. It is gone here too
    t.receive(GoldPacket.refused(nextSeq(), t.id, 9, ChestRefusal.GONE))
    assertNotNull("another chest's is nothing of this one", c.chest)
    t.receive(GoldPacket.refused(nextSeq(), t.id, 4, ChestRefusal.GONE))
    assertNull(c.chest)
    assertNull(c.goldNotice)
  }

  // ── What is kept, and what is forgotten ──

  @Test def ourGoldSurvivesAGateAndTheChestDoesNotAndNeitherANewMatch(): Unit = {
    inTheWorld()
    purse(300, 0, GoldSource.SYNC)
    chestStands(id = 6)
    t.receive(GoldPacket.opened(nextSeq(), UUID.randomUUID(), 5, Cx, Cy + 40, 600))
    // Through a gate: the cut forgets the zone and its chest, not our gold (the next zone says it again)
    t.receive(new GameEventPacket(nextSeq(), t.id, GameEvent.CROSSING, 40.toShort, 0, 0.toShort, 0.toShort, null, CrossingWord.GOING,
      0.toShort, 0.toShort, WorldRegistry.MmoZones.indexOf("wildwood").toByte))
    assertNotNull("crossing", c.zoneChange)
    assertEquals(300, c.gold)
    assertNull(c.chest)
    assertNull(c.chestOpened)
    // The next zone numbers its own chests from one: its first is taken, whatever the last zone's were
    chestStands(id = 1, at = (40, 40))
    assertEquals(1, c.chest.id)
    // The world gone into afresh (a new match of any kind): nothing of it
    t.lobby(LobbyAction.GAME_STARTING)
    assertEquals(0, c.gold)
    assertNull(c.chest)
    assertNull(c.goldNotice)
    purse(40, 0, GoldSource.SYNC)
    c.returnToLobbyBrowser()
    assertEquals("nor back in the lobby browser", 0, c.gold)
  }
}
