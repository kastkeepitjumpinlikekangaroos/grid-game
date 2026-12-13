package com.gridgame.client.devtools

import com.gridgame.client.render.{FrameClock, IsometricTransform}
import com.gridgame.common.Constants
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import com.gridgame.common.world.WorldLoader

import org.lwjgl.glfw.GLFW._

import java.io.File
import java.util.UUID
import javax.imageio.ImageIO
import com.gridgame.client.game.{ClientState, FadingProjectile, GameClient, KillFeedEntry, KillMoment}
import com.gridgame.client.gl.{GLFWManager, GLWindow, RenderQuality}
import com.gridgame.client.i18n.I18n
import com.gridgame.client.render.{DrunkLook, GLGameRenderer, MatchMenu, QuestPanel}
import com.gridgame.client.render.projectiles.GLProjectileRenderers

/**
 * Dev tool: fixed scenes drawn by the real GLGameRenderer on a stopped clock, so two builds of the
 * renderer can be compared pixel for pixel. Not shipped — run with
 *
 *   GRIDGAME_AUDIO=off bazel run //src/main/scala/com/gridgame/client:golden_frames -- out/dir
 *   GRIDGAME_AUDIO=off bazel run //src/main/scala/com/gridgame/client:golden_frames -- out/dir --quality=low
 *   ... -- out/dir --scenes=meadow_menu,meadow_scoreboard --lang=ko --zoom=150
 *
 * (`--scenes=` some of them, `--lang=` the HUD's words in Korean or Chinese, `--zoom=` the camera's
 * zoom for every scene that doesn't set its own, `--later=` every frame's clock that many ms on, a
 * moment later of whatever moves: never for a comparison of two builds, which the stopped clock is for.)
 *
 * then run it again on the other build and compare the directories (`cmp`, or any image diff).
 * A refactor of the renderer should leave every PNG byte for byte the same.
 *
 * Every scene is built from fixed ids, positions and characters, and everything in it that moves
 * with time is set against the frame's own clock (FrameClock), which is held still at [[T]] for
 * the captured frame. What the client works out against the system clock (its own status timers,
 * the match timer, the opening's countdown) is either set so it can't change while a scene is
 * drawn, or left out.
 */
object GoldenFrames {
  /** The time of the captured frame: in the future, so status timers set against it are running
    * on the system clock too, and about as big as a real time, so it rounds as one does. */
  val T: Long = 1900000000000L

  /** Frames drawn before the one captured, this far apart, so the match's fade-in is over. */
  private val WarmupFrames = 3
  private val FrameGapMs = 250L

  private val W = 1280
  private val H = 720

  final class HeldClock extends FrameClock {
    var ms: Long = T
    def nowMs(): Long = ms
    def nowNanos(): Long = ms * 1000000L
  }

  /** One picture: a map, where the local player stands, and what is going on round them.
    * `background` draws the map under another sky than its own; `character` is who we play; `cursor`
    * draws the mouse's pointer where we aim, as the match's window does over every frame; `titled` false
    * draws a frame three seconds before the rest, so the region's name lettered big as it is walked into
    * has come and gone by the captured one (it covers what hangs over a keeper's plate). */
  final case class Scene(name: String, map: String, at: (Int, Int), build: Stage => Unit,
                         background: Option[String] = None, character: CharacterId = CharacterId.Wizard,
                         cursor: Boolean = false, zoom: Int = 0, door: String = null, camp: Int = 0, giver: String = null,
                         wonder: Int = 0, titled: Boolean = true, whole: Boolean = false, rock: Tile = null)
  // `zoom`: the camera's zoom in percent (the settings' camera zoom); 0 for the run's (--zoom=, else 100)
  // `whole`: the map as it is loaded, everything in it (the zone's map shows all of it), where a scene is
  // otherwise drawn on its tiles and only what it is about

  /** `at` for a scene set at one of its map's camps (a zone of the MMO's world: where its mobs
    * live; the first, or the scene's `camp`, its place in the map's list), a few cells to one side
    * of its middle. */
  val AtACamp: (Int, Int) = (-1, -1)

  /** `at` for a scene set beside one of its map's quest givers (a zone of the MMO's world: design/mmo.md,
    * *Quests*), near enough to talk to them: the scene's `giver` by the name the map calls them, or the
    * map's first. */
  val AtTheGiver: (Int, Int) = (-2, -2)

  /** `at` for a scene set before one of its map's buildings' doors (a zone of the MMO's world, or a
    * building's inside: design/mmo.md, *Buildings*): where someone coming out of it stands, the door it
    * names (`Scene.door`) in view. */
  val AtADoor: (Int, Int) = (-3, -3)

  /** `at` for a scene set in one of its map's wonders (a zone of the MMO's world: design/mmo.md, *Wonders*):
    * the scene's `wonder`, its place in the map's list, on the open ground nearest a few cells toward us from
    * its middle, so its heart is up the screen from us. */
  val AtAWonder: (Int, Int) = (-4, -4)

  /** `at` for a scene set beside a mass of its map's rock (the scene's `rock`, the tile the mass is of): the
    * open cell of the map's own ground with about a quarter of what lies round it that tile, the first such on
    * a grid of cells ([[besideRock]]). A place read from the map, so the scene is there the next time the
    * world is made: these were cells by number until a zone was made four times as wide (2026-12-11). */
  val AtARock: (Int, Int) = (-5, -5)

  /** The open cell of a map's own ground, on a grid of them eight apart, with nearest a quarter of the cells
    * within fourteen of it (every other one looked at) the tile `rock`; the first of two as near. */
  private[devtools] def besideRock(w: WorldData, rock: Tile): (Int, Int) = {
    val want = 15 * 15 / 4
    var best = (w.playX + w.playWidth / 2, w.playY + w.playHeight / 2)
    var off = Int.MaxValue
    var y = w.playY + 16
    while (y < w.playY + w.playHeight - 16) {
      var x = w.playX + 16
      while (x < w.playX + w.playWidth - 16) {
        if (w.isWalkable(x, y)) {
          var n = 0
          var dy = -14
          while (dy <= 14) {
            var dx = -14
            while (dx <= 14) { if (w.getTile(x + dx, y + dy) eq rock) n += 1; dx += 2 }
            dy += 2
          }
          if (n > 0 && Math.abs(n - want) < off) { off = Math.abs(n - want); best = (x, y) }
        }
        x += 8
      }
      y += 8
    }
    best
  }

  /** What a scene is built on. */
  final class Stage(val client: GameClient, val world: WorldData, val home: (Int, Int), val camp: Camp = null,
                    val giver: Npc = null) {
    private var seq = 1
    def nextSeq(): Int = { seq += 1; seq }
    val me: UUID = client.getLocalPlayerId

    /** Walkable cells round home, nearest first, in a fixed order. */
    lazy val open: IndexedSeq[(Int, Int)] = {
      val (hx, hy) = home
      val cells = for {
        dy <- -14 to 14; dx <- -18 to 18
        x = hx + dx; y = hy + dy
        if (dx != 0 || dy != 0) && x >= 0 && y >= 0 && x < world.width && y < world.height && world.isWalkable(x, y)
      } yield (x, y)
      cells.sortBy { case (x, y) => ((x - hx) * (x - hx) + (y - hy) * (y - hy), y, x) }
    }

    def cell(i: Int): (Int, Int) = open(i % open.size)

    def remote(i: Int, charIdx: Int, at: (Int, Int), team: Byte = 0): Player = {
      val id = new UUID(0L, 1000L + i)
      val p = new Player(id, s"P$i", new Position(at._1, at._2), Player.generateColorFromUUID(id), 100)
      p.setCharacterId(CharacterDef.all(charIdx % CharacterDef.all.size).id.id)
      p.setTeamId(team)
      p.setDirection(Direction.fromId(i % 4))
      client.getPlayers.put(id, p)
      p
    }

    /** A mob in sight, as the MMO's world has one (design/mmo.md, *Mobs*): a player with a mob's
      * character and a mob's id, at `health` of its own. */
    def mob(i: Int, kind: CharacterDef, at: (Int, Int), health: Double = 1.0): Player = {
      val id = Mob.id(i)
      val p = new Player(id, kind.displayName, new Position(at._1, at._2), Player.generateColorFromUUID(id), kind.maxHealth, kind.maxHealth)
      p.setCharacterId(kind.id.id)
      p.setHealth(Math.round(kind.maxHealth * health).toInt)
      p.setDirection(Direction.fromId(i % 4))
      client.getPlayers.put(id, p)
      p
    }

    /** One of a town's people in sight, as the MMO's world has them (design/mmo.md, *Townsfolk*): a
      * player with a townsperson's id wearing `look`, at `health` of its own. */
    def townsperson(i: Int, look: CharacterId, at: (Int, Int), health: Double = 1.0): Player = {
      val id = Townsfolk.id(i)
      val p = new Player(id, Townsfolk.Name, new Position(at._1, at._2), Player.generateColorFromUUID(id), 100)
      p.setCharacterId(look.id)
      p.setHealth(Math.round(p.getMaxHealth * health).toInt)
      p.setDirection(Direction.fromId(i % 4))
      client.getPlayers.put(id, p)
      p
    }

    /** The server's word on a quest of ours, as its zone says it (design/mmo.md, *Quests*): where we
      * are with it and its kills. What the HUD says of the change is timed for the captured frame. */
    def quest(q: QuestDef, state: Byte, progress: Int = 0, change: Byte = QuestChange.SYNC): Unit = {
      client.processPacket(QuestPacket.state(nextSeq(), me, q.id, state, progress, change))
      val n = client.questNotice
      if (n != null) client.questNotice = new com.gridgame.client.game.Quests.Notice(n.kind, n.quest, T - 600L)
      if (client.questKillAt != 0L) client.questKillAt = T - 150L
    }

    /** The server's word on an escort of ours (design/mmo.md, *Escorts*): where we are with it, and
      * whose id walks with us. What the HUD says of the change is timed for the captured frame. */
    def escort(q: QuestDef, state: Byte, progress: Int, change: Byte = QuestChange.SYNC, walking: UUID = null): Unit = {
      client.processPacket(QuestPacket.state(nextSeq(), me, q.id, state, progress, change, walking))
      val n = client.questNotice
      if (n != null) client.questNotice = new com.gridgame.client.game.Quests.Notice(n.kind, n.quest, T - 600L)
    }

    /** Any other word of our zone's on the quests (a refusal, a traveller out with someone): what the HUD
      * says of it is timed for the captured frame. */
    def questWord(packet: QuestPacket): Unit = {
      client.processPacket(packet)
      val n = client.questNotice
      if (n != null) client.questNotice = new com.gridgame.client.game.Quests.Notice(n.kind, n.quest, T - 600L)
    }

    /** A traveller walking with someone in sight (design/mmo.md, *Escorts*): a player with a traveller's
      * id saying who they are, wearing their look, at `health` of their own. */
    def traveller(n: Int, who: NpcDef, at: (Int, Int), health: Double = 1.0): Player = {
      val id = Escort.id(n, who)
      val p = new Player(id, who.name, new Position(at._1, at._2), Player.generateColorFromUUID(id), 100)
      p.setCharacterId(who.look.id)
      p.setHealth(Math.round(p.getMaxHealth * health).toInt)
      p.setDirection(Direction.Down)
      client.getPlayers.put(id, p)
      p
    }

    /** Our purse, as our zone's server says it (design/mmo.md, *Gold*). */
    def purse(gold: Int): Unit =
      client.processPacket(GoldPacket.purse(nextSeq(), me, gold, 0, GoldSource.SYNC, home._1, home._2))

    /** The zone's chest in our sight, on the cell `at`, `guards` of its guards alive. */
    def chest(at: (Int, Int), guards: Int): Unit =
      client.processPacket(GoldPacket.chest(nextSeq(), 1, at._1, at._2, guards))

    /** Gold earned `agoMs` before the captured frame, from `source` (GoldSource), where `at` is: put
      * straight on the client's log, timed for the frame. */
    def gain(amount: Int, source: Byte, at: (Int, Int), agoMs: Long): Unit =
      client.goldLog.add(amount, source, at._1, at._2, T - agoMs)

    /** Gold lying on the ground in our sight, fallen `agoMs` before the captured frame. */
    def pile(id: Int, at: (Int, Int), amount: Int, agoMs: Long = 20000L): Unit =
      client.goldPiles.put(id, new com.gridgame.client.game.Gold.Pile(id, at._1, at._2, amount, T - agoMs))

    /** A pile seen to go `agoMs` before the captured frame, taken by `who` (Gold.TakenByUs...). */
    def taken(at: (Int, Int), amount: Int, agoMs: Long, who: Byte): Unit =
      client.goldGone.add(amount, who, at._1, at._2, T - agoMs)

    def localUpdate(flags: Int = 0, flags2: Int = 0, health: Int = 100, slowPercent: Int = 0): Unit = {
      val pos = client.getLocalPosition
      client.processPacket(new PlayerUpdatePacket(nextSeq(), me, Packet.getCurrentTimestamp, pos, 0xFF00AA00,
        health, 0, flags, client.selectedCharacterId, client.localTeamId, 0, flags2, 0, slowPercent))
    }

    /** The server pushing us to (x, y), as a knockback does: we are slid there from where we were
      * drawn (LocalMovement), and with the client's clock held at [[T]] the slide stays at its start,
      * so we are drawn where it caught us while we stand where it put us. */
    def knockedTo(x: Int, y: Int): Unit =
      client.processPacket(new PlayerUpdatePacket(nextSeq(), me, Packet.getCurrentTimestamp, new Position(x, y),
        0xFF00AA00, characterId = client.selectedCharacterId, teamId = client.localTeamId, serverMoves = 1,
        knockbacks = 1))

    def timer(remainingSeconds: Int): Unit =
      client.processPacket(new GameEventPacket(nextSeq(), new UUID(0L, 0L), Packet.getCurrentTimestamp,
        GameEvent.TIME_SYNC, 7.toShort, remainingSeconds, 0.toShort, 0.toShort, null, 0.toByte, 0.toShort,
        0.toShort, 0.toByte))

    /** Charging our shot, begun `ms` before the captured frame, aimed at world (x, y). The charge is
      * timed on the client's clock (nanoClock), which the frames hold at [[T]]. */
    def charge(ms: Long, x: Double, y: Double): Unit = {
      client.nanoClock = () => (T - ms) * 1000000L
      client.startCharging()
      client.nanoClock = () => T * 1000000L
      client.setMouseWorldPosition(x, y)
    }

    /** Aiming the attack in `slot` (an AttackSlot): the primary held down, or Q or E taken up, pressed
      * `ms` before the captured frame, aimed at world (x, y). Timed on the client's clock, as a charge
      * is. */
    def hold(slot: Int, ms: Long, x: Double, y: Double): Unit = {
      client.setMouseWorldPosition(x, y)
      client.nanoClock = () => (T - ms) * 1000000L
      HeldAims.press(client, slot)
      client.nanoClock = () => T * 1000000L
    }

    /** An open cell about `d` cells from home, toward the angle `a` (radians in the world) as near as
      * the map allows. */
    def openAt(d: Double, a: Double): (Int, Int) = {
      val (hx, hy) = home
      open.minBy { case (x, y) =>
        val dx = x - hx; val dy = y - hy
        val off = Math.abs(Math.sqrt(dx * dx + dy * dy) - d)
        val turn = Math.abs(Math.IEEEremainder(Math.atan2(dy, dx) - a, 2 * Math.PI))
        off + turn * d * 0.5
      }
    }

    /** R pressed `ms` before the captured frame, its minute timed on the client's clock as a charge
      * is. R does nothing with no ability cooling down, so one is cast first; R has it ready again. */
    def resetPressed(ms: Long): Unit = {
      client.nanoClock = () => (T - ms) * 1000000L
      client.shootAbility(0)
      client.pressReset()
      client.nanoClock = () => T * 1000000L
    }

    /** The match began `ms` before the captured frame: R is on its first minute. */
    def matchBegan(ms: Long): Unit = {
      client.nanoClock = () => (T - ms) * 1000000L
      client.startResetCooldown()
      client.nanoClock = () => T * 1000000L
    }

    /** Our run of kills in a row come to `run`, the last of them `ms` before the captured frame, of
      * whoever plays `victim` (render/CLAUDE.md, *A kill is announced*). */
    def ourKills(run: Int, ms: Long, victim: CharacterId, firstBlood: Boolean = false): Unit = {
      client.killCount = run
      client.killStreak = run
      client.lastKill = new KillMoment(T - ms, run, victim.name, victim.id, firstBlood)
    }

    def inventory(itemType: ItemType, n: Int): Unit =
      (0 until n).foreach { k =>
        client.processPacket(new ItemPacket(nextSeq(), me, 0, 0, itemType.id, 5000 + itemType.id * 10 + k,
          ItemAction.INVENTORY))
      }

    /** Run just before every frame: the match timer, which the client counts down on the system
      * clock, is told again, so it reads the same however long the frames took. */
    var beforeFrame: () => Unit = () => timer(300)
    /** Run between the first frame and the second: health changes, which is what damage numbers are. */
    var afterFirstFrame: () => Unit = () => ()
    /** Run once the renderer is made, with the window's size in units and its lines: what is up over the
      * HUD at the player's asking (the menu Esc brings up, the scoreboard Tab holds up). */
    var overHud: (GLGameRenderer, Float, Float, Int) => Unit = (_, _, _, _) => ()
  }

  // ── What goes in the scenes ─────────────────────────────────────────────

  private lazy val projectileTypes: IndexedSeq[Byte] =
    (0 until 256).map(_.toByte).filter(t => GLProjectileRenderers.getRenderer(t) != null)

  /** Every (character, type, radius) that sets off a blast, as a match throws them. */
  private lazy val blastRoster: IndexedSeq[(Byte, Byte, Float)] = CharacterDef.all.flatMap { c =>
    Seq(c.primaryProjectileType, c.qAbility.projectileType, c.eAbility.projectileType).flatMap { t =>
      if (t >= -4 && t < 0) None
      else {
        val d = ProjectileDef.get(t)
        d.aoeOnHit.map(_.radius).orElse(d.explosionConfig.map(_.blastRadius)).orElse(d.aoeOnMaxRange.map(_.radius))
          .map(r => (c.id.id, t, r))
      }
    }
  }.distinct.toIndexedSeq

  private def projectiles(s: Stage, types: Seq[Byte], firstId: Int, spread: Int): Unit = {
    types.zipWithIndex.foreach { case (t, i) =>
      val (x, y) = s.cell(spread + i * 3)
      val ang = i * 0.61
      val owner = if (i % 5 == 0) s.me else new UUID(0L, 1000L + (i % 12))
      val p = new Projectile(firstId + i, owner, x + 0.25f, y - 0.2f, Math.cos(ang).toFloat, Math.sin(ang).toFloat,
        Player.generateColorFromUUID(owner), (i * 37) % 100, t)
      var k = 0
      while (k < 3 + i % 5) { p.moveStep(0.33f); k += 1 }
      s.client.getProjectiles.put(firstId + i, p)
    }
  }

  private def blasts(s: Stage, n: Int, from: Int): Unit = {
    var i = 0
    while (i < n) {
      val (who, t, r) = blastRoster((from + i * 7) % blastRoster.size)
      val (x, y) = s.cell(i * 11 + 5)
      val key = 900000L + from * 100 + i
      val age = 40L + (i * 97) % 900
      s.client.getBlasts.put(key, Array(T - age, ((x + 0.3f) * 1000).toLong, ((y - 0.2f) * 1000).toLong,
        0xFF8899FFL, (r * 1000).toLong, t.toLong, who.toLong, 0L,
        ((key ^ (key >>> 29)) * 0x9E3779B97F4A7C15L) >>> 40, 0L))
      i += 1
    }
  }

  private def everything(s: Stage, withEffects: Boolean): Unit = {
    val c = s.client
    // Players round us, every fourth an ally holding a barrier up
    val players = (0 until 14).map { i =>
      val p = s.remote(i, i * 8 + 3, s.cell(i * 6 + 2), team = (if (i % 2 == 0) 1 else 2).toByte)
      if (withEffects) (i % 9) match {
        case 0 => p.setFrozenUntil(T + 3600000L)
        case 1 => p.setFrozenUntil(T + 3600000L); p.setStunnedUntil(T + 3600000L)
        case 2 => p.applyPoison(1, 3600000, 1000, null)
        case 3 => p.applyBurn(1, 3600000, 1000, null)
        case 4 => p.setRootedUntil(T + 3600000L)
        case 5 => p.setSlowedUntil(T + 3600000L); p.setSlowMultiplier(0.4f)
        case 6 => p.setSpeedBoostUntil(T + 3600000L)
        case 7 => p.setShieldUntil(T + 3600000L); p.setGemBoostUntil(T + 3600000L)
        case _ => p.setPhasedUntil(T + 3600000L); p.setChargeLevel(70)
      }
      if (i % 4 == 1) p.raiseBarrier(T - 400L - i * 30, 3600000, (i * 0.9).toFloat)
      if (i % 3 == 0) p.setHealth(35 + i * 3)
      p
    }
    players.filter(_.hasBarrier).zipWithIndex.foreach { case (p, k) =>
      val a = p.getBarrierAngle
      val pos = p.getPosition
      c.recordBarrierImpact(p.getId, pos.getX + 2f * Math.cos(a).toFloat, pos.getY + 2f * Math.sin(a).toFloat, T - 60L - k * 70)
    }
    // Hit, just now and a moment ago
    Seq(1, 4, 7, 10).foreach { i =>
      val p = players(i)
      val pos = p.getPosition
      c.recordHit(p.getId, 0xFFFF7733, pos.getX - 1.6f, pos.getY + 1.2f, 0.8f, -0.6f, projectileTypes(i * 5), T - 40L * i)
    }
    // Items on the ground
    val kinds = Array[ItemType](ItemType.Gem, ItemType.Heart, ItemType.Star, ItemType.Shield, ItemType.Fence)
    (0 until 10).foreach { i =>
      val (x, y) = s.cell(i * 9 + 4)
      c.getItems.put(i, new Item(i, x, y, kinds(i % kinds.length)))
    }
    // Traps: every kind, ours and an enemy's, arming, armed, running out
    val trapTypes = TrapDef.all.map(_.id).toIndexedSeq
    (0 until 10).foreach { i =>
      val (x, y) = s.cell(i * 13 + 7)
      val tt = trapTypes(i % trapTypes.size)
      val d = TrapDef.get(tt)
      val placed = if (i % 3 == 0) T - 200L else T - 4000L
      val expires = if (i % 4 == 3) T + 300L else placed + d.lifetimeMs
      c.getTraps.put(i, new Trap(i, if (i % 2 == 0) s.me else new UUID(0L, 1001L), 0.toByte, x, y, tt,
        placed, placed + d.armDelayMs, expires))
    }
    (0 until 5).foreach { i =>
      val (x, y) = s.cell(i * 17 + 9)
      c.getTrapEffects.put(100 + i, Array(T - 80L * (i + 1), x * 1000L, y * 1000L, trapTypes(i % trapTypes.size).toLong))
    }
    // Deaths and teleports going off
    (0 until 3).foreach { i =>
      val (x, y) = s.cell(i * 19 + 3)
      c.getDeathAnimations.put(new UUID(1L, i), Array(T - 150L - i * 350, x.toLong, y.toLong, 0xFF44CCFFL + i * 0x1000, (i * 23 % 112).toLong))
    }
    (0 until 2).foreach { i =>
      val (x, y) = s.cell(i * 23 + 1)
      val (nx, ny) = s.cell(i * 23 + 40)
      c.getTeleportAnimations.put(new UUID(2L, i), Array(T - 120L - i * 300, x.toLong, y.toLong, nx.toLong, ny.toLong, 0xFFFFD700L))
    }
    // Shots stopped by the terrain and at the end of their range, fading
    (0 until 4).foreach { i =>
      val (x, y) = s.cell(i * 7 + 30)
      val p = new Projectile(7000 + i, new UUID(0L, 1003L), x.toFloat, y.toFloat, 1f, 0f, 0xFFAA66FF, 0,
        projectileTypes(i * 17))
      c.getFadingProjectiles.put(7000 + i, new FadingProjectile(p, T - 60L * (i + 1), i % 2 == 0, 0xFF888888))
    }
    // The kill feed and the chat
    c.killFeed.add(new KillFeedEntry(T - 2600L, "You", "Wizard", c.selectedCharacterId, CharacterId.Wizard.id, 0, 0,
      byUs = true, onUs = false))
    c.killFeed.add(new KillFeedEntry(T - 1200L, "Kraken", "Golem", CharacterId.Kraken.id, CharacterId.Golem.id, 0, 0,
      byUs = false, onUs = false))
    c.killFeed.add(new KillFeedEntry(T - 100L, "Pirate", "You", CharacterId.Pirate.id, c.selectedCharacterId, 0, 0,
      byUs = false, onUs = true))
    c.chatMessages.add(Array[AnyRef](java.lang.Long.valueOf(T - 900L), "P1", "hello there", java.lang.Byte.valueOf(ChatScope.GAME)))
    c.chatMessages.add(Array[AnyRef](java.lang.Long.valueOf(T - 300L), "P2", "behind you!", java.lang.Byte.valueOf(ChatScope.TEAM)))
    // Something to carry
    s.inventory(ItemType.Heart, 2)
    s.inventory(ItemType.Star, 1)
    s.inventory(ItemType.Shield, 1)
    // Damage between the first frame and the second, for the numbers
    s.afterFirstFrame = () => {
      players(2).setHealth(players(2).getHealth - 23)
      players(5).setHealth(players(5).getHealth - 61)
    }
  }

  /** Aiming an attack of `kind` (HeldAims) at (dx, dy) from home, taken up 400ms before the frame,
    * as the first character in the roster with one. */
  private def aimScene(name: String, map: String, at: (Int, Int), kind: String, aim: (Double, Double),
                       extra: Stage => Unit = _ => ()): Scene = {
    val (who, slot) = HeldAims.holder(kind)
    Scene(name, map, at, s => {
      extra(s)
      s.hold(slot, 400L, s.home._1 + aim._1, s.home._2 + aim._2)
    }, character = who)
  }

  /** Every item lying round us (render/CLAUDE.md, *An item is drawn as the characters are*):
    * each kind near us and again further off, at another moment of its own motion, with a player
    * among them for their size and a few kinds in our inventory, the rest of it empty. */
  private def itemScene(name: String, map: String, at: (Int, Int)): Scene = Scene(name, map, at, s => {
    val kinds = ItemType.all.toArray
    kinds.indices.foreach { i =>
      val near = s.openAt(3.2, 0.5 + i * 2 * Math.PI / kinds.length)
      val far = s.openAt(6.5, 1.1 + i * 2 * Math.PI / kinds.length)
      s.client.getItems.put(100 + i, new Item(100 + i, near._1, near._2, kinds(i)))
      s.client.getItems.put(300 + i * 7, new Item(300 + i * 7, far._1, far._2, kinds(i)))
    }
    s.remote(0, 20, s.openAt(4.8, 2.4))
    s.inventory(ItemType.Heart, 1)
    s.inventory(ItemType.Gem, 1)
    s.inventory(ItemType.Shield, 1)
    s.inventory(ItemType.Cross, 1)
    s.inventory(ItemType.Arrow, 2)
  })

  /** Players round us struck a moment apart, each at another stage of the blood a hit draws
    * (render/CLAUDE.md, *A hit draws blood*): the spurt leaving them, its drops in the air and
    * landing, splats wet, drying and fading; each struck from another way, and one by a slam on top
    * of them, which spurts all round. */
  private def bloodScene(name: String, map: String, at: (Int, Int)): Scene = Scene(name, map, at, s => {
    val ages = Seq(20L, 60L, 120L, 200L, 320L, 700L, 1600L, 2900L)
    ages.zipWithIndex.foreach { case (age, i) =>
      val p = s.remote(i, i * 13 + 5, s.openAt(3.0 + (i % 2) * 1.5, i * Math.PI / 4))
      val pos = p.getPosition
      val from = i * 2.3
      val (dx, dy) = (Math.cos(from).toFloat, Math.sin(from).toFloat)
      if (i == 2) s.client.recordHit(p.getId, 0xFFFF7733, pos.getX.toFloat, pos.getY.toFloat, 0f, 0f,
        ProjectileType.SHOCKWAVE, T - age)
      else s.client.recordHit(p.getId, 0xFFFF7733, pos.getX - 1.8f * dx, pos.getY - 1.8f * dy, dx, dy,
        ProjectileType.ARROW, T - age)
    }
  })

  /** The open cell nearest (x, y), or (x, y) itself if it is open. */
  private def openNear(s: Stage, x: Int, y: Int): (Int, Int) =
    if (s.world.isWalkable(x, y)) (x, y)
    else s.open.minBy { case (ox, oy) => (ox - x) * (ox - x) + (oy - y) * (oy - y) }

  /** The cell `du` half-cells across the screen and `dv` down it from home (a cell to the right on the
    * screen is du 2: x - y and x + y are the screen's two axes), opened as [[openNear]] does. */
  private def onScreen(s: Stage, du: Int, dv: Int): (Int, Int) = {
    val (hx, hy) = s.home
    openNear(s, hx + (du + dv) / 2, hy + (dv - du) / 2)
  }

  /** Every kind of trap on one ground, with nothing round them but us for their size (design/traps.md,
    * *Drawn*; render/CLAUDE.md, *A trap reads on every ground*): a row of ours, armed, one of each kind,
    * across the screen over us; the same row an enemy's under it, at half strength; a row arming, ours
    * and an enemy's by turns, two of them running out; and each kind going off a moment ago, each at
    * another moment of it. */
  private def trapScene(name: String, map: String, at: (Int, Int)): Scene = Scene(name, map, at, s => {
    val kinds = TrapDef.all.toIndexedSeq
    val enemy = new UUID(0L, 1001L)
    val c = s.client
    kinds.indices.foreach { k =>
      val d = kinds(k)
      val du = (k - 3) * 4 + 2
      def lay(id: Int, dv: Int, owner: UUID, placed: Long, expires: Long): Unit = {
        val (x, y) = onScreen(s, du, dv)
        c.getTraps.put(id, new Trap(id, owner, 0.toByte, x, y, d.id, placed, placed + d.armDelayMs, expires))
      }
      lay(k, -10, s.me, T - 4000L - k * 450L, T + 20000L)
      lay(10 + k, -4, enemy, T - 4000L - k * 450L, T + 20000L)
      lay(20 + k, 4, if (k % 2 == 0) s.me else enemy, T - 150L - k * 100L,
        if (k == 1 || k == 4) T + 350L else T + 20000L)
      val (x, y) = onScreen(s, du, 10)
      if (d.kind != TrapKind.MINE) c.getTrapEffects.put(100 + k, Array(T - 40L - k * 90L, x * 1000L, y * 1000L, d.id.toLong))
    }
  })

  /** Barriers held up round us (design/barriers.md, *Drawn*), allies' and enemies' by turns, facing each
    * way one can on the screen: down it and up it (seen across), to either side (edge on, where the strip
    * on the ground is what shows it) and on the diagonals; one going up a moment ago, one coming down,
    * two struck a moment ago, and shots in front of and behind them. */
  private def barrierScene(name: String, map: String, at: (Int, Int)): Scene = Scene(name, map, at, s => {
    val c = s.client
    c.localTeamId = 1
    val q = Math.PI.toFloat / 4f
    // (across the screen, down it, facing, ally?, raised how long ago, down how long ago or not yet)
    val holders = Seq(
      (-14, -10, q, true, 900L, -1L),
      (0, -8, -3 * q, false, 900L, -1L),
      (14, -10, -q, true, 70L, -1L),
      (-14, 8, 3 * q, false, 900L, -1L),
      (0, 10, 0f, false, 900L, -1L),
      (14, 8, 2 * q, true, 1800L, 90L))
    holders.zipWithIndex.foreach { case ((du, dv, face, ally, raised, down), i) =>
      val p = s.remote(i, i * 17 + 3, onScreen(s, du, dv), team = (if (ally) 1 else 2).toByte)
      val until = if (down >= 0L) T - down else T + 3600000L
      p.raiseBarrier(T - raised, (until - (T - raised)).toInt, face)
      if (i == 1 || i == 4) {
        val pos = p.getPosition
        Seq(-1.4f, 0.9f).zipWithIndex.foreach { case (a, j) =>
          val fx = Barrier.forwardAt(a)
          val (co, si) = (Math.cos(face).toFloat, Math.sin(face).toFloat)
          c.recordBarrierImpact(p.getId, pos.getX + fx * co - a * si, pos.getY + fx * si + a * co, T - 50L - j * 130L)
        }
      }
    }
    // Shots in front of an enemy's barrier and behind it, and one beside an ally's
    val shots = Seq((-2, 10, 0), (2, 6, 1), (-12, 10, 2), (12, -8, 3))
    shots.foreach { case (du, dv, k) =>
      val (x, y) = onScreen(s, du, dv)
      val t = projectileTypes((k * 23 + 7) % projectileTypes.size)
      val p = new Projectile(500 + k, new UUID(0L, 1003L), x + 0.2f, y - 0.1f, 1f, 0f, 0xFFAA66FF, 0, t)
      c.getProjectiles.put(500 + k, p)
    }
  })

  /** Looking out over the edge of the map, with a player and a shot or two in front of it. */
  private def edgeScene(s: Stage): Unit = {
    val (hx, hy) = s.home
    s.remote(0, 40, (hx + 2, hy + 1))
    val p = new Projectile(1, s.me, hx + 1.5f, hy - 0.5f, 0.6f, -0.8f, 0xFF66CCFF, 30, projectileTypes(9))
    s.client.getProjectiles.put(1, p)
  }

  private val scenes: Seq[Scene] = Seq(
    Scene("hive_firefight", "the_hive.json", (0, 0), s => {
      everything(s, withEffects = true)
      projectiles(s, projectileTypes.take(90), 1, 0)
      blasts(s, 16, 0)
      s.client.setMouseWorldPosition(s.home._1 + 4.5, s.home._2 - 2.0)
    }),
    Scene("hive_rest", "the_hive.json", (0, 0), s => {
      everything(s, withEffects = false)
      projectiles(s, projectileTypes.drop(90), 101, 1)
      blasts(s, 16, 16)
      s.client.setMovementInputActive(true)
      s.localUpdate(flags = 0x10 | 0x20, flags2 = 0x02)
    }),
    Scene("meadow", "the_meadow.json", (60, 17), s => {
      everything(s, withEffects = true)
      projectiles(s, projectileTypes.filter(_ % 3 == 0), 1, 2)
      blasts(s, 12, 32)
      s.localUpdate(flags = 0x04, flags2 = 0x01)
    }),
    Scene("snowglobe", "the_snowglobe.json", (50, 14), s => {
      everything(s, withEffects = true)
      projectiles(s, projectileTypes.filter(_ % 3 == 1), 1, 3)
      blasts(s, 12, 44)
      s.localUpdate(flags = 0x40 | 0x80, slowPercent = 40)
    }),
    Scene("lagoon", "the_lagoon.json", (65, 18), s => {
      everything(s, withEffects = false)
      projectiles(s, projectileTypes.filter(_ % 3 == 2), 1, 4)
      blasts(s, 12, 56)
    }),
    Scene("cell_divider", "the_cell.json", (0, 0), s => {
      s.client.localTeamId = 1
      everything(s, withEffects = true)
      projectiles(s, projectileTypes.take(40), 1, 5)
      val (hx, hy) = s.home
      s.world.divider = new TeamDivider(true, hx + 5, T + 20000L)
      (0 until 4).foreach(i => s.client.recordDividerImpact((hx + 5).toFloat, (hy - 3 + i * 2).toFloat, T - 50L - i * 120))
    }),
    Scene("colony_ceasefire", "the_colony.json", (0, 0), s => {
      everything(s, withEffects = false)
      s.matchBegan(12000L)
      s.beforeFrame = () => {
        s.timer(240)
        s.client.processPacket(new GameEventPacket(s.nextSeq(), new UUID(0L, 0L), Packet.getCurrentTimestamp,
          GameEvent.MATCH_OPENING, 7.toShort, 0, 0.toShort, 0.toShort, null, 0.toByte, 0.toShort, 0.toShort,
          0.toByte, 3600000, MatchOpening.NO_ATTACKS))
      }
    }),
    Scene("nexus_dead", "the_nexus.json", (0, 0), s => {
      everything(s, withEffects = true)
      s.localUpdate(health = 0)
      s.client.lastKillerCharacterName = CharacterId.Pirate.name
      s.client.lastKillerCharacter = CharacterId.Pirate.id
    }),
    Scene("nexus_game_over", "the_nexus.json", (0, 0), s => {
      s.localUpdate(health = 0)
      s.client.isRespawning = false
    }),
    // The volcano, the graveyard by night and the desert: lava and its light, lanterns, an oasis
    Scene("caldera", "the_caldera.json", (70, 58), s => {
      everything(s, withEffects = false)
      projectiles(s, projectileTypes.filter(_ % 3 == 0), 1, 4)
    }),
    Scene("graveyard", "the_graveyard.json", (70, 66), s => {
      everything(s, withEffects = false)
      projectiles(s, projectileTypes.filter(_ % 3 == 1), 1, 4)
    }),
    Scene("oasis", "the_oasis.json", (70, 59), s => {
      everything(s, withEffects = false)
      projectiles(s, projectileTypes.filter(_ % 3 == 2), 1, 4)
    }),
    // The edge of the world, where the background shows: each sky the renderer draws
    Scene("edge_sky", "the_meadow.json", (4, 30), s => edgeScene(s)),
    Scene("edge_sea", "the_lagoon.json", (4, 40), s => edgeScene(s)),
    Scene("edge_snow", "the_snowglobe.json", (4, 30), s => edgeScene(s)),
    Scene("edge_space", "the_hive.json", (4, 30), s => edgeScene(s)),
    Scene("edge_cityscape", "the_cell.json", (4, 30), s => edgeScene(s), background = Some("cityscape")),
    Scene("edge_desert", "the_tomb.json", (4, 30), s => edgeScene(s)),
    Scene("edge_volcano", "the_crucible.json", (4, 30), s => edgeScene(s)),
    Scene("edge_night", "the_crypt.json", (4, 30), s => edgeScene(s)),
    Scene("edge_ocean", "the_cell.json", (4, 30), s => edgeScene(s), background = Some("ocean")),
    // The Hollow's dusk (design/mmo.md, *How it looks*) over the crypt's graves; its leaves fall only on a
    // clock that moves, so none here
    Scene("edge_dusk", "the_crypt.json", (4, 30), s => edgeScene(s), background = Some("dusk")),
    // The Tangle's jungle over the meadow's grass (no lobby map has the jungle's tiles); its fireflies drift
    // only on a clock that moves, so none here
    Scene("edge_jungle", "the_meadow.json", (4, 30), s => edgeScene(s), background = Some("jungle")),
    // The Aerie's sky above its sea of cloud over the meadow's grass (no lobby map has the Aerie's tiles); nothing falls
    Scene("edge_clouds", "the_meadow.json", (4, 30), s => edgeScene(s), background = Some("clouds")),
    // The Shogunate's spring sky over the meadow's grass (no lobby map has the Shogunate's tiles); its petals fall,
    // which a stopped clock shows none of
    Scene("edge_blossom", "the_meadow.json", (4, 30), s => edgeScene(s), background = Some("blossom")),
    // The Arcanum's violet twilight over the meadow's grass (no lobby map has the Arcanum's tiles); its motes rise only on
    // a clock that moves, so none here
    Scene("edge_arcane", "the_meadow.json", (4, 30), s => edgeScene(s), background = Some("arcane")),
    // The Carnival's rose dusk over the meadow's grass (no lobby map has the Carnival's tiles); its confetti falls only on a
    // clock that moves, and its fireworks burst on one, so none here
    Scene("edge_carnival", "the_meadow.json", (4, 30), s => edgeScene(s), background = Some("carnival")),
    // The Ironpeaks' overcast over the meadow's grass (no lobby map has the Ironpeaks' tiles); its soot falls only on a
    // clock that moves
    Scene("edge_ironpeaks", "the_meadow.json", (4, 30), s => edgeScene(s), background = Some("ironpeaks")),
    // The Reef's daylight over the meadow's grass (no lobby map has the Reef's tiles): the sea held back on its horizon, the
    // seabed's ranks and its gulls
    Scene("edge_reef", "the_meadow.json", (4, 30), s => edgeScene(s), background = Some("reef")),
    // Charging a shot: its lane on a dark map's open floor, lit, landing short of where a full charge
    // would (the Monk's, short enough to be on screen whole); and on snow at full, running on through
    // the trees in its way to its whole reach
    Scene("hive_charging", "the_hive.json", (66, 84), s => {
      val (hx, hy) = s.home
      s.charge(2000L, hx + 1.5, hy + 6.0)
    }, character = CharacterId.Monk),
    Scene("snowglobe_charged", "the_snowglobe.json", (50, 14), s => {
      val (hx, hy) = s.home
      s.charge(5000L, hx + 1.5, hy + 6.0)
    }, character = CharacterId.Tidecaller),
    // Attacks being aimed (AimArrowPainter.drawHeld), each as the first character with one: a shot
    // that blasts where it lands, on the Meadow; a fan on the Hive's dark floor; a dash over the
    // Colony's pillar; a blink toward the trees on snow, which stops short of them; a trap thrown
    // beside the Cell's wall; a primary held; and a shot aimed through a free-for-all's ceasefire, grey
    aimScene("meadow_aim_blast", "the_meadow.json", (60, 30), "blast", (6.0, -1.0)),
    aimScene("hive_aim_fan", "the_hive.json", (66, 84), "fan", (4.0, -4.0)),
    aimScene("colony_aim_dash", "the_colony.json", (146, 150), "dash", (8.0, 0.5)),
    aimScene("snowglobe_aim_blink", "the_snowglobe.json", (50, 14), "blink", (1.5, 6.0)),
    aimScene("cell_aim_trap", "the_cell.json", (41, 21), "trap", (2.0, 4.0)),
    aimScene("meadow_aim_primary", "the_meadow.json", (60, 17), "primary", (5.0, 2.0)),
    // The primary held with a gem's boost on, which fires three: a lane, and a narrower one either side
    aimScene("meadow_aim_gem", "the_meadow.json", (60, 30), "primary", (5.0, -3.0), s => {
      s.inventory(ItemType.Gem, 1)
      s.client.useItem(ItemType.Gem.id)
    }),
    aimScene("colony_aim_ceasefire", "the_colony.json", (0, 0), "shot", (3.0, 4.0), s => {
      s.matchBegan(12000L)
      s.beforeFrame = () => {
        s.timer(240)
        s.client.processPacket(new GameEventPacket(s.nextSeq(), new UUID(0L, 0L), Packet.getCurrentTimestamp,
          GameEvent.MATCH_OPENING, 7.toShort, 0, 0.toShort, 0.toShort, null, 0.toByte, 0.toShort, 0.toShort,
          0.toByte, 3600000, MatchOpening.NO_ATTACKS))
      }
    }),
    // Walls in front of and beside us. Knocked two cells along the Colony's pillar (x 149-151,
    // y 149-151): drawn where the push caught us, beside it and behind its front face, while we
    // stand where it put us, past it. And at rest with a wall at our side: our ring and shadow lie
    // on the ground, so the wall covers the part of them behind it
    Scene("colony_knocked_by_pillar", "the_colony.json", (148, 150), s => {
      s.afterFirstFrame = () => s.knockedTo(148, 152)
    }),
    Scene("cell_beside_wall", "the_cell.json", (41, 21), s => ()),
    // Blood: a hit's on grass, on snow, and on the Hive's dark floor
    bloodScene("meadow_blood", "the_meadow.json", (60, 30)),
    bloodScene("snowglobe_blood", "the_snowglobe.json", (50, 14)),
    bloodScene("hive_blood", "the_hive.json", (66, 84)),
    bloodScene("oasis_blood", "the_oasis.json", (70, 59)),
    bloodScene("caldera_blood", "the_caldera.json", (70, 58)),
    // Every kind of trap, ours, an enemy's, arming and going off, on grass, snow, sand, the Hive's dark
    // deck, the volcano's scorched rock and the graveyard by night
    trapScene("traps_meadow", "the_meadow.json", (60, 30)),
    trapScene("traps_snowglobe", "the_snowglobe.json", (46, 53)),
    trapScene("traps_oasis", "the_oasis.json", (52, 69)),
    trapScene("traps_hive", "the_hive.json", (66, 84)),
    trapScene("traps_caldera", "the_caldera.json", (46, 69)),
    trapScene("traps_graveyard", "the_graveyard.json", (45, 81)),
    // Barriers facing every way, allies' and enemies', going up, coming down and struck, over the same
    barrierScene("barriers_meadow", "the_meadow.json", (60, 30)),
    barrierScene("barriers_snowglobe", "the_snowglobe.json", (46, 53)),
    barrierScene("barriers_oasis", "the_oasis.json", (52, 69)),
    barrierScene("barriers_hive", "the_hive.json", (66, 84)),
    barrierScene("barriers_caldera", "the_caldera.json", (46, 69)),
    // Carrying all we may with an item at our feet: the count beside the inventory in amber, and
    // above the bar the notice that the item stays on the ground until we use one of ours
    Scene("meadow_inventory_full", "the_meadow.json", (60, 30), s => {
      s.inventory(ItemType.Heart, 4)
      s.inventory(ItemType.Star, 2)
      s.inventory(ItemType.Gem, 2)
      s.inventory(ItemType.Shield, 1)
      s.inventory(ItemType.Fence, 1)
      val (hx, hy) = s.home
      s.client.getItems.put(1, new Item(1, hx + 1, hy, ItemType.Gem))
    }),
    // The items on the ground: on grass and a path, on snow, on sand and on the Hive's dark deck
    itemScene("meadow_items", "the_meadow.json", (60, 30)),
    itemScene("snowglobe_items", "the_snowglobe.json", (50, 14)),
    itemScene("lagoon_items", "the_lagoon.json", (65, 18)),
    itemScene("hive_items", "the_hive.json", (66, 84)),
    // What the blood drop and the cross do (design/combat.md, *Item Types*): life steal on us and on another
    // player, and a cross just held up by a third, its heal going out over the ground round them; one of
    // each of the three newest items in the tray
    Scene("meadow_item_effects", "the_meadow.json", (60, 30), s => {
      s.client.holdLifeSteal(System.currentTimeMillis() + 3600000L)
      s.remote(0, 20, s.openAt(3.6, 2.6)).setLifeStealUntil(T + 3600000L)
      val at = s.openAt(4.6, 0.4)
      val healer = s.remote(1, 31, at)
      s.client.recordHealBurst(healer.getId, at._1, at._2, T - 260L)
      s.inventory(ItemType.BloodDrop, 1)
      s.inventory(ItemType.Cross, 1)
      s.inventory(ItemType.Arrow, 1)
    }),
    // R pressed 23 seconds ago (design/characters.md, *R resets the cooldowns*): its slot beside Q's
    // and E's sweeping round its minute, with the seconds still to go
    Scene("meadow_reset_cooling", "the_meadow.json", (60, 30), s => s.resetPressed(23000L)),
    Scene("practice_chat", "the_meadow.json", (60, 30), s => {
      everything(s, withEffects = false)
      val c = s.client
      c.isPracticeMode = true
      c.practiceHits = 17; c.practiceShots = 40; c.practiceBestCombo = 6
      s.ourKills(3, 2600L, CharacterId.Samurai)
      c.killCount = 17
      c.isChatOpen = true
      c.chatInputText = "gg well played"
    }),
    // A kill of ours announced (render/CLAUDE.md, *A kill is announced*): the match's first blood just
    // landed, over the Meadow's grass; a third in a row with its light running over it, and the chip
    // beside the score counting the run, over the Hive's dark floor; a fifth as it lands, its ring going
    // out, over snow; and practice's run of four, the time for a fifth running out under its count
    Scene("meadow_first_blood", "the_meadow.json", (60, 30), s => {
      everything(s, withEffects = false)
      s.ourKills(1, 600L, CharacterId.Gladiator, firstBlood = true)
    }),
    Scene("hive_triple_kill", "the_hive.json", (66, 84), s => {
      everything(s, withEffects = false)
      s.ourKills(3, 330L, CharacterId.Samurai)
    }),
    Scene("snowglobe_rampage", "the_snowglobe.json", (50, 14), s => {
      everything(s, withEffects = true)
      s.ourKills(5, 150L, CharacterId.Kraken)
    }),
    Scene("lagoon_practice_combo", "the_lagoon.json", (65, 18), s => {
      val c = s.client
      c.isPracticeMode = true
      c.practiceHits = 23; c.practiceShots = 51; c.practiceBestCombo = 6
      s.ourKills(4, 1500L, CharacterId.Golem)
      c.killCount = 23
    }),
    // F8 just marked the match's second moment for a problem report (design/diagnostics.md): the notice
    // under the top of the screen
    Scene("lagoon_moment_marked", "the_lagoon.json", (65, 18), s => {
      everything(s, withEffects = false)
      com.gridgame.client.diagnostics.Diagnostics.lastMarkNumber = 2
      com.gridgame.client.diagnostics.Diagnostics.markNoticeUntilMs = T + 2000L
    }),
    // The scoreboard Tab holds up (render/hud/ScoreboardPainter), a free-for-all: everyone placed on
    // kills less deaths, the first three on medals, us in gold, one dead just now, one who has left
    Scene("meadow_scoreboard", "the_meadow.json", (60, 30), s => scoreboardScene(s, teams = false)),
    // and Teams: a section a team, with its kills and its score, the one ahead marked
    Scene("hive_scoreboard_teams", "the_hive.json", (66, 84), s => scoreboardScene(s, teams = true)),
    // The menu Esc brings up (render/MatchMenu), over a fight: the settings as they are, the pointer on Resume
    Scene("meadow_menu", "the_meadow.json", (60, 30), s => {
      everything(s, withEffects = false)
      s.overHud = (r, w, h, lines) => {
        val m = r.menu
        m.open()
        m.layout(w, h, lines)
        m.pointerMoved(m.x(MatchMenu.Resume) + m.w(MatchMenu.Resume) / 2, m.y(MatchMenu.Resume) + m.h(MatchMenu.Resume) / 2)
      }
    }),
    // worked from the keyboard (its ring in sky blue), Leave pressed once and waiting for the second,
    // with the camera zoomed in to 150%
    Scene("snowglobe_menu_leave", "the_snowglobe.json", (50, 14), s => {
      everything(s, withEffects = false)
      s.overHud = (r, _, _, _) => {
        r.menu.open()
        r.menu.navigate(-1, 0)
        r.menu.activateFocused()
      }
    }, zoom = 150),
    // and in practice, where leaving is ending it: the longer words made to fit their button
    Scene("practice_menu_end", "the_meadow.json", (60, 30), s => {
      s.client.isPracticeMode = true
      s.overHud = (r, _, _, _) => {
        r.menu.open()
        r.menu.navigate(-1, 0)
        r.menu.activateFocused()
      }
    }),
    // The camera zoomed all the way in (200%): the world twice the size it is drawn at by default, the
    // HUD, the name plates, health bars and damage numbers as they were
    Scene("meadow_zoomed", "the_meadow.json", (60, 30), s => everything(s, withEffects = true), zoom = 200)
  ) ++ mobScenes ++ questScenes ++ goldScenes ++ townScenes ++ buildingScenes ++ shopScenes ++ tavernScenes ++ pitScenes ++
    hireScenes ++ petScenes ++ rockScenes ++ wonderScenes ++ zoneMapScenes ++ adventureScenes

  /** The zone's map Tab holds up in the MMO's world, where a match has its scoreboard (render/hud/ZoneMapPainter;
    * design/mmo.md, *The zone's map*): each zone's from beside its first quest giver in its town, its second quest
    * under way (its mob's camps beating, its giver's mark grey) and its first with every kill made (its giver's
    * `?` gold), the rest to take (`zone_map_<zone>`); the Citadel's with Nessa walking with us, home to the
    * Necropolis by its west gate, which beats (`zone_map_escort`); out in the Tangle's wilds at a camp
    * (`zone_map_wilds`); and inside the Citadel's tavern (`zone_map_inside`). */
  private def zoneMapScenes: Seq[Scene] = {
    def held(s: Stage, zone: String): Unit = {
      s.client.isMmoMode = true
      s.client.zoneHere = zone
      s.beforeFrame = () => ()
      s.overHud = (r, _, _, _) => r.scoreboardShown = true
    }
    val zones = WorldRegistry.MmoZones.map { zone =>
      Scene(s"zone_map_$zone", WorldRegistry.mmoZoneFile(zone), AtTheGiver, s => {
        held(s, zone)
        val kills = QuestDef.all.filter(q => q.zone == zone && !q.isEscort)
        if (kills.size >= 2) {
          s.quest(kills(0), QuestState.Active, kills(0).count)
          s.quest(kills(1), QuestState.Active, kills(1).count / 3)
        }
      }, whole = true)
    }
    zones ++ Seq(
      Scene("zone_map_escort", WorldRegistry.mmoZoneFile("citadel"), AtTheGiver, s => {
        held(s, "citadel")
        val nessa = QuestDef.givenBy(NpcDef.named("nessa")).head
        val her = s.traveller(1, nessa.giver, s.openAt(2, Math.PI * 0.75))
        s.escort(nessa, QuestState.Active, Escort.With, QuestChange.SYNC, her.getId)
      }, giver = "nessa", whole = true),
      Scene("zone_map_wilds", WorldRegistry.mmoZoneFile("tangle"), AtACamp, s => held(s, "tangle"), camp = 7, whole = true),
      Scene("zone_map_inside", WorldRegistry.mmoZoneFile("citadel_tavern"), AtTheGiver, s => held(s, "citadel_tavern"),
        whole = true)
    )
  }

  /** The rock that stands in masses (render/CLAUDE.md, *A mass of rock is one rounded solid*): a
    * mountain range rising in three levels, a mesa in two with what stands on it, a volcano's basalt,
    * shelves of ice, a town of crypts and an arena's rim and walls at the edge of its map. */
  private def rockScenes: Seq[Scene] = {
    def inTheWorld(s: Stage): Unit = {
      s.client.isMmoMode = true
      s.beforeFrame = () => ()
    }
    Seq(
      Scene("rock_mountain", WorldRegistry.mmoZoneFile("citadel"), AtARock, s => inTheWorld(s), rock = Tile.Mountain),
      Scene("rock_mesa", WorldRegistry.mmoZoneFile("dunes"), AtARock, s => inTheWorld(s), rock = Tile.Mesa),
      Scene("rock_basalt", WorldRegistry.mmoZoneFile("cinderlands"), AtARock, s => inTheWorld(s), rock = Tile.Basalt),
      Scene("rock_ice", WorldRegistry.mmoZoneFile("tundra"), AtARock, s => inTheWorld(s), rock = Tile.IceBlock),
      Scene("rock_crypts", WorldRegistry.mmoZoneFile("necropolis"), AtARock, s => inTheWorld(s), rock = Tile.Crypt),
      Scene("rock_rim", "the_tomb.json", (75, 61), s => ()),
      Scene("rock_cliff", "the_meadow.json", (34, 34), s => ())
    )
  }

  /** The MMO's buildings (design/mmo.md, *Buildings*): in every zone's town, the street before its
    * tavern's door as someone comes out of it (the door's lit step, its sign, the plates over its shop's,
    * tavern's and bank's doors, whichever are in view); and every building's inside from where someone
    * coming in stands, its people about it, the plate over the way out. */
  private def buildingScenes: Seq[Scene] = {
    def inTheWorld(s: Stage): Unit = {
      s.client.isMmoMode = true
      s.beforeFrame = () => ()
    }
    val streets = WorldRegistry.MmoZones.map { zone =>
      Scene(s"doors_$zone", WorldRegistry.mmoZoneFile(zone), AtADoor, s => inTheWorld(s), door = "tavern")
    }
    val insides = WorldRegistry.MmoInteriors.map { zone =>
      Scene(s"inside_$zone", WorldRegistry.mmoZoneFile(zone), AtADoor, s => {
        inTheWorld(s)
        // A few of its people about the room, the nearer cells first left for us to stand in
        val looks = Townsfolk.buildings(WorldRegistry.mmoBuildingOf(zone))
        val apart = s.open.filter { case (x, y) => Math.hypot(x - s.home._1, y - s.home._2) >= 4 && (x * 7 + y * 3) % 11 == 0 }
        apart.take(4).zipWithIndex.foreach { case (at, i) => s.townsperson(i, looks(i % looks.size), at) }
      }, door = "door")
    }
    streets ++ insides
  }

  /** The MMO's shops (design/mmo.md, *Shops*): in every town's shop its keeper behind its counter, the coin
    * over their plate and the key that buys from them over the tray, us before the counter with our purse
    * (`shop_keeper_<town>`); then, in the Citadel's, the shop's card up: with the gold for all of it, with the
    * gold for some (the dear ones' prices in berry, their Buy dimmed, the keyboard on a row), with no room left
    * to carry, a purchase just made (its notice, the purse lit), and one we hadn't the gold for. */
  private def shopScenes: Seq[Scene] = {
    import com.gridgame.client.game.Gold
    def inTheWorld(s: Stage): Unit = {
      s.client.isMmoMode = true
      s.beforeFrame = () => ()
    }
    def carrying(s: Stage, items: ItemType*): Unit = items.zipWithIndex.foreach { case (t, i) =>
      s.client.processPacket(new ItemPacket(s.nextSeq(), s.me, s.home._1, s.home._2, t.id, 5000 + i, ItemAction.INVENTORY))
    }
    val keepers = NpcDef.keepers.filter(_.keepsShop).map { k =>
      Scene(s"shop_keeper_${WorldRegistry.mmoTownOf(k.zone)}", WorldRegistry.mmoZoneFile(k.zone), AtTheGiver, s => {
        inTheWorld(s)
        s.purse(1254)
      }, giver = k.key)
    }
    val citadel = WorldRegistry.mmoZoneFile("citadel_shop")
    val flint = NpcDef.keeperOf("citadel_shop").key
    def card(s: Stage): Unit = s.overHud = (r, _, _, _) => r.quests.openTalk(s.giver)
    keepers ++ Seq(
      Scene("shop_card", citadel, AtTheGiver, s => {
        inTheWorld(s)
        s.purse(1254)
        carrying(s, ItemType.Heart, ItemType.Heart, ItemType.Star)
        card(s)
      }, giver = flint),
      // The gold for some: a heart, a gem and a fence, not a star or a shield; the keyboard on the gem's Buy
      Scene("shop_card_poor", citadel, AtTheGiver, s => {
        inTheWorld(s)
        s.purse(180)
        carrying(s, ItemType.Heart)
        s.overHud = (r, _, _, _) => { r.quests.openTalk(s.giver); for (_ <- 0 to 2) r.quests.navigate(0, 1) }
      }, giver = flint),
      // Carrying all anyone may: every Buy dimmed, the count in gold
      Scene("shop_card_full", citadel, AtTheGiver, s => {
        inTheWorld(s)
        s.purse(2400)
        carrying(s, Seq.fill(Constants.MAX_INVENTORY_SIZE)(ItemType.Heart): _*)
        card(s)
      }, giver = flint),
      // A shield just bought: the notice, what is left, and the shield in the tray
      Scene("shop_bought", citadel, AtTheGiver, s => {
        inTheWorld(s)
        s.purse(1004)
        carrying(s, ItemType.Heart, ItemType.Shield)
        s.client.goldNotice = new Gold.Notice(Gold.Bought, Shop.ShieldPrice, null, T - 600L, ItemType.Shield)
        card(s)
      }, giver = flint),
      // One we hadn't the gold for: said in a refusal's berry
      Scene("shop_too_poor", citadel, AtTheGiver, s => {
        inTheWorld(s)
        s.purse(40)
        s.client.goldNotice = new Gold.Notice(Gold.Poor, Shop.ShieldPrice, null, T - 600L, ItemType.Shield)
        card(s)
      }, giver = flint)
    )
  }

  /** The MMO's taverns (design/mmo.md, *Taverns*): in every town's tavern its barkeep behind the bar, the mug over
    * their plate and the key that orders from them over the tray, us before the bar with our purse
    * (`tavern_keeper_<town>`); then, in the Citadel's, the barkeep's card up (sober, and tipsy with the HUD's pill
    * beside the purse; and with all a barkeep pours in us, Drink dimmed and the barkeep's refusal said); us drinking,
    * the mug at our mouth mid-gulp (`tavern_drinking`); us tipsy, drunk and smashed, the room swaying, wobbling and
    * doubling for us more and more, beer's bubbles up the screen's sides, a hiccup or two; and a crowd at the bar
    * as a sober drinker sees it, some swaying, one drinking, one hiccupping. */
  /** The MMO's hirelings (design/mmo.md, *Hirelings*), in the Citadel's town before its tavern's door: one of its
    * people two cells off and the prompt to hire them; their hire's card, with the gold for it and without, and with
    * every place of our party taken; walking with us, hurt a little, the tracker's row of them and the notice of
    * their hire, and someone else's hireling by a player of the town; a party of six round us, the tracker's row a
    * bar each; our own's card with Dismiss waiting for its second press; and at a camp of rats with us, a blow of
    * theirs in the air. */
  /** The MMO's pets (design/mmo.md, *Pets*): three of ours gathered round us before the Citadel's tavern; another
    * player's three that float and flutter beside them; every one of the seventeen, three to a player and two more, round us in the
    * town; and in the Citadel's shop, its keeper's card turned to its pets (one of ours, and all three places taken with
    * a Let go pressed once), and a pet just adopted (its puff and hearts, the notice). */
  private def petScenes: Seq[Scene] = {
    import com.gridgame.client.game.Gold
    def inTheWorld(s: Stage, zone: String): Unit = {
      s.client.isMmoMode = true
      s.client.zoneHere = zone
      s.beforeFrame = () => ()
    }
    def place(s: Stage, dx: Int, dy: Int): (Int, Int) =
      s.open.minBy { case (x, y) => (x - s.home._1 - dx) * (x - s.home._1 - dx) + (y - s.home._2 - dy) * (y - s.home._2 - dy) }
    def pets(keys: String*): Array[Byte] = keys.map(k => Pet.all.find(_.key == k).get.id).toArray
    /** Another player in sight, named `name`, playing `look`, followed by these pets. */
    def owner(s: Stage, n: Int, name: String, look: CharacterId, at: (Int, Int), kept: Array[Byte]): Player = {
      val id = new UUID(0L, 1300L + n)
      val p = new Player(id, name, new Position(at._1, at._2), Player.generateColorFromUUID(id), 100)
      p.setCharacterId(look.id)
      p.setDirection(Direction.Left)
      s.client.getPlayers.put(id, p)
      s.client.holdPetsOf(id, kept)
      p
    }
    val citadel = WorldRegistry.mmoZoneFile("citadel")
    val shop = WorldRegistry.mmoZoneFile("citadel_shop")
    val flint = NpcDef.keeperOf("citadel_shop").key
    def card(s: Stage, pressLetGo: Int = -1): Unit = s.overHud = (r, _, _, _) => {
      r.quests.openPets(s.giver)
      if (pressLetGo >= 0) r.quests.activate(QuestPanel.BuyBase + 1 + pressLetGo)
    }
    Seq(
      Scene("pets_gathered", citadel, AtADoor, s => {
        inTheWorld(s, "citadel")
        s.purse(640)
        s.client.holdPets(pets("corgi", "kitten", "red_panda"))
      }, door = "tavern", titled = false),
      Scene("pets_floating", citadel, AtADoor, s => {
        inTheWorld(s, "citadel")
        s.purse(640)
        s.client.holdPets(pets("ghost", "owlet", "dragon"))
        owner(s, 0, "Annika", CharacterId.Samurai, place(s, 4, -1), pets("bot", "lamb", "axolotl"))
      }, door = "tavern", titled = false),
      Scene("pets_all", citadel, AtADoor, s => {
        inTheWorld(s, "citadel")
        s.purse(640)
        s.client.holdPets(pets("corgi", "penguin", "hedgehog"))
        owner(s, 0, "Annika", CharacterId.Samurai, place(s, 5, -2), pets("turtle", "ghost", "bot"))
        owner(s, 1, "Bram", CharacterId.Ranger, place(s, -5, 2), pets("dragon", "fennec", "owlet"))
        owner(s, 2, "Cass", CharacterId.Monk, place(s, 3, 4), pets("kitten", "frog", "lamb"))
        owner(s, 3, "Dov", CharacterId.Bard, place(s, -3, -4), pets("red_panda", "axolotl", "inkling"))
        owner(s, 4, "Edda", CharacterId.Jester, place(s, -6, 1), pets("balloon_pup", "pebble"))
      }, door = "tavern", titled = false),
      Scene("pet_card", shop, AtTheGiver, s => {
        inTheWorld(s, "citadel_shop")
        s.purse(1254)
        s.client.holdPets(pets("kitten"))
        card(s)
      }, giver = flint, titled = false),
      Scene("pet_card_full", shop, AtTheGiver, s => {
        inTheWorld(s, "citadel_shop")
        s.purse(320)
        s.client.holdPets(pets("corgi", "frog", "ghost"))
        card(s, pressLetGo = 1)
      }, giver = flint, titled = false),
      Scene("pet_adopted", shop, AtTheGiver, s => {
        inTheWorld(s, "citadel_shop")
        s.purse(754)
        s.client.holdPets(pets("kitten", "corgi"))
        s.client.petAdopted = new com.gridgame.client.game.Pets.Adoption(s.me, 1, T - 500L)
        s.client.goldNotice = new Gold.Notice(Gold.Adopted, Pet.Price, "Corgi Pup", T - 500L)
        card(s)
      }, giver = flint, titled = false),
      Scene("shop_card_pets", shop, AtTheGiver, s => {
        inTheWorld(s, "citadel_shop")
        s.purse(1254)
        s.client.holdPets(pets("kitten"))
        s.overHud = (r, _, _, _) => r.quests.openTalk(s.giver)
      }, giver = flint, titled = false)
    )
  }

  private def hireScenes: Seq[Scene] = {
    import com.gridgame.client.game.Gold
    def inTheWorld(s: Stage): Unit = {
      s.client.isMmoMode = true
      s.client.zoneHere = "citadel"
      s.beforeFrame = () => ()
    }
    def place(s: Stage, dx: Int, dy: Int): (Int, Int) =
      s.open.minBy { case (x, y) => (x - s.home._1 - dx) * (x - s.home._1 - dx) + (y - s.home._2 - dy) * (y - s.home._2 - dy) }
    val citadel = WorldRegistry.mmoZoneFile("citadel")
    val Look = CharacterId.Crusader
    // A party's looks: the Citadel's people's (Townsfolk.looksIn)
    val PartyLooks = Seq(CharacterId.Crusader, CharacterId.Paladin, CharacterId.Cleric, CharacterId.Bard, CharacterId.Jester,
      CharacterId.Monk)
    // Forty-two minutes and five seconds left of a hire, on the frame's clock
    val Left = (42L * 60L + 5L) * 1000L
    /** A hireling in sight: a player with a hireling's id wearing `look`, at `health` of their own. Ours, the
      * server says so (HIRELING, in `place` of our party), the hire `Left` from the frame and `place` minutes
      * less. */
    def hireling(s: Stage, n: Int, look: CharacterId, at: (Int, Int), health: Double, ours: Boolean, place: Int = 0): Player = {
      val id = Hireling.id(n)
      val p = new Player(id, CharacterDef.get(look).displayName, new Position(at._1, at._2), Player.generateColorFromUUID(id), 100)
      p.setCharacterId(look.id)
      p.setHealth(Math.round(p.getMaxHealth * health).toInt)
      p.setDirection(Direction.Down)
      s.client.getPlayers.put(id, p)
      if (ours) {
        s.client.processPacket(GoldPacket.hireling(s.nextSeq(), s.me, place, HireChange.SYNC, id, look.id, Left.toInt))
        s.client.holdHire(place, id, look.id, T + Left - place * 60000L)
      }
      p
    }
    /** Another player in sight, named `name`, playing `look`, at `health` of their own, turned to us. */
    def player(s: Stage, n: Int, name: String, look: CharacterId, at: (Int, Int), health: Double): Player = {
      val id = new UUID(0L, 1100L + n)
      val p = new Player(id, name, new Position(at._1, at._2), Player.generateColorFromUUID(id), 100)
      p.setCharacterId(look.id)
      p.setHealth(Math.round(p.getMaxHealth * health).toInt)
      p.setDirection(Direction.Left)
      s.client.getPlayers.put(id, p)
      p
    }
    /** One of the town's people two cells off, turned to us: whom F asks about a hire. */
    def folk(s: Stage): Player = {
      val t = s.townsperson(0, Look, place(s, 2, 0))
      t.setDirection(Direction.Left)
      t
    }
    def card(s: Stage, who: Player, own: Boolean): Unit =
      s.overHud = (r, _, _, _) => r.quests.openHire(who.getId, who.getCharacterId & 0xFF, own)
    Seq(
      Scene("hire_prompt", citadel, AtADoor, s => {
        inTheWorld(s)
        s.purse(2640)
        folk(s)
      }, door = "tavern", titled = false),
      Scene("hire_card", citadel, AtADoor, s => {
        inTheWorld(s)
        s.purse(2640)
        card(s, folk(s), own = false)
      }, door = "tavern", titled = false),
      // Without the gold: its price in berry, Hire dimmed and why
      Scene("hire_card_poor", citadel, AtADoor, s => {
        inTheWorld(s)
        s.purse(1240)
        card(s, folk(s), own = false)
      }, door = "tavern", titled = false),
      // With every place of our party taken (behind us, out of the frame's way): Hire dimmed and why
      Scene("hire_card_full", citadel, AtADoor, s => {
        inTheWorld(s)
        s.purse(4400)
        (0 until Hireling.MostAtOnce).foreach { i =>
          hireling(s, 10 + i, PartyLooks(i), place(s, -3 - i % 3, 2 + i / 3), 1.0, ours = true, place = i)
        }
        card(s, folk(s), own = false)
      }, door = "tavern", titled = false),
      // Walking with us out of the tavern: their plate in a friend's leaf, our party's pane of one, a quest of ours in
      // the tracker, the notice of the hire; someone else's hireling by a player of the town, on a steel-rimmed plate
      Scene("hire_walking", citadel, AtADoor, s => {
        inTheWorld(s)
        s.purse(340)
        hireling(s, 1, Look, place(s, -2, 1), 0.82, ours = true)
        s.client.goldNotice = new Gold.Notice(Gold.Hired, Hireling.Price, I18n.characterName(CharacterDef.get(Look)), T - 900L)
        s.quest(QuestDef.get(0), QuestState.Active, 23)
        val them = s.remote(0, CharacterDef.all.indexWhere(_.id == CharacterId.Ranger), place(s, 5, -3))
        them.setDirection(Direction.Left)
        hireling(s, 2, CharacterId.Monk, place(s, 6, -1), 1.0, ours = false)
      }, door = "tavern", titled = false),
      // A party of six round us, hurt more and less, one of them low: their plates in a friend's leaf, and our
      // party's pane at the top right, a row each, the kill feed under it (two players' kills a moment ago)
      Scene("hire_party", citadel, AtADoor, s => {
        inTheWorld(s)
        s.purse(540)
        val round = Seq((-2, 1), (2, 1), (-1, 2), (1, 2), (-2, -1), (2, -1))
        val hurt = Seq(1.0, 0.82, 0.64, 0.25, 0.9, 0.5)
        (0 until Hireling.MostAtOnce).foreach { i =>
          hireling(s, 10 + i, PartyLooks(i), place(s, round(i)._1, round(i)._2), hurt(i), ours = true, place = i)
        }
        s.quest(QuestDef.get(0), QuestState.Active, 23)
        s.client.killFeed.add(new KillFeedEntry(T - 2200L, "Ranger", "Monk", CharacterId.Ranger.id, CharacterId.Monk.id,
          0, 0, byUs = false, onUs = false))
        s.client.killFeed.add(new KillFeedEntry(T - 700L, "You", "Spaceman", s.client.selectedCharacterId,
          CharacterId.Spaceman.id, 0, 0, byUs = true, onUs = false))
      }, door = "tavern", titled = false),
      // Our own's card: how long is left over their health, Dismiss pressed once and waiting for its second
      Scene("hire_card_own", citadel, AtADoor, s => {
        inTheWorld(s)
        s.purse(340)
        val h = hireling(s, 1, Look, place(s, -2, 1), 0.64, ours = true)
        s.overHud = (r, _, _, _) => {
          r.quests.openHire(h.getId, Look.id, own = true)
          r.quests.activate(QuestPanel.Secondary)
        }
      }, door = "tavern", titled = false),
      // Our party of players (design/mmo.md, *Parties*): two others with us, one beside us hurt and one in the Wildwood,
      // and two hirelings of ours; their plates by their own names in a friend's leaf, the pane's rows of both kinds
      Scene("party_pane", citadel, AtADoor, s => {
        inTheWorld(s)
        s.purse(540)
        val annika = player(s, 0, "Annika", CharacterId.Samurai, place(s, 2, 1), 0.3)
        val wildwood = WorldRegistry.mmoZoneIndex("wildwood")
        val here = WorldRegistry.mmoZoneIndex("citadel")
        s.client.holdParty(IndexedSeq(Parties.Member(s.me, "You", s.client.selectedCharacterId, here, leads = true),
          Parties.Member(annika.getId, "Annika", CharacterId.Samurai.id, here, leads = false),
          Parties.Member(new UUID(0L, 2001L), "Bramwell", CharacterId.Ranger.id, wildwood, leads = false)))
        hireling(s, 10, PartyLooks(0), place(s, -2, 1), 0.9, ours = true, place = 0)
        hireling(s, 11, PartyLooks(1), place(s, -1, 2), 0.55, ours = true, place = 1)
        s.client.goldNotice = new Gold.Notice(Gold.PartyJoined, 0, "Annika", T - 900L)
      }, door = "tavern", titled = false),
      // P's card in no party: an ask standing from someone, the nearest we may ask with Ask, and the pane's ask row
      Scene("party_card", citadel, AtADoor, s => {
        inTheWorld(s)
        s.purse(540)
        val cora = player(s, 0, "Cora", CharacterId.Bard, place(s, 3, 0), 1.0)
        player(s, 1, "Dunstan", CharacterId.Monk, place(s, -3, 2), 1.0)
        s.client.holdParty(IndexedSeq.empty, new com.gridgame.client.game.Fellows.Ask(cora.getId, "Cora", CharacterId.Bard.id,
          T + 40000L))
        s.overHud = (r, _, _, _) => r.party.open()
      }, door = "tavern", titled = false),
      // At the Citadel's first camp with us, hurt, a blow of theirs in the air at one of its mobs
      Scene("hire_fight", citadel, AtACamp, s => {
        inTheWorld(s)
        val h = hireling(s, 1, Look, s.openAt(2, Math.PI * 0.6), 0.7, ours = true)
        val kind = CharacterDef.mobNamed(s.camp.mob)
        val rats = Seq(s.openAt(4, -0.3), s.openAt(5, 0.4), s.openAt(4, -0.9)).zipWithIndex.map { case (at, i) =>
          s.mob(i, kind, at, if (i == 0) 0.45 else 1.0)
        }
        val from = h.getPosition
        val to = rats.head.getPosition
        val dx = to.getX - from.getX; val dy = to.getY - from.getY
        val d = Math.max(0.01, Math.hypot(dx, dy)).toFloat
        val blow = new Projectile(903, h.getId, from.getX + dx / d * 1.2f, from.getY + dy / d * 1.2f, dx / d, dy / d,
          h.getColorRGB, 0, CharacterDef.get(Look).primaryProjectileType)
        s.client.getProjectiles.put(blow.id, blow)
      }, titled = false)
    )
  }

  private def tavernScenes: Seq[Scene] = {
    import com.gridgame.client.game.Gold
    def inTheWorld(s: Stage): Unit = {
      s.client.isMmoMode = true
      s.beforeFrame = () => ()
    }
    /** We are `level` drunk with `drinks` in us, eased into it long before the frame; drunk last `drankAgo` ms
      * before it (none: not drinking). */
    def drunkUs(s: Stage, level: Int, drinks: Int, drankAgo: Long = -1L): Unit = {
      s.client.drunk.heard(level, T - 30000L)
      s.client.drunkUntil = T + (drinks - 1) * Tavern.MsPerDrink + Tavern.MsPerDrink / 2
      if (drankAgo >= 0L) s.client.drunk.drankAt = T - drankAgo
    }
    def place(s: Stage, dx: Int, dy: Int): (Int, Int) =
      s.open.minBy { case (x, y) => (x - s.home._1 - dx) * (x - s.home._1 - dx) + (y - s.home._2 - dy) * (y - s.home._2 - dy) }
    val keepers = NpcDef.keepers.filter(_.keepsTavern).map { k =>
      Scene(s"tavern_keeper_${WorldRegistry.mmoTownOf(k.zone)}", WorldRegistry.mmoZoneFile(k.zone), AtTheGiver, s => {
        inTheWorld(s)
        s.purse(1254)
      }, giver = k.key, titled = false)
    }
    val citadel = WorldRegistry.mmoZoneFile("citadel_tavern")
    val garrick = NpcDef.keeperOf("citadel_tavern").key
    def card(s: Stage): Unit = s.overHud = (r, _, _, _) => r.quests.openTalk(s.giver)
    // A tavern's evening: drinkers about the bar, at their levels, one drinking and one smashed
    def crowd(s: Stage): Unit = {
      val at = Seq((-3, 2), (3, 2), (-5, 4), (5, 5), (0, 5), (-2, 7))
      val looks = Seq(CharacterId.Barbarian, CharacterId.Pirate, CharacterId.Bard, CharacterId.Gladiator, CharacterId.Monk,
        CharacterId.Valkyrie)
      val levels = Seq(Tavern.Smashed, Tavern.Drunk, Tavern.Tipsy, Tavern.Smashed, Tavern.Drunk, Tavern.Sober)
      at.zipWithIndex.foreach { case ((dx, dy), i) =>
        val p = s.remote(i, CharacterDef.all.indexWhere(_.id == looks(i)), place(s, dx, dy))
        p.drunk.heard(levels(i), T - 30000L)
        p.setDirection(if (i % 2 == 0) Direction.Right else Direction.Down)
        if (i == 4) p.drunk.drankAt = T - 640L
      }
      // And one smashed, hiccupping as the frame is caught: whoever's hiccups fall there (DrunkLook, by their id)
      val hic = (40 until 4000).find { i =>
        val age = DrunkLook.hiccupAge(1f, T, DrunkLook.seedOf(new UUID(0L, 1000L + i)))
        age >= 160 && age < 320
      }.getOrElse(40)
      val p = s.remote(hic, CharacterDef.all.indexWhere(_.id == CharacterId.Berserker), place(s, 2, 8))
      p.drunk.heard(Tavern.Smashed, T - 30000L)
      p.setDirection(Direction.Down)
    }
    keepers ++ Seq(
      Scene("tavern_card", citadel, AtTheGiver, s => {
        inTheWorld(s)
        s.purse(1254)
        card(s)
      }, giver = garrick, titled = false),
      Scene("tavern_card_tipsy", citadel, AtTheGiver, s => {
        inTheWorld(s)
        s.purse(1249)
        drunkUs(s, Tavern.Tipsy, 1)
        s.client.goldNotice = new Gold.Notice(Gold.Drank, Tavern.Beer.price, null, T - 900L, drink = Tavern.Beer)
        card(s)
      }, giver = garrick),
      // All a barkeep pours in us: Drink dimmed, every pip full, and the barkeep's word on it
      Scene("tavern_had_enough", citadel, AtTheGiver, s => {
        inTheWorld(s)
        s.purse(1224)
        drunkUs(s, Tavern.Smashed, Tavern.MostDrinks)
        s.client.goldNotice = new Gold.Notice(Gold.HadEnough, 0, "Old Garrick", T - 900L, drink = Tavern.Beer)
        card(s)
      }, giver = garrick),
      // Mid-gulp: the mug tipped at our mouth, foam flying, the first one just taking hold
      Scene("tavern_drinking", citadel, AtTheGiver, s => {
        inTheWorld(s)
        s.purse(1249)
        s.client.drunk.drankAt = T - 640L
        drunkUs(s, Tavern.Tipsy, 1, 640L)
        s.client.drunk.heard(Tavern.Tipsy, T - 640L)
      }, giver = garrick, titled = false),
      Scene("tavern_tipsy", citadel, AtTheGiver, s => { inTheWorld(s); s.purse(1249); drunkUs(s, Tavern.Tipsy, 1); crowd(s) },
        giver = garrick, titled = false),
      Scene("tavern_drunk", citadel, AtTheGiver, s => { inTheWorld(s); s.purse(1239); drunkUs(s, Tavern.Drunk, 3); crowd(s) },
        giver = garrick, titled = false),
      Scene("tavern_smashed", citadel, AtTheGiver, s => { inTheWorld(s); s.purse(1224); drunkUs(s, Tavern.Smashed, 6); crowd(s) },
        giver = garrick, titled = false),
      // The crowd as a sober drinker sees it
      Scene("tavern_crowd", citadel, AtTheGiver, s => { inTheWorld(s); s.purse(1254); crowd(s) }, giver = garrick,
        titled = false)
    )
  }

  /** A tavern's pit (design/mmo.md, *The tavern's pit*; render/hud PitPainter): its pane at the top in the Citadel's
    * tavern with a challenge filling; its card with nothing on (a button a kind of bout), three a side filling, and the
    * book open (offers, one ours, our bet, our stake, odds of our own); the book's word to us; watching a bout (no
    * player of ours, the camera on a fighter, the pill naming them); and a bout's end, its scoreboard up by itself and
    * who won over it. */
  private def pitScenes: Seq[Scene] = {
    import com.gridgame.client.game.{ArenaShown, ArenaTrip, Pits}
    val tavern = WorldRegistry.mmoZoneFile("citadel_tavern")
    val garrick = NpcDef.keeperOf("citadel_tavern").key
    def inTheTavern(s: Stage): Unit = {
      s.client.isMmoMode = true
      s.client.zoneHere = "citadel_tavern"
      s.beforeFrame = () => ()
      s.purse(2480)
    }
    def seat(who: UUID, seat: Int, side: Int, look: CharacterId, name: String, flags: Int = 0): ArenaShown.Seat =
      new ArenaShown.Seat(who, seat, side, look.id, flags, name)
    val Ann = new UUID(0L, 1000L); val Bo = new UUID(0L, 1001L); val Cy = new UUID(0L, 1002L); val Di = new UUID(0L, 1003L)
    def pit(s: Stage, phase: Int, kind: Int, seats: Seq[ArenaShown.Seat], offers: Seq[ArenaShown.Offer] = Nil,
            bets: Seq[ArenaShown.Bet] = Nil, msLeft: Long = 42000L, winner: Int = -1): Unit =
      s.client.arena = new ArenaShown(phase, kind, winner, 7, T + msLeft, 3, phase == Arena.Fighting, seats.toIndexedSeq,
        offers.toIndexedSeq, bets.toIndexedSeq)
    def duelSeats(s: Stage): Seq[ArenaShown.Seat] =
      Seq(seat(Ann, 0, 0, CharacterId.Samurai, "Annika", ArenaPacket.Challenger), seat(Bo, 1, 1, CharacterId.Pirate, "Borro"))
    def card(s: Stage): Unit = s.overHud = (r, _, _, _) => r.pit.open()
    Seq(
      Scene("pit_pane", tavern, AtTheGiver, s => {
        inTheTavern(s)
        pit(s, Arena.Gathering, Arena.Duel, Seq(seat(Ann, 0, 0, CharacterId.Samurai, "Annika", ArenaPacket.Challenger)),
          msLeft = 151000L)
      }, giver = garrick, titled = false),
      Scene("pit_card_idle", tavern, AtTheGiver, s => { inTheTavern(s); card(s) }, giver = garrick, titled = false),
      Scene("pit_card_teams", tavern, AtTheGiver, s => {
        inTheTavern(s)
        pit(s, Arena.Gathering, Arena.Teams, Seq(
          seat(Ann, 0, 0, CharacterId.Samurai, "Annika", ArenaPacket.Challenger), seat(Cy, 1, 0, CharacterId.Monk, "Cyrene"),
          seat(Bo, 3, 1, CharacterId.Pirate, "Borro"), seat(Di, 4, 1, CharacterId.Bard, "Dimitri")), msLeft = 98000L)
        card(s)
      }, giver = garrick, titled = false),
      Scene("pit_card_betting", tavern, AtTheGiver, s => {
        inTheTavern(s)
        val two = Arena.Ladder.indexOf(Arena.Odds(2, 1))
        pit(s, Arena.Betting, Arena.Duel, duelSeats(s), Seq(
          new ArenaShown.Offer(1, Cy, 1, two, false, 600, 400, 100, "Cyrene"),
          new ArenaShown.Offer(2, s.me, 0, Arena.Evens, false, 300, 300, 0, "me"),
          new ArenaShown.Offer(3, Di, 0, Arena.Ladder.indexOf(Arena.Odds(1, 2)), false, 150, 150, 0, "Dimitri")),
          Seq(new ArenaShown.Bet(s.me, 1, 100, 200, "me")), msLeft = 37000L)
        card(s)
      }, giver = garrick, titled = false),
      // A full book of three a side on the frames' 720-line window: fewer offers than six shown, the rest counted, so
      // the card stands clear of the tray (it stood over the tray's top with all six)
      Scene("pit_card_full_book", tavern, AtTheGiver, s => {
        inTheTavern(s)
        val Ed = new UUID(0L, 1004L); val Fi = new UUID(0L, 1005L)
        val seats = Seq(seat(Ann, 0, 0, CharacterId.Samurai, "Annika", ArenaPacket.Challenger),
          seat(Cy, 1, 0, CharacterId.Monk, "Cyrene"), seat(Ed, 2, 0, CharacterId.Bard, "Edda"),
          seat(Bo, 3, 1, CharacterId.Pirate, "Borro"), seat(Di, 4, 1, CharacterId.Bard, "Dimitri"),
          seat(Fi, 5, 1, CharacterId.Monk, "Fennick"))
        val names = Seq("Annika", "Borro", "Cyrene", "Dimitri", "Edda", "Fennick", "Gwyn", "Hollis")
        val offers = names.indices.map { i =>
          new ArenaShown.Offer(i + 1, new UUID(0L, 1100L + i), i % 2, Arena.Evens + (i % 4), false, 200 + 50 * i,
            200 + 50 * i, 0, names(i))
        }
        pit(s, Arena.Betting, Arena.Teams, seats, offers, msLeft = 37000L)
        card(s)
      }, giver = garrick, titled = false),
      Scene("pit_won", tavern, AtTheGiver, s => {
        inTheTavern(s)
        pit(s, Arena.Settled, Arena.Duel, duelSeats(s), winner = 1, msLeft = 20000L)
        s.client.arenaNotice = new Pits.Notice(Arena.Word.Won, 0, 1, 0, 300, 200, "Borro", T - 800L)
      }, giver = garrick, titled = false),
      // At the bout, watching it: two fighters on the Crucible, the camera on one, nobody of ours
      Scene("pit_watching", "the_crucible.json", (45, 45), s => {
        s.client.isMmoMode = false
        val trip = new ArenaTrip(Pits.Watcher, "citadel_tavern")
        trip.inBout = true
        s.client.arenaTrip = trip
        val a = s.remote(0, CharacterDef.all.indexWhere(_.id == CharacterId.Samurai), s.cell(3))
        s.remote(1, CharacterDef.all.indexWhere(_.id == CharacterId.Pirate), s.cell(9))
        s.client.watched = a.getId
        s.beforeFrame = () => s.timer(141)
      }, titled = false),
      // A bout's end, as a fighter sees it: its scoreboard up by itself, who won over it, the way back said
      Scene("pit_bout_over", "the_crucible.json", (45, 45), s => {
        s.client.isMmoMode = false
        val trip = new ArenaTrip(Pits.Fighter, "citadel_tavern")
        trip.inBout = true
        trip.over = true
        s.client.arenaTrip = trip
        val b = s.remote(1, CharacterDef.all.indexWhere(_.id == CharacterId.Pirate), s.cell(9))
        s.client.scoreboard.add(new ScoreEntry(s.me, 3, 1, 1))
        s.client.scoreboard.add(new ScoreEntry(b.getId, 1, 3, 2))
        s.beforeFrame = () => s.timer(0)
      }, titled = false),
      // A bout's end after the fighter ahead forfeited: placed first on its scoreboard, gone from the bout, and the one
      // who stayed won, as the book pays (design/mmo.md, *Who won*)
      Scene("pit_bout_forfeit", "the_crucible.json", (45, 45), s => {
        s.client.isMmoMode = false
        val trip = new ArenaTrip(Pits.Fighter, "citadel_tavern")
        trip.inBout = true
        trip.over = true
        s.client.arenaTrip = trip
        val b = s.remote(1, CharacterDef.all.indexWhere(_.id == CharacterId.Pirate), s.cell(9))
        s.client.processPacket(new PlayerLeavePacket(s.nextSeq(), b.getId))
        s.client.scoreboard.add(new ScoreEntry(b.getId, 2, 0, 1))
        s.client.scoreboard.add(new ScoreEntry(s.me, 0, 2, 2))
        s.beforeFrame = () => s.timer(0)
      }, titled = false)
    )
  }

  /** The MMO's townsfolk (design/mmo.md, *Townsfolk*): in every zone, its town's people about its
    * middle by the quest giver, in their sky-blue rims and plates, and a player who broke its peace
    * among them, WANTED over their plate, its people turned on them and a blow of one's in the air;
    * then, in the Citadel, the town after us: the HUD's notice, our own plate, their rims red. */
  private def townScenes: Seq[Scene] = {
    def inTheWorld(s: Stage): Unit = {
      s.client.isMmoMode = true
      s.beforeFrame = () => ()
    }
    def place(s: Stage, dx: Int, dy: Int): (Int, Int) =
      s.open.minBy { case (x, y) => (x - s.home._1 - dx) * (x - s.home._1 - dx) + (y - s.home._2 - dy) * (y - s.home._2 - dy) }
    def turnTo(p: Player, at: (Int, Int)): Unit =
      p.setDirection(Direction.fromMovement(Integer.signum(at._1 - p.getPosition.getX), Integer.signum(at._2 - p.getPosition.getY)))
    val perZone = WorldRegistry.MmoZones.map { zone =>
      Scene(s"townsfolk_$zone", WorldRegistry.mmoZoneFile(zone), AtTheGiver, s => {
        inTheWorld(s)
        val looks = Townsfolk.zones(zone)
        // The wanted one, a few cells off, and the town's people round them, a few more strolling by
        val outlaw = s.remote(0, CharacterId.Rogue.id, place(s, 5, -2))
        outlaw.setWantedByTown(true)
        outlaw.setHealth(41)
        val target = (outlaw.getPosition.getX, outlaw.getPosition.getY)
        val round = Seq((2, -4), (8, -4), (3, 1), (8, 1), (-1, -6))
        round.zipWithIndex.foreach { case ((dx, dy), i) =>
          val t = s.townsperson(i, looks(i % looks.size), place(s, dx, dy), health = if (i == 2) 0.6 else 1.0)
          turnTo(t, target)
        }
        Seq((-4, 4), (-6, -1), (1, 5)).zipWithIndex.foreach { case ((dx, dy), i) =>
          s.townsperson(10 + i, looks((5 + i) % looks.size), place(s, dx, dy))
        }
        // A player who keeps the peace, for scale
        s.remote(1, CharacterId.Paladin.id, place(s, -3, 2))
        // A blow of the first of them in flight at the wanted one
        val first = s.client.getPlayers.get(Townsfolk.id(0)).getPosition
        val kind = CharacterDef.get(looks(0))
        val dx = target._1 - first.getX; val dy = target._2 - first.getY
        val d = Math.max(0.01, Math.hypot(dx, dy)).toFloat
        val blow = new Projectile(901, Townsfolk.id(0), first.getX + dx / d * 0.8f, first.getY + dy / d * 0.8f, dx / d, dy / d,
          0xFF88CCFF, 0, kind.primaryProjectileType)
        s.client.getProjectiles.put(blow.id, blow)
      })
    }
    val citadel = WorldRegistry.mmoZoneFile("citadel")
    perZone :+
      // The town after us: the notice under the region's name, WANTED over our plate, their rims red
      Scene("townsfolk_wanted_us", citadel, AtTheGiver, s => {
        inTheWorld(s)
        s.localUpdate(flags2 = Townsfolk.WantedFlag, health = 52)
        // (wanted since a moment on the frame's clock: heard, it is the system's, and the pill's dot beat by
        // it, a different size every run)
        s.client.wantedSince = T - 1130L
        val looks = Townsfolk.zones("citadel")
        Seq((4, -3), (-4, -2), (3, 4), (-5, 3), (7, 1)).zipWithIndex.foreach { case ((dx, dy), i) =>
          val t = s.townsperson(i, looks(i % looks.size), place(s, dx, dy))
          turnTo(t, s.home)
        }
      })
  }

  /** The MMO's gold (design/mmo.md, *Gold*, *The chest*). In every zone, the chest on its own ground
    * beside one of its camps, guarded in some (a dull red, the prompt saying by how many) and free in
    * the rest (gold light, a glint, the key that opens it), our purse under our score; then, in the
    * Citadel, the chest opened a moment ago with what it held rising from it, gold lying on the
    * ground in piles of every size, falling and being taken, and what a death leaves. */
  private def goldScenes: Seq[Scene] = {
    import com.gridgame.client.game.Gold
    def inTheWorld(s: Stage): Unit = {
      s.client.isMmoMode = true
      s.beforeFrame = () => ()
    }
    // A cell two or so from us, toward the camp: within reach of opening
    def spot(s: Stage): (Int, Int) = s.open.find { case (x, y) => x - s.home._1 == 2 && y - s.home._2 == -1 }.getOrElse(s.cell(4))
    def guards(s: Stage, n: Int): Unit = {
      val kind = CharacterDef.mobNamed(s.camp.mob)
      val (cx, cy) = spot(s)
      s.open.filter { case (x, y) => Math.max(Math.abs(x - cx), Math.abs(y - cy)) == 3 && (x + 2 * y) % 3 == 0 && x > s.home._1 }
        .take(n).zipWithIndex.foreach { case (at, i) => s.mob(i, kind, at) }
    }
    val zones = WorldRegistry.MmoZones.zipWithIndex.map { case (zone, i) =>
      val guarded = i % 2 == 1
      Scene(s"gold_chest_$zone", WorldRegistry.mmoZoneFile(zone), AtACamp, s => {
        inTheWorld(s)
        s.purse(1254 + i * 317)
        s.chest(spot(s), if (guarded) 3 else 0)
        if (guarded) guards(s, 3)
        s.remote(0, CharacterId.Paladin.id, s.open.find { case (x, y) => x - s.home._1 == -3 && y - s.home._2 == 2 }.getOrElse(s.cell(12)))
      })
    }
    val citadel = WorldRegistry.mmoZoneFile("citadel")
    zones ++ Seq(
      // Opened a fifth of a second ago: its lid up, what it held rising, the notice, the purse lit
      Scene("gold_chest_opened", citadel, AtACamp, s => {
        inTheWorld(s)
        s.purse(1996)
        val at = spot(s)
        s.client.chestOpened = new Gold.Opened(1, at._1, at._2, T - 220L, true)
        s.gain(742, GoldSource.CHEST, at, 220L)
        s.client.goldNotice = new Gold.Notice(Gold.Opened, 742, null, T - 600L)
      }),
      // Gold on the ground: what a rat dropped, what a yeti did, a camp's worth, and someone's whole
      // purse with its sum over it; one just fallen, still in the air; one we took a moment ago, its
      // sparks and its sum rising; one taken further off by someone else; and a quest's pay beside us
      Scene("gold_drops", citadel, AtACamp, s => {
        inTheWorld(s)
        s.purse(455)
        s.pile(1, s.openAt(3, -0.5), 7)
        s.pile(2, s.openAt(5, 0.2), 30)
        s.pile(3, s.openAt(6, 1.0), 85)
        s.pile(4, s.openAt(4, 1.9), 1254)
        s.pile(5, s.openAt(6, -1.1), 34, agoMs = 150L)
        s.taken(s.openAt(2, 2.9), 30, 120L, Gold.TakenByUs)
        s.gain(30, GoldSource.GROUND, s.openAt(2, 2.9), 120L)
        s.taken(s.openAt(7, 2.5), 10, 60L, Gold.TakenByAnother)
        s.gain(420, GoldSource.QUEST, s.openAt(5, 3.6), 450L)
        s.remote(0, CharacterId.Paladin.id, s.openAt(8, 2.4))
      }),
      // We died and dropped it all: the notice, the purse empty, and what we carried lying where we fell
      Scene("gold_dropped", citadel, AtACamp, s => {
        inTheWorld(s)
        s.purse(0)
        s.pile(1, s.home, 1254)
        s.client.goldNotice = new Gold.Notice(Gold.Dropped, 1254, null, T - 600L)
        s.remote(0, CharacterId.Paladin.id, s.openAt(6, 0.4))
      })
    )
  }

  /** The MMO's quests (design/mmo.md, *Quests*). Each zone's first giver on their own ground, the mark
    * of a quest to take over their head and the key that talks to them over the tray, two players beside
    * them for scale (`quest_giver_<zone>`), and everyone else where they stand, the town's other beside
    * them and the three out in each zone's wilds by their ways (`quest_giver_<key>`); then, in the
    * Citadel, the talk at each of its stages, the tracker with a quest under way (a kill just counted)
    * and one with every kill made, and the quest log; and a talk out in the wilds with one of the
    * longest offers, the tracker with the longest titles, and a log with more in it than a window
    * holds. */
  private def questScenes: Seq[Scene] = {
    def inTheWorld(s: Stage): Unit = {
      s.client.isMmoMode = true
      s.beforeFrame = () => ()
    }
    def quest(i: Int): QuestDef = QuestDef.get(i)
    def withTwoBeside(s: Stage): Unit = {
      inTheWorld(s)
      // where there is room for them (out in the wilds there may be none just there: then any open
      // cell a few off the giver)
      def near(where: ((Int, Int)) => Boolean, apart: (Int, Int)*): (Int, Int) =
        s.open.find(where).getOrElse(s.open.find { case (x, y) =>
          Math.hypot(x - s.giver.x, y - s.giver.y) >= 4 && apart.forall { case (ax, ay) => Math.hypot(x - ax, y - ay) >= 3 } }.get)
      val one = near { case (x, y) => x - s.giver.x >= 4 && y - s.giver.y >= 3 }
      s.remote(0, CharacterId.Paladin.id, one)
      s.remote(1, CharacterId.Ranger.id, near({ case (x, y) => s.giver.x - x >= 5 && Math.abs(y - s.giver.y) <= 1 }, one))
    }
    val givers = WorldRegistry.MmoZones.map { zone =>
      Scene(s"quest_giver_$zone", WorldRegistry.mmoZoneFile(zone), AtTheGiver, withTwoBeside)
    }
    // (the shopkeepers and the barkeeps, who have no quests, are the shops' and the taverns' scenes)
    val everyoneElse = NpcDef.all.filterNot(n => (NpcDef.firstGiverOf(n.zone) eq n) || n.keeps != null).map { n =>
      Scene(s"quest_giver_${n.key}", WorldRegistry.mmoZoneFile(n.zone), AtTheGiver, withTwoBeside, giver = n.key)
    }
    val citadel = WorldRegistry.mmoZoneFile("citadel")
    def by(key: String): QuestDef = QuestDef.givenBy(NpcDef.named(key)).head
    givers ++ everyoneElse ++ Seq(
      // Out in the wilds, the talk with someone whose offer is one of the longest: Zoltan in the
      // Cinderlands' ash dunes
      Scene("quest_talk_wilds", WorldRegistry.mmoZoneFile("cinderlands"), AtTheGiver, s => {
        inTheWorld(s)
        s.overHud = (r, _, _, _) => r.quests.openTalk(s.giver)
      }, giver = "zoltan"),
      // The tracker with the longest titles there are
      Scene("quest_tracker_long", citadel, AtTheGiver, s => {
        inTheWorld(s)
        s.quest(by("hester"), QuestState.Active, 17, QuestChange.PROGRESS)
        s.quest(by("pholus"), QuestState.Active, 3)
        s.quest(by("rook"), QuestState.Active, by("rook").count)
        s.quest(by("okoro"), QuestState.Active, 4)
        s.quest(by("elsie"), QuestState.Active, 0, QuestChange.ACCEPTED)
      }),
      // The quest log with more in it than the window holds: those under way first, then those
      // handed in, and how many more there are
      Scene("quest_log_many", citadel, AtTheGiver, s => {
        inTheWorld(s)
        for (q <- QuestDef.all.take(7)) s.quest(q, QuestState.Active, q.count / 2)
        for (q <- QuestDef.all.slice(9, 20)) s.quest(q, QuestState.Done, q.count)
        s.overHud = (r, _, _, _) => r.quests.openLog()
      }),
      // ...and scrolled down it by the keyboard, to the last under way, its scroll bar part way
      Scene("quest_log_scrolled", citadel, AtTheGiver, s => {
        inTheWorld(s)
        for (q <- QuestDef.all.take(7)) s.quest(q, QuestState.Active, q.count / 2)
        for (q <- QuestDef.all.slice(9, 20)) s.quest(q, QuestState.Done, q.count)
        s.overHud = (r, w, h, _) => {
          val p = r.quests
          p.openLog()
          p.layoutLog(w, h)
          for (_ <- 0 until 7) p.navigate(0, 1)
        }
      }),
      // The talk, a quest offered: the pointer on Accept
      Scene("quest_talk_offer", citadel, AtTheGiver, s => {
        inTheWorld(s)
        s.overHud = (r, _, _, _) => r.quests.openTalk(s.giver)
      }),
      // under way, its kills so far; the giver's mark grey
      Scene("quest_talk_underway", citadel, AtTheGiver, s => {
        inTheWorld(s)
        s.quest(quest(0), QuestState.Active, 23)
        s.overHud = (r, _, _, _) => r.quests.openTalk(s.giver)
      }),
      // every kill made: handed in from here, worked from the keyboard (its ring on Later)
      Scene("quest_talk_ready", citadel, AtTheGiver, s => {
        inTheWorld(s)
        s.quest(quest(0), QuestState.Active, quest(0).count)
        s.overHud = (r, _, _, _) => { r.quests.openTalk(s.giver); r.quests.navigate(-1, 0) }
      }),
      // and handed in before
      Scene("quest_talk_thanks", citadel, AtTheGiver, s => {
        inTheWorld(s)
        s.quest(quest(0), QuestState.Done, quest(0).count)
        s.overHud = (r, _, _, _) => r.quests.openTalk(s.giver)
      }),
      // The tracker: one just taken (the notice), one a kill just counted toward, one to take back
      Scene("quest_tracker", citadel, AtTheGiver, s => {
        inTheWorld(s)
        s.quest(quest(1), QuestState.Active, 12, QuestChange.PROGRESS)
        s.quest(quest(2), QuestState.Active, quest(2).count)
        s.quest(quest(0), QuestState.Active, 0, QuestChange.ACCEPTED)
      }),
      // The quest log: three under way (one with every kill made, one asked to be given up and
      // waiting for its second press), one handed in
      Scene("quest_log", citadel, AtTheGiver, s => {
        inTheWorld(s)
        s.quest(quest(0), QuestState.Active, 41)
        s.quest(quest(1), QuestState.Active, quest(1).count)
        s.quest(quest(5), QuestState.Active, 7)
        s.quest(quest(3), QuestState.Done, quest(3).count)
        s.overHud = (r, w, h, _) => {
          val p = r.quests
          p.openLog()
          p.layoutLog(w, h)
          p.activate(QuestPanel.AbandonBase + 2)
          p.pointerMoved(p.x(QuestPanel.AbandonBase) + 10f, p.y(QuestPanel.AbandonBase) + 10f)
        }
      }),
      // and with nothing in it
      Scene("quest_log_empty", citadel, AtTheGiver, s => {
        inTheWorld(s)
        s.overHud = (r, _, _, _) => r.quests.openLog()
      })
    ) ++ escortScenes
  }

  /** The MMO's escorts (design/mmo.md, *Escorts*), in the Citadel with Nessa, who waits there to be taken
    * home to the Necropolis: the talk as she asks; walking with us out of her town, her spot empty for us,
    * the tracker's way home through the west gate over her health; her and us at a camp of rats, a blow of
    * hers in the air; fallen, waiting at her spot again, the notice and the tracker in berry, and the talk
    * taking her up again; home in the Necropolis's town, her thanks up as she comes home; and the log with
    * an escort under way and one fallen. */
  private def escortScenes: Seq[Scene] = {
    def inTheWorld(s: Stage, zone: String = "citadel"): Unit = {
      s.client.isMmoMode = true
      s.client.zoneHere = zone
      s.beforeFrame = () => ()
    }
    def escortOf(key: String): QuestDef = QuestDef.givenBy(NpcDef.named(key)).head
    val nessa = escortOf("nessa")
    val citadel = WorldRegistry.mmoZoneFile("citadel")
    def walking(s: Stage, at: (Int, Int), health: Double = 1.0): Player = {
      val her = s.traveller(1, nessa.giver, at, health)
      s.escort(nessa, QuestState.Active, Escort.With, QuestChange.SYNC, her.getId)
      her
    }
    Seq(
      // She asks: the talk, her home and how many gates away
      Scene("escort_talk_offer", citadel, AtTheGiver, s => {
        inTheWorld(s)
        s.overHud = (r, _, _, _) => r.quests.openTalk(s.giver)
      }, giver = "nessa"),
      // Walking with us a few cells from where she waited (her spot empty for us), a player of the
      // town passing for scale, and the tracker's way home over her health, just taken (the notice)
      Scene("escort_walking", citadel, AtTheGiver, s => {
        inTheWorld(s)
        val her = walking(s, s.openAt(2, Math.PI * 0.75), 0.86)
        s.escort(nessa, QuestState.Active, Escort.With, QuestChange.ACCEPTED, her.getId)
        s.quest(QuestDef.get(0), QuestState.Active, 23)
        s.remote(0, CharacterId.Paladin.id, s.openAt(6, 0.3))
      }, giver = "nessa"),
      // At a camp of rats with us, hurt, a blow of hers in the air at one of them
      Scene("escort_fight", citadel, AtACamp, s => {
        inTheWorld(s)
        val her = walking(s, s.openAt(2, Math.PI * 0.6), 0.62)
        val kind = CharacterDef.mobNamed(s.camp.mob)
        val rats = Seq(s.openAt(5, -0.3), s.openAt(6, 0.4), s.openAt(4, -0.9)).zipWithIndex.map { case (at, i) =>
          s.mob(i, kind, at, if (i == 0) 0.45 else 1.0)
        }
        val from = her.getPosition
        val to = rats.head.getPosition
        val dx = to.getX - from.getX; val dy = to.getY - from.getY
        val d = Math.max(0.01, Math.hypot(dx, dy)).toFloat
        val blow = new Projectile(902, her.getId, from.getX + dx / d * 1.4f, from.getY + dy / d * 1.4f, dx / d, dy / d,
          her.getColorRGB, 0, CharacterDef.get(nessa.giver.look).primaryProjectileType)
        s.client.getProjectiles.put(blow.id, blow)
      }),
      // Fallen on the way: the escort failed (the notice in berry), and she is back where she waited under
      // her gold `!`, for whoever reaches her first, us among them
      Scene("escort_failed", citadel, AtTheGiver, s => {
        inTheWorld(s)
        s.escort(nessa, QuestState.Active, Escort.With, QuestChange.SYNC, Escort.id(1, nessa.giver))
        s.escort(nessa, QuestState.None, 0, QuestChange.LOST)
      }, giver = "nessa"),
      // Out with someone else: her spot empty, she walking beside them a few cells off in a traveller's
      // gold, and what we are told asking for her
      Scene("escort_taken", citadel, AtTheGiver, s => {
        inTheWorld(s)
        val them = s.remote(0, CharacterId.Ranger.id, s.openAt(4, Math.PI * 0.3))
        s.traveller(3, nessa.giver, s.openAt(5, Math.PI * 0.42), 0.9)
        s.questWord(QuestPacket.away(s.nextSeq(), nessa.id, them.getId))
        s.questWord(QuestPacket.refused(s.nextSeq(), s.me, nessa.id, QuestRefusal.TAKEN))
      }, giver = "nessa"),
      // Home in the Necropolis's town: her thanks as she comes home, the notice, what it paid rising
      Scene("escort_home", WorldRegistry.mmoZoneFile("necropolis"), AtTheGiver, s => {
        inTheWorld(s, "necropolis")
        val at = s.openAt(2, Math.PI * 0.75)
        val her = walking(s, at)
        s.escort(nessa, QuestState.Done, Escort.With, QuestChange.DELIVERED)
        s.client.escortHome = new com.gridgame.client.game.Quests.Home(nessa, T - 300L)
        s.gain(nessa.reward, GoldSource.QUEST, at, 300L)
        s.purse(nessa.reward)
        s.client.getPlayers.put(her.getId, her)
      }, giver = "brand"),
      // The log: Brand walking with us, Nessa brought home before, a quest to kill under way
      Scene("escort_log", citadel, AtTheGiver, s => {
        inTheWorld(s)
        s.escort(nessa, QuestState.Done, Escort.With, QuestChange.SYNC)
        s.escort(escortOf("brand"), QuestState.Active, Escort.With, QuestChange.SYNC, Escort.id(2, NpcDef.named("brand")))
        s.quest(QuestDef.get(0), QuestState.Active, 23)
        s.overHud = (r, _, _, _) => r.quests.openLog()
      }, giver = "nessa")
    )
  }

  /** The MMO's wonders (design/mmo.md, *Wonders*), each zone's two (`wonder_<zone>_1`, `_2`): us a few cells
    * toward the eye from its middle, as the server has just placed us there, so its name is up as it is
    * walked into (DISCOVERED over it) and the pill names it; two players beside us for scale. Which wonders
    * there are is the maps' to say, so each zone's is read for it. */
  private def wonderScenes: Seq[Scene] = WorldRegistry.MmoZones.flatMap { zone =>
    val wonders = WorldLoader.load("worlds/" + WorldRegistry.mmoZoneFile(zone)).wonders
    wonders.indices.map { i =>
      Scene(s"wonder_${zone}_${i + 1}", WorldRegistry.mmoZoneFile(zone), AtAWonder, wonder = i, build = s => {
        s.client.isMmoMode = true
        s.remote(0, CharacterId.Paladin.id, s.cell(6))
        s.remote(1, CharacterId.Ranger.id, s.cell(13))
      })
    }
  }

  /** The MMO's adventures (design/mmo.md, *Adventures*): a wonder's door down into the one beneath it, from where
    * whoever comes back up stands, its rune pad and its plate (`adventure_door_wyrms_rest`, in the Wyrm's Rest among its
    * ribs; `adventure_door_krakens_reach`, where the Kraken's Reach's pier comes ashore); and the hall beneath the Wyrm's
    * Rest from half way down it: its third wave marching at us and two of our party (`adventure_wave`, the pill under
    * its name saying how many are left), the hall waiting for its next (`adventure_wave_coming`), and our party fallen
    * (`adventure_fallen`, the pill in berry). */
  private def adventureScenes: Seq[Scene] = {
    val hall = WorldRegistry.mmoAdventure("necropolis", "wyrms_rest")
    val waves = WorldLoader.load("worlds/" + WorldRegistry.mmoZoneFile(hall)).waves
    def told(s: Stage, word: Byte, n: Int, left: Int, seconds: Int): Unit =
      s.client.processPacket(new GameEventPacket(s.nextSeq(), s.me, Packet.getCurrentTimestamp, GameEvent.WAVE, 7.toShort,
        seconds, n.toShort, left.toShort, null, word, 0.toShort, 0.toShort))
    def inTheHall(s: Stage): Unit = {
      s.client.isMmoMode = true
      s.client.zoneHere = hall
    }
    val doors = Seq(("necropolis", "wyrms_rest"), ("archipelago", "krakens_reach")).map { case (zone, wonder) =>
      Scene(s"adventure_door_$wonder", WorldRegistry.mmoZoneFile(zone), AtADoor, s => {
        s.client.isMmoMode = true
        s.client.zoneHere = zone
        s.remote(0, CharacterId.Paladin.id, s.cell(9))
        // (drawn once its name, lettered as it was walked into, has come and gone: it is over the plate)
      }, door = wonder, titled = false)
    }
    val Mid = (11, 64)
    doors ++ Seq(
      Scene("adventure_wave", WorldRegistry.mmoZoneFile(hall), Mid, s => {
        inTheHall(s)
        // A wave of the hall's third kind, a loose line across it eight to fourteen cells up from us, marching
        val kind = CharacterDef.mobNamed(waves.mobs(2 % waves.mobs.size))
        val line = for (i <- 0 until 10) yield (2 + i * 2, Mid._2 - 8 - (i % 3) * 3)
        line.zipWithIndex.foreach { case (at, i) => s.mob(i, kind, at, health = if (i % 4 == 1) 0.4 else 1.0) }
        s.remote(0, CharacterId.Paladin.id, (Mid._1 - 3, Mid._2 + 1))
        s.remote(1, CharacterId.Ranger.id, (Mid._1 + 3, Mid._2 + 2))
        told(s, WaveWord.UNDER_WAY, 3, 10, 0)
      }, titled = false, whole = true),
      Scene("adventure_wave_coming", WorldRegistry.mmoZoneFile(hall), Mid, s => {
        inTheHall(s)
        told(s, WaveWord.CLEARED, 2, 0, 6)
      }, whole = true),
      Scene("adventure_fallen", WorldRegistry.mmoZoneFile(hall), (11, 108), s => {
        inTheHall(s)
        told(s, WaveWord.FALLEN, 1, 0, 9)
      }, titled = false, whole = true))
  }

  /** The MMO's mobs, each at a camp of its own land of its own zone, on its own ground (design/mmo.md,
    * *Mobs*: a mob for each of a zone's five lands, so five scenes a zone, `mobs_<zone>_<land>`): the
    * camp's mobs standing about it facing every way, one of them hurt, and beside us two players for
    * scale, a blow of the mob's in the air. Which camps there are is the maps' to say, so each zone's
    * is read for it (a second or two as the tool starts). */
  private def mobScenes: Seq[Scene] = WorldRegistry.MmoZones.flatMap { zone =>
    val camps = WorldLoader.load("worlds/" + WorldRegistry.mmoZoneFile(zone)).camps
    // The first camp of each land, in the map's order
    camps.map(_.area).distinct.map { area =>
    Scene(s"mobs_${zone}_$area", WorldRegistry.mmoZoneFile(zone), AtACamp, camp = camps.indexWhere(_.area == area), build = s => {
      val kind = CharacterDef.mobNamed(s.camp.mob)
      // Round the camp's middle, a few cells apart, every facing among them
      val spots = s.open.filter { case (x, y) =>
        Math.hypot(x - s.camp.x, y - s.camp.y) <= s.camp.radius && (x + 2 * y) % 5 == 0 }.take(Math.max(4, s.camp.count))
      spots.zipWithIndex.foreach { case (at, i) => s.mob(i, kind, at, health = if (i == 1) 0.45 else 1.0) }
      s.remote(0, CharacterId.Paladin.id, s.cell(3))
      s.remote(1, CharacterId.Ranger.id, s.cell(9))
      // A blow of the mob's in flight, from the first of them, knowing whose it is as the client's copy of one does
      // (NetProjectile): a mob whose shared blow has a look of its own is drawn so (the Kitsune's foxfire, blue)
      val from = spots.head
      val blow = new Projectile(900, Mob.id(0), from._1 + 0.6f, from._2 + 0.2f, 0.9f, 0.3f, 0xFFCC8844, 0, kind.primaryProjectileType,
        kind.id.id)
      blow.moveStep(0.33f)
      blow.moveStep(0.33f)
      s.client.getProjectiles.put(blow.id, blow)
    })
    }
  }

  /** Eight in a match, each with their kills and deaths as the KILLs tell them (each carries its
    * killer's own count), one dead just now and one gone from it, and the scoreboard held up; our ping
    * and the clock along its top. In Teams, two teams of four, us on the first. */
  private def scoreboardScene(s: Stage, teams: Boolean): Unit = {
    val c = s.client
    if (teams) c.localTeamId = 1
    val lines = Seq((7, 3), (5, 5), (4, 1), (2, 4), (6, 2), (1, 3), (3, 3))
    val players = lines.indices.map { i =>
      val team = if (!teams) 0.toByte else if (i % 2 == 0) 2.toByte else 1.toByte
      s.remote(i, i * 13 + 5, s.cell(i * 7 + 3), team)
    }
    def kill(killer: UUID, kills: Int, deaths: Int): Unit =
      c.processPacket(new GameEventPacket(s.nextSeq(), killer, Packet.getCurrentTimestamp, GameEvent.KILL, 7.toShort, 0,
        kills.toShort, deaths.toShort, null, 0.toByte, 0.toShort, 0.toShort))
    lines.zip(players).foreach { case ((k, d), p) => kill(p.getId, k, d) }
    kill(s.me, 5, 2)
    players(3).setHealth(0)
    c.processPacket(new PlayerLeavePacket(s.nextSeq(), players(5).getId))
    c.lastRoundTripMs = 38
    s.beforeFrame = () => s.timer(222)
    s.overHud = (r, _, _, _) => r.scoreboardShown = true
  }

  /** The mouse's pointer where we aim: over the thick of the Hive's firefight, and over the snow's. */
  private val cursorScenes: Seq[Scene] = {
    def like(name: String, as: String, aim: Option[(Double, Double)]): Scene = {
      val base = scenes.find(_.name == name).get
      base.copy(name = as, cursor = true, build = s => {
        base.build(s)
        aim.foreach { case (dx, dy) => s.client.setMouseWorldPosition(s.home._1 + dx, s.home._2 + dy) }
      })
    }
    Seq(like("hive_firefight", "hive_cursor", None), like("snowglobe", "snowglobe_cursor", Some((3.0, 2.0))))
  }

  def main(args: Array[String]): Unit = {
    val rest = RenderQuality.configure(if (args.exists(_.startsWith("--quality="))) args else args :+ "--quality=high")
    val outDir = new File(rest.headOption.getOrElse("golden"))
    val only = rest.find(_.startsWith("--scenes=")).map(_.substring("--scenes=".length).split(",").toSet)
    // A moment on: every frame's clock this many ms later than the scene was set for (what was timed against T
    // stays so), to see what moves (a drunk's sway and second image: render/CLAUDE.md, *The MMO's taverns*). A
    // frame of a scene that moves differs with it; the golden frames themselves are drawn without it
    val later = rest.find(_.startsWith("--later=")).map(_.substring("--later=".length).toLong).getOrElse(0L)
    // The HUD's words in another language (en, ko, zh_CN), for this run only: English otherwise
    rest.find(_.startsWith("--lang=")).foreach(l => com.gridgame.client.i18n.Messages.useForThisRun(l.substring("--lang=".length)))
    outDir.mkdirs()
    CharacterDef.all // registers every ProjectileDef

    val window = new GLWindow("Golden frames", W, H)
    window.create()
    val runZoom = RenderQuality.zoomPercent

    (scenes ++ cursorScenes).filter(sc => only.forall(_.contains(sc.name))).foreach { scene =>
      RenderQuality.setZoom(if (scene.zoom > 0) scene.zoom else runZoom)
      val loaded = WorldLoader.load("worlds/" + scene.map)
      val camp = if (scene.at == AtACamp) loaded.camps(scene.camp) else null
      val giver = if (scene.at != AtTheGiver) null else if (scene.giver != null) loaded.npc(scene.giver) else loaded.npcs.head
      val door = if (scene.at == AtADoor) loaded.gate(scene.door) else null
      val wonder = if (scene.at == AtAWonder) loaded.wonders(scene.wonder) else null
      val home =
        if (door != null) (door.arriveX, door.arriveY)
        else if (wonder != null) openNear(loaded, wonder.x + 7, wonder.y + 7)
        else if (camp != null) (camp.x - camp.radius - 2, camp.y + 1)
        // (before a shopkeeper's counter, or a barkeep's bar: they stand behind it)
        else if (giver != null) { if (giver.who != null && giver.who.keeps != null) (giver.x, giver.y + 2) else (giver.x - 2, giver.y + 1) }
        else if (scene.at == AtARock) besideRock(loaded, scene.rock)
        else if (scene.at != ((0, 0))) scene.at else (loaded.spawnPoints.head.getX, loaded.spawnPoints.head.getY)
      // (A scene by a quest giver is in the MMO's world: its region named, its people standing in it)
      val world =
        if (scene.whole) loaded
        // (and one at a door with its gates, which are its doors, and its people)
        // (a wonder's door down with its wonders, which the HUD names, and the landmarks standing in them)
        else if (door != null) new WorldData(loaded.name, loaded.width, loaded.height, loaded.tiles, Seq(new Position(home._1, home._2)),
          scene.background.getOrElse(loaded.background), loaded.regions, loaded.gates, loaded.play, Nil, loaded.npcs,
          wonders = if (WorldRegistry.isMmoAdventure(door.to)) loaded.wonders else Nil,
          landmarks = if (WorldRegistry.isMmoAdventure(door.to)) loaded.landmarks else Nil)
        else if (giver != null) new WorldData(loaded.name, loaded.width, loaded.height, loaded.tiles, Seq(new Position(home._1, home._2)),
          scene.background.getOrElse(loaded.background), loaded.regions, Nil, loaded.play, Nil, loaded.npcs)
        // (and one in a wonder with its wonders, which the HUD names, and the landmarks standing in them)
        else if (wonder != null) new WorldData(loaded.name, loaded.width, loaded.height, loaded.tiles, Seq(new Position(home._1, home._2)),
          scene.background.getOrElse(loaded.background), loaded.regions, Nil, loaded.play, wonders = loaded.wonders,
          landmarks = loaded.landmarks)
        else new WorldData(loaded.name, loaded.width, loaded.height, loaded.tiles, Seq(new Position(home._1, home._2)),
          scene.background.getOrElse(loaded.background))
      val client = new GameClient("localhost", 0, world, "Golden")
      client.packetSink = _ => ()
      client.completeAuthAndJoin(new UUID(0L, 999L), "Golden")
      client.selectedCharacterId = scene.character.id
      client.clientState = ClientState.PLAYING
      client.setWorld(world)
      client.processPacket(new PlayerJoinPacket(1, client.getLocalPlayerId, Packet.getCurrentTimestamp,
        new Position(home._1, home._2), 0xFF00AA00, "Golden", CharacterDef.get(scene.character.id).maxHealth,
        scene.character.id, client.localTeamId))
      client.nanoClock = () => T * 1000000L
      val stage = new Stage(client, world, home, camp, giver)
      // The marked-moment notice is the app's diagnostics', not the client's: down, unless the scene
      // puts it up
      com.gridgame.client.diagnostics.Diagnostics.markNoticeUntilMs = 0L
      scene.build(stage)

      val clock = new HeldClock
      val renderer = new GLGameRenderer(client, clock)
      renderer.seedRandom(12345L)
      stage.overHud(renderer, window.width.toFloat, window.height.toFloat, window.fbHeight)
      if (!scene.titled) {
        // The region's name lettered as it is walked into, gone by the frames that follow (RegionTitles.ShowMs)
        glfwPollEvents()
        clock.ms = T + later - 3000L
        stage.beforeFrame()
        renderer.render(1.0 / 60, window.fbWidth, window.fbHeight, window.width, window.height)
        window.swapBuffers()
      }
      var f = 0
      while (f <= WarmupFrames) {
        glfwPollEvents()
        clock.ms = T + later - (WarmupFrames - f) * FrameGapMs
        stage.beforeFrame()
        renderer.render(1.0 / 60, window.fbWidth, window.fbHeight, window.width, window.height)
        if (scene.cursor) {
          // Where the aim is on the window: the world's screen position is in the zoomed world's units
          val cam = renderer.camera
          val zoom = cam.zoom
          renderer.drawCursor(
            IsometricTransform.worldToScreenX(client.getMouseWorldX, client.getMouseWorldY, cam.camOffX) * zoom,
            IsometricTransform.worldToScreenY(client.getMouseWorldX, client.getMouseWorldY, cam.camOffY) * zoom,
            window.fbWidth, window.width, window.height)
        }
        if (f == 0) stage.afterFirstFrame()
        if (f == WarmupFrames) save(new File(outDir, scene.name + ".png"), window.fbWidth, window.fbHeight)
        window.swapBuffers()
        f += 1
      }
      renderer.dispose()
      println(s"golden: ${scene.name}")
    }
    window.destroy()
    GLFWManager.terminate()
    println(s"wrote golden frames (${RenderQuality.tierName}) to ${outDir.getAbsolutePath}")
    System.exit(0)
  }

  /** The open cell of a map's own ground nearest (x, y), nearer the eye before further from it. */
  private def openNear(w: WorldData, x: Int, y: Int): (Int, Int) = {
    val cells = for (dy <- -12 to 12; dx <- -12 to 12 if w.isWalkable(x + dx, y + dy)) yield (x + dx, y + dy)
    if (cells.isEmpty) (x, y) else cells.minBy { case (cx, cy) => ((cx - x) * (cx - x) + (cy - y) * (cy - y), -(cx + cy), cx) }
  }

  /** The default framebuffer, as it is about to be shown. */
  private def save(file: File, w: Int, h: Int): Unit = {
    val buf = org.lwjgl.BufferUtils.createByteBuffer(w * h * 4)
    org.lwjgl.opengl.GL30.glBindFramebuffer(org.lwjgl.opengl.GL30.GL_FRAMEBUFFER, 0)
    org.lwjgl.opengl.GL11.glReadPixels(0, 0, w, h, org.lwjgl.opengl.GL11.GL_RGBA,
      org.lwjgl.opengl.GL11.GL_UNSIGNED_BYTE, buf)
    val img = new java.awt.image.BufferedImage(w, h, java.awt.image.BufferedImage.TYPE_INT_RGB)
    var y = 0
    while (y < h) {
      var x = 0
      while (x < w) {
        val o = ((h - 1 - y) * w + x) * 4
        img.setRGB(x, y, ((buf.get(o) & 0xFF) << 16) | ((buf.get(o + 1) & 0xFF) << 8) | (buf.get(o + 2) & 0xFF))
        x += 1
      }
      y += 1
    }
    ImageIO.write(img, "png", file)
  }
}
