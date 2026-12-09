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
 * The pets of the MMO's world as the client keeps them (design/mmo.md, *Pets*; client/game `Pets`), through the real
 * keyboard handler (headless), with the shop's card on the client's own log: the card's Pets turns it to the pets
 * the shop sells, Adopt asks the zone's server for its pet at its price and changes nothing here until it answers;
 * its PURSE that ADOPTED is our gold, said in a notice and heard as coins; its PETS is what follows us; without the gold,
 * a place, or at another town's shop nothing is asked and the HUD says why; Let go asks only on a second press; a
 * refusal the player can mend is said; everyone else's pets are theirs as said, forgotten with the zone, ours kept
 * through a gate and forgotten with the match.
 */
class GameClientPetTest {
  private val Keeper = NpcDef.keeperOf("citadel_shop")
  private val Kx = 11
  private val Ky = 4
  private val Corgi = Pet.soldIn("citadel")
  private val shop: WorldData = {
    val base = WorldData.createEmpty(60, 60)
    val title = WorldRegistry.mmoZoneTitle("citadel_shop")
    new WorldData(title, 60, 60, base.tiles, base.spawnPoints, "indoors",
      Seq(Region(title, "indoors", 30, 30, 40)), Nil, null, Nil, Seq(Npc(Keeper.key, Kx, Ky)))
  }
  private val t = new TestClient(shop)
  private val c = t.client
  private val panel = new QuestPanel(c.questLog)
  panel.onBuy = item => c.buyItem(item)
  panel.onAdopt = pet => c.adoptPet(pet)
  panel.onLetGo = place => c.letGoPet(place)
  private val keys = new GLKeyboardHandler(c, new MatchMenu(), panel)
  private var seq = 90000
  private val heard = mutable.Buffer[String]()
  AudioManager.heardBy = name => heard.synchronized(heard += name)

  @After def quiet(): Unit = AudioManager.heardBy = null

  private def nextSeq(): Int = { seq += 1; seq }

  /** In the world, in the shop, before its counter, with `gold`. */
  private def inTheShop(gold: Int): Unit = {
    c.joinMmo()
    t.lobby(LobbyAction.JOINED, lobbyId = 40, status = 1)
    t.startMatch(spawn = (Kx, Ky + 2))
    c.zoneHere = "citadel_shop"
    t.receive(GoldPacket.purse(nextSeq(), t.id, gold, 0, GoldSource.SYNC, Kx, Ky + 2))
    t.clearSent()
    heard.clear()
  }

  private def press(key: Int): Unit = keys.invoke(0L, key, 0, GLFW_PRESS, 0)
  private def asked: Seq[(Byte, Int)] = t.sent.collect { case g: GoldPacket if g.getAction == GoldAction.ADOPT => (g.getPet, g.getPrice) }
  private def letGos: Seq[Int] = t.sent.collect { case g: GoldPacket if g.getAction == GoldAction.LET_GO => g.getPlace }
  private def pets(of: UUID, places: Byte*): GoldPacket = told(of, PetChange.SYNC, 0, 0, places: _*)
  private def told(of: UUID, change: Byte, place: Int, pet: Byte, places: Byte*): GoldPacket =
    GoldPacket.pets(nextSeq(), of, Pet.pack(places.toArray), change, place, pet, Kx, Ky + 2)
  private def layPets(): Unit = panel.layoutPets(1280f, 720f, 2, 23f, 104f, c.ourPets)
  private def laidCard(): Unit = { panel.openPets(c.shopkeeperInReach); layPets() }

  @Test def theShopsPetsAskForItsPetAndNothingChangesUntilTheServerSays(): Unit = {
    inTheShop(gold = 900)
    press(GLFW_KEY_F)
    assertTrue(panel.isShop)
    panel.layoutShop(1280f, 720f, 2, 23f, 104f)
    // Up from the first row to its Pets, and F turns the card to them
    press(GLFW_KEY_DOWN); press(GLFW_KEY_UP)
    assertEquals(QuestPanel.Secondary, panel.focus)
    press(GLFW_KEY_F)
    assertTrue("its pets", panel.isPets)
    assertSame(Corgi, c.petForSale)
    layPets()
    press(GLFW_KEY_DOWN)
    press(GLFW_KEY_F)
    assertEquals(Seq((Corgi.id, Pet.Price)), asked)
    assertTrue("up for more", panel.isPets)
    assertEquals(900, c.gold)
    assertEquals(0, c.petCount)
    assertNull(c.goldNotice)
    // The server's word: the purse, said and heard, then the pets that follow us now
    t.receive(GoldPacket.adoptedPurse(nextSeq(), t.id, 400, Pet.Price, Corgi.id, Kx, Ky))
    assertEquals(400, c.gold)
    assertEquals(Gold.Adopted, c.goldNotice.kind)
    assertEquals("Adopted a Corgi Pup for 500 gold!", c.goldNotice.text)
    assertFalse(c.goldNotice.refusal)
    assertTrue(heard.contains("coins"))
    assertEquals("no gain rising", 0L, c.goldLog.heard)
    t.receive(told(t.id, PetChange.ADOPTED, 0, Corgi.id, Corgi.id, 0, 0))
    assertArrayEquals(Array[Byte](Corgi.id, 0, 0), c.ourPets)
    assertEquals(1, c.petCount)
    assertSame("seen adopted, for the renderer's joy", t.id, c.petAdopted.owner)
    assertEquals(0, c.petAdopted.place)
  }

  @Test def withoutTheGoldOrAPlaceOrAtAnotherTownsShopNothingIsAsked(): Unit = {
    inTheShop(gold = Pet.Price - 1)
    laidCard()
    assertFalse("no keeper of a shop: nothing to ask", { val far = new TestClient(shop); far.client.adoptPet(Corgi) })
    assertTrue(c.adoptPet(Corgi))
    assertTrue("a coin short", asked.isEmpty)
    assertEquals("Not enough gold: a pet costs 500", c.goldNotice.text)
    assertTrue(c.goldNotice.refusal)
    t.receive(GoldPacket.purse(nextSeq(), t.id, 5000, 0, GoldSource.SYNC, Kx, Ky + 2))
    t.receive(pets(t.id, 1, 1, 1))
    assertTrue(c.petsFull)
    c.adoptPet(Corgi)
    assertTrue("every place taken", asked.isEmpty)
    assertEquals("3 pets follow you already: let one go first", c.goldNotice.text)
    t.receive(pets(t.id, 1, 0, 1))
    c.adoptPet(Pet.soldIn("tundra"))
    assertTrue("the Tundra's pet isn't this shop's", asked.isEmpty)
    assertEquals("That pet is sold in another town", c.goldNotice.text)
    c.adoptPet(Corgi)
    assertEquals(Seq((Corgi.id, Pet.Price)), asked)
  }

  @Test def letGoAsksOnlyOnASecondPressAndTheServerSaysItsGone(): Unit = {
    inTheShop(gold = 100)
    t.receive(pets(t.id, 1, 13, 0))
    laidCard()
    // Down past Adopt to the first Let go, pressed twice
    press(GLFW_KEY_DOWN); press(GLFW_KEY_DOWN)
    assertEquals(QuestPanel.BuyBase + 1, panel.focus)
    press(GLFW_KEY_F)
    assertTrue("pressed once: nothing yet", letGos.isEmpty)
    press(GLFW_KEY_F)
    assertEquals(Seq(0), letGos)
    assertArrayEquals("nothing changes until the server says", Array[Byte](1, 13, 0), c.ourPets)
    t.receive(told(t.id, PetChange.LET_GO, 0, 1, 0, 13, 0))
    assertArrayEquals(Array[Byte](0, 13, 0), c.ourPets)
    assertEquals("Said goodbye to your Corgi Pup", c.goldNotice.text)
    // Nothing asked of a place with nobody in it
    assertFalse(c.letGoPet(0))
    assertFalse(c.letGoPet(Pet.MostAtOnce))
    assertEquals(Seq(0), letGos)
  }

  @Test def aRefusalThePlayerCanMendIsSaidAndOneThatIsntOursIsnt(): Unit = {
    inTheShop(gold = 900)
    def refused(why: Byte, who: UUID = t.id): String = {
      c.goldNotice = null
      t.receive(GoldPacket.adoptRefused(nextSeq(), who, Corgi.id, why))
      if (c.goldNotice == null) null else c.goldNotice.text
    }
    assertEquals("Not enough gold: a pet costs 500", refused(ShopRefusal.POOR))
    assertEquals("3 pets follow you already: let one go first", refused(ShopRefusal.PETS_FULL))
    assertEquals("Too far from the shopkeeper", refused(ShopRefusal.TOO_FAR))
    assertEquals("That pet is sold in another town", refused(ShopRefusal.NOT_SOLD))
    assertEquals("The prices have changed: have another look", refused(ShopRefusal.PRICE))
    assertNull("dead: nothing to mend", refused(ShopRefusal.DEAD))
    assertNull("someone else's", refused(ShopRefusal.POOR, UUID.randomUUID()))
  }

  @Test def everyoneElsesAreTheirsAsSaidAGateKeepsOursAndANewMatchForgetsAll(): Unit = {
    inTheShop(gold = 100)
    val bob = UUID.randomUUID()
    val ann = UUID.randomUUID()
    t.receive(pets(t.id, 1, 0, 0))
    t.receive(pets(bob, 5, 6, 0))
    t.receive(pets(ann, 0, 0, 12))
    assertArrayEquals(Array[Byte](5, 6, 0), c.petsOf(bob))
    assertArrayEquals(Array[Byte](0, 0, 12), c.petsOf(ann))
    assertArrayEquals("ours too, by our id", Array[Byte](1, 0, 0), c.petsOf(t.id))
    assertNull("nobody else's", c.petsOf(UUID.randomUUID()))
    // Someone else's adoption is seen (the renderer's joy), and none at all forgets them
    t.receive(told(bob, PetChange.ADOPTED, 2, 7, 5, 6, 7))
    assertArrayEquals(Array[Byte](5, 6, 7), c.petsOf(bob))
    assertEquals(bob, c.petAdopted.owner)
    assertEquals(2, c.petAdopted.place)
    t.receive(pets(ann))
    assertNull(c.petsOf(ann))
    // A gate: everyone else's forgotten at its cut, ours kept, the next zone saying them again
    t.receive(new GameEventPacket(nextSeq(), t.id, GameEvent.CROSSING, 40.toShort, 0, 0.toShort, 0.toShort, null, CrossingWord.GOING,
      0.toShort, 0.toShort, WorldRegistry.MmoAllZones.indexOf("citadel").toByte))
    assertNull(c.petsOf(bob))
    assertArrayEquals("ours kept through the cut", Array[Byte](1, 0, 0), c.ourPets)
    t.receive(pets(t.id, 1, 0, 0))
    assertArrayEquals(Array[Byte](1, 0, 0), c.ourPets)
    // A new match (the world gone into afresh, a lobby's): none of it
    t.lobby(LobbyAction.GAME_STARTING)
    assertEquals(0, c.petCount)
    assertNull(c.petsOf(t.id))
    assertTrue(c.othersWithPets.isEmpty)
  }
}
