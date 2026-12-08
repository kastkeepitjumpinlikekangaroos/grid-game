package com.gridgame.client

import com.gridgame.client.game.Attacks
import com.gridgame.client.input.ControllerHandler
import com.gridgame.client.render.{MatchMenu, QuestPanel}
import com.gridgame.common.Constants
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import org.junit.Assert._
import org.junit.Test
import org.lwjgl.glfw.GLFW._
import org.lwjgl.glfw.GLFWGamepadState

/**
 * A controller in a match (client/input `ControllerHandler`), through the pad's state a frame at a time as GLFW would
 * hand it (`applyPad`: the seam below the hardware), with no pad and no window: the left stick walks, a step across
 * the screen taking two of a step's intervals (design/characters.md, *Movement*), nothing inside its dead zone; the
 * right stick aims; the right trigger is the mouse's left button (the primary held and fired as it comes up, or the Q
 * or E aimed cast); A and B take Q and E up, the left bumper puts them away, Y is R, X the burst once a cooldown; the
 * D-pad the first four items and, with the right bumper held, the cross, the arrow, the blood drop and the fence
 * (design/combat.md, *Item Types*); Start brings up the match's menu and puts it away, the pad moving about it and A
 * pressing what it is on, nothing else done meanwhile; Back held the scoreboard; the dead doing nothing; and in the
 * MMO's world the left stick pressed talks and the right stick pressed is the log, the pad and A working a card, B
 * closing it, and the left stick still walking (design/mmo.md, *Quests*). And the mapping made for a joystick GLFW has
 * none for (`ControllerHandler.autoMapping`).
 */
class ControllerHandlerTest {
  private val giver = Npc("aldric", 40, 40)
  private val world: WorldData = {
    val base = WorldData.createEmpty(100, 100)
    new WorldData("pad", 100, 100, base.tiles, base.spawnPoints, "sky", Nil, Nil, null, Nil, Seq(giver))
  }
  private val t = new TestClient(world)
  private val c = t.client
  private val menu = new MatchMenu()
  private val quests = new QuestPanel(c.questLog)
  private val pad = new ControllerHandler(c, menu, quests)
  private val state = GLFWGamepadState.create()

  private def charges(d: CharacterDef): Boolean = ProjectileDef.get(d.primaryProjectileType).chargeSpeedScaling.isDefined
  private def aimed(a: AbilityDef): Boolean = !Attacks.goesOffOnPress(a)

  /** Playing someone whose primary doesn't charge and whose Q and E are both aimed, at (30, 30). */
  private def play(practice: Boolean = false): CharacterDef = {
    val d = CharacterDef.all.find(d => !charges(d) && aimed(d.qAbility) && aimed(d.eAbility)).get
    c.selectedCharacterId = d.id.id
    c.isPracticeMode = practice
    t.startMatch(spawn = (30, 30))
    c.setMouseWorldPosition(38.0, 30.0)
    t.clearSent()
    d
  }

  // ── The pad ──────────────────────────────────────────────────────────

  private def button(b: Int, down: Boolean): Unit = state.buttons().put(b, (if (down) GLFW_PRESS else GLFW_RELEASE).toByte)
  private def axis(a: Int, v: Float): Unit = state.axes().put(a, v)
  private def letGo(): Unit = {
    for (b <- 0 until 15) button(b, down = false)
    Seq(GLFW_GAMEPAD_AXIS_LEFT_X, GLFW_GAMEPAD_AXIS_LEFT_Y, GLFW_GAMEPAD_AXIS_RIGHT_X, GLFW_GAMEPAD_AXIS_RIGHT_Y).foreach(axis(_, 0f))
    // The triggers rest at one end
    axis(GLFW_GAMEPAD_AXIS_LEFT_TRIGGER, -1f)
    axis(GLFW_GAMEPAD_AXIS_RIGHT_TRIGGER, -1f)
  }
  letGo()

  /** A frame `ms` after the last, the pad as it is now. */
  private def frame(ms: Long = 16): Unit = { t.nanos += ms * 1000000L; pad.applyPad(state) }

  /** `b` pressed for a frame and let go the next. */
  private def tap(b: Int): Unit = { button(b, down = true); frame(); button(b, down = false); frame() }

  private def stick(x: Float, y: Float): Unit = { axis(GLFW_GAMEPAD_AXIS_LEFT_X, x); axis(GLFW_GAMEPAD_AXIS_LEFT_Y, y) }
  private def trigger(pulled: Boolean): Unit = axis(GLFW_GAMEPAD_AXIS_RIGHT_TRIGGER, if (pulled) 1f else -1f)

  /** How many steps the left stick held at (x, y) for `ms` takes, a frame every 10ms. */
  private def stepsHeld(x: Float, y: Float, ms: Int): Int = {
    val from = t.at
    var steps = 0
    var last = from
    stick(x, y)
    var held = 0
    while (held <= ms) {
      frame(10)
      if (t.at != last) { steps += 1; last = t.at }
      held += 10
    }
    stick(0f, 0f)
    frame(10)
    steps
  }

  // ── Walking and aiming ──────────────────────────────────────────────

  @Test def theLeftStickWalksAndAStepAcrossTheScreenTakesTwoIntervals(): Unit = {
    play()
    val interval = c.moveStepIntervalMs
    val span = interval * 20
    // Down the screen is a step down the world's diagonal (as S is)
    val from = t.at
    val down = stepsHeld(0f, 1f, span)
    assertEquals(s"held down for $span ms at a step every $interval ms", 21.0, down.toDouble, 1.0)
    assertEquals("each step (1, 1)", (from._1 + down, from._2 + down), t.at)
    // Across the screen (as D alone) goes twice as far on the screen a step, so it takes two intervals
    val before = t.at
    val across = stepsHeld(1f, 0f, span)
    assertEquals(11.0, across.toDouble, 1.0)
    assertEquals("each step (1, -1)", (before._1 + across, before._2 - across), t.at)
    // Up the screen is (-1, -1), left (-1, 1)
    val b2 = t.at
    val up = stepsHeld(0f, -1f, interval * 3)
    assertEquals((b2._1 - up, b2._2 - up), t.at)
    val b3 = t.at
    val left = stepsHeld(-1f, 0f, interval * 4)
    assertEquals((b3._1 - left, b3._2 + left), t.at)
    assertTrue("and every step is told the server", t.sentUpdates.nonEmpty)
  }

  @Test def nothingWalksInsideTheDeadZoneAndADiagonalIsAScreenDiagonal(): Unit = {
    play()
    assertEquals("a stick barely off the middle", 0, stepsHeld(0.15f, 0.15f, c.moveStepIntervalMs * 5))
    assertEquals((30, 30), t.at)
    // Down and right on the screen is a step along the world's x alone (as S and D together)
    val n = stepsHeld(0.7f, 0.7f, c.moveStepIntervalMs * 4)
    assertTrue(n > 0)
    assertEquals((30 + n, 30), t.at)
  }

  @Test def theRightStickAimsTenCellsOffTheWayItIsPushedOnTheScreen(): Unit = {
    play()
    // Right on the screen is (1, -1) in the world
    axis(GLFW_GAMEPAD_AXIS_RIGHT_X, 1f)
    frame()
    assertTrue(pad.stickAiming)
    val k = 10.0 / Math.sqrt(2.0)
    assertEquals(30 + k, c.getMouseWorldX, 1e-6)
    assertEquals(30 - k, c.getMouseWorldY, 1e-6)
    // Up the screen is (-1, -1)
    axis(GLFW_GAMEPAD_AXIS_RIGHT_X, 0f)
    axis(GLFW_GAMEPAD_AXIS_RIGHT_Y, -1f)
    frame()
    assertEquals(30 - k, c.getMouseWorldX, 1e-6)
    assertEquals(30 - k, c.getMouseWorldY, 1e-6)
    // Let go, the aim stays where it was and the mouse's is the aim again
    axis(GLFW_GAMEPAD_AXIS_RIGHT_Y, 0.1f)
    frame()
    assertFalse("inside its dead zone it aims nothing", pad.stickAiming)
    assertEquals(30 - k, c.getMouseWorldX, 1e-6)
  }

  // ── Attacks ─────────────────────────────────────────────────────────

  @Test def theRightTriggerIsThePrimaryHeldAndFiredAsItComesUp(): Unit = {
    play()
    trigger(pulled = true)
    frame(); frame(); frame()
    assertTrue("held, nothing goes yet", t.sentSpawns.isEmpty)
    trigger(pulled = false)
    frame()
    assertEquals("it goes as the trigger comes up", 1, t.sentSpawns.size)
    assertEquals(AttackSlot.PRIMARY, t.sentSpawns.head.getAttackSlot)
    // Toward the aim: east
    assertEquals(1f, t.sentSpawns.head.getDx, 1e-4f)
    frame(); frame()
    assertEquals("and once", 1, t.sentSpawns.size)
  }

  @Test def aAndBTakeQAndEUpTheTriggerCastsAndTheLeftBumperPutsThemAway(): Unit = {
    play()
    tap(GLFW_GAMEPAD_BUTTON_A)
    assertEquals("Q taken up", 0, c.aimedAbility)
    assertTrue("nothing cast as it goes down", t.sentSpawns.isEmpty)
    tap(GLFW_GAMEPAD_BUTTON_B)
    assertEquals("E takes over", 1, c.aimedAbility)
    tap(GLFW_GAMEPAD_BUTTON_LEFT_BUMPER)
    assertEquals("put away", -1, c.aimedAbility)
    assertTrue("and nothing cast", t.sentSpawns.isEmpty)
    // Taken up again, the trigger casts it as it goes down, and nothing goes as it comes up
    tap(GLFW_GAMEPAD_BUTTON_A)
    trigger(pulled = true)
    frame()
    assertEquals(1, t.sentSpawns.size)
    assertEquals(AttackSlot.Q, t.sentSpawns.head.getAttackSlot)
    trigger(pulled = false)
    frame()
    assertEquals("the pull was the cast", 1, t.sentSpawns.size)
  }

  @Test def yIsRWithSomethingToReset(): Unit = {
    play(practice = true)
    def resets = t.sent.collect { case r: CooldownResetPacket => r }
    tap(GLFW_GAMEPAD_BUTTON_Y)
    assertTrue("nothing cooling down, nothing asked", resets.isEmpty)
    tap(GLFW_GAMEPAD_BUTTON_A)
    trigger(pulled = true); frame(); trigger(pulled = false); frame()
    assertTrue("Q cast", c.getQCooldownFraction > 0f)
    tap(GLFW_GAMEPAD_BUTTON_Y)
    assertEquals(1, resets.size)
    assertEquals(CooldownResetAction.REQUEST, resets.head.getAction)
    assertEquals("both ready again", 0f, c.getQCooldownFraction, 0f)
  }

  @Test def xIsTheBurstOnceACooldown(): Unit = {
    play()
    tap(GLFW_GAMEPAD_BUTTON_X)
    val burst = t.sentSpawns.filter(_.getAttackSlot == AttackSlot.BURST)
    assertEquals(AttackSlot.BurstDirections.size, burst.size)
    tap(GLFW_GAMEPAD_BUTTON_X)
    assertEquals("not again within its cooldown", burst.size, t.sentSpawns.count(_.getAttackSlot == AttackSlot.BURST))
    assertTrue(Constants.BURST_SHOT_COOLDOWN_MS > 100)
  }

  @Test def thePadIsTheFirstFourItemsAndWithTheRightBumperTheLastFour(): Unit = {
    play()
    c.setMouseWorldPosition(34.0, 30.0)
    ItemType.all.zipWithIndex.foreach { case (it, i) => t.item(ItemAction.INVENTORY, 100 + i, it) }
    def used: Seq[ItemType] = t.sent.collect { case p: ItemPacket if p.getAction == ItemAction.USE => p.getItemType }
    tap(GLFW_GAMEPAD_BUTTON_DPAD_UP)
    tap(GLFW_GAMEPAD_BUTTON_DPAD_RIGHT)
    // (the star took us four cells east: aim on from there)
    c.setMouseWorldPosition(t.at._1 + 4.0, t.at._2.toDouble)
    tap(GLFW_GAMEPAD_BUTTON_DPAD_DOWN)
    tap(GLFW_GAMEPAD_BUTTON_DPAD_LEFT)
    assertEquals(Seq(ItemType.Heart, ItemType.Star, ItemType.Gem, ItemType.Shield), used)
    t.clearSent()
    button(GLFW_GAMEPAD_BUTTON_RIGHT_BUMPER, down = true)
    tap(GLFW_GAMEPAD_BUTTON_DPAD_UP)
    tap(GLFW_GAMEPAD_BUTTON_DPAD_RIGHT)
    tap(GLFW_GAMEPAD_BUTTON_DPAD_DOWN)
    tap(GLFW_GAMEPAD_BUTTON_DPAD_LEFT)
    button(GLFW_GAMEPAD_BUTTON_RIGHT_BUMPER, down = false)
    assertEquals(Seq(ItemType.Cross, ItemType.Arrow, ItemType.BloodDrop, ItemType.Fence), used)
  }

  @Test def aButtonHeldIsPressedOnce(): Unit = {
    play()
    t.item(ItemAction.INVENTORY, 1, ItemType.Heart)
    t.item(ItemAction.INVENTORY, 2, ItemType.Heart)
    button(GLFW_GAMEPAD_BUTTON_DPAD_UP, down = true)
    for (_ <- 0 until 20) frame()
    assertEquals("one heart for one press however long it is held", 1, c.getItemCount(ItemType.Heart.id))
    button(GLFW_GAMEPAD_BUTTON_DPAD_UP, down = false)
    frame()
    tap(GLFW_GAMEPAD_BUTTON_DPAD_UP)
    assertEquals(0, c.getItemCount(ItemType.Heart.id))
  }

  // ── The menu and the scoreboard ──────────────────────────────────────

  @Test def startBringsUpTheMenuThePadWorksItAndNothingElseIsDone(): Unit = {
    play()
    tap(GLFW_GAMEPAD_BUTTON_A)
    assertEquals(0, c.aimedAbility)
    tap(GLFW_GAMEPAD_BUTTON_START)
    assertTrue(menu.isOpen)
    assertEquals("what was aimed is put away", -1, c.aimedAbility)
    // Meanwhile the sticks, the trigger and the buttons are the menu's
    assertEquals(0, stepsHeld(0f, 1f, c.moveStepIntervalMs * 3))
    trigger(pulled = true); frame(); trigger(pulled = false); frame()
    tap(GLFW_GAMEPAD_BUTTON_X)
    assertTrue("nothing fired", t.sentSpawns.isEmpty)
    // Up the rows and back down to the actions; A presses Resume, and the menu is away
    val actions = menu.focusRow
    tap(GLFW_GAMEPAD_BUTTON_DPAD_UP)
    assertEquals(actions - 1, menu.focusRow)
    assertTrue(menu.focusVisible)
    tap(GLFW_GAMEPAD_BUTTON_A)
    assertTrue("A on a row of settings presses no button", menu.isOpen)
    tap(GLFW_GAMEPAD_BUTTON_DPAD_DOWN)
    assertEquals(actions, menu.focusRow)
    tap(GLFW_GAMEPAD_BUTTON_A)
    assertFalse("Resume", menu.isOpen)
    // B puts it away too, and Start again
    tap(GLFW_GAMEPAD_BUTTON_START)
    tap(GLFW_GAMEPAD_BUTTON_B)
    assertFalse(menu.isOpen)
    assertEquals("B put the menu away: it took up no E", -1, c.aimedAbility)
    tap(GLFW_GAMEPAD_BUTTON_START)
    tap(GLFW_GAMEPAD_BUTTON_START)
    assertFalse(menu.isOpen)
    // Back to the game: the stick walks again
    assertTrue(stepsHeld(0f, 1f, c.moveStepIntervalMs * 2) > 0)
  }

  @Test def backHeldHoldsTheScoreboardUp(): Unit = {
    play()
    assertFalse(pad.backHeld)
    button(GLFW_GAMEPAD_BUTTON_BACK, down = true)
    frame(); frame()
    assertTrue(pad.backHeld)
    button(GLFW_GAMEPAD_BUTTON_BACK, down = false)
    frame()
    assertFalse(pad.backHeld)
  }

  @Test def theDeadDoNothing(): Unit = {
    play()
    t.item(ItemAction.INVENTORY, 1, ItemType.Heart)
    t.update(t.id, 30, 30, health = 0)
    assertTrue(c.getIsDead)
    assertEquals(0, stepsHeld(0f, 1f, c.moveStepIntervalMs * 3))
    tap(GLFW_GAMEPAD_BUTTON_A)
    trigger(pulled = true); frame(); trigger(pulled = false); frame()
    tap(GLFW_GAMEPAD_BUTTON_DPAD_UP)
    tap(GLFW_GAMEPAD_BUTTON_X)
    assertTrue(t.sentSpawns.isEmpty)
    assertEquals(-1, c.aimedAbility)
    assertEquals(1, c.getItemCount(ItemType.Heart.id))
  }

  // ── The MMO's cards ──────────────────────────────────────────────────

  @Test def inTheWorldTheLeftStickPressedTalksAndTheRightIsTheLog(): Unit = {
    play()
    c.joinMmo()
    t.lobby(LobbyAction.JOINED, lobbyId = 40, status = 1)
    t.startMatch(spawn = (giver.x + 2, giver.y))
    t.clearSent()
    assertNotNull(c.npcInReach)
    tap(GLFW_GAMEPAD_BUTTON_LEFT_THUMB)
    assertTrue("talking to the quest giver", quests.isTalk)
    assertEquals(giver, quests.npc)
    // The pad moves about the card; B puts it away
    tap(GLFW_GAMEPAD_BUTTON_DPAD_DOWN)
    assertTrue(quests.focusVisible)
    // ...and nothing fires meanwhile, but the stick still walks
    trigger(pulled = true); frame(); trigger(pulled = false); frame()
    assertTrue(t.sentSpawns.isEmpty)
    tap(GLFW_GAMEPAD_BUTTON_B)
    assertFalse(quests.isOpen)
    assertEquals("B closed the card: no E taken up", -1, c.aimedAbility)
    // The right stick pressed brings up the log, and pressed again (or B) puts it away
    tap(GLFW_GAMEPAD_BUTTON_RIGHT_THUMB)
    assertTrue(quests.isLog)
    val at = t.at
    assertTrue("the left stick walks with a card up", stepsHeld(0f, 1f, c.moveStepIntervalMs * 2) > 0)
    assertNotEquals(at, t.at)
    tap(GLFW_GAMEPAD_BUTTON_RIGHT_THUMB)
    assertFalse(quests.isOpen)
  }

  @Test def outOfTheWorldTheSticksPressedAreNothing(): Unit = {
    play()
    t.startMatch(spawn = (giver.x + 2, giver.y))
    tap(GLFW_GAMEPAD_BUTTON_LEFT_THUMB)
    tap(GLFW_GAMEPAD_BUTTON_RIGHT_THUMB)
    assertFalse("a lobby's match has no quests", quests.isOpen)
  }

  // ── A joystick with no mapping ───────────────────────────────────────

  @Test def aJoystickWithNoMappingIsMappedAsAnXboxPadByWhereItsAxesRest(): Unit = {
    // Sticks rest in the middle, triggers at an end: here the triggers are the third and sixth axes
    val m = ControllerHandler.autoMapping("03000000abcd", "Pad", "Mac OS X", Array(0.01f, -0.02f, -1f, 0f, 0.03f, -0.99f), 15)
    assertTrue(m, m.startsWith("03000000abcd,Pad,platform:Mac OS X,"))
    assertTrue(m, m.contains(",leftx:a0,lefty:a1,rightx:a3,righty:a4,"))
    assertTrue(m, m.contains(",lefttrigger:a2,righttrigger:a5,"))
    assertTrue(m, m.contains(",a:b0,b:b1,x:b2,y:b3,leftshoulder:b4,rightshoulder:b5,back:b6,start:b7,"))
    assertTrue(m, m.endsWith(",dpright:b14,"))
    // As many buttons as it has, and no trigger it hasn't
    val small = ControllerHandler.autoMapping("g", "Small", "Linux", Array(0f, 0f, 0f, 0f), 4)
    assertEquals("g,Small,platform:Linux,leftx:a0,lefty:a1,rightx:a2,righty:a3,a:b0,b:b1,x:b2,y:b3,", small)
  }
}
