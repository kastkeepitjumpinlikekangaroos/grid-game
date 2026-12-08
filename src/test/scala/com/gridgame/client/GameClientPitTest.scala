package com.gridgame.client

import com.gridgame.client.game.{ClientState, Pits}
import com.gridgame.client.input.GLKeyboardHandler
import com.gridgame.client.render.{MatchMenu, PitPanel, QuestPanel}
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import org.junit.Assert._
import org.junit.Test
import org.lwjgl.glfw.GLFW._

import java.util.UUID

/**
 * A tavern's pit as the client keeps it (design/mmo.md, *The tavern's pit*; client/game `Pits`, render `PitPanel`):
 * the pit taken whole at its END and never half; the book's word to us a notice, nobody else's; asking only in a
 * tavern, only with the gold, through the card and its keys; a trip to a bout and back (the tavern's cut, the bout's
 * start a match's, its end shown in the window rather than the menus, the way back and the world again); watching,
 * with no player of ours and the keys only changing whom the camera is on; and leaving a bout for the tavern, never
 * the world.
 */
class GameClientPitTest {
  private val t = new TestClient(WorldData.createEmpty(60, 60))
  private val c = t.client
  private var seq = 70000
  private def nextSeq(): Int = { seq += 1; seq }
  private val Bob = new UUID(0xB0BL, 2L)
  private val Carol = new UUID(0xCA20L, 3L)

  /** In the world, in the Citadel's tavern (as its WORLD_INFO names it), standing somewhere, with `gold`. */
  private def inTheTavern(gold: Int = 1000): Unit = {
    c.joinMmo()
    t.lobby(LobbyAction.JOINED, lobbyId = 40, status = 1)
    t.startMatch(spawn = (20, 20))
    t.receive(new WorldInfoPacket(nextSeq(), "realm/citadel_tavern.json"))
    t.receive(GoldPacket.purse(nextSeq(), t.id, gold, 0, GoldSource.SYNC, 20, 20))
    t.clearSent()
  }

  /** The pit as a zone tells it: a STATE, its seats, offers and bets, an END. */
  private def tell(phase: Int, kind: Int, seats: Seq[(UUID, Int, String)], offers: Seq[(Int, UUID, Int, Int, Int)] = Nil,
                   version: Int = 1, msLeft: Int = 30000, winner: Int = -1, watchable: Boolean = false,
                   end: Boolean = true): Unit = {
    t.receive(ArenaPacket.state(nextSeq(), phase, kind, winner, 7, msLeft, version, seats.size, offers.size, 0, watchable))
    seats.zipWithIndex.foreach { case ((who, side, name), i) =>
      t.receive(ArenaPacket.seat(nextSeq(), who, i, side, 1.toByte, if (i == 0) ArenaPacket.Challenger else 0, name))
    }
    offers.foreach { case (id, layer, side, odds, gold) =>
      t.receive(ArenaPacket.offerState(nextSeq(), layer, id, side, odds, withdrawn = false, gold, gold, 0, "layer"))
    }
    if (end) t.receive(ArenaPacket.end(nextSeq(), version))
  }

  private def arenaSent: Seq[ArenaPacket] = t.sent.collect { case a: ArenaPacket => a }

  @Test def thePitIsTakenWholeAtItsEndAndNeverHalf(): Unit = {
    inTheTavern()
    assertTrue(c.inTavern)
    assertTrue(c.arena.isIdle)
    // Told up to its last bet, but no END: nothing yet
    tell(Arena.Gathering, Arena.Duel, Seq((t.id, 0, "me")), version = 1, end = false)
    assertTrue("half a state changes nothing", c.arena.isIdle)
    // An END of another state is no END of this one
    t.receive(ArenaPacket.end(nextSeq(), 99))
    assertTrue(c.arena.isIdle)
    // Whole: taken
    tell(Arena.Gathering, Arena.Duel, Seq((t.id, 0, "me")), version = 2, msLeft = 30000)
    val p = c.arena
    assertEquals(Arena.Gathering, p.phase)
    assertEquals(Arena.Duel, p.kind)
    assertEquals(1, p.seats.size)
    assertEquals(t.id, p.challenger.player)
    assertEquals(0, p.sideOf(t.id))
    assertTrue(p.msLeft(System.currentTimeMillis()) > 25000)
    assertEquals(1, p.freeSeats(1))
    // Out of the tavern through its door: its pit is the tavern's, forgotten at the cut
    t.receive(new GameEventPacket(nextSeq(), t.id, GameEvent.CROSSING, 40.toShort, 0, 0.toShort, 0.toShort, null,
      CrossingWord.GOING, 0.toShort, 0.toShort, com.gridgame.common.WorldRegistry.mmoZoneIndex("citadel").toByte))
    assertTrue(c.arena.isIdle)
  }

  @Test def askingGoesToTheZoneOnlyInATavernAndWithTheGold(): Unit = {
    inTheTavern(gold = 300)
    assertTrue(c.postChallenge(Arena.Teams))
    assertEquals(Seq(ArenaAction.POST -> Arena.Teams), arenaSent.map(a => a.getAction -> a.getKind))
    assertTrue("it goes to the zone's server", MatchConnectionHelp.goesToMatch(arenaSent.head))
    t.clearSent()
    assertTrue(c.joinChallenge(1))
    assertEquals(1, arenaSent.head.getSide)
    t.clearSent()
    // Odds: the side, the odds and the gold behind them
    assertTrue(c.offerOdds(1, Arena.Evens, 200))
    val o = arenaSent.head
    assertEquals((ArenaAction.OFFER, 1, Arena.Evens, 200), (o.getAction, o.getSide, o.getOdds, o.getGold))
    t.clearSent()
    // More than our purse holds: nothing asked, and the HUD says why
    assertFalse(c.offerOdds(1, Arena.Evens, 301))
    assertFalse(c.backOffer(3, 400))
    assertTrue(arenaSent.isEmpty)
    assertEquals(Arena.Word.Refused, c.arenaNotice.word)
    assertEquals(Arena.Refusal.Poor, c.arenaNotice.why)
    assertTrue(c.backOffer(3, 300))
    assertEquals((ArenaAction.BACK, 3, 300), (arenaSent.head.getAction, arenaSent.head.getOffer, arenaSent.head.getGold))
    t.clearSent()
    // Out of a tavern: nothing asked at all
    t.receive(new WorldInfoPacket(nextSeq(), "realm/citadel.json"))
    assertFalse(c.inTavern)
    assertFalse(c.postChallenge(Arena.Duel))
    assertFalse(c.watchBout())
    assertTrue(arenaSent.isEmpty)
    assertEquals(Arena.Refusal.NotHere, c.arenaNotice.why)
  }

  @Test def theBooksWordToUsIsANoticeAndNobodyElsesIs(): Unit = {
    inTheTavern()
    tell(Arena.Settled, Arena.Duel, Seq((t.id, 0, "me"), (Bob, 1, "Bob")), winner = 0)
    t.receive(ArenaPacket.word(nextSeq(), Bob, Arena.Word.Lost, gold = 100, net = -100, name = "me"))
    assertNull("Bob's word is Bob's", c.arenaNotice)
    t.receive(ArenaPacket.word(nextSeq(), t.id, Arena.Word.Won, gold = 300, net = 200, name = "me"))
    val n = c.arenaNotice
    assertEquals(Arena.Word.Won, n.word)
    assertEquals(300, n.gold)
    assertEquals(200, n.net)
    assertFalse(n.bad)
    assertTrue(n.text(c.arena).contains("300"))
    // A refusal says why
    t.receive(ArenaPacket.refused(nextSeq(), t.id, Arena.Refusal.Fighter))
    assertTrue(c.arenaNotice.bad)
    assertEquals(Pits.refusalText(Arena.Refusal.Fighter), c.arenaNotice.text(c.arena))
  }

  /** The tavern's cut, out to a bout (CROSSING TO_THE_ARENA). */
  private def outToTheBout(): Unit =
    t.receive(new GameEventPacket(nextSeq(), t.id, GameEvent.CROSSING, 40.toShort, 0, 0.toShort, 0.toShort, null,
      CrossingWord.TO_THE_ARENA, 0.toShort, 0.toShort, com.gridgame.common.WorldRegistry.mmoZoneIndex("citadel_tavern").toByte))

  @Test def aFightersTripToABoutAndBack(): Unit = {
    inTheTavern()
    tell(Arena.Betting, Arena.Duel, Seq((t.id, 0, "me"), (Bob, 1, "Bob")))
    var gameOver = false
    c.gameOverListener = () => gameOver = true
    outToTheBout()
    val trip = c.arenaTrip
    assertNotNull(trip)
    assertFalse("seated: to fight", trip.watching)
    assertEquals("citadel_tavern", trip.tavern)
    assertEquals("the frame fades through the pit", com.gridgame.client.i18n.Messages.t("The Pit"), c.zoneChange.title)
    assertTrue("nothing of the tavern's pit kept", c.arena.isIdle)
    assertTrue(c.inNeitherZone)
    // The bout's start: a match, out of the world's ways while it lasts
    t.startMatch(spawn = (30, 30), others = Seq(Bob -> (34, 30)))
    assertTrue(c.inBout)
    assertFalse(c.isMmoMode)
    assertFalse(c.isWatching)
    assertTrue(c.isPlaced)
    // Its end: shown here, never the menus' scoreboard
    t.gameEvent(GameEvent.GAME_OVER)
    t.gameEvent(GameEvent.SCORE_ENTRY, who = t.id, kills = 1, rank = 1)
    t.gameEvent(GameEvent.SCORE_END)
    assertTrue(trip.over)
    assertFalse(gameOver)
    assertEquals(ClientState.PLAYING, c.clientState)
    // Leaving now would be the bout's: an ARENA LEAVE, never a lobby LEAVE (which is leaving the world)
    t.clearSent()
    // The way back: the central server's word, then the tavern's start
    t.receive(new GameEventPacket(nextSeq(), t.id, GameEvent.CROSSING, 40.toShort, 0, 0.toShort, 0.toShort, null,
      CrossingWord.FROM_THE_ARENA, 0.toShort, 0.toShort, com.gridgame.common.WorldRegistry.mmoZoneIndex("citadel_tavern").toByte))
    assertTrue(trip.returning)
    t.startMatch(spawn = (20, 20))
    t.receive(new WorldInfoPacket(nextSeq(), "realm/citadel_tavern.json"))
    assertNull(c.arenaTrip)
    assertTrue("the world again", c.isMmoMode)
    assertTrue(c.inTavern)
    assertTrue(t.sentLobbyActions.isEmpty)
  }

  /** A bout's end as its match server tells it: GAME_OVER, a SCORE_ENTRY each (who, kills, deaths, rank, team), END. */
  private def boutEnds(scores: Seq[(java.util.UUID, Int, Int, Int, Byte)]): Unit = {
    t.gameEvent(GameEvent.GAME_OVER)
    scores.foreach { case (who, k, d, rank, team) => t.gameEvent(GameEvent.SCORE_ENTRY, who = who, kills = k, deaths = d, rank = rank, team = team) }
    t.gameEvent(GameEvent.SCORE_END)
  }

  @Test def whoWonABoutIsWhomItsBookPaysAndAFighterWhoLeftHasLost(): Unit = {
    // design/mmo.md, *Who won*: the side placed first among those who stayed; a side nobody stayed in has lost
    inTheTavern()
    tell(Arena.Betting, Arena.Duel, Seq((t.id, 0, "me"), (Bob, 1, "Bob")))
    outToTheBout()
    t.startMatch(spawn = (30, 30), others = Seq(Bob -> (34, 30)))
    // Bob two kills up, then forfeits: the scoreboard still places him first, the book pays us
    t.leave(Bob)
    boutEnds(Seq((Bob, 2, 0, 1, 0.toByte), (t.id, 0, 2, 2, 0.toByte)))
    assertEquals("the one who stayed won", t.id, c.boutWinner.playerId)
    // Both stayed: the first placed, whoever it is
    val u = new TestClient(WorldData.createEmpty(60, 60))
    val Dan = new UUID(0xDA2L, 4L)
    u.startMatch(spawn = (30, 30), others = Seq(Bob -> (34, 30), Carol -> (36, 30), Dan -> (38, 30)))
    u.gameEvent(GameEvent.GAME_OVER)
    u.gameEvent(GameEvent.SCORE_ENTRY, who = Bob, kills = 2, rank = 1)
    u.gameEvent(GameEvent.SCORE_ENTRY, who = u.id, kills = 1, rank = 2)
    assertEquals(Bob, u.client.boutWinner.playerId)
    // A draw: two placed first is no winner
    u.gameEvent(GameEvent.GAME_OVER)
    u.gameEvent(GameEvent.SCORE_ENTRY, who = Bob, kills = 1, rank = 1)
    u.gameEvent(GameEvent.SCORE_ENTRY, who = u.id, kills = 1, rank = 1)
    assertNull(u.client.boutWinner)
    // A free-for-all's leaver first: the first of those who stayed (a lone first among them)
    u.leave(Bob)
    u.gameEvent(GameEvent.GAME_OVER)
    u.gameEvent(GameEvent.SCORE_ENTRY, who = Bob, kills = 5, rank = 1)
    u.gameEvent(GameEvent.SCORE_ENTRY, who = Carol, kills = 3, rank = 2)
    u.gameEvent(GameEvent.SCORE_ENTRY, who = u.id, kills = 1, rank = 3)
    u.gameEvent(GameEvent.SCORE_ENTRY, who = Dan, kills = 0, rank = 4)
    assertEquals(Carol, u.client.boutWinner.playerId)
    // Three a side: Blue ahead, every one of them gone, Red won
    val v = new TestClient(WorldData.createEmpty(60, 60))
    val blue = Seq(Bob, Carol, Dan)
    val red = Seq(v.id, new UUID(0xE1L, 5L), new UUID(0xE2L, 6L))
    v.startMatch(spawn = (30, 30), others = (blue ++ red.tail).zipWithIndex.map { case (id, i) => id -> (32 + i, 30) }, team = 2)
    blue.foreach(v.leave(_))
    v.gameEvent(GameEvent.GAME_OVER)
    blue.foreach(id => v.gameEvent(GameEvent.SCORE_ENTRY, who = id, kills = 3, rank = 1, team = 1))
    red.foreach(id => v.gameEvent(GameEvent.SCORE_ENTRY, who = id, kills = 0, rank = 4, team = 2))
    assertEquals("Red, the team that stayed", 2, v.client.boutWinner.teamId)
    // ...and with both teams there, Blue's lead stands
    val w = new TestClient(WorldData.createEmpty(60, 60))
    w.startMatch(spawn = (30, 30), others = (blue ++ red.tail).zipWithIndex.map { case (id, i) => id -> (32 + i, 30) }, team = 2)
    w.gameEvent(GameEvent.GAME_OVER)
    blue.foreach(id => w.gameEvent(GameEvent.SCORE_ENTRY, who = id, kills = 3, rank = 1, team = 1))
    Seq(w.id, red(1), red(2)).foreach(id => w.gameEvent(GameEvent.SCORE_ENTRY, who = id, kills = 0, rank = 4, team = 2))
    assertEquals(1, w.client.boutWinner.teamId)
  }

  @Test def eachBoutsEndSaysItsOwnWinner(): Unit = {
    import com.gridgame.client.i18n.Messages
    def bout(scores: Seq[(java.util.UUID, Int, Int, Int, Byte)]): String = {
      tell(Arena.Betting, Arena.Duel, Seq((t.id, 0, "me"), (Bob, 1, "Bob")))
      outToTheBout()
      t.startMatch(spawn = (30, 30), others = Seq(Bob -> (34, 30)))
      boutEnds(scores)
      val words = c.boutWinnerWords
      // Back to the tavern
      t.receive(new GameEventPacket(nextSeq(), t.id, GameEvent.CROSSING, 40.toShort, 0, 0.toShort, 0.toShort, null,
        CrossingWord.FROM_THE_ARENA, 0.toShort, 0.toShort, com.gridgame.common.WorldRegistry.mmoZoneIndex("citadel_tavern").toByte))
      t.startMatch(spawn = (20, 20))
      t.receive(new WorldInfoPacket(nextSeq(), "realm/citadel_tavern.json"))
      words
    }
    inTheTavern()
    assertEquals(Messages.t("{0} won!", Messages.t("You")), bout(Seq((t.id, 2, 0, 1, 0.toByte), (Bob, 0, 2, 2, 0.toByte))))
    // A second duel, its scoreboard as long as the first's: its own winner, never the last one's
    assertEquals(Messages.t("{0} won!", "them"), bout(Seq((Bob, 3, 0, 1, 0.toByte), (t.id, 0, 3, 2, 0.toByte))))
    assertEquals(Messages.t("A draw: no winner"), bout(Seq((Bob, 1, 1, 1, 0.toByte), (t.id, 1, 1, 1, 0.toByte))))
  }

  @Test def leavingABoutIsForTheTavernNeverTheWorld(): Unit = {
    inTheTavern()
    tell(Arena.Betting, Arena.Duel, Seq((t.id, 0, "me"), (Bob, 1, "Bob")))
    outToTheBout()
    t.startMatch(spawn = (30, 30), others = Seq(Bob -> (34, 30)))
    t.clearSent()
    c.leaveMatch()
    assertEquals(Seq(ArenaAction.LEAVE), arenaSent.map(_.getAction))
    assertTrue("no lobby LEAVE", t.sentLobbyActions.isEmpty)
    assertTrue(c.arenaTrip.leaving)
    // Once: a second asks nothing more
    c.leaveMatch()
    assertEquals(1, arenaSent.size)
  }

  @Test def watchingHasNoPlayerOfOursAndTheKeysOnlyChangeWhomWeWatch(): Unit = {
    inTheTavern()
    tell(Arena.Fighting, Arena.Duel, Seq((Bob, 0, "Bob"), (Carol, 1, "Carol")), watchable = true)
    assertTrue(c.watchBout())
    assertEquals(ArenaAction.WATCH, arenaSent.head.getAction)
    outToTheBout()
    assertTrue("not seated: to watch", c.arenaTrip.watching)
    // The bout as a watcher is sent it: its start, everyone in it with their tallies, no join of ours
    t.lobby(LobbyAction.GAME_STARTING)
    c.setWorld(t.world)
    t.receive(PlayerJoinPacket.inWorld(nextSeq(), Bob, new Position(10, 10), 0xFF00AA00, "Bob", 100, 1.toByte, 0.toByte, 3, 1))
    t.receive(PlayerJoinPacket.inWorld(nextSeq(), Carol, new Position(14, 10), 0xFF00AA00, "Carol", 100, 1.toByte, 0.toByte, 1, 3))
    assertTrue(c.isWatching)
    assertFalse(c.isPlaced)
    assertEquals("its scoreboard right from the first", 3, c.killsOf(Bob))
    assertEquals(3, c.deathsOf(Carol))
    // The camera on one of them, and the keys put it on the other and back
    val keys = new GLKeyboardHandler(c, new MatchMenu(), new QuestPanel(c.questLog), new PitPanel)
    val first = c.watchedPlayer.getId
    t.clearSent()
    keys.invoke(0L, GLFW_KEY_D, 0, GLFW_PRESS, 0)
    keys.update()
    val second = c.watchedPlayer.getId
    assertNotEquals(first, second)
    keys.invoke(0L, GLFW_KEY_A, 0, GLFW_PRESS, 0)
    assertEquals(first, c.watchedPlayer.getId)
    // ...and nothing we press is a step, a shot or a cast
    keys.invoke(0L, GLFW_KEY_W, 0, GLFW_PRESS, 0)
    keys.invoke(0L, GLFW_KEY_Q, 0, GLFW_PRESS, 0)
    keys.update()
    keys.invoke(0L, GLFW_KEY_W, 0, GLFW_RELEASE, 0)
    assertTrue(t.sent.collect { case p @ (_: PlayerUpdatePacket | _: ProjectilePacket) => p }.isEmpty)
  }

  @Test def theCardAsksThroughTheClientAndBBringsItUp(): Unit = {
    inTheTavern(gold = 500)
    tell(Arena.Betting, Arena.Duel, Seq((Bob, 0, "Bob"), (Carol, 1, "Carol")), offers = Seq((4, Carol, 1, Arena.Evens, 200)))
    val pit = new PitPanel
    pit.onOffer = (side, odds, gold) => c.offerOdds(side, odds, gold)
    pit.onBack = (offer, stake) => c.backOffer(offer, stake)
    val keys = new GLKeyboardHandler(c, new MatchMenu(), new QuestPanel(c.questLog), pit)
    keys.invoke(0L, GLFW_KEY_B, 0, GLFW_PRESS, 0)
    assertTrue("B in a tavern brings up the pit", pit.isOpen)
    pit.layout(c.arena, t.id, 1440f, 900f, 120f)
    assertTrue(pit.has(PitPanel.OfferButton))
    assertEquals("Carol's offer on its row", 4, pit.offerOnRow(0))
    t.clearSent()
    // Back Carol's odds with our stake (100, the chooser's start), then offer odds of our own on the other side
    pit.activate(PitPanel.RowBase)
    assertEquals((ArenaAction.BACK, 4, 100), (arenaSent.head.getAction, arenaSent.head.getOffer, arenaSent.head.getGold))
    pit.activate(PitPanel.SideUp)
    pit.activate(PitPanel.OddsUp)
    pit.activate(PitPanel.StakeUp)
    pit.activate(PitPanel.OfferButton)
    val o = arenaSent.last
    assertEquals((ArenaAction.OFFER, pit.side, Arena.Evens + 1, 250), (o.getAction, o.getSide, o.getOdds, o.getGold))
    assertTrue(pit.side == 0 || pit.side == 1)
    // B again puts it away
    keys.invoke(0L, GLFW_KEY_B, 0, GLFW_PRESS, 0)
    assertFalse(pit.isOpen)
    // Out of a tavern, B is nothing
    t.receive(new WorldInfoPacket(nextSeq(), "realm/citadel.json"))
    keys.invoke(0L, GLFW_KEY_B, 0, GLFW_PRESS, 0)
    assertFalse(pit.isOpen)
  }
}

/** The client's rule for which server a packet goes to (MatchConnection.goesToMatch), from the test's package. */
private object MatchConnectionHelp {
  def goesToMatch(p: Packet): Boolean = com.gridgame.client.game.MatchConnection.goesToMatch(p)
}
