package com.gridgame.common.model

import com.gridgame.common.{Constants, WorldRegistry}
import org.junit.Assert._
import org.junit.Test

import java.util.UUID

/**
 * The people of the MMO's towns as data (design/mmo.md, *Townsfolk*): how one is told from a
 * player, a lobby's bot and a mob by its id alone, how tough one is, and who lives in each zone's
 * town: roster characters, each with a primary that can hurt whoever the town is after, from as
 * near as it stands to strike.
 */
class TownsfolkTest {
  @Test def oneIsToldByItsIdAlone(): Unit = {
    for (n <- Seq(0, 1, 23, 5000)) {
      val id = Townsfolk.id(n)
      assertTrue(Townsfolk.is(id))
      assertTrue("a mob's id too: left off every tally a mob is left off", Mob.is(id))
      assertTrue("and a bot's: it picks nothing up and is saved in no results", TeamAssignment.isBot(id))
    }
    assertEquals("an id each", 100, (0 until 100).map(Townsfolk.id).distinct.size)
    // No mob a zone could ever have is taken for one, nor a lobby's bot, nor a player
    for (n <- Seq(0, 1, 760, 1 << 20)) assertFalse(s"mob $n", Townsfolk.is(Mob.id(n)))
    assertFalse(Townsfolk.is(new UUID(0L, 1L)))
    assertFalse(Townsfolk.is(new UUID(0L, 7001L)))
    assertFalse(Townsfolk.is(UUID.randomUUID()))
    assertFalse(Townsfolk.is(new UUID(1L, (1L << 40) + (1L << 30))))
    assertFalse(Townsfolk.is(null))
  }

  @Test def oneIsTougherThanTheCharacterWhoseLookItWears(): Unit = {
    val crusader = CharacterDef.get(CharacterId.Crusader)
    assertEquals(crusader.maxHealth, Townsfolk.healthOf(UUID.randomUUID(), crusader))
    assertEquals(crusader.maxHealth * Townsfolk.HealthTimes, Townsfolk.healthOf(Townsfolk.id(3), crusader))
    assertTrue(Townsfolk.HealthTimes >= 2)
    // Both ends give a player their character through here, so a health bar has the right whole
    val one = new Player(Townsfolk.id(3), Townsfolk.Name, new Position(1, 1), 0)
    one.setCharacterId(CharacterId.Crusader.id)
    assertEquals(crusader.maxHealth * Townsfolk.HealthTimes, one.getMaxHealth)
    val player = new Player(UUID.randomUUID(), "p", new Position(1, 1), 0)
    player.setCharacterId(CharacterId.Crusader.id)
    assertEquals(crusader.maxHealth, player.getMaxHealth)
    val mob = new Player(Mob.id(3), "Yeti", new Position(1, 1), 0)
    mob.setCharacterId(CharacterId.Yeti.id)
    assertEquals(CharacterDef.get(CharacterId.Yeti).maxHealth, mob.getMaxHealth)
  }

  @Test def everyZonesTownHasPeopleOfItsOwn(): Unit = {
    assertEquals("a town for each zone", WorldRegistry.MmoZones.toSet, Townsfolk.zones.keySet)
    for (zone <- WorldRegistry.MmoZones) {
      val looks = Townsfolk.looksIn(WorldRegistry.mmoZoneTitle(zone))
      assertEquals(s"$zone: by its region's name", Townsfolk.zones(zone), looks)
      assertTrue(s"$zone: a few kinds of people, not one or the whole roster: ${looks.size}", looks.size >= 6 && looks.size <= 10)
      assertEquals(s"$zone: nobody twice", looks.size, looks.distinct.size)
      assertTrue(s"$zone: some who strike from beside whoever they are after and some from across the street: " +
          looks.map(l => s"${l.name} ${Townsfolk.standOffCells(CharacterDef.get(l))}").mkString(", "),
        looks.exists(l => Townsfolk.standOffCells(CharacterDef.get(l)) <= 3f) && looks.exists(l => Townsfolk.standOffCells(CharacterDef.get(l)) >= 4f))
    }
    // No two towns the same people
    assertEquals(WorldRegistry.MmoZones.size, WorldRegistry.MmoZones.map(Townsfolk.zones).distinct.size)
    // A town of no zone's has people all the same
    assertTrue(Townsfolk.looksIn("Nowhere").nonEmpty)
    assertTrue(Townsfolk.looksIn(null).nonEmpty)
  }

  @Test def everyBuildingHasPeopleOfItsKindInside(): Unit = {
    assertEquals("the three kinds", WorldRegistry.MmoBuildings.toSet, Townsfolk.buildings.keySet)
    assertEquals(WorldRegistry.MmoBuildings.toSet, Townsfolk.InABuilding.keySet)
    for ((kind, looks) <- Townsfolk.buildings) {
      assertTrue(s"$kind: a few kinds of people: ${looks.size}", looks.size >= 4 && looks.size <= 10)
      assertEquals(s"$kind: nobody twice", looks.size, looks.distinct.size)
      assertTrue(s"$kind: some who strike from beside whoever they are after and some from across the room",
        looks.exists(l => Townsfolk.standOffCells(CharacterDef.get(l)) <= 3f) && looks.exists(l => Townsfolk.standOffCells(CharacterDef.get(l)) >= 4f))
      val n = Townsfolk.InABuilding(kind)
      assertTrue(s"$kind: enough to keep its peace, fewer than a town's: $n", n >= 4 && n < Townsfolk.ToATown)
    }
    // Every building's inside, by the name its region has, is a room with its kind's people
    for (zone <- WorldRegistry.MmoInteriors) {
      val title = WorldRegistry.mmoZoneTitle(zone)
      val kind = WorldRegistry.mmoBuildingOf(zone)
      assertTrue(title, Townsfolk.isInside(title))
      assertEquals(title, Townsfolk.buildings(kind), Townsfolk.looksIn(title))
      assertEquals(title, Townsfolk.InABuilding(kind), Townsfolk.peopleIn(title))
    }
    // ...and a town is no room
    for (zone <- WorldRegistry.MmoZones) {
      val title = WorldRegistry.mmoZoneTitle(zone)
      assertFalse(title, Townsfolk.isInside(title))
      assertEquals(title, Townsfolk.ToATown, Townsfolk.peopleIn(title))
    }
    assertFalse(Townsfolk.isInside("Nowhere"))
    assertFalse(Townsfolk.isInside(null))
    assertEquals(Townsfolk.ToATown, Townsfolk.peopleIn("Nowhere"))
  }

  @Test def everyoneWhoLivesInATownCanStrikeWhoeverItIsAfter(): Unit = {
    val everyone = (Townsfolk.zones.values.flatten ++ Townsfolk.buildings.values.flatten ++ Townsfolk.looksIn("Nowhere")).toSeq.distinct
    for (look <- everyone) {
      val kind = CharacterDef.get(look)
      val who = kind.displayName
      assertTrue(s"$who is a character of the roster's, with a sheet of its own", CharacterDef.isValid(look.id) && !kind.isMob)
      val blow = ProjectileDef.get(kind.primaryProjectileType)
      // What it does to whoever it reaches, thrown as a townsperson throws it: uncharged
      val direct = blow.effectiveDamage(0, 1f)
      val splash = blow.aoeOnHit.map(_.damage).getOrElse(0)
      val blast = if (blow.explodesOnPlayerHit) blow.explosionConfig.map(_.centerDamage).getOrElse(0) else 0
      assertTrue(s"$who's ${blow.name} hurts whoever it lands on: $direct, splash $splash, blast $blast", direct + splash + blast > 0)
      assertTrue(s"$who's ${blow.name} flies: ${blow.effectiveSpeed(0)}", blow.effectiveSpeed(0) > 0f)
      val reach = Townsfolk.reachOf(blow)
      val standOff = Townsfolk.standOffCells(kind)
      assertTrue(s"$who stands within its blow's reach: $standOff of $reach", standOff >= 1.5f && standOff <= 9f && standOff <= reach)
      assertTrue(s"$who's ${blow.name} reaches whoever stands beside it: $reach", reach >= 1.5f)
    }
  }

  @Test def theRulesNumbers(): Unit = {
    assertTrue("a town has people enough to be seen walking about it", Townsfolk.ToATown >= 12)
    assertTrue("wanted for longer than a fight's three seconds at a gate", Townsfolk.WantedMs > Crossing.FightMs)
    assertTrue("nobody wanted walks away from them", Townsfolk.RushPace > 1.0)
    assertTrue("a stroll is a walk a client draws as one", Townsfolk.StrollStepMs < 334 && Townsfolk.StrollStepMs > Movement.BASE_STEP_MS)
    assertTrue("no quicker with a blow than a player", Townsfolk.AttackEveryMs >= Constants.SHOOT_COOLDOWN_MS)
    // A town wakes before anyone could be told of one of its people at the end of its leash
    assertTrue(Townsfolk.WakePastEdgeCells > Townsfolk.LeashCells + Sight.Farthest)
    // The flag is one of the bits a PLAYER_UPDATE's second flags byte had free
    assertEquals(0x10, Townsfolk.WantedFlag)
  }
}
