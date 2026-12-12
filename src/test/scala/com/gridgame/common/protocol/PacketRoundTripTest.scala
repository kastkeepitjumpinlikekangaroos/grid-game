package com.gridgame.common.protocol

import com.gridgame.common.Constants
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{Arena, Escort, Hireling, ItemType, MatchOpening, NpcDef, Parties, Pet, QuestDef, QuestState, Tavern, Townsfolk}
import com.gridgame.common.model.Position
import com.gridgame.common.model.ProjectileType
import com.gridgame.common.model.TrapDef
import com.gridgame.common.model.TrapType
import org.junit.Assert._
import org.junit.Test

import java.nio.charset.StandardCharsets
import java.util.UUID

/**
 * Every packet goes over the wire as 64 bytes and comes back as the packet that was sent. The
 * client and server share these classes, so a field that doesn't survive the trip is wrong on
 * both sides at once and no other test would notice.
 */
class PacketRoundTripTest {
  private val id = UUID.fromString("0f1e2d3c-4b5a-6978-8796-a5b4c3d2e1f0")
  private val other = UUID.fromString("11111111-2222-3333-4444-555555555555")

  private def trip[P <: Packet](p: P): P = {
    val bytes = p.serialize()
    assertEquals(s"${p.getType} payload size", Constants.PACKET_PAYLOAD_SIZE, bytes.length)
    val back = PacketSerializer.deserialize(bytes)
    assertEquals(p.getType, back.getType)
    assertEquals(p.getSequenceNumber, back.getSequenceNumber)
    back.asInstanceOf[P]
  }

  @Test def playerUpdateKeepsEveryField(): Unit = {
    val p = trip(new PlayerUpdatePacket(77, id, 1234, new Position(999, 0), 0xFF102030, 87, 100,
      0xFF, 111.toByte, 2.toByte, 123456))
    assertEquals(id, p.getPlayerId)
    assertEquals(new Position(999, 0), p.getPosition)
    assertEquals(0xFF102030, p.getColorRGB)
    assertEquals(87, p.getHealth)
    assertEquals(100, p.getChargeLevel)
    assertEquals("all eight status flags, the top one included", 0xFF, p.getEffectFlags)
    assertEquals(111.toByte, p.getCharacterId)
    assertEquals(2.toByte, p.getTeamId)
    assertEquals(123456, p.getServerMoves)
  }

  @Test def playerUpdateKeepsTheSecondFlagByteAimAndSlowStrength(): Unit = {
    val p = trip(new PlayerUpdatePacket(78, id, 1234, new Position(4, 9), 0, 100, 0, 0x84,
      1.toByte, 0.toByte, 5, 0x07, 40000, 30, 3500))
    assertEquals("stunned, poisoned and a barrier", 0x07, p.getEffectFlags2)
    assertEquals(40000, p.getAimAngle)
    assertEquals("a Slow(_, 0.3f) reaches the client as 30%", 30, p.getSlowPercent)
    assertEquals("and how long the barrier has left", 3500, p.getBarrierMs)
    // The first flag byte is untouched by the second
    assertEquals(0x84, p.getEffectFlags)
    assertEquals(5, p.getServerMoves)
  }

  @Test def theKnockbackCountSurvivesTheTrip(): Unit = {
    // What tells a client a move was a shove, to draw it as one: in the bytes after the barrier's
    for (n <- Seq(0, 1, 7, 70000, Int.MaxValue)) {
      val p = trip(new PlayerUpdatePacket(1, id, 0, new Position(5, 5), 0, 100, 0, 0x84, 0.toByte,
        0.toByte, 9, 0x07, 40000, 30, 3500, n))
      assertEquals(s"$n knockbacks", n, p.getKnockbacks)
      assertEquals("the barrier's time before it", 3500, p.getBarrierMs)
      assertEquals(9, p.getServerMoves)
      assertEquals(0x07, p.getEffectFlags2)
    }
  }

  @Test def aSpeedBoostsTimeLeftSurvivesTheTripBesideTheKnockbacks(): Unit = {
    // In the bytes after the knockbacks, which it must leave as they were
    for (ms <- Seq(0, 1, 1500, 4000, 65535)) {
      val p = trip(new PlayerUpdatePacket(1, id, 0, new Position(5, 5), 0, 100, 0, 0x20, 0.toByte,
        0.toByte, 3, 0, 0, 0, 2500, Int.MaxValue, ms))
      assertEquals(s"$ms ms of boost left", ms, p.getSpeedBoostMs)
      assertEquals("the knockbacks before it", Int.MaxValue, p.getKnockbacks)
      assertEquals("and the barrier's time", 2500, p.getBarrierMs)
      assertEquals(0x20, p.getEffectFlags)
    }
    // Longer than the field holds is capped rather than wrapped to nothing
    val capped = trip(new PlayerUpdatePacket(1, id, 0, new Position(5, 5), 0, 100, 0, 0x20, 0.toByte,
      0.toByte, 0, 0, 0, 0, 0, 0, 70000))
    assertEquals(65535, capped.getSpeedBoostMs)
  }

  @Test def howLongAHoldARootAndASlowHaveLeftSurviveTheTrip(): Unit = {
    // Bytes [61-63], after the boost's, which they must leave as they were: 20ms steps each
    for ((held, rooted, slowed) <- Seq((0, 0, 0), (20, 1500, 3000), (3000, 0, 5100), (5100, 20, 0))) {
      val p = trip(new PlayerUpdatePacket(1, id, 0, new Position(5, 5), 0, 100, 0, 0xC4, 0.toByte,
        0.toByte, 3, 0x01, 0, 30, 2500, Int.MaxValue, 65535, held, rooted, slowed))
      assertEquals(s"$held ms held", held, p.getHeldMs)
      assertEquals(s"$rooted ms rooted", rooted, p.getRootedMs)
      assertEquals(s"$slowed ms slowed", slowed, p.getSlowedMs)
      assertEquals("the boost's time before them", 65535, p.getSpeedBoostMs)
      assertEquals(Int.MaxValue, p.getKnockbacks)
      assertEquals(0xC4, p.getEffectFlags)
    }
    // Rounded up to a whole step, so the client it reaches never lets its player go first
    val between = trip(new PlayerUpdatePacket(1, id, 0, new Position(5, 5), 0, 100, 0, 0x04, 0.toByte,
      0.toByte, 0, 0, 0, 0, 0, 0, 0, 1, 1999, 2001))
    assertEquals(20, between.getHeldMs)
    assertEquals(2000, between.getRootedMs)
    assertEquals(2020, between.getSlowedMs)
    // Longer than a byte of steps holds is capped rather than wrapped to nothing
    val capped = trip(new PlayerUpdatePacket(1, id, 0, new Position(5, 5), 0, 100, 0, 0x04, 0.toByte,
      0.toByte, 0, 0, 0, 0, 0, 0, 0, 60000, Int.MaxValue, 5101))
    assertEquals(PlayerUpdatePacket.MaxEffectMs, capped.getHeldMs)
    assertEquals(PlayerUpdatePacket.MaxEffectMs, capped.getRootedMs)
    assertEquals(PlayerUpdatePacket.MaxEffectMs, capped.getSlowedMs)
  }

  @Test def aBarriersTimeLeftSurvivesTheWholeRange(): Unit = {
    for (ms <- Seq(0, 1, 600, 3500, 14000, 65535)) {
      val p = trip(new PlayerUpdatePacket(1, id, 0, new Position(5, 5), 0, 100, 0, 0, 0.toByte,
        0.toByte, 0, 0x04, 0, 0, ms))
      assertEquals(s"$ms ms left", ms, p.getBarrierMs)
    }
    // Longer than the field holds is capped rather than wrapped to nothing
    val capped = trip(new PlayerUpdatePacket(1, id, 0, new Position(5, 5), 0, 100, 0, 0, 0.toByte,
      0.toByte, 0, 0x04, 0, 0, 70000))
    assertEquals(65535, capped.getBarrierMs)
  }

  @Test def eachSecondaryStatusFlagSurvivesOnItsOwn(): Unit = {
    for (bit <- 0 until 8) {
      val flag = 1 << bit
      val p = trip(new PlayerUpdatePacket(1, id, 0, new Position(5, 5), 0, 100, 0, 0, 0.toByte,
        0.toByte, 0, flag))
      assertEquals(s"flag2 0x${flag.toHexString}", flag, p.getEffectFlags2)
    }
  }

  @Test def aimAnglesMakeTheRoundTripToWithinAStep(): Unit = {
    // 16 bits over a full turn: a step is 2pi/65536, well under a pixel of aim at any range
    val step = 2 * Math.PI / 65536
    for (i <- 0 until 16) {
      val radians = i * (2 * Math.PI / 16)
      val p = trip(new PlayerUpdatePacket(1, id, 0, new Position(5, 5), 0, 100, 0, 0, 0.toByte,
        0.toByte, 0, 0, PlayerUpdatePacket.encodeAimAngle(radians)))
      assertEquals(f"$radians%.3f rad", radians, p.aimAngleRadians, step)
    }
    assertEquals("a full turn wraps to zero", 0, PlayerUpdatePacket.encodeAimAngle(2 * Math.PI))
    assertEquals("and so does a negative angle", PlayerUpdatePacket.encodeAimAngle(1.0),
      PlayerUpdatePacket.encodeAimAngle(1.0 - 2 * Math.PI))
  }

  @Test def slowPercentCoversTheWholeRange(): Unit = {
    for (pct <- Seq(0, 1, 30, 50, 60, 100)) {
      val p = trip(new PlayerUpdatePacket(1, id, 0, new Position(5, 5), 0, 100, 0, 0, 0.toByte,
        0.toByte, 0, 0, 0, pct))
      assertEquals(pct, p.getSlowPercent)
    }
  }

  @Test def eachStatusFlagSurvivesOnItsOwn(): Unit = {
    for (bit <- 0 until 8) {
      val flag = 1 << bit
      val p = trip(new PlayerUpdatePacket(1, id, new Position(5, 5), 0, 100, 0, flag))
      assertEquals(s"flag 0x${flag.toHexString}", flag, p.getEffectFlags)
    }
  }

  @Test def playerJoinKeepsEveryFieldAndCutsLongNames(): Unit = {
    val p = trip(new PlayerJoinPacket(3, id, new Position(12, 34), 0x00ABCDEF, "Wizardly", 120, 42.toByte, 1.toByte))
    assertEquals(new Position(12, 34), p.getPosition)
    assertEquals("Wizardly", p.getPlayerName)
    assertEquals(120, p.getHealth)
    assertEquals(42.toByte, p.getCharacterId)
    assertEquals(1.toByte, p.getTeamId)
    val long = trip(new PlayerJoinPacket(4, id, new Position(1, 1), 0, "abcdefghijklmnopqrstuvwxyz"))
    assertEquals("names are cut to the 21-byte field", "abcdefghijklmnopqrstu", long.getPlayerName)
  }

  @Test def projectileKeepsPositionTypeTargetAndAction(): Unit = {
    for (action <- Seq(ProjectileAction.SPAWN, ProjectileAction.MOVE, ProjectileAction.HIT,
                       ProjectileAction.DESPAWN, ProjectileAction.PIERCE, ProjectileAction.BLOCKED)) {
      val p = trip(new ProjectilePacket(9, id, 12.375f, 998.5f, 0x44556677, 31337, 0.6f, -0.8f, action,
        other, 100.toByte, ProjectileType.VENOM_BOLT_LIGHT))
      assertEquals(12.375f, p.getX, 0f)
      assertEquals(998.5f, p.getY, 0f)
      assertEquals(31337, p.getProjectileId)
      assertEquals(action, p.getAction)
      assertEquals(other, p.getTargetId)
      assertEquals(100, p.getChargeLevel)
      assertEquals("types past 127 travel as negative bytes", ProjectileType.VENOM_BOLT_LIGHT, p.getProjectileType)
      assertEquals(0.6f, p.getDx, 1f / 32767)
      assertEquals(-0.8f, p.getDy, 1f / 32767)
    }
  }

  @Test def aProjectileSaysWhichServerTickItIsFrom(): Unit = {
    // The client flies projectiles between their positions on the server's own timeline
    val p = trip(new ProjectilePacket(9, id, 1234567, 3f, 4f, 0, 44, 1f, 0f, ProjectileAction.MOVE, null,
      0.toByte, ProjectileType.ARROW))
    assertEquals(1234567, p.getTick)
  }

  @Test def aBlockedProjectileSaysWhereItStoppedAndWhoseBarrierItWas(): Unit = {
    val p = trip(new ProjectilePacket(9, id, 22.05f, 30f, 0, 44, -1f, 0f, ProjectileAction.BLOCKED, other))
    assertEquals(ProjectileAction.BLOCKED, p.getAction)
    assertEquals("where it met the barrier", 22.05f, p.getX, 0f)
    assertEquals(30f, p.getY, 0f)
    assertEquals("the barrier's holder", other, p.getTargetId)
    assertTrue(p.toString.contains("BLOCKED"))
  }

  @Test def aProjectileWithNoTargetHasNone(): Unit = {
    val p = trip(new ProjectilePacket(1, id, 1f, 1f, 0, 5, 1f, 0f, ProjectileAction.MOVE))
    assertNull(p.getTargetId)
  }

  @Test def unitHeadingsSurviveInEveryDirection(): Unit = {
    for (deg <- 0 until 360 by 15) {
      val a = Math.toRadians(deg)
      val (dx, dy) = (Math.cos(a).toFloat, Math.sin(a).toFloat)
      val p = trip(new ProjectilePacket(1, id, 1f, 1f, 0, 5, dx, dy, ProjectileAction.MOVE))
      assertEquals(s"$deg degrees", dx, p.getDx, 1e-4f)
      assertEquals(s"$deg degrees", dy, p.getDy, 1e-4f)
    }
  }

  @Test def aSpawnRequestCarriesItsAttackSlot(): Unit = {
    for (slot <- Seq(AttackSlot.PRIMARY, AttackSlot.Q, AttackSlot.E, AttackSlot.BURST)) {
      val p = trip(ProjectilePacket.spawnRequest(5, id, 3f, 4f, 0, 1f, 0f, 0.toByte, ProjectileType.ARROW, slot))
      assertEquals(ProjectileAction.SPAWN, p.getAction)
      assertEquals(slot, p.getAttackSlot)
      assertEquals(ProjectileType.ARROW, p.getProjectileType)
    }
  }

  @Test def burstDirectionsAreTheEightCompassPoints(): Unit = {
    val dirs = AttackSlot.BurstDirections
    assertEquals(8, dirs.size)
    dirs.foreach { case (dx, dy) => assertEquals(1.0, Math.hypot(dx, dy), 1e-6) }
    val degrees = dirs.map { case (dx, dy) => Math.floorMod(Math.round(Math.toDegrees(Math.atan2(dy, dx))), 360L) }.sorted
    assertEquals(Seq(0L, 45L, 90L, 135L, 180L, 225L, 270L, 315L), degrees)
  }

  @Test def itemKeepsItsFields(): Unit = {
    for (action <- Seq(ItemAction.SPAWN, ItemAction.PICKUP, ItemAction.INVENTORY, ItemAction.USE, ItemAction.USE_REJECTED)) {
      val p = trip(new ItemPacket(2, id, 40, 50, 3.toByte, 901, action))
      assertEquals((40, 50), (p.getX, p.getY))
      assertEquals(3.toByte, p.getItemTypeId)
      assertEquals(901, p.getItemId)
      assertEquals(action, p.getAction)
      assertEquals("no heading but an arrow's", 0f, p.getAimDx, 0f)
      assertEquals(0f, p.getAimDy, 0f)
    }
    // An arrow's USE carries which way it is loosed
    val arrow = trip(new ItemPacket(3, id, 40, 50, ItemType.Arrow.id, 902, ItemAction.USE, -0.6f, 0.8f))
    assertEquals(ItemType.Arrow, arrow.getItemType)
    assertEquals(-0.6f, arrow.getAimDx, 0f)
    assertEquals(0.8f, arrow.getAimDy, 0f)
  }

  @Test def trapKeepsItsFieldsThroughEveryAction(): Unit = {
    for (action <- Seq(TrapAction.PLACE, TrapAction.SPAWN, TrapAction.TRIGGER, TrapAction.REMOVE,
                       TrapAction.REJECTED)) {
      val p = trip(new TrapPacket(9, id, 61, 42, 777, action, TrapType.MINE, 2.toByte,
        AttackSlot.E, other))
      assertEquals(id, p.getPlayerId)
      assertEquals((61, 42), (p.getX, p.getY))
      assertEquals(777, p.getTrapId)
      assertEquals(s"action $action", action, p.getAction)
      assertEquals(TrapType.MINE, p.getTrapType)
      assertEquals(2.toByte, p.getTeamId)
      assertEquals("the slot that threw it", AttackSlot.E, p.getAttackSlot)
      assertEquals("and who stepped on it", other, p.getVictimId)
    }
  }

  @Test def aTrapWithNoVictimComesBackWithNone(): Unit = {
    // A SPAWN names nobody, and a zeroed UUID has to come back as null rather than as a player
    // whose id is all zeros
    val p = trip(new TrapPacket(10, id, 5, 6, 3, TrapAction.SPAWN, TrapType.BEAR_TRAP, 0.toByte, 0, null))
    assertNull(p.getVictimId)
    assertEquals("and it carries its type's colour", TrapDef.BearTrap.colorRGB, p.getColorRGB)
  }

  @Test def tileUpdateKeepsItsFields(): Unit = {
    val p = trip(new TileUpdatePacket(8, id, 17, 23, 12))
    assertEquals((17, 23, 12), (p.getTileX, p.getTileY, p.getTileId))
  }

  @Test def everyMapAServerNamesComesThroughTheWorldInfoPacketWhole(): Unit = {
    // A lobby's maps, and every zone of the MMO's world with the insides of its towns' buildings:
    // with room for 27 bytes, the taverns of the Archipelago, the Necropolis and the Cinderlands came
    // through cut ("realm/cinderlands_tavern.js"), and the client put whoever went in in an empty world
    for (i <- 0 until WorldRegistry.size) {
      val name = WorldRegistry.getFilename(i)
      assertEquals(name, trip(new WorldInfoPacket(1, name)).getWorldFile)
    }
    for (zone <- WorldRegistry.MmoAllZones) {
      val name = trip(new WorldInfoPacket(1, WorldRegistry.mmoZoneFile(zone))).getWorldFile
      assertEquals(WorldRegistry.mmoZoneFile(zone), name)
      // and as the client takes it: a name with a folder in it only if it is a zone's
      assertTrue(name, WorldRegistry.isMmoZoneFile(name))
    }
  }

  @Test def aWorldNameOf27BytesOrFewerIsWrittenAsItAlwaysWas(): Unit = {
    val name = "realm/cinderlands_shop.json" // 27
    val bytes = new WorldInfoPacket(5, 1234, name).serialize()
    val ascii = name.getBytes(StandardCharsets.UTF_8)
    assertEquals(27, ascii.length)
    assertArrayEquals("[5-32] zeros", new Array[Byte](28), bytes.slice(5, 33))
    assertArrayEquals("[37-63] the name", ascii, bytes.slice(37, 64))
    val short = new WorldInfoPacket(5, 1234, "the_cell.json").serialize()
    assertArrayEquals(new Array[Byte](28), short.slice(5, 33))
    assertArrayEquals("the_cell.json".getBytes(StandardCharsets.UTF_8) ++ new Array[Byte](27 - 13), short.slice(37, 64))
  }

  @Test def aLongerWorldNameBeginsWhereAnOlderClientReadsIt(): Unit = {
    val name = "realm/cinderlands_tavern.json" // 29
    val bytes = new WorldInfoPacket(5, 1234, name).serialize()
    val utf8 = name.getBytes(StandardCharsets.UTF_8)
    assertArrayEquals("[37-63] its first 27 bytes", utf8.take(27), bytes.slice(37, 64))
    assertArrayEquals("[5-32] the rest", utf8.drop(27) ++ new Array[Byte](26), bytes.slice(5, 33))
    assertEquals("the timestamp where it was", 1234, java.nio.ByteBuffer.wrap(bytes, 33, 4).getInt)
  }

  @Test def aWorldInfoFromAnOlderServerReadsAsItDid(): Unit = {
    // Its [5-32] were always zeros, and a name that filled [37-63] stopped there
    for (name <- Seq("realm/cinderlands_shop.json", "the_cell.json", "")) {
      val b = java.nio.ByteBuffer.allocate(Constants.PACKET_PAYLOAD_SIZE)
      b.put(PacketType.WORLD_INFO.id).putInt(9).put(new Array[Byte](28)).putInt(77)
      b.put(name.getBytes(StandardCharsets.UTF_8))
      val p = PacketSerializer.deserialize(b.array()).asInstanceOf[WorldInfoPacket]
      assertEquals(name, p.getWorldFile)
      assertEquals(77, p.getTimestamp)
    }
  }

  @Test def aWorldNameIsCutAtItsLastWholeCharacterWithin55Bytes(): Unit = {
    // A character of three bytes across the head's end comes back whole
    val across = "a" * 26 + "가" + ".json"
    assertEquals(across, trip(new WorldInfoPacket(1, across)).getWorldFile)
    val long = "realm/" + "x" * 60 + ".json"
    assertEquals(long.take(55), trip(new WorldInfoPacket(1, long)).getWorldFile)
    // and one whose 55th byte is inside a character stops before it
    val korean = "a" * 53 + "가"
    assertEquals("a" * 53, trip(new WorldInfoPacket(1, korean)).getWorldFile)
  }

  @Test def lobbyActionKeepsEveryField(): Unit = {
    val p = trip(new LobbyActionPacket(6, id, 99, LobbyAction.CONFIG_UPDATE, 4321.toShort, 3.toByte, 15.toByte,
      7.toByte, 8.toByte, LobbyStatusCode, "The Lobby With A Long Name", 88.toByte, 1.toByte, 4.toByte))
    assertEquals(LobbyAction.CONFIG_UPDATE, p.getAction)
    assertEquals(4321.toShort, p.getLobbyId)
    assertEquals(3.toByte, p.getMapIndex)
    assertEquals(15.toByte, p.getDurationMinutes)
    assertEquals(7.toByte, p.getPlayerCount)
    assertEquals(8.toByte, p.getMaxPlayers)
    assertEquals(LobbyStatusCode, p.getLobbyStatus)
    assertEquals("cut to 24 bytes", "The Lobby With A Long Na", p.getLobbyName)
    assertEquals(88.toByte, p.getCharacterId)
    assertEquals(1.toByte, p.getGameMode)
    assertEquals(4.toByte, p.getTeamSize)
  }

  private val LobbyStatusCode: Byte = 2

  @Test def aJoinRequestCarriesTheCharacter(): Unit = {
    // GameClient.joinLobby: the character rides in the join, so the server enters us as it
    val p = trip(new LobbyActionPacket(1, id, 0, LobbyAction.JOIN, 12.toShort, characterId = 57.toByte))
    assertEquals(LobbyAction.JOIN, p.getAction)
    assertEquals(12.toShort, p.getLobbyId)
    assertEquals(57.toByte, p.getCharacterId)
  }

  @Test def gameEventKeepsEveryField(): Unit = {
    val p = trip(new GameEventPacket(4, id, 0, GameEvent.SCORE_ENTRY, 777.toShort, 299, 31.toShort, 12.toShort,
      other, 3.toByte, 230.toShort, 17.toShort, 2.toByte))
    assertEquals(GameEvent.SCORE_ENTRY, p.getEventType)
    assertEquals(777.toShort, p.getGameId)
    assertEquals(299, p.getRemainingSeconds)
    assertEquals(31.toShort, p.getKills)
    assertEquals(12.toShort, p.getDeaths)
    assertEquals(other, p.getTargetId)
    assertEquals(3.toByte, p.getRank)
    assertEquals(230.toShort, p.getSpawnX)
    assertEquals(17.toShort, p.getSpawnY)
    assertEquals(2.toByte, p.getTeamId)
    assertNull(trip(new GameEventPacket(5, id, GameEvent.TIME_SYNC, 1.toShort, 10, 0.toShort, 0.toShort,
      null, 0.toByte, 0.toShort, 0.toShort)).getTargetId)
    // The match's opening says how long it has left, in milliseconds, and what it does
    val opening = trip(new GameEventPacket(6, id, 0, GameEvent.MATCH_OPENING, 9.toShort, 0, 0.toShort,
      0.toShort, null, 0.toByte, 0.toShort, 0.toShort, 0.toByte, 29970, MatchOpening.DIVIDER))
    assertEquals(GameEvent.MATCH_OPENING, opening.getEventType)
    assertEquals(29970, opening.getOpeningMs)
    assertEquals(MatchOpening.DIVIDER, opening.getOpeningRules)
    val over = trip(new GameEventPacket(7, id, 0, GameEvent.MATCH_OPENING, 9.toShort, 0, 0.toShort,
      0.toShort, null, 0.toByte, 0.toShort, 0.toShort, 0.toByte, 0, MatchOpening.NO_ATTACKS))
    assertEquals(0, over.getOpeningMs)
    assertEquals(MatchOpening.NO_ATTACKS, over.getOpeningRules)
  }

  @Test def authRequestKeepsCredentialsUpToTheirFields(): Unit = {
    val p = trip(new AuthRequestPacket(0, AuthAction.SIGNUP, "user_name-20chars_ok", "password1234567890ab"))
    assertEquals(AuthAction.SIGNUP, p.getAction)
    assertEquals("user_name-20chars_ok", p.getUsername)
    assertEquals("password1234567890ab", p.getPassword)
  }

  @Test def everyAuthReplyReachesTheClientWhole(): Unit = {
    // The message field is 23 bytes. "Password must be 6+ chars" didn't fit, and the login
    // screen showed "Password must be 6+ cha".
    val replies = Seq(AuthRules.PasswordTooShort, AuthRules.InvalidUsername, AuthRules.UsernameTaken,
      AuthRules.InvalidCredentials, AuthRules.TooManyAttempts, AuthRules.AccountCreated, AuthRules.LoginSuccessful,
      AuthRules.LoginExpired, AuthRules.TryAgainLater)
    for (msg <- replies) {
      assertTrue(s"'$msg' is ${msg.getBytes(StandardCharsets.UTF_8).length} bytes",
        msg.getBytes(StandardCharsets.UTF_8).length <= 23)
      val p = trip(new AuthResponsePacket(1, false, null, msg))
      assertEquals(msg, p.getMessage)
    }
    val ok = trip(new AuthResponsePacket(2, true, id, AuthRules.LoginSuccessful))
    assertTrue(ok.getSuccess)
    assertEquals(id, ok.getAssignedUUID)
  }

  @Test def matchHistoryEntryStatsAndEnd(): Unit = {
    val e = trip(new MatchHistoryPacket(1, id, 0, MatchHistoryAction.ENTRY, 4000000, 3.toByte, 20.toByte,
      Int.MaxValue, 250.toShort, 40.toShort, 7.toByte, 32.toByte, matchType = 4.toByte))
    assertEquals(MatchHistoryAction.ENTRY, e.getAction)
    assertEquals(4000000, e.getMatchId)
    assertEquals(3.toByte, e.getMapIndex)
    assertEquals(20.toByte, e.getDuration)
    assertEquals(Int.MaxValue, e.getPlayedAt)
    assertEquals(250.toShort, e.getKills)
    assertEquals(40.toShort, e.getDeaths)
    assertEquals(7.toByte, e.getRank)
    assertEquals(32.toByte, e.getTotalPlayers)
    assertEquals(4.toByte, e.getMatchType)
    val s = trip(new MatchHistoryPacket(2, id, 0, MatchHistoryAction.STATS, totalKills = 1234, totalDeaths = 567,
      matchesPlayed = 89, wins = 10, elo = 1543.toShort, oldElo = 1521.toShort))
    assertEquals((1234, 567, 89, 10), (s.getTotalKills, s.getTotalDeaths, s.getMatchesPlayed, s.getWins))
    assertEquals(1543.toShort, s.getElo)
    assertEquals(1521.toShort, s.getOldElo)
    assertEquals(MatchHistoryAction.END, trip(new MatchHistoryPacket(3, id, MatchHistoryAction.END)).getAction)
  }

  @Test def leaderboardEntryAndEnd(): Unit = {
    val e = trip(new LeaderboardPacket(1, id, 0, LeaderboardAction.ENTRY, 50.toByte, 1999.toShort, 321, 654, "top_player"))
    assertEquals((50.toByte, 1999.toShort, 321, 654, "top_player"),
      (e.getRank, e.getElo, e.getWins, e.getMatchesPlayed, e.getUsername))
    assertEquals(LeaderboardAction.END, trip(new LeaderboardPacket(2, id, LeaderboardAction.END)).getAction)
  }

  @Test def rankedQueueKeepsEveryField(): Unit = {
    val p = trip(new RankedQueuePacket(1, id, 0, RankedQueueAction.MATCH_FOUND, 99.toByte, 6.toByte, 1234.toShort,
      75, 300.toShort, 2.toByte, 5.toByte, 6.toByte, 6.toByte, "Ranked Teams", RankedQueueMode.TEAMS))
    assertEquals(RankedQueueAction.MATCH_FOUND, p.getAction)
    assertEquals(99.toByte, p.getCharacterId)
    assertEquals(6.toByte, p.getQueueSize)
    assertEquals(1234.toShort, p.getElo)
    assertEquals(75, p.getWaitTimeSeconds)
    assertEquals(300.toShort, p.getLobbyId)
    assertEquals(2.toByte, p.getMapIndex)
    assertEquals(5.toByte, p.getDurationMinutes)
    assertEquals((6.toByte, 6.toByte), (p.getPlayerCount, p.getMaxPlayers))
    assertEquals("Ranked Teams", p.getLobbyName)
    assertEquals(RankedQueueMode.TEAMS, p.getMode)
  }

  @Test def aRefreshLoginOrALogoutCarriesItsWholeToken(): Unit = {
    val token = Array.tabulate[Byte](Constants.REFRESH_TOKEN_SIZE)(i => (255 - i * 9).toByte)
    for (action <- Seq(AuthAction.REFRESH, AuthAction.LOGOUT)) {
      val p = trip(new AuthRequestPacket(3, action, token))
      assertEquals(action, p.getAction)
      assertArrayEquals(token, p.getRefreshToken)
      assertEquals("", p.getUsername)
      assertEquals("", p.getPassword)
    }
    assertNull("a login carries no token", trip(new AuthRequestPacket(0, AuthAction.LOGIN, "bob", "secret1")).getRefreshToken)
  }

  @Test def aRefreshTokenKeepsItsBytesAndWhenItRunsOut(): Unit = {
    val token = Array.tabulate[Byte](Constants.REFRESH_TOKEN_SIZE)(i => (i * 11 - 7).toByte)
    val expiresAt = 1793000000123L
    val p = trip(new RefreshTokenPacket(4, id, token, expiresAt))
    assertEquals(id, p.getPlayerId)
    assertArrayEquals(token, p.getRefreshToken)
    assertEquals(expiresAt, p.getExpiresAt)
  }

  @Test def aSessionEndSaysWhy(): Unit =
    for (reason <- Seq(SessionEndReason.REPLACED, SessionEndReason.REVOKED)) {
      val p = trip(new SessionEndPacket(5, id, reason))
      assertEquals(reason, p.getReason)
      assertEquals(id, p.getPlayerId)
    }

  @Test def aCooldownResetSaysWhatItIsAndHowLongTheServerStillWants(): Unit = {
    val asked = trip(new CooldownResetPacket(6, id, CooldownResetAction.REQUEST, 0))
    assertEquals(PacketType.COOLDOWN_RESET, asked.getType)
    assertTrue("a player's request goes over TCP", asked.getType.tcp)
    assertEquals(CooldownResetAction.REQUEST, asked.getAction)
    assertEquals(id, asked.getPlayerId)
    for (left <- Seq(0, 1, 47250, Constants.COOLDOWN_RESET_MS)) {
      val refused = trip(new CooldownResetPacket(7, id, CooldownResetAction.REJECTED, left))
      assertEquals(CooldownResetAction.REJECTED, refused.getAction)
      assertEquals(left, refused.getMsLeft)
    }
  }

  @Test def aQuestPacketCarriesTheQuestAndTheServersWordOnIt(): Unit = {
    // What a client asks: take it, hand it in, give it up
    for (action <- Seq(QuestAction.ACCEPT, QuestAction.TURN_IN, QuestAction.ABANDON)) {
      val asked = trip(new QuestPacket(8, id, action, 7.toByte))
      assertEquals(PacketType.QUEST, asked.getType)
      assertTrue("to and from one player, over TCP", asked.getType.tcp)
      assertEquals(action, asked.getAction)
      assertEquals(7, asked.getQuest.toInt)
      assertEquals(id, asked.getPlayerId)
      assertTrue(QuestAction.isRequest(action))
    }
    // The server's word: where the player is with it, its kills, what changed
    for (change <- Seq(QuestChange.SYNC, QuestChange.ACCEPTED, QuestChange.PROGRESS, QuestChange.TURNED_IN, QuestChange.ABANDONED,
                       QuestChange.LOST, QuestChange.DELIVERED);
         (state, kills) <- Seq((0.toByte, 0), (1.toByte, 1), (1.toByte, 59), (2.toByte, 60), (1.toByte, 40000))) {
      val said = trip(QuestPacket.state(9, id, 3.toByte, state, kills, change))
      assertEquals(QuestAction.STATE, said.getAction)
      assertEquals(3, said.getQuest.toInt)
      assertEquals(state, said.getState)
      assertEquals(kills, said.getProgress)
      assertEquals(change, said.getWord)
      assertTrue(QuestChange.isOne(change))
      assertFalse(QuestAction.isRequest(said.getAction))
      assertNull("nobody walking with them", said.getEscortId)
    }
    // An escort's: whose id walks with the player here (design/mmo.md, *Escorts*)
    val walking = Escort.id(12345, NpcDef.get(45))
    val withThem = trip(QuestPacket.state(13, id, 45.toByte, QuestState.Active, Escort.With, QuestChange.ACCEPTED, walking))
    assertEquals(walking, withThem.getEscortId)
    assertEquals(Escort.With, withThem.getProgress)
    assertEquals(QuestChange.ACCEPTED, withThem.getWord)
    assertNull("a request names nobody", trip(new QuestPacket(14, id, QuestAction.ACCEPT, 45.toByte)).getEscortId)
    assertFalse(QuestChange.isOne(7.toByte))
    for (why <- Seq(QuestRefusal.TOO_FAR, QuestRefusal.ALREADY, QuestRefusal.NOT_HELD, QuestRefusal.NOT_READY, QuestRefusal.DEAD, QuestRefusal.UNKNOWN,
                    QuestRefusal.ESCORTING, QuestRefusal.NO_ROOM, QuestRefusal.TAKEN)) {
      val refused = trip(QuestPacket.refused(10, id, 5.toByte, why))
      assertEquals(QuestAction.REFUSED, refused.getAction)
      assertEquals(5, refused.getQuest.toInt)
      assertEquals(why, refused.getWord)
    }
    assertEquals(QuestAction.LOG, trip(QuestPacket.log(11, id)).getAction)
    // Whether an escort's giver is out, and with whom, to everyone in the zone they wait in; never asked
    val holder = UUID.randomUUID()
    val out = trip(QuestPacket.away(15, 45.toByte, holder))
    assertEquals(QuestAction.AWAY, out.getAction)
    assertEquals(45, out.getQuest.toInt)
    assertEquals("whom with", holder, out.getPlayerId)
    assertEquals(1, out.getWord.toInt)
    val back = trip(QuestPacket.away(16, 45.toByte, null))
    assertEquals(QuestAction.AWAY, back.getAction)
    assertEquals("nobody", QuestPacket.Nobody, back.getPlayerId)
    assertEquals(0, back.getWord.toInt)
    assertFalse(QuestAction.isRequest(QuestAction.AWAY))
    // A quest's id is a byte read unsigned, 0 to 255 (QuestDef.MostIds): the world has 84, and four more zones
    // bring 24, eight more 48. Read signed, as it was until 2026-12-12, 128 and past were negative, and nobody's
    for (q <- Seq(127, 128, 130, 200, 254, 255)) {
      assertEquals(s"asked for $q", q, trip(new QuestPacket(17, id, QuestAction.ACCEPT, q)).getQuest)
      assertEquals(s"the word on $q", q, trip(QuestPacket.state(18, id, q, QuestState.Active, 23, QuestChange.PROGRESS)).getQuest)
      assertEquals(s"$q refused", q, trip(QuestPacket.refused(19, id, q, QuestRefusal.TOO_FAR)).getQuest)
      assertEquals(s"$q away", q, trip(QuestPacket.away(20, q, holder)).getQuest)
    }
    assertEquals(256, QuestDef.MostIds)
    assertTrue("every quest's id in its byte", QuestDef.all.forall(q => q.id >= 0 && q.id < QuestDef.MostIds))
    // An action there isn't is no packet
    val bytes = new QuestPacket(12, id, QuestAction.ACCEPT, 1.toByte).serialize()
    bytes(21) = 77
    try { PacketSerializer.deserialize(bytes); fail("read as a packet") } catch { case _: IllegalArgumentException => }
  }

  @Test def aGoldPacketCarriesAPurseTheChestAndItsOpening(): Unit = {
    // The server's word on a purse: all of it, what was just earned, from what and where
    for (source <- Seq(GoldSource.SYNC, GoldSource.GROUND, GoldSource.QUEST, GoldSource.CHEST, GoldSource.DROPPED);
         (total, earned) <- Seq((0, 0), (7, 7), (1254, 420), (999999999, 1000), (70000, 65536))) {
      val purse = trip(GoldPacket.purse(8, id, total, earned, source, 503, 41))
      assertEquals(PacketType.GOLD, purse.getType)
      assertTrue("to its player, over TCP", purse.getType.tcp)
      assertEquals(GoldAction.PURSE, purse.getAction)
      assertEquals(id, purse.getPlayerId)
      assertEquals(total, purse.getTotal)
      assertEquals(earned, purse.getAmount)
      assertEquals(source, purse.getWord)
      assertEquals((503, 41), (purse.getX, purse.getY))
      assertTrue(GoldSource.isOne(source))
      assertFalse(GoldAction.isRequest(purse.getAction))
    }
    // The zone's chest: its number, where it stands, how many guard it
    for (guards <- Seq(0, 1, 4, 6); chest <- Seq(1, 2, 70000)) {
      val stands = trip(GoldPacket.chest(9, chest, 499, 415, guards))
      assertEquals(GoldAction.CHEST, stands.getAction)
      assertEquals(chest, stands.getChest)
      assertEquals(guards, stands.getWord.toInt)
      assertEquals((499, 415), (stands.getX, stands.getY))
      assertEquals("it is nobody's", new UUID(0L, 0L), stands.getPlayerId)
    }
    // Opened: by whom, which, where, and what was in it
    val opened = trip(GoldPacket.opened(10, other, 3, 67, 407, 742))
    assertEquals(GoldAction.OPENED, opened.getAction)
    assertEquals(other, opened.getPlayerId)
    assertEquals(3, opened.getChest)
    assertEquals(742, opened.getAmount)
    assertEquals((67, 407), (opened.getX, opened.getY))
    // What a client asks, and why it may be refused
    val ask = trip(GoldPacket.open(11, id, 3))
    assertEquals(GoldAction.OPEN, ask.getAction)
    assertEquals(3, ask.getChest)
    assertEquals(id, ask.getPlayerId)
    assertTrue(GoldAction.isRequest(ask.getAction))
    for (why <- Seq(ChestRefusal.TOO_FAR, ChestRefusal.GUARDED, ChestRefusal.GONE, ChestRefusal.DEAD)) {
      val refused = trip(GoldPacket.refused(12, id, 3, why))
      assertEquals(GoldAction.REFUSED, refused.getAction)
      assertEquals(3, refused.getChest)
      assertEquals(why, refused.getWord)
    }
    assertEquals(4, Seq(ChestRefusal.TOO_FAR, ChestRefusal.GUARDED, ChestRefusal.GONE, ChestRefusal.DEAD).map(ChestRefusal.nameOf).distinct.size)
    // Gold on the ground: its number, where, how much, how long ago it fell; and its going, to whom or to nobody
    for ((pile, amount, ago) <- Seq((1, 7, 0L), (70000, 1254, 59999L), (3, 999999999, 5000000000L))) {
      val lies = trip(GoldPacket.pile(14, pile, 131, 96, amount, ago))
      assertEquals(GoldAction.PILE, lies.getAction)
      assertEquals(pile, lies.getPile)
      assertEquals(amount, lies.getAmount)
      assertEquals("how long ago, as far as an int goes", Math.min(ago, Int.MaxValue.toLong).toInt, lies.getTotal)
      assertEquals((131, 96), (lies.getX, lies.getY))
      assertEquals("it is nobody's", new UUID(0L, 0L), lies.getPlayerId)
      assertFalse(GoldAction.isRequest(lies.getAction))
    }
    val took = trip(GoldPacket.taken(15, other, 9, 131, 96, 34))
    assertEquals(GoldAction.TAKEN, took.getAction)
    assertEquals((other, 9, 34, 131, 96), (took.getPlayerId, took.getPile, took.getAmount, took.getX, took.getY))
    assertEquals("by nobody: it lay too long", new UUID(0L, 0L), trip(GoldPacket.taken(16, null, 9, 131, 96, 34)).getPlayerId)
    assertTrue(Seq(GoldSource.GROUND, GoldSource.QUEST, GoldSource.CHEST).forall(GoldSource.isGain))
    assertFalse(GoldSource.isGain(GoldSource.SYNC) || GoldSource.isGain(GoldSource.DROPPED) || GoldSource.isGain(GoldSource.SPENT))
    // A shop (design/mmo.md, *Shops*): asking for an item at the price shown, the purse as it is bought (what
    // it cost, what it was, where the keeper stands), and a refusal of it, why and of what
    for (item <- ItemType.all; price <- Seq(0, 25, 250, Int.MaxValue)) {
      val buy = trip(GoldPacket.buy(17, id, item.id, price))
      assertEquals(GoldAction.BUY, buy.getAction)
      assertTrue("what a client may ask", GoldAction.isRequest(buy.getAction))
      assertEquals((id, item.id, price), (buy.getPlayerId, buy.getItem, buy.getPrice))
    }
    val spent = trip(GoldPacket.spent(18, id, 1004, 250, ItemType.Shield.id, 11, 4))
    assertEquals(GoldAction.PURSE, spent.getAction)
    assertEquals(GoldSource.SPENT, spent.getWord)
    assertTrue(GoldSource.isOne(GoldSource.SPENT))
    assertEquals((1004, 250, ItemType.Shield.id, 11, 4), (spent.getTotal, spent.getAmount, spent.getItem, spent.getX, spent.getY))
    val whys = Seq(ShopRefusal.TOO_FAR, ShopRefusal.NOT_SOLD, ShopRefusal.POOR, ShopRefusal.FULL, ShopRefusal.DEAD, ShopRefusal.PRICE)
    for (why <- whys) {
      val no = trip(GoldPacket.buyRefused(19, id, ItemType.Star.id, why))
      assertEquals(GoldAction.BUY_REFUSED, no.getAction)
      assertFalse(GoldAction.isRequest(no.getAction))
      assertEquals((why, ItemType.Star.id), (no.getWord, no.getItem))
      assertTrue(ShopRefusal.isOne(why))
    }
    assertEquals("each refusal its own words", whys.size, whys.map(ShopRefusal.nameOf).distinct.size)
    assertFalse(ShopRefusal.isOne((ShopRefusal.PETS_FULL + 1).toByte))
    // A tavern (design/mmo.md, *Taverns*): asking for a drink at the price shown, the purse as it is poured (what
    // it cost, which drink, where the barkeep stands, how long it leaves the drinker drunk), everyone in sight
    // told it was drunk (by whom, where, how drunk now and for how long), and a refusal of it, why and of what
    for (drink <- Tavern.Drinks; price <- Seq(0, 5, Int.MaxValue)) {
      val ask = trip(GoldPacket.drink(21, id, drink.id, price))
      assertEquals(GoldAction.DRINK, ask.getAction)
      assertTrue("what a client may ask", GoldAction.isRequest(ask.getAction))
      assertEquals((id, drink.id, price), (ask.getPlayerId, ask.getItem, ask.getPrice))
    }
    for (ms <- Seq(1, 40000, 240000, Int.MaxValue)) {
      val drank = trip(GoldPacket.drankPurse(22, id, 1249, 5, Tavern.Beer.id, 5, 4, ms))
      assertEquals(GoldAction.PURSE, drank.getAction)
      assertEquals(GoldSource.DRANK, drank.getWord)
      assertTrue(GoldSource.isOne(GoldSource.DRANK))
      assertFalse("spending is no gain", GoldSource.isGain(GoldSource.DRANK))
      assertEquals((1249, 5, Tavern.Beer.id, 5, 4, ms), (drank.getTotal, drank.getAmount, drank.getItem, drank.getX, drank.getY,
        drank.getDrunkMs))
    }
    for (level <- Tavern.Sober to Tavern.Smashed) {
      val seen = trip(GoldPacket.drank(23, other, Tavern.Beer.id, 14, 7, level, 80000))
      assertEquals(GoldAction.DRANK, seen.getAction)
      assertFalse(GoldAction.isRequest(seen.getAction))
      assertEquals((other, Tavern.Beer.id, 14, 7, level, 80000),
        (seen.getPlayerId, seen.getItem, seen.getX, seen.getY, seen.getWord.toInt, seen.getDrunkMs))
    }
    for (why <- whys :+ ShopRefusal.HAD_ENOUGH) {
      val no = trip(GoldPacket.drinkRefused(24, id, Tavern.Beer.id, why))
      assertEquals(GoldAction.DRINK_REFUSED, no.getAction)
      assertFalse(GoldAction.isRequest(no.getAction))
      assertEquals((why, Tavern.Beer.id), (no.getWord, no.getItem))
      assertTrue(ShopRefusal.isOne(why))
    }
    assertEquals("had enough its own words", whys.size + 1, (whys :+ ShopRefusal.HAD_ENOUGH).map(ShopRefusal.nameOf).distinct.size)
    // An action that names nobody has nothing past [43]: the drunk's time is the last of it (a hire's [44-59]
    // name whom: aGoldPacketCarriesAHire)
    val drankBytes = GoldPacket.drank(25, other, Tavern.Beer.id, 14, 7, Tavern.Drunk, 0x01020304).serialize()
    assertEquals(Seq[Byte](1, 2, 3, 4), drankBytes.slice(40, 44).toSeq)
    assertTrue(drankBytes.slice(44, 64).forall(_ == 0))
    // The item byte is read as it was written, whatever it is: an id no shop sells is the server's to refuse
    assertEquals(-7.toByte, trip(GoldPacket.buy(20, id, -7, 25)).getItem)
    // An action there isn't is no packet
    val bytes = GoldPacket.open(13, id, 1).serialize()
    bytes(21) = 77
    try { PacketSerializer.deserialize(bytes); fail("read as a packet") } catch { case _: IllegalArgumentException => }
  }

  @Test def aGoldPacketCarriesAHire(): Unit = {
    // design/mmo.md, *Hirelings*: asking to hire one of a town's people (whom, at the price shown), the purse as
    // they are hired (what it cost, the look they wear, where they stood), a hireling as the hire stands (their
    // place in the party, what changed, the id they go by, the look, how long is left), a refusal (why, of whom),
    // and letting one go (by their place)
    val folk = Townsfolk.id(17)
    val ask = trip(GoldPacket.hire(30, id, folk, Hireling.Price))
    assertEquals(GoldAction.HIRE, ask.getAction)
    assertTrue("what a client may ask", GoldAction.isRequest(ask.getAction))
    assertEquals((id, folk, Hireling.Price), (ask.getPlayerId, ask.getWho, ask.getPrice))
    val hiredPurse = trip(GoldPacket.hiredPurse(31, id, 950, Hireling.Price, 47.toByte, 302, 288))
    assertEquals((GoldAction.PURSE, GoldSource.HIRED), (hiredPurse.getAction, hiredPurse.getWord))
    assertTrue(GoldSource.isOne(GoldSource.HIRED))
    assertFalse("spending is no gain", GoldSource.isGain(GoldSource.HIRED))
    assertEquals((950, Hireling.Price, 47.toByte, 302, 288), (hiredPurse.getTotal, hiredPurse.getAmount, hiredPurse.getLook,
      hiredPurse.getX, hiredPurse.getY))
    val hireling = Hireling.id(5)
    for (change <- HireChange.SYNC to HireChange.DISMISSED; ms <- Seq(0, 1, Hireling.ForMs.toInt, Int.MaxValue);
         place <- 0 until Hireling.MostAtOnce) {
      val told = trip(GoldPacket.hireling(32, id, place, change.toByte, if (HireChange.isOver(change.toByte)) null else hireling, 47.toByte, ms))
      assertEquals(GoldAction.HIRELING, told.getAction)
      assertFalse(GoldAction.isRequest(told.getAction))
      assertTrue(HireChange.isOne(change.toByte))
      assertEquals((place, change.toByte, 47.toByte, ms), (told.getPlace, told.getWord, told.getLook, told.getHireMs))
      assertEquals("whom, while it runs; nobody once it is over", if (HireChange.isOver(change.toByte)) null else hireling, told.getWho)
    }
    assertEquals("each change its own words", 5, (HireChange.SYNC to HireChange.DISMISSED).map(c => HireChange.nameOf(c.toByte)).distinct.size)
    assertEquals(Seq(HireChange.FELL, HireChange.EXPIRED, HireChange.DISMISSED),
      (HireChange.SYNC to HireChange.DISMISSED).map(_.toByte).filter(HireChange.isOver))
    val whys = Seq(ShopRefusal.TOO_FAR, ShopRefusal.NOT_SOLD, ShopRefusal.POOR, ShopRefusal.DEAD, ShopRefusal.PRICE,
      ShopRefusal.PARTY_FULL, ShopRefusal.WANTED)
    for (why <- whys) {
      val no = trip(GoldPacket.hireRefused(33, id, folk, why))
      assertEquals(GoldAction.HIRE_REFUSED, no.getAction)
      assertFalse(GoldAction.isRequest(no.getAction))
      assertEquals((why, folk), (no.getWord, no.getWho))
      assertTrue(ShopRefusal.isOne(why))
    }
    assertEquals("each refusal its own words", whys.size, whys.map(ShopRefusal.nameOf).distinct.size)
    for (place <- 0 until Hireling.MostAtOnce) {
      val let = trip(GoldPacket.dismiss(34, id, place))
      assertEquals((GoldAction.DISMISS, id, null, place), (let.getAction, let.getPlayerId, let.getWho, let.getPlace))
      assertTrue("what a client may ask", GoldAction.isRequest(let.getAction))
    }
    // A place no party has is read as it was written: the server's to refuse
    assertEquals(-1, trip(GoldPacket.dismiss(34, id, -1)).getPlace)
    assertFalse(Hireling.isPlace(-1) || Hireling.isPlace(Hireling.MostAtOnce))
    // Whom, in [44-59], and the place in [60]; nothing past it
    val bytes = GoldPacket.hire(35, id, new UUID(0x0102030405060708L, 0x090A0B0C0D0E0F10L), 300).serialize()
    assertEquals((1 to 16).map(_.toByte), bytes.slice(44, 60).toSeq)
    assertTrue(bytes.slice(60, 64).forall(_ == 0))
    val placed = GoldPacket.hireling(36, id, 5, HireChange.SYNC, hireling, 47.toByte, 1000).serialize()
    assertEquals(5.toByte, placed(60))
    assertTrue(placed.slice(61, 64).forall(_ == 0))
  }

  @Test def aGoldPacketCarriesAPetsAdoptionAndThePetsFollowingSomeone(): Unit = {
    // Asking for a pet at the price shown, and the purse as it is adopted (what it cost, which pet, the keeper's cell)
    for (pet <- Pet.all; price <- Seq(0, Pet.Price, Int.MaxValue)) {
      val ask = trip(GoldPacket.adopt(40, id, pet.id, price))
      assertEquals((GoldAction.ADOPT, pet.id, price), (ask.getAction, ask.getPet, ask.getPrice))
      assertTrue("what a client may ask", GoldAction.isRequest(ask.getAction))
    }
    val paid = trip(GoldPacket.adoptedPurse(41, id, 754, Pet.Price, 13.toByte, 15, 8))
    assertEquals((GoldAction.PURSE, GoldSource.ADOPTED), (paid.getAction, paid.getWord))
    assertTrue(GoldSource.isOne(GoldSource.ADOPTED))
    assertFalse("spent, not earned", GoldSource.isGain(GoldSource.ADOPTED))
    assertEquals((754, Pet.Price, 13.toByte, 15, 8), (paid.getTotal, paid.getAmount, paid.getPet, paid.getX, paid.getY))
    // A refusal, why and of what
    for (why <- Seq(ShopRefusal.TOO_FAR, ShopRefusal.NOT_SOLD, ShopRefusal.POOR, ShopRefusal.DEAD, ShopRefusal.PRICE,
                    ShopRefusal.PETS_FULL)) {
      val no = trip(GoldPacket.adoptRefused(42, id, 4.toByte, why))
      assertEquals((GoldAction.ADOPT_REFUSED, why, 4.toByte), (no.getAction, no.getWord, no.getPet))
      assertFalse(GoldAction.isRequest(no.getAction))
    }
    assertNotEquals(ShopRefusal.nameOf(ShopRefusal.PARTY_FULL), ShopRefusal.nameOf(ShopRefusal.PETS_FULL))
    // The pets following someone: each place's pet in [61-63], what changed, the place, the pet, where they stand
    for (places <- Seq(Array[Byte](0, 0, 0), Array[Byte](1, 0, 0), Array[Byte](14, 7, 1), Array[Byte](0, 0, 12));
         change <- Seq(PetChange.SYNC, PetChange.ADOPTED, PetChange.LET_GO); place <- 0 until Pet.MostAtOnce) {
      val told = trip(GoldPacket.pets(43, other, Pet.pack(places), change, place, 7.toByte, 300, 412))
      assertEquals((GoldAction.PETS, other, change, place, 7.toByte, 300, 412),
        (told.getAction, told.getPlayerId, told.getWord, told.getPlace, told.getPet, told.getX, told.getY))
      assertArrayEquals(places, Pet.unpack(told.getPets))
      assertTrue(PetChange.isOne(change))
      assertFalse(GoldAction.isRequest(told.getAction))
    }
    // ...in [61-63], a byte a place, and nothing else of the packet moved for them
    val bytes = GoldPacket.pets(44, id, Pet.pack(Array[Byte](3, 9, 14)), PetChange.SYNC, 0, 0, 0, 0).serialize()
    assertEquals(Seq[Byte](3, 9, 14), bytes.slice(61, 64).toSeq)
    for (place <- 0 until Pet.MostAtOnce) {
      val let = trip(GoldPacket.letGo(45, id, place))
      assertEquals((GoldAction.LET_GO, place), (let.getAction, let.getPlace))
      assertTrue("what a client may ask", GoldAction.isRequest(let.getAction))
    }
    assertFalse(PetChange.isOne((PetChange.LET_GO + 1).toByte))
    assertFalse(GoldAction.isOne((GoldAction.LET_GO + 1).toByte))
  }

  @Test def aProblemReportCarriesWhatEachOfItsStepsNeeds(): Unit = {
    val report = UUID.fromString("9a8b7c6d-5e4f-3a2b-1c0d-efdecdbcab9a")
    val begin = trip(ProblemReportPacket.begin(8, id, report, 3456789, 0xCAFEBABE, other, ProblemReportKind.CRASH))
    assertEquals(PacketType.PROBLEM_REPORT, begin.getType)
    assertTrue("every step of it is the session's, over TCP", begin.getType.tcp)
    assertEquals(ProblemReportAction.BEGIN, begin.getAction)
    assertEquals(id, begin.getPlayerId)
    assertEquals(report, begin.getReportId)
    assertEquals(3456789, begin.getSize)
    assertEquals(0xCAFEBABE, begin.getCrc)
    assertEquals(other, begin.getMatchId)
    assertEquals(ProblemReportKind.CRASH, begin.getKind)
    assertNull("a report about no match names none",
      trip(ProblemReportPacket.begin(9, id, report, 1, 0, null, ProblemReportKind.GENERAL)).getMatchId)

    val ticket = Array.tabulate[Byte](ProblemReportPacket.TicketSize)(i => (i * 13 + 1).toByte)
    val ready = trip(ProblemReportPacket.ready(10, id, report, ticket))
    assertEquals(ProblemReportAction.READY, ready.getAction)
    assertArrayEquals(ticket, ready.getTicket)
    assertArrayEquals("the upload connection's go-ahead has none", new Array[Byte](ProblemReportPacket.TicketSize),
      trip(ProblemReportPacket.ready(11, id, report, null)).getTicket)

    val refused = trip(ProblemReportPacket.refused(12, id, report, ProblemReportRefusal.TOO_MANY, 3600))
    assertEquals(ProblemReportAction.REFUSED, refused.getAction)
    assertEquals(ProblemReportRefusal.TOO_MANY, refused.getReason)
    assertEquals(3600, refused.getRetryAfterSeconds)

    val accepted = trip(ProblemReportPacket.accepted(13, id, report, "GG-7K3F9QX2"))
    assertEquals(ProblemReportAction.ACCEPTED, accepted.getAction)
    assertEquals(report, accepted.getReportId)
    assertEquals("GG-7K3F9QX2", accepted.getCode)

    val failed = trip(ProblemReportPacket.failed(14, id, report, ProblemReportRefusal.CORRUPT))
    assertEquals(ProblemReportAction.FAILED, failed.getAction)
    assertEquals(ProblemReportRefusal.CORRUPT, failed.getReason)
  }

  @Test def anUploadConnectionLogsInWithItsTicketAndItsReport(): Unit = {
    val report = UUID.fromString("9a8b7c6d-5e4f-3a2b-1c0d-efdecdbcab9a")
    val ticket = Array.tabulate[Byte](ProblemReportPacket.TicketSize)(i => (200 - i * 7).toByte)
    val token = ProblemReportPacket.uploadToken(ticket, report)
    assertEquals(Constants.REFRESH_TOKEN_SIZE, token.length)
    val p = trip(new AuthRequestPacket(3, AuthAction.UPLOAD, token))
    assertEquals(AuthAction.UPLOAD, p.getAction)
    assertArrayEquals(ticket, ProblemReportPacket.ticketOf(p.getRefreshToken))
    assertEquals(report, ProblemReportPacket.reportIdOf(p.getRefreshToken))
  }

  @Test def aMatchAssignmentSaysWhereWithWhatTicketAndWhichKey(): Unit = {
    val ticket = Array.tabulate[Byte](MatchAssignPacket.TicketSize)(i => (i * 11 - 90).toByte)
    for (address <- Seq("10.244.0.17", "127.0.0.1", "2001:db8::7")) {
      val at = trip(MatchAssignPacket.address(4, id, java.net.InetAddress.getByName(address), 26003, ticket))
      assertEquals(PacketType.MATCH_ASSIGN, at.getType)
      assertTrue("sent on the session, over TCP", at.getType.tcp)
      assertEquals(MatchAssignPart.ADDRESS, at.getPart)
      assertEquals(id, at.getPlayerId)
      assertEquals(java.net.InetAddress.getByName(address), at.getAddress)
      assertEquals(26003, at.getPort)
      assertArrayEquals(ticket, at.getTicket)
    }
    assertEquals("the top of the port range", 65535,
      trip(MatchAssignPacket.address(5, id, java.net.InetAddress.getByName("10.0.0.1"), 65535, ticket)).getPort)

    val fingerprint = "SHA256:" + java.util.Base64.getEncoder.withoutPadding.encodeToString(Array.tabulate[Byte](32)(i => (i * 3).toByte))
    val key = trip(MatchAssignPacket.identity(6, id, MatchAssignPacket.keyHashOf(fingerprint)))
    assertEquals(MatchAssignPart.IDENTITY, key.getPart)
    assertEquals("the fingerprint a client pins, whole", fingerprint, key.fingerprint)
    assertNull("not a fingerprint", MatchAssignPacket.keyHashOf("SHA256:short"))
    assertNull("not a fingerprint", MatchAssignPacket.keyHashOf("MD5:" + fingerprint.drop(7)))
    assertFalse("the ticket isn't printed", key.toString.contains("ticket=") || trip(MatchAssignPacket.address(7, id,
      java.net.InetAddress.getByName("10.0.0.1"), 1, ticket)).toString.contains(java.util.Arrays.toString(ticket)))
  }

  @Test def anAddressOfNeitherFourNorSixteenBytesIsMalformed(): Unit = {
    val bytes = MatchAssignPacket.address(8, id, java.net.InetAddress.getByName("10.0.0.1"), 1, new Array[Byte](16)).serialize()
    bytes(22) = 5
    try { PacketSerializer.deserialize(bytes); fail("an address of 5 bytes was read") }
    catch { case _: IllegalArgumentException => }
  }

  @Test def aMatchServerIsLoggedInToWithTheMatchTicket(): Unit = {
    val ticket = Array.tabulate[Byte](MatchAssignPacket.TicketSize)(i => (i + 1).toByte)
    val p = trip(new AuthRequestPacket(9, AuthAction.MATCH_JOIN, java.util.Arrays.copyOf(ticket, Constants.REFRESH_TOKEN_SIZE)))
    assertEquals(AuthAction.MATCH_JOIN, p.getAction)
    assertArrayEquals(ticket, java.util.Arrays.copyOf(p.getRefreshToken, MatchAssignPacket.TicketSize))
  }

  @Test def aMatchSaysWhichMatchItIs(): Unit = {
    val matchId = UUID.fromString("01234567-89ab-cdef-0123-456789abcdef")
    val p = trip(new GameEventPacket(15, new UUID(0L, 0L), Packet.getCurrentTimestamp, GameEvent.MATCH_INFO,
      gameId = 42.toShort, targetId = matchId))
    assertEquals(GameEvent.MATCH_INFO, p.getEventType)
    assertEquals(matchId, p.getTargetId)
    assertEquals(42.toShort, p.getGameId)
  }

  @Test def nothingSecretGoesIntoALogLine(): Unit = {
    // A packet printed in a log, or in a test's failure, must not show what logs a player in
    val token = Array.tabulate[Byte](Constants.REFRESH_TOKEN_SIZE)(i => (i + 65).toByte) // "ABC...", readable if printed
    val printed = Seq(new AuthRequestPacket(1, AuthAction.LOGIN, "bob", "hunter22").toString,
      new AuthRequestPacket(2, AuthAction.REFRESH, token).toString,
      new RefreshTokenPacket(3, id, token, 0L).toString)
    for (line <- printed) {
      assertFalse(line, line.contains("hunter22"))
      assertFalse(line, line.contains(new String(token, StandardCharsets.US_ASCII).take(8)))
      assertFalse(line, line.contains(java.util.Base64.getEncoder.encodeToString(token).take(8)))
    }
  }

  @Test def sessionTokenKeepsAll32Bytes(): Unit = {
    val token = Array.tabulate[Byte](32)(i => (i * 7 - 100).toByte)
    assertArrayEquals(token, trip(new SessionTokenPacket(1, id, token)).getSessionToken)
  }

  @Test def chatKeepsScopeAndTextUpToItsField(): Unit = {
    val msg = "gg well played, rematch?"
    val p = trip(new ChatMessagePacket(1, id, 0, ChatScope.TEAM, msg))
    assertEquals(ChatScope.TEAM, p.getScope)
    assertEquals(msg, p.getMessage)
    val long = trip(new ChatMessagePacket(2, id, 0, ChatScope.GAME, "x" * 60))
    assertEquals("x" * Constants.MAX_CHAT_MESSAGE_LEN, long.getMessage)
  }

  @Test def aStepKeepsItsAliasAndPlace(): Unit = {
    val p = trip(new PlayerStepPacket(77, 40123, new Position(959, 3)))
    assertEquals(77, p.getSequenceNumber)
    assertEquals(40123, p.getAlias)
    assertEquals((959, 3), (p.getPosition.getX, p.getPosition.getY))
    assertEquals(PacketType.PLAYER_STEP, p.getType)
    assertFalse("a datagram's", p.getType.tcp)
    // ...and its short form, written out in full, is the same packet
    val short = PlayerStepPacket.short(77, 40123, 959, 3)
    assertEquals(PlayerStepPacket.ShortSize, short.length)
    assertArrayEquals(p.serialize(), PlayerStepPacket.expand(short, 0))
    assertEquals(PlayerStepPacket.ShortSize, PlayerStepPacket.entrySize(short(0)))
    assertEquals(Constants.PACKET_PAYLOAD_SIZE, PlayerStepPacket.entrySize(PacketType.PLAYER_UPDATE.id))
  }

  @Test def anUpdateCarriesTheAliasAWorldGivesItsPlayer(): Unit = {
    // Where its timestamp goes (PlayerUpdatePacket.getAlias): a world told by range puts it there
    val p = trip(new PlayerUpdatePacket(5, id, 513, new Position(3, 4), 0xFF112233, 80, 0, 0, 0.toByte, 0.toByte, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0))
    assertEquals(513, p.getAlias)
  }

  @Test def aWorldsJoinCarriesItsPlayersKillsAndDeaths(): Unit = {
    val p = trip(PlayerJoinPacket.inWorld(9, id, new Position(10, 20), 0xFF445566, "Ann", 64, 3.toByte, 0.toByte, 41, 7))
    assertEquals((41, 7), (p.getKills, p.getDeaths))
    assertEquals("Ann", p.getPlayerName)
    assertEquals(64, p.getHealth)
    val most = trip(PlayerJoinPacket.inWorld(9, id, new Position(10, 20), 0, "Ann", 64, 3.toByte, 0.toByte, 100000, -5))
    assertEquals("held to what two bytes carry", (65535, 0), (most.getKills, most.getDeaths))
  }

  @Test def heartbeatAndLeaveKeepTheirPlayer(): Unit = {
    assertEquals(id, trip(new HeartbeatPacket(1, id)).getPlayerId)
    assertEquals(id, trip(new PlayerLeavePacket(2, id)).getPlayerId)
  }

  @Test(expected = classOf[IllegalArgumentException])
  def anUnknownTypeIsRefused(): Unit = {
    val bytes = new Array[Byte](Constants.PACKET_PAYLOAD_SIZE)
    bytes(0) = 0x7F
    PacketSerializer.deserialize(bytes)
  }

  @Test def aPartyPacketCarriesItsRequestsThePartyAndItsWords(): Unit = {
    val other = new UUID(0xFE11L, 7L)
    // A client's requests, each with whom it names
    val ask = trip(PartyPacket.ask(50, id, other))
    assertEquals(PacketType.PARTY, ask.getType)
    assertTrue("by TCP", ask.getType.tcp)
    assertEquals((PartyAction.ASK, id, other), (ask.getAction, ask.getPlayerId, ask.getWho))
    val yes = trip(PartyPacket.answer(51, id, other, yes = true))
    assertEquals((PartyAction.ANSWER, other, true), (yes.getAction, yes.getWho, yes.isYes))
    assertFalse(trip(PartyPacket.answer(52, id, other, yes = false)).isYes)
    val leave = trip(PartyPacket.leave(53, id))
    assertEquals((PartyAction.LEAVE, null), (leave.getAction, leave.getWho))
    assertEquals((PartyAction.PUT_OUT, other), { val p = trip(PartyPacket.putOut(54, id, other)); (p.getAction, p.getWho) })
    for (a <- Seq(PartyAction.ASK, PartyAction.ANSWER, PartyAction.LEAVE, PartyAction.PUT_OUT)) assertTrue(PartyAction.isRequest(a))
    for (a <- Seq(PartyAction.MEMBER, PartyAction.END, PartyAction.WORD)) assertFalse(PartyAction.isRequest(a))
    // The party: a member (a mob's id is a byte past 127, kept as itself; a zone past the first nine), on their way, END
    val m = trip(PartyPacket.member(55, id, other, "아저씨 Jo", -76.toByte, 38, leads = true))
    assertEquals((id, other, "아저씨 Jo", -76.toByte, 38, true), (m.getPlayerId, m.getWho, m.getName, m.getCharacter, m.getZone, m.leads))
    val away = trip(PartyPacket.member(56, id, other, "Jo", 3.toByte, -1, leads = false))
    assertEquals((-1, false), (away.getZone, away.leads))
    assertEquals(6, trip(PartyPacket.end(57, id, 6)).getCount)
    // A word: an ask's, with the asker's character, and a refusal's, with why
    val asked = trip(PartyPacket.word(58, id, Parties.Word.Asked, other, "Bob", character = 9.toByte))
    assertEquals((Parties.Word.Asked, other, "Bob", 9.toByte), (asked.getWord, asked.getWho, asked.getName, asked.getCharacter))
    val no = trip(PartyPacket.word(59, id, Parties.Word.Refused, other, "Bob", why = Parties.Refusal.InAParty))
    assertEquals((Parties.Word.Refused, Parties.Refusal.InAParty), (no.getWord, no.getWhy))
    // A name longer than its field is cut at a whole character
    assertEquals("ㅋ" * 7, trip(PartyPacket.word(60, id, Parties.Word.Joined, other, "ㅋ" * 30)).getName)
    // An action there isn't is no packet
    val bytes = PartyPacket.leave(61, id).serialize()
    bytes(21) = 77
    try { PacketSerializer.deserialize(bytes); fail("read as a packet") } catch { case _: IllegalArgumentException => }
  }

  @Test def anArenaPacketCarriesThePitTheBookAndItsRequests(): Unit = {
    // A client's requests, each with what it asks
    val post = trip(ArenaPacket.post(30, id, Arena.Brawl))
    assertEquals(PacketType.ARENA, post.getType)
    assertTrue("by TCP", post.getType.tcp)
    assertEquals((ArenaAction.POST, Arena.Brawl, id), (post.getAction, post.getKind, post.getPlayerId))
    assertEquals(1, trip(ArenaPacket.join(31, id, 1)).getSide)
    val offer = trip(ArenaPacket.offer(32, id, 4, Arena.Ladder.size - 1, 123456))
    assertEquals((ArenaAction.OFFER, 4, Arena.Ladder.size - 1, 123456), (offer.getAction, offer.getSide, offer.getOdds, offer.getGold))
    val back = trip(ArenaPacket.back(33, id, 12, Arena.MostStake))
    assertEquals((ArenaAction.BACK, 12, Arena.MostStake), (back.getAction, back.getOffer, back.getGold))
    assertEquals(7, trip(ArenaPacket.withdraw(34, id, 7)).getOffer)
    for (a <- Seq(ArenaAction.UNSEAT, ArenaAction.CALL_OFF, ArenaAction.BEGIN, ArenaAction.WATCH, ArenaAction.LEAVE)) {
      assertTrue(ArenaAction.isRequest(a))
      assertEquals(a, trip(new ArenaPacket(35, id, Packet.getCurrentTimestamp, a)).getAction)
    }
    // The pit as it stands: its head, a seat, an offer, a bet, its end
    val state = trip(ArenaPacket.state(36, Arena.Betting, Arena.Teams, -1, 18, 42000, 77777, 6, 12, 40, watchable = true))
    assertEquals((Arena.Betting, Arena.Teams, -1, 18, 42000, 77777), (state.getPhase, state.getKind, state.getWinner, state.getMap,
      state.getMsLeft, state.getVersion))
    assertEquals((6, 12, 40, true), (state.getSeatCount, state.getOfferCount, state.getBetCount, state.isWatchable))
    assertEquals(5, trip(ArenaPacket.state(37, Arena.Settled, Arena.Brawl, 5, 0, 0, 1, 0, 0, 0, watchable = false)).getWinner)
    val other = new UUID(0x5EA7L, 99L)
    // A mob's id is a byte past 127: read unsigned where it is a character, kept as itself
    val seat = trip(ArenaPacket.seat(38, other, 5, 5, -76.toByte, ArenaPacket.Challenger | ArenaPacket.GoneFromIt, "아저씨 Jo"))
    assertEquals((other, 5, 5, -76.toByte, ArenaPacket.Challenger | ArenaPacket.GoneFromIt, "아저씨 Jo"),
      (seat.getPlayerId, seat.getSeat, seat.getSide, seat.getCharacter, seat.getFlags, seat.getName))
    val o = trip(ArenaPacket.offerState(39, other, 11, 1, 6, withdrawn = true, 900, 120, 780, "Carol"))
    assertEquals((other, 11, 1, 6, 1, 900, 120, 780, "Carol"),
      (o.getPlayerId, o.getOffer, o.getSide, o.getOdds, o.getFlags, o.getPosted, o.getLeft, o.getMatched, o.getName))
    val bet = trip(ArenaPacket.bet(40, other, 11, 300, 450, "Dave"))
    assertEquals((other, 11, 300, 450, "Dave"), (bet.getPlayerId, bet.getOffer, bet.getStake, bet.getProfit, bet.getName))
    assertEquals(77777, trip(ArenaPacket.end(41, 77777)).getVersion)
    // The book's word to one player, signed: what came of it for them
    val word = trip(ArenaPacket.word(42, id, Arena.Word.Lost, side = 1, odds = 4, gold = 250, net = -250, name = "Bob"))
    assertEquals((Arena.Word.Lost.toInt, 1, 4, 250, -250, "Bob"), (word.getWord, word.getSide, word.getOdds, word.getGold, word.getNet, word.getName))
    val no = trip(ArenaPacket.refused(43, id, Arena.Refusal.Fighter))
    assertEquals((Arena.Word.Refused.toInt, Arena.Refusal.Fighter.toInt), (no.getWord, no.getWhy))
    // A name longer than its field is cut at a whole character
    val long = trip(ArenaPacket.seat(44, other, 0, 0, 1.toByte, 0, "ㅋ" * 30))
    assertEquals("ㅋ" * 7, long.getName)
    // An action there isn't is no packet
    val bytes = ArenaPacket.post(45, id, 0).serialize()
    bytes(21) = 77
    try { PacketSerializer.deserialize(bytes); fail("read as a packet") } catch { case _: IllegalArgumentException => }
    // The purse's two new words: gold into the book, and from it
    assertFalse(GoldSource.isGain(GoldSource.STAKED))
    assertTrue(GoldSource.isGain(GoldSource.BOOK))
    assertEquals(GoldSource.BOOK, trip(GoldPacket.purse(46, id, 900, 300, GoldSource.BOOK, 3, 4)).getWord)
    // And the crossing's: out to a bout and back from one
    for (w <- Seq(CrossingWord.TO_THE_ARENA, CrossingWord.FROM_THE_ARENA))
      assertEquals(w, trip(new GameEventPacket(47, id, GameEvent.CROSSING, 1.toShort, 0, 0.toShort, 0.toShort, null, w,
        0.toShort, 0.toShort, 38.toByte)).getRank)
  }

  @Test def aCrossingNamesItsZoneInAByteReadUnsigned(): Unit = {
    // Its place in WorldRegistry.MmoAllZones (84 of them, 2026-12-12; a zone brings six, so eight more zones are
    // past 127): read signed, as the client did until 2026-12-12, a place past 127 was negative, and the hub's
    for (place <- Seq(0, 4, 83, 127, 128, 132, 200, 254)) {
      val c = trip(new GameEventPacket(48, id, GameEvent.CROSSING, 1.toShort, 0, 0.toShort, 0.toShort, null, CrossingWord.GOING,
        0.toShort, 0.toShort, place.toByte))
      assertEquals(s"place $place", place, c.getZoneIndex)
      assertEquals(GameEvent.CROSSING, c.getEventType)
      assertEquals(CrossingWord.GOING, c.getRank)
    }
    for ((zone, place) <- com.gridgame.common.WorldRegistry.MmoAllZones.zipWithIndex)
      assertEquals(zone, com.gridgame.common.WorldRegistry.mmoZoneAt(trip(new GameEventPacket(49, id, GameEvent.CROSSING, 1.toShort,
        0, 0.toShort, 0.toShort, null, CrossingWord.GOING, 0.toShort, 0.toShort, place.toByte)).getZoneIndex))
  }

  @Test(expected = classOf[IllegalArgumentException])
  def aShortPacketIsRefused(): Unit = PacketSerializer.deserialize(new Array[Byte](10))
}
