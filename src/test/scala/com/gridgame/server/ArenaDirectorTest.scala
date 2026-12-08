package com.gridgame.server.cluster

import com.gridgame.common.GameClock
import com.gridgame.common.model.{Arena, Player, PlayerResult, Position}
import com.gridgame.common.protocol.ArenaAction
import com.gridgame.server.Sim
import com.gridgame.server.game.{ArenaAsk, ArenaView, Arenas, MatchOutcome}
import com.gridgame.server.lobby.{Lobby, LobbyManager, RemoteMatch, RemoteMatches}
import com.google.gson.JsonObject
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import scala.collection.mutable
import scala.jdk.CollectionConverters._

/**
 * The central server's side of the taverns' pits (`ArenaDirector`; design/mmo.md, *The tavern's pit*), on a clock of the
 * test's own, against a zones' director and match servers of the test's (`Zones`, `Bouts`), which note what they are
 * asked and answer as the test says: one challenge at a time, the seats, a challenge lapsing, a fighter leaving the
 * tavern (their seat given up, the challenger's calling it off, and once the book is open everything called off and
 * given back), every refusal's gold given back, the book closing (what nobody backed given back, the fighters asked
 * out, those who can't go out of it, too few to fight called off), the bout launched as a lobby of the arenas' (its
 * fighters on the teams they sat on), started, watched, a fighter leaving it (a forfeit, and a bout one side is left
 * standing in ended), every fighter leaving it, its end paid out and everyone sent back a moment later, a lost bout
 * giving everything back, and the book's word to someone away kept until they arrive. `TavernPitTest` (e2e) is the
 * whole of it with real servers and clients.
 */
class ArenaDirectorTest {
  private val Tavern = "citadel_tavern"
  private val Zone = new UUID(0x7A7EL, 1L)
  private def id(n: Int) = new UUID(0xA11EL, n.toLong)
  private val Alice = id(1); private val Bob = id(2); private val Carol = id(3); private val Dave = id(4)
  private val Erin = id(5); private val Frank = id(6); private val Gail = id(7)

  /** The zones' director as the pits ask it: who is where, whom it was asked to take out and send back, and what it
    * was asked to tell whom (and with how much gold). */
  private final class Zones extends ArenaZones {
    val where = mutable.Map.empty[UUID, ZoneDirector.Whereabouts]
    val sentOut = mutable.Buffer.empty[(UUID, Byte)]
    val calledOff = mutable.Buffer.empty[UUID]
    val sentBack = mutable.Buffer.empty[UUID]
    val words = mutable.Buffer.empty[(UUID, ArenaSpec.Word)]
    val states = mutable.Buffer.empty[ArenaView]
    var away = Set.empty[UUID]
    var canGo: UUID => Boolean = _ => true
    def inTavern(ids: UUID*): Unit = ids.foreach(i => where(i) = ZoneDirector.Whereabouts(Tavern, arrived = true, away = false))
    def whereabouts(p: UUID): ZoneDirector.Whereabouts = where.getOrElse(p, null)
    def sendToArena(p: UUID, tavern: String, role: Byte): Boolean =
      if (canGo(p) && where.get(p).exists(w => w.zone == tavern && !w.away)) { sentOut += (p -> role); true } else false
    def calledOffArena(p: UUID): Unit = calledOff += p
    def wentToArena(server: RegisteredServer, msg: JsonObject): UUID = ZoneSpec.playerOf(msg)
    def backFromArena(p: UUID): Boolean = { sentBack += p; away -= p; where(p) = ZoneDirector.Whereabouts(Tavern, true, false); true }
    def tellPlayer(p: UUID, w: ArenaSpec.Word, notArrival: Long): Int = {
      words += (p -> w)
      if (away.contains(p)) ZoneDirector.Carried else if (where.contains(p)) ZoneDirector.Told else ZoneDirector.Nowhere
    }
    def tellCopies(name: String, m: UUID => JsonObject): Unit = states += ArenaSpec.viewFrom(m(Zone))
    def nameOfZone(zone: UUID): String = if (zone == Zone) Tavern else null
    /** Gone out to a bout: away, as the zones' director has someone it took out. */
    def goneOut(p: UUID): Unit = { away += p; where(p) = ZoneDirector.Whereabouts(Tavern, false, true) }
    def wordsTo(p: UUID): Seq[ArenaSpec.Word] = words.collect { case (`p`, w) => w }.toSeq
    def paidTo(p: UUID): Int = wordsTo(p).map(_.pay).sum
  }

  /** The match servers' director: the bouts it was asked to play, and what each was asked since. */
  private final class Bouts extends RemoteMatches {
    val launched = mutable.Buffer.empty[(Lobby, Bout)]
    var refuse = false
    def launch(lobby: Lobby, withBots: Boolean): RemoteMatch = {
      if (refuse) throw new IllegalStateException("no match server")
      val b = new Bout
      lobby.remoteMatch = b
      launched += (lobby -> b)
      b
    }
  }

  private final class Bout extends RemoteMatch {
    val matchId: UUID = UUID.randomUUID()
    var abandoned = false
    var ended = false
    val watchers = mutable.Buffer.empty[UUID]
    def removePlayer(playerId: UUID): Unit = ()
    def endNow(): Unit = ended = true
    def abandon(): Unit = abandoned = true
    override def watch(watcher: Player): Boolean = { watchers += watcher.getId; true }
  }

  private val zones = new Zones
  private val bouts = new Bouts
  private val lobbies = new LobbyManager
  private val director = new ArenaDirector(zones, bouts, lobbies, new ArenaHost {
    def getConnectedPlayer(p: UUID): Player = new Player(p, "p", new Position(0, 0), 0, 100)
  }, new java.util.Random(7), clocked = false)

  private def ask(who: UUID, act: Byte, kind: Int = 0, side: Int = 0, odds: Int = 0, offer: Int = 0, gold: Int = 0): Unit =
    director.request(ArenaSpec.Request(Zone, who, 1L, Tavern, s"p${who.getLeastSignificantBits}", 3.toByte,
      ArenaAsk(act, kind, side, odds, offer, gold)))

  private def phase: Int = director.phaseOf(Tavern)
  private def lastWord(p: UUID): ArenaSpec.Word = zones.wordsTo(p).last

  /** A duel of Alice and Bob, its book open. */
  private def duel(): Unit = {
    zones.inTavern(Alice, Bob, Carol, Dave)
    ask(Alice, ArenaAction.POST, kind = Arena.Duel)
    ask(Bob, ArenaAction.JOIN, side = 1)
    assertEquals(Arena.Betting, phase)
  }

  @Test def oneChallengeAtATimeItsSeatsAndRefusalsGivingGoldBack(): Unit = Sim() { _ =>
    zones.inTavern(Alice, Bob, Carol)
    ask(Alice, ArenaAction.POST, kind = Arena.Teams)
    assertEquals(Arena.Gathering, phase)
    assertEquals(Alice, director.bookOf(Tavern).challenger)
    ask(Bob, ArenaAction.POST, kind = Arena.Duel)
    assertEquals(Arena.Refusal.Busy.toInt, lastWord(Bob).why)
    // A stake before the book opens: refused, and every coin of it given back with the word
    ask(Carol, ArenaAction.OFFER, side = 0, odds = Arena.Evens, gold = 150)
    assertEquals((Arena.Word.Refused.toInt, Arena.Refusal.Closed.toInt, 150), (lastWord(Carol).word, lastWord(Carol).why, lastWord(Carol).pay))
    ask(Bob, ArenaAction.JOIN, side = 1)
    ask(Carol, ArenaAction.JOIN, side = 1)
    assertEquals(Seq(0, 1, 1), director.bookOf(Tavern).fighters.map(_.side))
    // Only the challenger calls it off, or begins (and a three a side begins by itself only full)
    ask(Bob, ArenaAction.CALL_OFF)
    assertEquals(Arena.Refusal.NotYours.toInt, lastWord(Bob).why)
    ask(Alice, ArenaAction.BEGIN)
    assertEquals(Arena.Refusal.TooFew.toInt, lastWord(Alice).why)
    assertEquals(Arena.Gathering, phase)
    // Requests from a zone that isn't the tavern it names are nobody's
    director.request(ArenaSpec.Request(new UUID(9, 9), Dave, 1L, Tavern, "d", 1, ArenaAsk(ArenaAction.JOIN, gold = 0)))
    assertEquals(Arena.Refusal.NotHere.toInt, lastWord(Dave).why)
    // Every state told the tavern, numbered up
    val versions = zones.states.map(_.version)
    assertEquals(versions.sorted, versions)
    assertEquals(Arena.Gathering, zones.states.last.phase)
  }

  @Test def aChallengeLapsesUnfilledAndAFighterLeavingGivesUpTheirSeat(): Unit = Sim() { clock =>
    zones.inTavern(Alice, Bob, Carol)
    ask(Alice, ArenaAction.POST, kind = Arena.Brawl)
    ask(Bob, ArenaAction.JOIN)
    ask(Carol, ArenaAction.JOIN)
    // Carol walks out of the tavern: her seat is free again
    zones.where(Carol) = ZoneDirector.Whereabouts("citadel", arrived = true, away = false)
    director.tick()
    assertEquals(Seq(Alice, Bob), director.bookOf(Tavern).fighters.map(_.player))
    // Too few now to begin
    ask(Alice, ArenaAction.BEGIN)
    assertEquals(Arena.Refusal.TooFew.toInt, lastWord(Alice).why)
    // The challenger gone: called off
    zones.where.remove(Alice)
    director.tick()
    assertEquals(Arena.Idle, phase)
    // And one unfilled lapses
    zones.inTavern(Alice)
    ask(Alice, ArenaAction.POST, kind = Arena.Duel)
    clock.advance(Arena.GatherMs)
    director.tick()
    assertEquals(Arena.Gathering, phase)
    clock.advance(1)
    director.tick()
    assertEquals(Arena.Idle, phase)
  }

  @Test def aFighterLeavingAsTheBookIsOpenCallsItAllOffAndGivesEverythingBack(): Unit = Sim() { _ =>
    duel()
    ask(Carol, ArenaAction.OFFER, side = 0, odds = Arena.Evens, gold = 200)
    val offer = director.bookOf(Tavern).offers.head.id
    ask(Dave, ArenaAction.BACK, offer = offer, gold = 80)
    zones.words.clear()
    zones.where(Bob) = ZoneDirector.Whereabouts("citadel", arrived = true, away = false)
    director.tick()
    assertEquals(Arena.Idle, phase)
    assertEquals((Arena.Word.Void.toInt, 200), (lastWord(Carol).word, zones.paidTo(Carol)))
    assertEquals((Arena.Word.Void.toInt, 80), (lastWord(Dave).word, zones.paidTo(Dave)))
  }

  @Test def theBookClosesTheFightersGoOutAndTheBoutIsLaunched(): Unit = Sim() { clock =>
    duel()
    ask(Carol, ArenaAction.OFFER, side = 1, odds = Arena.Ladder.indexOf(Arena.Odds(2, 1)), gold = 300)
    val offer = director.bookOf(Tavern).offers.head.id
    // Alice backs Bob? a fighter, on the other side: refused, her stake back
    ask(Alice, ArenaAction.BACK, offer = offer, gold = 50)
    assertEquals((Arena.Refusal.Fighter.toInt, 50), (lastWord(Alice).why, lastWord(Alice).pay))
    ask(Dave, ArenaAction.BACK, offer = offer, gold = 100)
    assertEquals((Arena.Word.Backed.toInt, 100, 200), (lastWord(Dave).word, lastWord(Dave).gold, lastWord(Dave).net))
    zones.words.clear()
    clock.advance(director.bettingMs + 1)
    director.tick()
    assertEquals(Arena.Starting, phase)
    // What nobody backed of Carol's odds: 300 less the 200 Dave's stake can win
    assertEquals((Arena.Word.Returned.toInt, 100), (lastWord(Carol).word, zones.paidTo(Carol)))
    assertEquals(Seq(Alice -> Arenas.Fighter, Bob -> Arenas.Fighter), zones.sentOut.toSeq)
    assertTrue("not launched until they are out", bouts.launched.isEmpty)
    // Out they go (the zones' director says so as each zone does)
    zones.goneOut(Alice)
    director.onMessage(null, gone(Alice))
    assertTrue(bouts.launched.isEmpty)
    zones.goneOut(Bob)
    director.onMessage(null, gone(Bob))
    assertEquals(1, bouts.launched.size)
    val (lobby, bout) = bouts.launched.head
    assertTrue(lobby.isArena)
    assertEquals(Set(Alice, Bob), lobby.players.toArray.toSet)
    assertTrue(Arena.mapsOf(Arena.Duel).contains(com.gridgame.common.WorldRegistry.getFilename(lobby.mapIndex)))
    assertEquals(Arena.minutesOf(Arena.Duel), lobby.durationMinutes)
    assertSame(lobby, lobbies.getLobby(lobby.id))
    // Started: watchable, and a watcher goes out and is let watch it
    director.boutStarted(lobby)
    assertEquals(Arena.Fighting, phase)
    assertTrue(zones.states.last.watchable)
    ask(Carol, ArenaAction.WATCH)
    assertEquals(Carol -> Arenas.Watcher, zones.sentOut.last)
    zones.goneOut(Carol)
    director.onMessage(null, gone(Carol))
    assertEquals(Seq(Carol), bout.watchers.toSeq)
    // A fighter can't watch their own bout
    ask(Alice, ArenaAction.WATCH)
    assertEquals(Arena.Refusal.NoBout.toInt, lastWord(Alice).why)
  }

  /** A zone's word that it took someone out (the zones' director's part is the test's: `goneOut`). */
  private def gone(p: UUID): JsonObject = {
    val m = com.gridgame.server.cluster.ZoneSpec.about("arena-gone", Zone, p, 1L)
    m
  }

  /** The duel's bout under way, Carol having offered evens on Bob with 200 behind it and Dave 100 on Bob. */
  private def underWay(): (Lobby, Bout) = {
    duel()
    ask(Carol, ArenaAction.OFFER, side = 1, odds = Arena.Evens, gold = 200)
    ask(Dave, ArenaAction.BACK, offer = director.bookOf(Tavern).offers.head.id, gold = 100)
    director.tick(GameClock.now() + director.bettingMs + 1)
    for (p <- Seq(Alice, Bob)) { zones.goneOut(p); director.onMessage(null, gone(p)) }
    val (lobby, bout) = bouts.launched.last
    director.boutStarted(lobby)
    zones.words.clear()
    (lobby, bout)
  }

  @Test def theBoutsEndPaysTheBookAndSendsEveryoneBackAMomentLater(): Unit = Sim() { clock =>
    val (lobby, _) = underWay()
    // Bob places first: Dave's 100 comes back with the 100 it won, Carol's 100 left over came back as it closed
    director.boutEnded(lobby, MatchOutcome(UUID.randomUUID(), 90, Seq(PlayerResult(Bob, 3, 0, 1), PlayerResult(Alice, 0, 3, 2)), Map.empty))
    assertEquals(Arena.Settled, phase)
    assertEquals(1, zones.states.last.winner)
    assertEquals((Arena.Word.Won.toInt, 200, 100), (lastWord(Dave).word, lastWord(Dave).pay, lastWord(Dave).net))
    assertEquals((Arena.Word.Lost.toInt, 0, -100), (lastWord(Carol).word, lastWord(Carol).pay, lastWord(Carol).net))
    // Back in the tavern once the result has been shown, not before
    director.tick()
    assertTrue(zones.sentBack.isEmpty)
    clock.advance(director.resultMs)
    director.tick()
    assertEquals(Set(Alice, Bob), zones.sentBack.toSet)
    // A new one may be posted at once
    ask(Carol, ArenaAction.POST, kind = Arena.Duel)
    assertEquals(Arena.Gathering, phase)
  }

  @Test def aFighterLeavingTheBoutForfeitsAndOneSideLeftStandingEndsIt(): Unit = Sim() { _ =>
    val (lobby, bout) = underWay()
    director.leftBout(lobby, Alice)
    assertTrue("the bout ends: Bob is all that is left standing", bout.ended)
    director.tick()
    assertTrue("she goes back to the tavern at once", zones.sentBack.contains(Alice))
    // Ahead on the board as she left, she lost all the same
    director.boutEnded(lobby, MatchOutcome(UUID.randomUUID(), 30, Seq(PlayerResult(Alice, 2, 0, 1), PlayerResult(Bob, 0, 2, 2)), Map.empty))
    assertEquals(1, zones.states.last.winner)
    assertEquals(Arena.Word.Won.toInt, lastWord(Dave).word)
  }

  @Test def everyFighterLeavingTheBoutOrItBeingLostGivesEverythingBack(): Unit = Sim() { _ =>
    val (lobby, bout) = underWay()
    director.leftBout(lobby, Alice)
    director.leftBout(lobby, Bob)
    assertTrue(bout.abandoned)
    assertEquals(Arena.Idle, phase)
    assertEquals((Arena.Word.Void.toInt, 100), (lastWord(Dave).word, zones.paidTo(Dave)))
    // Carol's 100 backed came back void; her other 100 came back as the book closed
    assertEquals(Arena.Word.Void.toInt, lastWord(Carol).word)
    assertNull("its lobby gone", lobbies.getLobby(lobby.id))
    // A lost one the same
    zones.words.clear()
    val (lobby2, _) = underWay()
    director.boutLost(lobby2, "its match server went away")
    assertEquals(Arena.Idle, phase)
    assertEquals((Arena.Word.Void.toInt, 100), (lastWord(Dave).word, zones.paidTo(Dave)))
  }

  @Test def tooFewFightersGoingOutCallsItOffAndNoMatchServerToo(): Unit = Sim() { clock =>
    duel()
    zones.canGo = _ != Bob
    ask(Carol, ArenaAction.OFFER, side = 0, odds = Arena.Evens, gold = 100)
    clock.advance(director.bettingMs + 1)
    director.tick()
    // Bob couldn't be taken: Alice alone is no bout
    zones.goneOut(Alice)
    director.onMessage(null, gone(Alice))
    assertTrue(bouts.launched.isEmpty)
    assertEquals(Arena.Idle, phase)
    assertTrue("alice back", { director.tick(); zones.sentBack.contains(Alice) })
    // No match server to play it: called off, everything back
    zones.canGo = _ => true
    zones.inTavern(Alice)
    duel()
    bouts.refuse = true
    ask(Dave, ArenaAction.OFFER, side = 1, odds = Arena.Evens, gold = 60)
    clock.advance(director.bettingMs + 1)
    director.tick()
    for (p <- Seq(Alice, Bob)) { zones.goneOut(p); director.onMessage(null, gone(p)) }
    assertEquals(Arena.Idle, phase)
    assertEquals(60, zones.paidTo(Dave))
  }

  @Test def theBooksWordToSomeoneAwayWaitsForThemToArrive(): Unit = Sim() { clock =>
    val (lobby, _) = underWay()
    // Dave went out to watch, and is away as the bout ends
    zones.goneOut(Dave)
    director.boutEnded(lobby, MatchOutcome(UUID.randomUUID(), 90, Seq(PlayerResult(Bob, 1, 0, 1), PlayerResult(Alice, 0, 1, 2)), Map.empty))
    val paid = zones.wordsTo(Dave)
    assertEquals("his gold went into what he carries", 200, paid.map(_.pay).sum)
    zones.words.clear()
    // Back in the tavern
    zones.away -= Dave
    zones.inTavern(Dave)
    director.arrived(Dave)
    assertEquals("and the word itself as he arrives, with no gold this time", Seq((Arena.Word.Won.toInt, 0)),
      zones.wordsTo(Dave).map(w => (w.word, w.pay)))
    director.arrived(Dave)
    assertEquals("once", 1, zones.wordsTo(Dave).size)
  }

  @Test def aSeatGivenUpIsFreeAgainAndTheChallengersGivenUpCallsItOff(): Unit = Sim() { _ =>
    zones.inTavern(Alice, Bob, Carol)
    ask(Alice, ArenaAction.POST, kind = Arena.Teams)
    ask(Bob, ArenaAction.JOIN, side = 1)
    ask(Carol, ArenaAction.UNSEAT)
    assertEquals("Carol has no seat to give up", Arena.Refusal.NotSeated.toInt, lastWord(Carol).why)
    ask(Bob, ArenaAction.UNSEAT)
    assertEquals(Seq(Alice), director.bookOf(Tavern).fighters.map(_.player))
    assertEquals("still gathering", Arena.Gathering, phase)
    // Bob sits again, on the other side this time; then the challenger's seat given up calls it all off
    ask(Bob, ArenaAction.JOIN, side = 0)
    assertEquals(Seq(0, 0), director.bookOf(Tavern).fighters.map(_.side))
    ask(Alice, ArenaAction.UNSEAT)
    assertEquals(Arena.Idle, phase)
    assertNull(director.bookOf(Tavern))
    // Nothing to sit in now
    ask(Bob, ArenaAction.JOIN, side = 1)
    assertEquals(Arena.Refusal.NoChallenge.toInt, lastWord(Bob).why)
  }

  @Test def theChallengerCallsItOffWhileItGathersAndNotOnceTheBookIsOpen(): Unit = Sim() { _ =>
    zones.inTavern(Alice, Bob, Carol, Dave)
    ask(Alice, ArenaAction.POST, kind = Arena.Brawl)
    ask(Bob, ArenaAction.JOIN)
    ask(Alice, ArenaAction.CALL_OFF)
    assertEquals(Arena.Idle, phase)
    duel()
    ask(Alice, ArenaAction.CALL_OFF)
    assertEquals("the book open, it is past calling off", Arena.Refusal.Closed.toInt, lastWord(Alice).why)
    ask(Alice, ArenaAction.UNSEAT)
    assertEquals("nor any seat given up", Arena.Refusal.Closed.toInt, lastWord(Alice).why)
    ask(Alice, ArenaAction.BEGIN)
    assertEquals(Arena.Refusal.Closed.toInt, lastWord(Alice).why)
    ask(Alice, ArenaAction.POST, kind = Arena.Duel)
    assertEquals(Arena.Refusal.Busy.toInt, lastWord(Alice).why)
    assertEquals(Arena.Betting, phase)
  }

  @Test def aFreeForAllBeginsOnItsChallengersWordWithThreeSeated(): Unit = Sim() { _ =>
    zones.inTavern(Alice, Bob, Carol, Dave, Erin, Frank, Gail)
    ask(Alice, ArenaAction.POST, kind = Arena.Brawl)
    ask(Bob, ArenaAction.JOIN)
    ask(Carol, ArenaAction.JOIN)
    ask(Bob, ArenaAction.BEGIN)
    assertEquals("only its challenger begins it", Arena.Refusal.NotYours.toInt, lastWord(Bob).why)
    assertEquals(Arena.Gathering, phase)
    ask(Alice, ArenaAction.BEGIN)
    assertEquals(Arena.Betting, phase)
    assertEquals("a side each", Seq(0, 1, 2), director.bookOf(Tavern).fighters.map(_.side))
  }

  @Test def sixSeatedBeginAFreeForAllByThemselvesAndASeventhHasNoSeat(): Unit = Sim() { _ =>
    zones.inTavern(Alice, Bob, Carol, Dave, Erin, Frank, Gail)
    ask(Alice, ArenaAction.POST, kind = Arena.Brawl)
    Seq(Bob, Carol, Dave, Erin).foreach(ask(_, ArenaAction.JOIN))
    assertEquals(Arena.Gathering, phase)
    ask(Frank, ArenaAction.JOIN)
    assertEquals(Arena.Betting, phase)
    assertEquals(6, director.bookOf(Tavern).fighters.size)
    ask(Gail, ArenaAction.JOIN)
    assertEquals(Arena.Refusal.Closed.toInt, lastWord(Gail).why)
  }

  @Test def anOfferTakenOffGivesBackWhatNobodyBackedAndOnlyItsOwnersMayTakeItOff(): Unit = Sim() { _ =>
    zones.inTavern(Erin)
    duel()
    ask(Carol, ArenaAction.WITHDRAW, offer = 1)
    assertEquals("no such offer yet", Arena.Refusal.Gone.toInt, lastWord(Carol).why)
    ask(Carol, ArenaAction.OFFER, side = 1, odds = Arena.Evens, gold = 200)
    val offer = director.bookOf(Tavern).offers.head.id
    ask(Dave, ArenaAction.BACK, offer = offer, gold = 50)
    ask(Dave, ArenaAction.WITHDRAW, offer = offer)
    assertEquals("not Dave's to take off", Arena.Refusal.Gone.toInt, lastWord(Dave).why)
    zones.words.clear()
    ask(Carol, ArenaAction.WITHDRAW, offer = offer)
    assertEquals("what nobody backed of it back: 200 less the 50 Dave's stake wins at evens",
      (Arena.Word.Withdrawn.toInt, 150), (lastWord(Carol).word, zones.paidTo(Carol)))
    // Taken off, it covers nothing more: nobody backs it, and their stake comes back with the word
    ask(Erin, ArenaAction.BACK, offer = offer, gold = 20)
    assertEquals((Arena.Word.Refused.toInt, 20), (lastWord(Erin).word, lastWord(Erin).pay))
    assertEquals("and it is not taken off twice", 150, { ask(Carol, ArenaAction.WITHDRAW, offer = offer); zones.paidTo(Carol) })
  }

  @Test def oneAskedOutWhoCouldNotBeTakenIsOutOfTheBout(): Unit = Sim() { clock =>
    // A free-for-all of three: Carol's zone says she couldn't be taken ("arena-stay"), and it is fought by the two
    zones.inTavern(Alice, Bob, Carol)
    ask(Alice, ArenaAction.POST, kind = Arena.Brawl)
    ask(Bob, ArenaAction.JOIN)
    ask(Carol, ArenaAction.JOIN)
    ask(Alice, ArenaAction.BEGIN)
    clock.advance(director.bettingMs + 1)
    director.tick()
    assertEquals(Arena.Starting, phase)
    Seq(Alice, Bob).foreach { p => zones.goneOut(p); director.onMessage(null, gone(p)) }
    assertTrue("waiting for Carol", bouts.launched.isEmpty)
    director.onMessage(null, com.gridgame.server.cluster.ZoneSpec.about("arena-stay", Zone, Carol, 1L))
    assertEquals("launched with whoever went", 1, bouts.launched.size)
    assertEquals(Set(Alice, Bob), bouts.launched.head._1.players.asScala.toSet)
  }

  @Test def aDuelOneOfWhomCouldNotBeTakenIsCalledOffAndTheOtherSentBack(): Unit = Sim() { clock =>
    duel()
    clock.advance(director.bettingMs + 1)
    director.tick()
    zones.goneOut(Alice)
    director.onMessage(null, gone(Alice))
    director.onMessage(null, com.gridgame.server.cluster.ZoneSpec.about("arena-stay", Zone, Bob, 1L))
    assertTrue("one side left: no bout", bouts.launched.isEmpty)
    assertEquals(Arena.Idle, phase)
    director.tick()
    assertEquals("Alice back in the tavern", Seq(Alice), zones.sentBack.toSeq)
  }
}
