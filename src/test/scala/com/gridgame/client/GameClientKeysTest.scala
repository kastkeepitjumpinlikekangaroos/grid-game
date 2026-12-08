package com.gridgame.client

import com.gridgame.client.input.GLKeyboardHandler
import com.gridgame.client.render.MatchMenu
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import org.junit.Assert._
import org.junit.Test
import org.lwjgl.glfw.GLFW._

/**
 * The keys of a match through the real keyboard handler, headless: 1 to 8 use the items in their order (design/combat.md,
 * *Item Types*: a heart, a star, a gem, a shield, a fence, a blood drop, a cross, an arrow), Shift and Space the burst
 * once a cooldown, and none of it while the chat is open or we are dead.
 */
class GameClientKeysTest {
  private val t = new TestClient(WorldData.createEmpty(60, 60))
  private val c = t.client
  private val keys = new GLKeyboardHandler(c, new MatchMenu())

  private def press(key: Int, mods: Int = 0): Unit = {
    keys.invoke(0L, key, 0, GLFW_PRESS, mods)
    keys.invoke(0L, key, 0, GLFW_RELEASE, mods)
  }
  private def used: Seq[ItemType] = t.sent.collect { case p: ItemPacket if p.getAction == ItemAction.USE => p.getItemType }
  private def bursts: Int = t.sentSpawns.count(_.getAttackSlot == AttackSlot.BURST)

  private def inAMatchWithEveryItem(): Unit = {
    t.startMatch(spawn = (30, 30))
    c.setMouseWorldPosition(34.0, 30.0)
    ItemType.all.zipWithIndex.foreach { case (it, i) => t.item(ItemAction.INVENTORY, 100 + i, it) }
    t.clearSent()
  }

  @Test def oneToEightUseTheItemsInTheirOrder(): Unit = {
    inAMatchWithEveryItem()
    press(GLFW_KEY_1)
    press(GLFW_KEY_2)
    // (the star took us east: aim on from there)
    c.setMouseWorldPosition(t.at._1 + 4.0, t.at._2.toDouble)
    Seq(GLFW_KEY_3, GLFW_KEY_4, GLFW_KEY_5, GLFW_KEY_6, GLFW_KEY_7, GLFW_KEY_8).foreach(press(_))
    assertEquals(Seq(ItemType.Heart, ItemType.Star, ItemType.Gem, ItemType.Shield, ItemType.Fence, ItemType.BloodDrop,
      ItemType.Cross, ItemType.Arrow), used)
    assertTrue("every one used", ItemType.all.forall(it => c.getItemCount(it.id) == 0))
    // And 9 is nothing
    press(GLFW_KEY_9)
    assertEquals(8, used.size)
  }

  @Test def shiftSpaceIsTheBurstOnceACooldown(): Unit = {
    t.startMatch(spawn = (30, 30))
    t.clearSent()
    press(GLFW_KEY_SPACE)
    assertEquals("Space alone is no burst", 0, bursts)
    press(GLFW_KEY_SPACE, GLFW_MOD_SHIFT)
    assertEquals(AttackSlot.BurstDirections.size, bursts)
    press(GLFW_KEY_SPACE, GLFW_MOD_SHIFT)
    assertEquals("not again within its cooldown", AttackSlot.BurstDirections.size, bursts)
  }

  @Test def noneOfItWhileTheChatIsOpenOrWeAreDead(): Unit = {
    inAMatchWithEveryItem()
    press(GLFW_KEY_T)
    assertTrue(c.isChatOpen)
    press(GLFW_KEY_1)
    press(GLFW_KEY_SPACE, GLFW_MOD_SHIFT)
    assertTrue("typed, not used", used.isEmpty)
    assertEquals(0, bursts)
    press(GLFW_KEY_ESCAPE)
    assertFalse(c.isChatOpen)
    t.update(t.id, 30, 30, health = 0)
    assertTrue(c.getIsDead)
    press(GLFW_KEY_1)
    press(GLFW_KEY_SPACE, GLFW_MOD_SHIFT)
    assertTrue(used.isEmpty)
    assertEquals(0, bursts)
    assertEquals(1, c.getItemCount(ItemType.Heart.id))
  }
}
