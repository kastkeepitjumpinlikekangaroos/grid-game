package com.gridgame.common.model

import com.gridgame.common.WorldRegistry
import org.junit.Assert._
import org.junit.Test

/**
 * The MMO's quests as data, and the rules a quest log keeps (design/mmo.md, *Quests*): someone for
 * each zone, each with a quest to kill so many of a mob; a quest taken once, counting kills of its
 * own mob while it is active and no further than it asks, handed in only with them all, given up
 * only while it is active; and a log said by someone else (the server to a client, a zone to the
 * next) kept inside those rules.
 */
class QuestTest {
  private val Rats = QuestDef.get(0)

  @Test def everyZoneHasSomeoneWithAQuest(): Unit = {
    assertEquals("someone in every zone, and one each", WorldRegistry.MmoZones.sorted, NpcDef.all.map(_.zone).sorted)
    assertEquals("ids from 0, in order", NpcDef.all.indices.map(_.toByte), NpcDef.all.map(_.id))
    assertEquals("nobody's key twice", NpcDef.all.size, NpcDef.all.map(_.key.toLowerCase).distinct.size)
    assertEquals("nobody's name twice", NpcDef.all.size, NpcDef.all.map(_.name).distinct.size)
    assertEquals("nobody's look twice", NpcDef.all.size, NpcDef.all.map(_.look).distinct.size)
    for (n <- NpcDef.all) {
      assertSame(n, NpcDef.get(n.id))
      assertSame("by the name a map gives them, whatever its case", n, NpcDef.named(n.key.toUpperCase))
      assertEquals(Seq(n), NpcDef.in(n.zone))
      assertTrue(s"${n.name} wears a character's look, not a mob's", CharacterDef.isValid(n.look.id))
      assertTrue(s"${n.name} is something", n.role.nonEmpty)
      assertEquals(s"${n.name} has a quest", 1, QuestDef.givenBy(n).size)
    }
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
    assertEquals("a quest for every mob, and each mob one quest's", CharacterDef.mobs.map(_.id).toSet, QuestDef.all.map(_.mob).toSet)
    for (q <- QuestDef.all) {
      assertSame(q, QuestDef.get(q.id))
      assertTrue(s"'${q.title}' is for a mob", CharacterDef.isMob(q.mob.id))
      assertSame(q.target, CharacterDef.get(q.mob))
      assertEquals(q.giver.zone, q.zone)
      // "X should be reasonably large so this takes the player a while": by the kind of mob, the
      // ones that run by the dozen and the ones that lumber one fight at a time
      val lumbers = q.target.moveSpeed < 0.6f
      assertTrue(s"'${q.title}' asks for ${q.count} ${q.target.displayName}",
        if (lumbers) q.count >= 20 && q.count <= 30 else q.count >= 40 && q.count <= 60)
      for ((what, text) <- Seq("offer" -> q.offer, "underway" -> q.underway, "ready" -> q.ready, "thanks" -> q.thanks))
        assertTrue(s"'${q.title}' says something as its $what", text.length > 15)
      assertTrue("a kill of its mob counts toward it", QuestDef.countingKillsOf(q.mob.id).contains(q))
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
