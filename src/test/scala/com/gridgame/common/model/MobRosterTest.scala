package com.gridgame.common.model

import com.gridgame.common.{Constants, WorldRegistry}
import org.junit.Assert._
import org.junit.Test

import java.io.File
import javax.imageio.ImageIO

/**
 * The MMO's mobs (design/mmo.md, *Mobs*; roster/Mobs.scala) are characters nobody plays, and the
 * game trusts that everywhere: the server takes no mob's id as a player's pick, the character grid
 * lists none, and everything that draws, strikes or names a character finds a mob by its id as it
 * finds anyone. Held here: which ids are theirs and what each lookup says of one (those past 127
 * too, which are negative bytes), the two kinds they come in (the ones that lumber and hit hard,
 * the ones that run and hit lightly, some of those from a few cells off), their blows, and their
 * sheets.
 */
class MobRosterTest {
  private val mobs = CharacterDef.mobs
  private val roster = CharacterDef.all

  private def blow(m: CharacterDef): ProjectileDef = ProjectileDef.get(m.primaryProjectileType)

  @Test def theirIdsFollowTheRosters(): Unit = {
    // One for each land of each zone: five lands a zone (WorldMapsTest holds the maps to it), their
    // ids from the roster's end on with no gap, each zone's five in a row as it was added
    assertEquals(5 * WorldRegistry.MmoZones.size, mobs.size)
    assertEquals("ids from 112 with no gap", (112 until 112 + mobs.size).toList, mobs.map(_.id.id & 0xFF).toList)
    assertEquals("a name each", mobs.size, mobs.map(_.id.name).distinct.size)
    assertEquals(mobs.size, mobs.map(_.displayName).distinct.size)
    assertEquals("no name the roster has", Set.empty, mobs.map(_.displayName).toSet & roster.map(_.displayName).toSet)
    assertEquals(Set.empty, mobs.map(_.id.name).toSet & roster.map(_.id.name).toSet)
    assertTrue("something to say of each", mobs.forall(_.description.length > 20))
  }

  @Test def aMobIsServedByIdAndIsNobodysPick(): Unit = {
    assertEquals("the roster is the 112 a player picks from", 112, roster.size)
    for (m <- mobs) {
      val id = m.id.id
      assertTrue(m.isMob)
      assertFalse(s"${m.displayName} among the characters to pick", roster.contains(m))
      assertSame("served by its id", m, CharacterDef.get(id))
      assertSame(m, CharacterDef.get(m.id))
      assertTrue(CharacterDef.isMob(id))
      assertTrue(CharacterDef.isKnown(id))
      // What the server holds a client's pick to (LobbyHandler, RankedQueue)
      assertFalse(s"${m.displayName} taken as a player's pick", CharacterDef.isValid(id))
      assertEquals("and read as the default's", CharacterId.DEFAULT, CharacterId.fromId(id))
      assertSame(m, CharacterDef.mobNamed(m.id.name))
      assertSame("whatever its case", m, CharacterDef.mobNamed(m.id.name.toUpperCase))
    }
    roster.foreach { c =>
      assertFalse(c.displayName, c.isMob || CharacterDef.isMob(c.id.id))
      assertTrue(CharacterDef.isKnown(c.id.id))
      assertNull(c.displayName, CharacterDef.mobNamed(c.id.name))
    }
    assertNull(CharacterDef.mobNamed("Dragon"))
    assertNull(CharacterDef.mobNamed(null))
    val past = (112 + mobs.size).toByte
    assertFalse("the id past the last mob is nobody's", CharacterDef.isMob(past) || CharacterDef.isKnown(past))
    assertFalse(CharacterDef.isMob(-1.toByte) || CharacterDef.isKnown(-1.toByte))
    // Past 127 an id is a negative byte: told from the roster's, and from no id at all, all the same
    assertTrue(CharacterId.SnappingTurtle.id < 0 && CharacterDef.isMob(CharacterId.SnappingTurtle.id))
    assertEquals(CharacterId.BronzeBull, CharacterDef.get(156.toByte).id)
  }

  @Test def aMobIsToldFromAPlayerAndFromALobbysBotByItsId(): Unit = {
    val ids = (0 until 2000).map(Mob.id)
    assertEquals(2000, ids.distinct.size)
    ids.foreach { id =>
      assertTrue(Mob.is(id))
      // A bot's id, so whatever leaves bots out (picking items up, a match's saved results) leaves mobs out
      assertTrue(TeamAssignment.isBot(id))
    }
    // A lobby's bots are UUID(0, n) from 1: never a mob however many matches a server has played
    assertFalse(Mob.is(new java.util.UUID(0L, 1L)))
    assertFalse(Mob.is(new java.util.UUID(0L, 1000000000L)))
    for (_ <- 0 until 1000) assertFalse(Mob.is(java.util.UUID.randomUUID()))
  }

  @Test def theyComeInTwoKinds(): Unit = {
    // A player walks at 0.94 (a fighter) to 1.0 (design/characters.md, *Roles, health and pace*)
    val fighter = CombatRole.Melee.speed
    val (lumber, run) = mobs.partition(_.moveSpeed < 0.6f)
    assertTrue(s"both kinds are there: ${lumber.size} that lumber, ${run.size} that run", lumber.size >= 15 && run.size >= 15)
    for (m <- lumber) {
      assertTrue(s"${m.displayName} is walked away from at a stroll: ${m.moveSpeed}", m.moveSpeed <= fighter / 2)
      assertTrue(s"${m.displayName} hits hard: ${blow(m).damage}", blow(m).damage >= 40)
      assertTrue(s"${m.displayName} takes some killing: ${m.maxHealth}", m.maxHealth >= 150)
    }
    for (m <- run) {
      assertTrue(s"${m.displayName} keeps up, and no more: ${m.moveSpeed}", m.moveSpeed >= 0.75f && m.moveSpeed < fighter)
      assertTrue(s"${m.displayName} hits lightly: ${blow(m).damage}", blow(m).damage <= 15)
      assertTrue(s"${m.displayName} can be killed in a blow or three: ${m.maxHealth}", m.maxHealth <= 80)
    }
    // Some of the ones that run stand off and throw something: from a few cells, never from across
    // the screen, and slow enough to be stepped out of or no harder than a bite
    val shoot = run.filter(_.mob.standOffCells > 2f)
    assertTrue(s"${shoot.size} that shoot", shoot.size >= 5)
    for (m <- shoot) {
      assertTrue(s"${m.displayName} throws from ${blow(m).maxRange} cells", blow(m).maxRange >= 4 && blow(m).maxRange <= 7)
      assertTrue(s"${m.displayName} stands ${m.mob.standOffCells} off", m.mob.standOffCells <= blow(m).maxRange - 1)
      assertEquals(s"${blow(m).name} strikes one and stops", (0, 0), (blow(m).pierceCount, blow(m).ricochetCount))
      assertTrue(blow(m).name, blow(m).aoeOnHit.isEmpty && blow(m).explosionConfig.isEmpty && !blow(m).passesThroughWalls)
    }
    assertTrue("none that lumbers shoots", lumber.forall(_.mob.standOffCells <= 2f))
    // No hit over 55, as for the roster (RosterBalanceTest), a burn or a poison left by it counted
    for (m <- mobs) {
      val after = blow(m).onHitEffects.collect { case Burn(total, _, _) => total; case Poison(total, _, _) => total }.sum
      assertTrue(s"${m.displayName}'s ${blow(m).name}: ${blow(m).damage} and $after", blow(m).damage <= 55 && blow(m).damage + after <= 60)
    }
  }

  @Test def eachHasNumbersToFightBy(): Unit = {
    for (m <- mobs) {
      val t = m.mob
      val name = m.displayName
      assertTrue(s"$name sets upon whoever comes near, and not from across the screen: ${t.aggroCells}", t.aggroCells >= 4f && t.aggroCells <= 12f)
      assertTrue(s"$name looks further for whoever hurt it", t.aggroCells < Mob.ProvokedCells)
      assertTrue(s"$name waits between blows: ${t.attackEveryMs}", t.attackEveryMs >= 500)
      // It stops to strike within reach of its own blow
      assertTrue(s"$name stands off ${t.standOffCells} with a blow that reaches ${blow(m).maxRange}",
        t.standOffCells >= 1.4f && t.standOffCells <= blow(m).maxRange + 1)
      assertTrue(name, m.maxHealth > 0)
    }
    assertTrue("a provoked mob looks no further than its leash", Mob.ProvokedCells <= Mob.LeashCells)
    assertTrue("a mob chases further than it sets upon anyone", Mob.ChaseCells > Mob.LeashCells)
    assertTrue("a camp is awake before anyone could be told of a mob as far out as it chases",
      Mob.WakeCells >= Sight.Farthest + Mob.ChaseCells)
    assertEquals("as far apart as two can be and one be told of the other", 64, Sight.Farthest)
  }

  @Test def eachBlowIsATypeOfItsOwn(): Unit = {
    val thrownByTheRoster = roster.flatMap(c => Seq(c.primaryProjectileType, c.qAbility.projectileType, c.eAbility.projectileType)).toSet
    // Mobs that strike alike share a blow (a type's id is a byte, and there are 45 of them), but
    // never across the two kinds: a blow is light or it is heavy
    val blows = mobs.groupBy(_.primaryProjectileType)
    assertTrue(s"${blows.size} blows among them", blows.size >= 20 && blows.size <= 30)
    for ((t, ms) <- blows)
      assertEquals(s"${ProjectileDef.get(t).name} is thrown by one kind: ${ms.map(_.displayName)}", 1, ms.map(_.moveSpeed < 0.6f).distinct.size)
    assertEquals("a name each", blows.size, blows.keys.map(t => ProjectileDef.get(t).name).toSet.size)
    for (m <- mobs) {
      val t = m.primaryProjectileType
      assertEquals(s"${m.displayName}'s blow is defined", t, blow(m).id)
      assertFalse(s"${m.displayName}'s ${blow(m).name} is thrown by a character too", thrownByTheRoster(t))
      assertTrue(s"${blow(m).name} flies and ends", blow(m).speedMultiplier > 0f && blow(m).maxRange > 0)
      // Nothing a mob's blow does to its thrower: no haste for landing one
      assertFalse(blow(m).name, blow(m).hastesCaster)
      // Its abilities are placeholders that look up to its own blow
      Seq(m.qAbility, m.eAbility).foreach(a => assertEquals(t, a.projectileType))
    }
  }

  @Test def everyMobHasASheetThatFitsItsTileAndItsFrame(): Unit = {
    // Bundled from sprites/ (a data dependency of this test), and held to what CharacterRosterTest
    // holds the roster's to: nothing wider than its tile, nothing drawn up to its frame's edge
    val frame = Constants.SPRITE_SIZE_PX
    val scale = Constants.PLAYER_DISPLAY_SIZE_PX.toDouble / frame
    assertEquals("a sheet each", mobs.size, mobs.map(_.spriteSheet).distinct.size)
    for (m <- mobs) {
      assertTrue(m.spriteSheet, new File(m.spriteSheet).isFile)
      val sheet = ImageIO.read(new File(m.spriteSheet))
      assertEquals(s"${m.spriteSheet}: four facings by eight poses", (SpriteSheet.WidthPx, SpriteSheet.HeightPx), (sheet.getWidth, sheet.getHeight))
      var widest = 0
      for (y <- 0 until sheet.getHeight; x <- 0 until sheet.getWidth) if ((sheet.getRGB(x, y) >>> 24) > 32) {
        val fx = x % frame
        widest = Math.max(widest, Math.max(frame / 2 - fx, fx + 1 - frame / 2))
      }
      assertTrue(s"${m.spriteSheet} reaches ${widest * scale} either side", widest * scale <= Constants.ISO_HALF_W)
      for (row <- 0 until SpriteSheet.Rows; col <- 0 until SpriteSheet.Columns) {
        var drawn = 0
        for (x <- 0 until frame) {
          assertTrue(s"${m.spriteSheet} frame ($col,$row) is cut off by its frame's top", (sheet.getRGB(col * frame + x, row * frame) >>> 24) < 128)
          assertTrue(s"${m.spriteSheet} frame ($col,$row) is cut off by its frame's foot",
            (sheet.getRGB(col * frame + x, row * frame + frame - 1) >>> 24) < 128)
        }
        for (y <- 0 until frame; x <- 0 until frame) if ((sheet.getRGB(col * frame + x, row * frame + y) >>> 24) > 128) drawn += 1
        assertTrue(s"${m.spriteSheet} frame ($col,$row) has something drawn in it", drawn > 200)
      }
    }
  }
}
