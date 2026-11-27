package com.gridgame.common.model

import com.gridgame.common.WorldRegistry
import org.junit.Assert._
import org.junit.Test

/**
 * The MMO's quests as data, and the rules a quest log keeps (design/mmo.md, *Quests*): five people
 * in each zone, one for each of its lands' mobs, each with a quest to kill so many of it; a quest
 * taken once, counting kills of its own mob while it is active and no further than it asks, handed
 * in only with them all, given up only while it is active; and a log said by someone else (the
 * server to a client, a zone to the next) kept inside those rules.
 */
class QuestTest {
  private val Rats = QuestDef.get(0)

  @Test def everyZoneHasSomeoneWithAQuestForEachOfItsMobs(): Unit = {
    // Five in every zone, one for each of its lands' mobs: the first nine the zones' first givers, in
    // the order of the zones' quests, then each zone's other four in that order
    assertEquals("five in every zone", WorldRegistry.MmoZones.flatMap(z => Seq.fill(5)(z)).sorted, NpcDef.all.map(_.zone).sorted)
    assertEquals("ids from 0, in order", NpcDef.all.indices.map(_.toByte), NpcDef.all.map(_.id))
    assertEquals("the zones' first givers first, one a zone", WorldRegistry.MmoZones.sorted, NpcDef.all.take(9).map(_.zone).sorted)
    assertEquals("then each zone's four together, in the first nine's order", NpcDef.all.take(9).map(_.zone).flatMap(z => Seq.fill(4)(z)),
      NpcDef.all.drop(9).map(_.zone))
    assertEquals("nobody's key twice", NpcDef.all.size, NpcDef.all.map(_.key.toLowerCase).distinct.size)
    assertEquals("nobody's name twice", NpcDef.all.size, NpcDef.all.map(_.name).distinct.size)
    assertEquals("nobody's look twice", NpcDef.all.size, NpcDef.all.map(_.look).distinct.size)
    assertFalse("nobody in the Wizard's, the face of the game", NpcDef.all.exists(_.look == CharacterId.Wizard))
    for (n <- NpcDef.all) {
      assertSame(n, NpcDef.get(n.id))
      assertSame("by the name a map gives them, whatever its case", n, NpcDef.named(n.key.toUpperCase))
      assertTrue(s"${n.name} is among whoever stands in ${n.zone}", NpcDef.in(n.zone).contains(n))
      assertTrue(s"${n.name}'s key is a word a map can name them by", n.key.matches("[a-z]+"))
      assertTrue(s"${n.name} wears a character's look, not a mob's", CharacterDef.isValid(n.look.id))
      assertTrue(s"${n.name} is something", n.role.nonEmpty)
      assertEquals(s"${n.name} has a quest", 1, QuestDef.givenBy(n).size)
    }
    for (z <- WorldRegistry.MmoZones)
      assertEquals(s"$z's in id order", NpcDef.all.filter(_.zone == z), NpcDef.in(z))
    assertNull(NpcDef.get(99))
    assertNull(NpcDef.get(-1))
    assertNull(NpcDef.named("nobody"))
    assertNull(NpcDef.named(null))
    assertEquals(Nil, QuestDef.givenBy(null))
  }

  @Test def everyQuestIsToKillSoManyOfAMob(): Unit = {
    assertEquals(QuestDef.Count, QuestDef.all.size)
    assertEquals("ids from 0, in order", QuestDef.all.indices.map(_.toByte), QuestDef.all.map(_.id))
    assertEquals("no title twice", QuestDef.Count, QuestDef.all.map(_.title).distinct.size)
    // A quest for every mob there is (each of a zone's five lands has a mob of its own), and each
    // mob one quest's: the first nine for the first nine mobs there were, the zones' first
    assertEquals("a quest for every mob", CharacterDef.mobs.map(_.id).toSet, QuestDef.all.map(_.mob).toSet)
    assertEquals("and each one quest's", CharacterDef.mobs.size, QuestDef.Count)
    assertEquals("the zones' first givers' for the first nine mobs", CharacterDef.mobs.take(9).map(_.id).toSet,
      QuestDef.all.take(9).map(_.mob).toSet)
    assertEquals("each giver's quest has their id", QuestDef.all.map(_.id), QuestDef.all.map(_.giver.id))
    for (q <- QuestDef.all) {
      assertSame(q, QuestDef.get(q.id))
      assertTrue(s"'${q.title}' is for a mob", CharacterDef.isMob(q.mob.id))
      assertSame(q.target, CharacterDef.get(q.mob))
      assertEquals(q.giver.zone, q.zone)
      // How many is by how many its land holds (WorldMapsTest holds each to its land's mobs): the ones
      // that run by the dozen, the ones that lumber by the handful, and no quest of a kill or two
      val lumbers = q.target.moveSpeed < 0.6f
      assertTrue(s"'${q.title}' asks for ${q.count} ${q.target.displayName}",
        if (lumbers) q.count >= 6 && q.count <= 30 else q.count >= 15 && q.count <= 60)
      for ((what, text) <- Seq("offer" -> q.offer, "underway" -> q.underway, "ready" -> q.ready, "thanks" -> q.thanks))
        assertTrue(s"'${q.title}' says something as its $what", text.length > 15)
      assertTrue(s"'${q.title}' is short enough for the tracker", q.title.length <= 24)
      assertTrue("a kill of its mob counts toward it", QuestDef.countingKillsOf(q.mob.id).contains(q))
      assertEquals("and toward no other", 1, QuestDef.countingKillsOf(q.mob.id).length)
    }
    assertNull(QuestDef.get(QuestDef.Count))
    assertNull(QuestDef.get(-1))
    assertEquals("a player's death counts toward none", 0, QuestDef.countingKillsOf(CharacterId.Wizard.id).length)
  }

  @Test def aQuestIsTakenOnceAndCountsItsOwnMobNoFurtherThanItAsks(): Unit = {
    val log = new QuestLog
    assertTrue(log.isEmpty)
    assertEquals(QuestState.None, log.state(Rats.id))
    var counted = 0
    // Not taken: a kill is nothing
    log.killed(Rats.mob.id, _ => counted += 1)
    assertEquals(0, counted)
    assertTrue(log.accept(Rats))
    assertFalse("once", log.accept(Rats))
    assertFalse(log.accept(null))
    assertTrue(log.isActive(Rats.id))
    assertEquals(1, log.active)
    assertFalse(log.isEmpty)
    // Another quest's mob is nothing to it
    log.killed(CharacterId.Yeti.id, _ => counted += 1)
    assertEquals(0, log.progress(Rats.id))
    for (n <- 1 to Rats.count) {
      assertFalse(s"not ready at ${n - 1}", log.isReady(Rats))
      log.killed(Rats.mob.id, q => { assertSame(Rats, q); counted += 1 })
      assertEquals(n, log.progress(Rats.id))
    }
    assertEquals(Rats.count, counted)
    assertTrue(log.isReady(Rats))
    log.killed(Rats.mob.id, _ => counted += 1)
    assertEquals("no further than it asks", Rats.count, log.progress(Rats.id))
    assertEquals("and nothing counted", Rats.count, counted)
  }

  @Test def aQuestIsHandedInOnlyWithEveryKillAndGivenUpOnlyWhileActive(): Unit = {
    val log = new QuestLog
    assertFalse("not taken", log.turnIn(Rats))
    assertFalse(log.abandon(Rats))
    log.accept(Rats)
    log.set(Rats.id, QuestState.Active, Rats.count - 1)
    assertFalse("a kill short", log.turnIn(Rats))
    assertTrue(log.isActive(Rats.id))
    // Given up, its kills are lost, and it is there to take again
    assertTrue(log.abandon(Rats))
    assertEquals(QuestState.None, log.state(Rats.id))
    assertEquals(0, log.progress(Rats.id))
    assertTrue(log.accept(Rats))
    assertEquals(0, log.progress(Rats.id))
    log.set(Rats.id, QuestState.Active, Rats.count)
    assertTrue(log.turnIn(Rats))
    assertTrue(log.isDone(Rats.id))
    assertEquals(0, log.active)
    assertFalse("done is done", log.turnIn(Rats) || log.abandon(Rats) || log.accept(Rats))
    var counted = 0
    log.killed(Rats.mob.id, _ => counted += 1)
    assertEquals("and counts nothing more", 0, counted)
  }

  @Test def aLogSaidBySomeoneElseStaysInsideTheRules(): Unit = {
    val log = new QuestLog
    log.set(Rats.id, QuestState.Active, 100000)
    assertEquals("no more kills than it asks for", Rats.count, log.progress(Rats.id))
    log.set(Rats.id, QuestState.Active, -5)
    assertEquals(0, log.progress(Rats.id))
    log.set(Rats.id, 9.toByte, 3)
    assertEquals("a state there isn't changes nothing", QuestState.Active, log.state(Rats.id))
    log.set(99, QuestState.Active, 3)
    log.set(-1, QuestState.Active, 3)
    assertEquals("nor a quest there isn't", 1, log.entries.size)
    assertEquals(QuestState.None, log.state(99))
    assertEquals(0, log.progress(99))
    log.set(Rats.id, QuestState.None, 7)
    assertTrue("nothing kept of a quest not held", log.isEmpty && log.progress(Rats.id) == 0)
    // What is carried through a gate, and put back
    log.set(2, QuestState.Active, 11)
    log.set(5, QuestState.Done, QuestDef.get(5).count)
    val carried = log.entries
    assertEquals(Seq(QuestLog.Entry(2, QuestState.Active, 11), QuestLog.Entry(5, QuestState.Done, QuestDef.get(5).count)), carried)
    val next = new QuestLog
    next.set(7, QuestState.Active, 1)
    next.restore(carried)
    assertEquals("as carried, and nothing else", carried, next.entries)
    next.clear()
    assertTrue(next.isEmpty)
  }

  @Test def someoneIsTalkedToFromNoFurtherThanATalk(): Unit = {
    val npc = Npc("aldric", 50, 50)
    assertSame(NpcDef.named("aldric"), npc.who)
    assertNull("someone the game doesn't know stands nowhere", Npc("nobody", 1, 1).who)
    assertFalse("in the town", npc.inTheWilds)
    assertTrue("out in a land of the zone's", Npc("elsie", 1, 1, "pasture").inTheWilds)
    assertTrue(Quest.inReach(npc, 50, 50))
    assertTrue("at the end of a talk", Quest.inReach(npc, 50 + Quest.TalkCells, 50))
    assertFalse("and a hair past it", Quest.inReach(npc, 50 + Quest.TalkCells + 0.01, 50))
    assertTrue("the server's slack", Quest.inReach(npc, 50 + Quest.TalkCells + Quest.TalkSlackCells, 50, Quest.TalkSlackCells))
    assertFalse(Quest.inReach(npc, 50 + Quest.TalkCells + Quest.TalkSlackCells + 0.01, 50, Quest.TalkSlackCells))
    assertFalse(Quest.inReach(null, 50, 50))
    // Whoever is nearest, of those near enough
    val tiles = Array.fill[Tile](60, 100)(Tile.Grass)
    val world = new WorldData("w", 100, 60, tiles, Seq(new Position(1, 1)), npcs = Seq(npc, Npc("rowan", 58, 50)))
    assertEquals(2, world.npcCount)
    assertSame(npc, world.npcNear(52, 50, 4))
    assertEquals(Npc("rowan", 58, 50), world.npcNear(55, 50, 4))
    assertNull(world.npcNear(54, 55, 4))
    assertSame(npc, world.npc("ALDRIC"))
    assertNull(world.npc("mort"))
    assertNull("a lobby's map has nobody", WorldData.createEmpty(20, 20).npcNear(10, 10, 100))
  }
}
