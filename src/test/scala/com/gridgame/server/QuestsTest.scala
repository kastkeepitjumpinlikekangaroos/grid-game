package com.gridgame.server

import com.gridgame.common.model._
import com.gridgame.common.protocol._
import com.gridgame.server.cluster.ZoneSpec
import com.gridgame.server.game.{Carried, MobState, ZoneRules}
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import scala.collection.mutable

/**
 * The quests of the MMO's world as a zone's server keeps them (design/mmo.md, *Quests*; server/game
 * `Quests`), on a clock of the test's own: a quest taken from its giver by someone standing by them
 * and by nobody further off, once; a kill counted for whoever struck the last blow, toward a quest
 * that counts that mob, while it is active and no further than its count; handed in to its giver
 * with every kill made and not before; given up from anywhere, its kills lost; each change told to
 * its player and to nobody else, each refusal with why; the log carried through a gate, sent whole to
 * an arrival, forgotten with a leaver; and none of it in a match.
 */
class QuestsTest {
  private val Size = 260
  // Where the zone's giver stands, and its mobs' camp: further apart than anyone is told of a mob from
  private val Nx = 20
  private val Ny = 20
  private val Cx = 160
  private val Cy = 160

  private val Rats = QuestDef.get(0)
  private val Aldric = Rats.giver
  private val Boars = QuestDef.get(1)

  private def map(mob: String = "GiantRat", count: Int = 3, giver: String = "aldric", gates: Seq[Gate] = Nil): WorldData = {
    val tiles = Array.fill[Tile](Size, Size)(Tile.Grass)
    new WorldData("quests", Size, Size, tiles, Seq(new Position(8, 8)), "sky", Nil, gates, null,
      Seq(Camp(Cx, Cy, 6, mob, count)), Seq(Npc(giver, Nx, Ny)))
  }

  private def zone(clock: com.gridgame.common.GameClock.Manual, on: WorldData = map()): SimMatch = {
    val m = new SimMatch(clock, on, persistent = true)
    m.instance.mobRandom = new java.util.Random(7)
    m
  }

  private var seq = 0
  private def ask(m: TestMatch, p: Player, action: Byte, q: QuestDef): Seq[QuestPacket] = ask(m, p, action, q.id)
  private def ask(m: TestMatch, p: Player, action: Byte, quest: Int): Seq[QuestPacket] = {
    seq += 1
    assertFalse("nothing of it is anyone else's to hear",
      m.instance.handler.processPacket(PacketSerializer.deserialize(new QuestPacket(seq, p.getId, action, quest).serialize()), null, null))
    quests(m, p)
  }
  private def quests(m: TestMatch, p: Player): Seq[QuestPacket] = m.tcpSent(p).collect { case q: QuestPacket => q }
  private def log(m: TestMatch, p: Player): QuestLog = m.instance.questLogOf(p.getId)
  private def at(p: Player, x: Int, y: Int): Unit = p.setPosition(new Position(x, y))
  private def mobs(m: SimMatch): Seq[MobState] = m.instance.mobCamps.flatMap(_.mobs).toSeq

  /** What `p` was told of `q`: its state, its kills, what changed. */
  private def said(packets: Seq[QuestPacket], q: QuestDef): Seq[(Byte, Int, Byte)] =
    packets.collect { case s if s.getAction == QuestAction.STATE && s.getQuest == q.id => (s.getState, s.getProgress, s.getWord) }
  private def refusals(packets: Seq[QuestPacket]): Seq[Byte] =
    packets.collect { case r if r.getAction == QuestAction.REFUSED => r.getWord }

  /** `killer` kills one of the camp's living mobs with a shot of theirs, standing beside it. */
  private def kill(m: SimMatch, killer: Player): MobState = {
    val mob = mobs(m).find(!_.player.isDead).getOrElse(throw new AssertionError("no mob left alive"))
    val back = killer.getPosition
    val mp = mob.player.getPosition
    at(killer, mp.getX + 2, mp.getY)
    mob.player.setHealth(1)
    m.launch(killer, ProjectileType.NORMAL, -1f, 0f)
    var ticks = 0
    while (!mob.player.isDead && ticks < 40) { m.tick(); ticks += 1 }
    assertTrue("the mob was killed", mob.player.isDead)
    killer.setPosition(back)
    killer.setHealth(killer.getMaxHealth)
    mob
  }

  @Test def aQuestIsTakenFromItsGiverByWhoeverStandsByThem(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 3, Ny)
    val other = m.join(CharacterId.Spaceman, Nx + 2, Ny + 2)
    m.clearSent()
    val heard = ask(m, p, QuestAction.ACCEPT, Rats)
    assertEquals("active, with no kills yet, and taken just now", Seq((QuestState.Active, 0, QuestChange.ACCEPTED)), said(heard, Rats))
    assertTrue(log(m, p).isActive(Rats.id))
    assertEquals(1, log(m, p).active)
    assertTrue("nobody else hears of it", quests(m, other).isEmpty)
    assertTrue("nor has it", log(m, other).isEmpty)
    // Taken once: asked again, it is refused, and nothing changes
    assertEquals(Seq(QuestRefusal.ALREADY), refusals(ask(m, p, QuestAction.ACCEPT, Rats)))
    assertEquals(1, log(m, p).active)
  }

  @Test def nobodyTakesAQuestFromFurtherOffThanATalk(): Unit = Sim() { clock =>
    val m = zone(clock)
    val reach = Quest.TalkCells + Quest.TalkSlackCells
    val near = Math.floor(reach).toInt
    val p = m.join(CharacterId.Wizard, Nx + near + 1, Ny)
    assertTrue(p.getPosition.getX - Nx > reach)
    assertEquals("a cell too far", Seq(QuestRefusal.TOO_FAR), refusals(ask(m, p, QuestAction.ACCEPT, Rats)))
    assertFalse(log(m, p).isActive(Rats.id))
    at(p, Nx + near, Ny)
    assertEquals("and at the last cell that isn't, taken", Seq((QuestState.Active, 0, QuestChange.ACCEPTED)),
      said(ask(m, p, QuestAction.ACCEPT, Rats), Rats))
  }

  @Test def aQuestWhoseGiverIsInAnotherZoneIsNotTakenHere(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 1, Ny)
    assertNotEquals(Aldric.zone, Boars.zone)
    assertEquals(Seq(QuestRefusal.TOO_FAR), refusals(ask(m, p, QuestAction.ACCEPT, Boars)))
    assertEquals("nor a quest there isn't", Seq(QuestRefusal.UNKNOWN), refusals(ask(m, p, QuestAction.ACCEPT, QuestDef.Count.toByte)))
    assertEquals("nor anything only a server says", Seq(QuestRefusal.UNKNOWN), refusals(ask(m, p, QuestAction.STATE, Rats)))
    assertTrue(log(m, p).isEmpty)
  }

  @Test def theDeadTakeNothingAndHandNothingIn(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 1, Ny)
    p.setHealth(0)
    assertTrue(p.isDead)
    assertEquals(Seq(QuestRefusal.DEAD), refusals(ask(m, p, QuestAction.ACCEPT, Rats)))
    p.setHealth(p.getMaxHealth)
    ask(m, p, QuestAction.ACCEPT, Rats)
    log(m, p).set(Rats.id, QuestState.Active, Rats.count)
    p.setHealth(0)
    assertEquals(Seq(QuestRefusal.DEAD), refusals(ask(m, p, QuestAction.TURN_IN, Rats)))
    assertTrue("still theirs to hand in", log(m, p).isReady(Rats))
  }

  @Test def aKillCountsForWhoeverStruckTheLastBlow(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 1, Ny)
    val other = m.join(CharacterId.Spaceman, Nx + 2, Ny)
    ask(m, p, QuestAction.ACCEPT, Rats)
    ask(m, other, QuestAction.ACCEPT, Rats)
    m.clearSent()
    kill(m, p)
    assertEquals("one kill, told as a kill", Seq((QuestState.Active, 1, QuestChange.PROGRESS)), said(quests(m, p), Rats))
    assertEquals(1, log(m, p).progress(Rats.id))
    assertEquals("and nothing for someone who has the quest and didn't strike the blow", 0, log(m, other).progress(Rats.id))
    assertTrue(quests(m, other).isEmpty)
    kill(m, other)
    assertEquals(1, log(m, p).progress(Rats.id))
    assertEquals(1, log(m, other).progress(Rats.id))
    assertEquals(Seq((QuestState.Active, 1, QuestChange.PROGRESS)), said(quests(m, other), Rats))
    assertEquals("nothing is scored for a mob, as before", 0, m.instance.killTracker.getKills(p.getId))
  }

  @Test def aKillCountsNothingForSomeoneWithoutTheQuest(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 1, Ny)
    m.clearSent()
    kill(m, p)
    assertTrue("nothing to count it toward", log(m, p).isEmpty)
    assertTrue("and nothing said", quests(m, p).isEmpty)
    // Taken after: it starts from nothing
    ask(m, p, QuestAction.ACCEPT, Rats)
    assertEquals(0, log(m, p).progress(Rats.id))
  }

  @Test def onlyTheQuestsOwnMobCounts(): Unit = Sim() { clock =>
    // A zone whose giver wants rats, with boars in its camp
    val m = zone(clock, map(mob = "WildBoar"))
    val p = m.join(CharacterId.Wizard, Nx + 1, Ny)
    ask(m, p, QuestAction.ACCEPT, Rats)
    m.clearSent()
    kill(m, p)
    assertEquals("a boar is no rat", 0, log(m, p).progress(Rats.id))
    assertTrue(quests(m, p).isEmpty)
  }

  @Test def aQuestCountsNoFurtherThanItAsksFor(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 1, Ny)
    ask(m, p, QuestAction.ACCEPT, Rats)
    log(m, p).set(Rats.id, QuestState.Active, Rats.count - 1)
    assertFalse(log(m, p).isReady(Rats))
    m.clearSent()
    kill(m, p)
    assertEquals("the last of them", Seq((QuestState.Active, Rats.count, QuestChange.PROGRESS)), said(quests(m, p), Rats))
    assertTrue(log(m, p).isReady(Rats))
    kill(m, p)
    assertEquals("and one more is nothing more", Rats.count, log(m, p).progress(Rats.id))
    assertTrue("nor said", quests(m, p).isEmpty)
  }

  @Test def aQuestIsHandedInToItsGiverWithEveryKillMadeAndNotBefore(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 1, Ny)
    assertEquals("nothing to hand in", Seq(QuestRefusal.NOT_HELD), refusals(ask(m, p, QuestAction.TURN_IN, Rats)))
    ask(m, p, QuestAction.ACCEPT, Rats)
    log(m, p).set(Rats.id, QuestState.Active, Rats.count - 1)
    assertEquals("a kill short", Seq(QuestRefusal.NOT_READY), refusals(ask(m, p, QuestAction.TURN_IN, Rats)))
    assertTrue(log(m, p).isActive(Rats.id))
    log(m, p).set(Rats.id, QuestState.Active, Rats.count)
    // Every kill made, but out in the wilds: its giver is where it is handed in
    at(p, Cx, Cy)
    assertEquals(Seq(QuestRefusal.TOO_FAR), refusals(ask(m, p, QuestAction.TURN_IN, Rats)))
    assertTrue(log(m, p).isActive(Rats.id))
    at(p, Nx - 2, Ny + 2)
    assertEquals(Seq((QuestState.Done, Rats.count, QuestChange.TURNED_IN)), said(ask(m, p, QuestAction.TURN_IN, Rats), Rats))
    assertTrue(log(m, p).isDone(Rats.id))
    assertEquals(0, log(m, p).active)
    // Done is done: not handed in twice, not taken again, not given up
    assertEquals(Seq(QuestRefusal.ALREADY), refusals(ask(m, p, QuestAction.TURN_IN, Rats)))
    assertEquals(Seq(QuestRefusal.ALREADY), refusals(ask(m, p, QuestAction.ACCEPT, Rats)))
    assertEquals(Seq(QuestRefusal.NOT_HELD), refusals(ask(m, p, QuestAction.ABANDON, Rats)))
    assertTrue(log(m, p).isDone(Rats.id))
    // and a rat killed after counts toward nothing
    m.clearSent()
    kill(m, p)
    assertTrue(quests(m, p).isEmpty)
  }

  @Test def aQuestIsGivenUpFromAnywhereAndItsKillsAreLost(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 1, Ny)
    assertEquals("nothing to give up", Seq(QuestRefusal.NOT_HELD), refusals(ask(m, p, QuestAction.ABANDON, Rats)))
    ask(m, p, QuestAction.ACCEPT, Rats)
    kill(m, p)
    assertEquals(1, log(m, p).progress(Rats.id))
    at(p, Cx + 40, Cy + 40)
    m.clearSent()
    assertEquals("far from its giver", Seq((QuestState.None, 0, QuestChange.ABANDONED)), said(ask(m, p, QuestAction.ABANDON, Rats), Rats))
    assertTrue(log(m, p).isEmpty)
    // There to take again, from nothing
    at(p, Nx + 1, Ny)
    assertEquals(Seq((QuestState.Active, 0, QuestChange.ACCEPTED)), said(ask(m, p, QuestAction.ACCEPT, Rats), Rats))
  }

  @Test def anArrivalIsSentTheirLogAndCarriesItThroughAGate(): Unit = Sim() { clock =>
    // A gate on the zone's east edge, and what the zone's server hears as someone goes through it
    val gate = Gate("east", "wildwood", "west", Size - 6, 100, 6, 7, Size - 12, 103)
    val m = zone(clock, map(gates = Seq(gate)))
    val went = mutable.Buffer[Carried]()
    m.instance.zone = new ZoneRules {
      def shut(zone: String): Byte = 0
      def crossed(player: Player, g: Gate, carried: Carried): Unit = went += carried
      def moved(player: Player, carried: Carried): Unit = went += carried
      def killedFromAfar(killerId: UUID, victimId: UUID, victimCharacter: Byte): Unit = ()
    }
    // Arriving at the hub afresh: told to forget whatever log their client had, and nothing follows
    val p = m.arrive(CharacterId.Wizard)
    val first = quests(m, p)
    assertEquals(Seq(QuestAction.LOG), first.map(_.getAction))
    assertTrue(log(m, p).isEmpty)
    // A quest under way and one handed in, then out through the gate
    at(p, Nx + 1, Ny)
    ask(m, p, QuestAction.ACCEPT, Rats)
    log(m, p).set(Rats.id, QuestState.Active, 17)
    log(m, p).set(Boars.id, QuestState.Done, Boars.count)
    at(p, gate.padX - 1, gate.padY + 3)
    clock.advance(5000)
    assertTrue("the step onto the pad is taken", m.move(p, gate.padX, gate.padY + 3, gapMs = 100) || went.nonEmpty)
    assertEquals("gone through, once", 1, went.size)
    val entries = Seq(QuestLog.Entry(Rats.id, QuestState.Active, 17), QuestLog.Entry(Boars.id, QuestState.Done, Boars.count))
    assertEquals("carrying their log", entries, went.head.quests)
    assertTrue("which this zone no longer keeps", log(m, p).isEmpty)
    // As the control link carries it, and back
    assertEquals(entries, ZoneSpec.carriedFrom(ZoneSpec.carriedJson(went.head)).quests)
    assertFalse("a log of nothing says nothing", ZoneSpec.carriedJson(went.head.copy(quests = Nil)).has("quests"))
    // The zone across puts it back, and sends it whole: forget yours, then each quest held
    val across = zone(clock)
    val q = across.arrive(CharacterId.Wizard, new Position(40, 40), went.head, p.getId)
    assertEquals(entries, across.instance.questLogOf(q.getId).entries)
    val told = quests(across, q)
    assertEquals(QuestAction.LOG, told.head.getAction)
    assertEquals(Seq((QuestState.Active, 17, QuestChange.SYNC)), said(told.tail, Rats))
    assertEquals(Seq((QuestState.Done, Boars.count, QuestChange.SYNC)), said(told.tail, Boars))
    assertEquals(3, told.size)
    // and it goes on from where it was
    kill(across, q)
    assertEquals(18, across.instance.questLogOf(q.getId).progress(Rats.id))
  }

  @Test def aLeaverIsForgotten(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 1, Ny)
    ask(m, p, QuestAction.ACCEPT, Rats)
    assertFalse(log(m, p).isEmpty)
    m.instance.handler.removePlayer(p.getId)
    assertTrue(log(m, p).isEmpty)
    // Back in at the hub afresh, as from a zone server that was lost: nothing of the last visit
    val again = m.arrive(CharacterId.Wizard, id = p.getId)
    assertEquals(Seq(QuestAction.LOG), quests(m, again).map(_.getAction))
    assertTrue(log(m, again).isEmpty)
  }

  @Test def aMatchHasNoQuests(): Unit = Sim() { clock =>
    // A lobby's match played on a map with someone standing in it: nothing is taken and nothing said
    val m = new SimMatch(clock, map())
    val p = m.join(CharacterId.Wizard, Nx + 1, Ny)
    assertTrue(ask(m, p, QuestAction.ACCEPT, Rats).isEmpty)
    assertTrue(log(m, p).isEmpty)
  }

  @Test def aRefusalIsWrittenInTheMatchsJournal(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 30, Ny)
    ask(m, p, QuestAction.ACCEPT, Rats)
    at(p, Nx + 1, Ny)
    ask(m, p, QuestAction.ACCEPT, Rats)
    val lines = m.instance.journal.lines
    assertTrue(lines.mkString("\n"), lines.exists(l => l.contains("quest refused (too far from its giver)") && l.contains(Rats.title)))
    assertTrue(lines.mkString("\n"), lines.exists(l => l.contains(s"took the quest '${Rats.title}' from ${Aldric.name}")))
  }
}
