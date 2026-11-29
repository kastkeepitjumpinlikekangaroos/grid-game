package com.gridgame.client

import com.gridgame.client.audio.AudioManager
import com.gridgame.client.game.Gold
import com.gridgame.client.input.GLKeyboardHandler
import com.gridgame.client.render.{MatchMenu, QuestPanel}
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import org.junit.Assert._
import org.junit.{After, Test}
import org.lwjgl.glfw.GLFW._

import java.util.UUID
import scala.collection.mutable

/**
 * A town's tavern as the client keeps it (design/mmo.md, *Taverns*; client/game `Gold`, `LocalPlayer`), through
 * the real keyboard handler (headless), with the tavern's card on the client's own log: F by the barkeep brings
 * up their drinks, not a talk; Drink asks the zone's server for one at the price the card shows and changes
 * nothing here until it answers; its PURSE that DRANK is our gold, a "Cheers!" and how long we are drunk for;
 * the DRANK everyone in sight is told is when we, or whoever else, are drawn drinking; how drunk anyone is comes
 * on every update about them, eased into; without the gold, or with all a barkeep pours in us, nothing is asked
 * and the HUD says why; a refusal the player can mend is said; our death, and a new match, sober us, and a gate
 * doesn't.
 */
class GameClientTavernTest {
  private val Barkeep = NpcDef.keeperOf("citadel_tavern")
  private val Kx = 5
  private val Ky = 4
  private val tavern: WorldData = {
    val base = WorldData.createEmpty(60, 60)
    val title = WorldRegistry.mmoZoneTitle("citadel_tavern")
    new WorldData(title, 60, 60, base.tiles, base.spawnPoints, "indoors",
      Seq(Region(title, "indoors", 30, 30, 40)), Nil, null, Nil, Seq(Npc(Barkeep.key, Kx, Ky), Npc("flint", 40, 40)))
  }
  private val t = new TestClient(tavern)
  private val c = t.client
  private val panel = new QuestPanel(c.questLog)
  panel.onDrink = d => c.orderDrink(d)
  panel.onBuy = item => c.buyItem(item)
  private val keys = new GLKeyboardHandler(c, new MatchMenu(), panel)
  private var seq = 90000
  private val heard = mutable.Buffer[String]()
  AudioManager.heardBy = name => heard.synchronized(heard += name)
  private val Beer = Tavern.Beer

  @After def quiet(): Unit = AudioManager.heardBy = null

  private def nextSeq(): Int = { seq += 1; seq }

  /** In the world, in the tavern, standing at (x, y) (before its bar by default), with `gold`. */
  private def inTheTavern(gold: Int, x: Int = Kx, y: Int = Ky + 2): Unit = {
    c.joinMmo()
    t.lobby(LobbyAction.JOINED, lobbyId = 40, status = 1)
    t.startMatch(spawn = (x, y))
    t.receive(GoldPacket.purse(nextSeq(), t.id, gold, 0, GoldSource.SYNC, x, y))
    t.clearSent()
    heard.clear()
  }

  private def press(key: Int): Unit = keys.invoke(0L, key, 0, GLFW_PRESS, 0)
  private def asked: Seq[(Byte, Int)] = t.sent.collect { case g: GoldPacket if g.getAction == GoldAction.DRINK => (g.getItem, g.getPrice) }

  /** The server's word on someone: an update about them, `level` drunk. */
  private def updateAbout(id: UUID, level: Int, x: Int = Kx, y: Int = Ky + 2, character: Byte = CharacterId.Wizard.id): Unit =
    t.receive(new PlayerUpdatePacket(nextSeq(), id, Packet.getCurrentTimestamp, new Position(x, y), 0xFF00AA00,
      100, 0, 0, character, 0, 0, Tavern.flagsOf(level)))

  @Test def fByTheBarkeepBringsUpTheirDrinksAndDrinkAsksTheServer(): Unit = {
    inTheTavern(gold = 100)
    assertEquals(Barkeep.key, c.npcInReach.npc)
    assertSame(c.npcInReach, c.barkeepInReach)
    assertNull("a barkeep is no shopkeeper", c.shopkeeperInReach)
    press(GLFW_KEY_F)
    assertTrue("their drinks, not a talk", panel.isTavern)
    assertFalse(panel.isShop)
    // The keyboard onto the beer's Drink, and F orders one at the price the card shows
    press(GLFW_KEY_DOWN)
    press(GLFW_KEY_F)
    assertEquals(Seq((Beer.id, Beer.price)), asked)
    assertTrue("up for another", panel.isTavern)
    // Nothing changes here until the server says
    assertEquals(100, c.gold)
    assertEquals(Tavern.Sober, c.drunkLevel)
    assertNull(c.goldNotice)
    // Walking off the bar puts it away
    t.receive(new PlayerUpdatePacket(nextSeq(), t.id, Packet.getCurrentTimestamp, new Position(Kx + 20, Ky + 20), 0xFF00AA00,
      100, 0, 0, CharacterId.Wizard.id, 0, 1))
    panel.frame(c.npcInReach, inWorld = true)
    assertFalse(panel.isOpen)
  }

  @Test def theServersWordIsWhatWeHaveHowDrunkAndWhenWeDrank(): Unit = {
    inTheTavern(gold = 100)
    val gains = c.goldLog.heard
    val before = System.currentTimeMillis()
    t.receive(GoldPacket.drankPurse(nextSeq(), t.id, 95, Beer.price, Beer.id, Kx, Ky, Tavern.MsPerDrink.toInt))
    assertEquals(95, c.gold)
    val n = c.goldNotice
    assertEquals((Gold.Drank, Beer.price, Beer), (n.kind, n.amount, n.drink))
    assertFalse("news, not a refusal", n.refusal)
    assertEquals("Cheers! A Beer for 5 gold", n.text)
    assertEquals("coins changing hands", Seq("coins"), heard.toList)
    assertEquals("no gain shown rising", gains, c.goldLog.heard)
    // How long for: one drink in us, as far as we know (the level is the server's word on us, which comes next)
    assertTrue(c.drunkUntil >= before + Tavern.MsPerDrink)
    assertEquals("not drunk until the server says", 0, c.drinksInUs(System.currentTimeMillis()))
    updateAbout(t.id, Tavern.Tipsy)
    assertEquals(Tavern.Tipsy, c.drunkLevel)
    assertEquals(1, c.drinksInUs(System.currentTimeMillis()))
    // The drinking itself: the DRANK everyone in sight is told, us too
    t.receive(GoldPacket.drank(nextSeq(), t.id, Beer.id, Kx, Ky + 2, Tavern.Tipsy, Tavern.MsPerDrink.toInt))
    assertTrue(c.drunk.drankAt >= before)
    // Eased in: a moment after, barely; a few seconds on, as tipsy as tipsy looks
    val heardAt = System.currentTimeMillis()
    assertTrue(c.drunk.intensity(heardAt) < Drunkenness.lookOf(Tavern.Tipsy))
    assertEquals(Drunkenness.lookOf(Tavern.Tipsy), c.drunk.intensity(heardAt + Drunkenness.InMs.toLong + 50), 1e-6f)
    // Someone else's purse is nothing of ours
    t.receive(GoldPacket.drankPurse(nextSeq(), UUID.randomUUID(), 0, Beer.price, Beer.id, Kx, Ky, 1000))
    assertEquals(95, c.gold)
  }

  @Test def someoneElseDrinkingAndDrunkIsSeen(): Unit = {
    inTheTavern(gold = 100)
    val other = UUID.randomUUID()
    updateAbout(other, Tavern.Sober, Kx + 2, Ky + 3, CharacterId.Monk.id)
    val them = c.getPlayers.get(other)
    assertNotNull(them)
    assertEquals(Tavern.Sober, them.drunk.current)
    val before = System.currentTimeMillis()
    t.receive(GoldPacket.drank(nextSeq(), other, Beer.id, Kx + 2, Ky + 3, Tavern.Smashed, 200000))
    assertTrue("seen drinking", them.drunk.drankAt >= before)
    assertEquals("but not our drinking", 0L, c.drunk.drankAt)
    updateAbout(other, Tavern.Smashed, Kx + 2, Ky + 3, CharacterId.Monk.id)
    assertEquals(Tavern.Smashed, them.drunk.current)
    assertEquals(Tavern.Sober, c.drunkLevel)
    // ...and sober again as the server says so, eased out
    updateAbout(other, Tavern.Sober, Kx + 2, Ky + 3, CharacterId.Monk.id)
    assertEquals(Tavern.Sober, them.drunk.current)
    val now = System.currentTimeMillis()
    assertEquals(0f, them.drunk.intensity(now + Drunkenness.OutMs.toLong + 50), 0f)
    // Someone we haven't seen drinks: nothing to draw, nothing breaks
    t.receive(GoldPacket.drank(nextSeq(), UUID.randomUUID(), Beer.id, 50, 50, Tavern.Tipsy, 40000))
  }

  @Test def withoutTheGoldOrWithEnoughInUsNothingIsAskedAndTheHudSaysWhy(): Unit = {
    inTheTavern(gold = Beer.price - 1)
    assertTrue(c.orderDrink(Beer))
    assertTrue("nothing asked", asked.isEmpty)
    val poor = c.goldNotice
    assertEquals((Gold.Poor, Beer.price), (poor.kind, poor.amount))
    assertTrue(poor.refusal)
    assertEquals("Not enough gold: a Beer costs 5", poor.text)
    // With the gold, and six in us as the server said: had enough, said with the barkeep's name
    t.receive(GoldPacket.purse(nextSeq(), t.id, 100, 0, GoldSource.SYNC, Kx, Ky))
    t.receive(GoldPacket.drankPurse(nextSeq(), t.id, 100, Beer.price, Beer.id, Kx, Ky,
      (Tavern.MostDrinks * Tavern.MsPerDrink).toInt))
    updateAbout(t.id, Tavern.Smashed)
    assertTrue(c.hadEnough(System.currentTimeMillis()))
    c.orderDrink(Beer)
    assertTrue("nothing asked", asked.isEmpty)
    assertEquals(Gold.HadEnough, c.goldNotice.kind)
    assertEquals("Old Garrick won’t pour you another: you’ve had enough", c.goldNotice.text)
    // ...until one has worn off, as far as we know: then it is asked
    c.drunkUntil = System.currentTimeMillis() + (Tavern.MostDrinks - 1) * Tavern.MsPerDrink
    c.orderDrink(Beer)
    assertEquals(Seq((Beer.id, Beer.price)), asked)
  }

  @Test def aRefusalThePlayerCanMendIsSaid(): Unit = {
    inTheTavern(gold = 100)
    def refused(why: Byte): Gold.Notice = {
      c.goldNotice = null
      t.receive(GoldPacket.drinkRefused(nextSeq(), t.id, Beer.id, why))
      c.goldNotice
    }
    assertEquals(Gold.Poor, refused(ShopRefusal.POOR).kind)
    assertEquals("Old Garrick won’t pour you another: you’ve had enough", refused(ShopRefusal.HAD_ENOUGH).text)
    assertEquals("Too far from the barkeep", refused(ShopRefusal.TOO_FAR).text)
    assertEquals(Gold.PriceChanged, refused(ShopRefusal.PRICE).kind)
    assertNull("dead: nothing to mend", refused(ShopRefusal.DEAD))
    assertNull("a drink no tavern pours: nothing to mend", refused(ShopRefusal.NOT_SOLD))
    // Someone else's refusal is nothing of ours
    c.goldNotice = null
    t.receive(GoldPacket.drinkRefused(nextSeq(), UUID.randomUUID(), Beer.id, ShopRefusal.POOR))
    assertNull(c.goldNotice)
  }

  @Test def nothingIsPouredByAnyoneWhoKeepsNoTavern(): Unit = {
    inTheTavern(gold = 100, x = 40, y = 42)
    assertNull(c.barkeepInReach)
    assertFalse("no barkeep to ask", c.orderDrink(Beer))
    assertTrue(asked.isEmpty)
    // F by the shopkeeper is their goods, not a barkeep's drinks
    press(GLFW_KEY_F)
    assertTrue(panel.isShop)
    assertFalse(panel.isTavern)
  }

  @Test def ourDeathSobersUsAndAGateDoesNot(): Unit = {
    inTheTavern(gold = 100)
    t.receive(GoldPacket.drankPurse(nextSeq(), t.id, 90, Beer.price, Beer.id, Kx, Ky, (2 * Tavern.MsPerDrink).toInt))
    updateAbout(t.id, Tavern.Drunk)
    assertEquals(Tavern.Drunk, c.drunkLevel)
    // A death: sober at once, with nothing to ease out of, and what we drank forgotten
    t.receive(new PlayerUpdatePacket(nextSeq(), t.id, Packet.getCurrentTimestamp, new Position(Kx, Ky + 2), 0xFF00AA00,
      0, 0, 0, CharacterId.Wizard.id, 0, 0, Tavern.flagsOf(Tavern.Drunk)))
    assertTrue(c.getIsDead)
    assertEquals(Tavern.Sober, c.drunkLevel)
    assertEquals(0f, c.drunk.intensity(System.currentTimeMillis()), 0f)
    assertEquals(0L, c.drunkUntil)
    assertEquals(0, c.drinksInUs(System.currentTimeMillis()))
  }

  @Test def aNewMatchStartsSober(): Unit = {
    inTheTavern(gold = 100)
    updateAbout(t.id, Tavern.Smashed)
    c.drunk.drankAt = System.currentTimeMillis()
    assertEquals(Tavern.Smashed, c.drunkLevel)
    t.startMatch(spawn = (Kx, Ky + 2))
    assertEquals(Tavern.Sober, c.drunkLevel)
    assertEquals(0L, c.drunk.drankAt)
  }
}
