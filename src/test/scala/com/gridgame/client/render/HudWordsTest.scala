package com.gridgame.client.render

import com.gridgame.client.game.{ArenaShown, Gold, Pits, Quests, ZoneChange}
import com.gridgame.client.i18n.Messages
import com.gridgame.client.render.hud.RegionPainter
import com.gridgame.common.model.{Arena, ItemType, Pet, QuestDef, Tavern, WaveWord}
import com.gridgame.common.protocol.{ArenaPacket, CrossingWord}
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import scala.collection.mutable

/**
 * Every notice the MMO's HUD says, in every language the game speaks: what is said of the chest, a shop, a tavern, a
 * hire and a party (client/game `Gold.Notice`, each kind), of the pit's book (`Pits.Notice`, each word, and every
 * refusal, kind of bout and rung of the ladder), of our quests and escorts (`Quests.Notice`, each kind for each quest it
 * can be of), of a refused crossing (`ZoneChange.Notice`) and the waves of an adventure's hall (`RegionPainter.waveText`):
 * each in the catalog of the language it is said in (`Messages.onMissing` hears any key one hasn't; a miss shows the
 * English to a player who chose another language), each saying something, with every placeholder filled. And the
 * waves' pill says what design/mmo.md, *Adventures*, has it say.
 */
class HudWordsTest {
  Messages.init()

  /** Every word said in `tag`, made by `say`: the keys its catalog hasn't, and the words. */
  private def inEvery(say: => Seq[(String, String)]): Unit = for (lang <- Messages.supported) {
    Messages.useForThisRun(lang.tag)
    val missing = mutable.LinkedHashSet[String]()
    Messages.onMissing = key => missing.synchronized(missing += key)
    val said = try say finally Messages.onMissing = null
    assertTrue(s"${lang.tag}: not in its catalog: ${missing.mkString(" | ")}", missing.isEmpty)
    for ((what, words) <- said) {
      assertTrue(s"${lang.tag}: $what says nothing", words != null && words.trim.nonEmpty)
      assertFalse(s"${lang.tag}: $what left a placeholder: $words", words.matches(".*\\{\\d+\\}.*"))
    }
  }

  @Test def everyNoticeOfTheGoldAShopATavernAHireAndAPartyIsInEveryLanguage(): Unit = inEvery {
    val kinds = (Gold.Opened to Gold.PetLetGo).map(_.toByte)
    kinds.flatMap { k =>
      Seq(
        s"gold notice $k with a name" -> new Gold.Notice(k, 250, "Bob", 0L, ItemType.Shield, null).text,
        s"gold notice $k with nobody's" -> new Gold.Notice(k, 250, null, 0L, ItemType.Heart, null).text,
        s"gold notice $k of a drink" -> new Gold.Notice(k, 5, "Old Tom", 0L, null, Tavern.Drinks.head).text)
    }
  }

  @Test def everyPetAndThePetCardsWordsAreInEveryLanguage(): Unit = inEvery {
    // (design/mmo.md, *Pets*: what a shop's pet card says, and each pet's name and what its row says of it)
    val card = Seq("Pets", "Adopt", "Let go", "Press again", "Goods", "An empty place", "Each town’s shop has its own", "Close")
      .map(k => s"the pet card's '$k'" -> Messages.t(k)) :+ ("your pets" -> Messages.t("YOUR PETS {0}/{1}", "2", "3"))
    val pets = Pet.all.flatMap(p => Seq(s"pet ${p.key}" -> com.gridgame.client.i18n.I18n.petName(p),
      s"pet ${p.key}'s row" -> com.gridgame.client.i18n.I18n.petDesc(p)))
    // (a pet's words are content, looked up with the English to fall back on: `tOr` tells the ear of a miss too)
    card ++ pets
  }

  @Test def everyWordOfThePitsBookEveryRefusalKindAndOddsIsInEveryLanguage(): Unit = inEvery {
    val shown = new ArenaShown(Arena.Betting, Arena.Duel, -1, 0, 0L, 1, false,
      IndexedSeq(new ArenaShown.Seat(new UUID(1, 1), 0, 0, 3.toByte, ArenaPacket.Challenger, "Bob"),
        new ArenaShown.Seat(new UUID(2, 2), 1, 1, 4.toByte, 0, "Cat")), IndexedSeq.empty, IndexedSeq.empty)
    val teams = new ArenaShown(Arena.Betting, Arena.Teams, -1, 0, 0L, 1, false, IndexedSeq.empty, IndexedSeq.empty,
      IndexedSeq.empty)
    val words = (Arena.Word.Offered to Arena.Word.Even).flatMap { w =>
      Seq(s"pit word $w" -> new Pits.Notice(w, 0, 1, Arena.Evens, 120, 60, "Bob", 0L).text(shown),
        s"pit word $w, three a side" -> new Pits.Notice(w, 0, 0, Arena.Evens, 120, 60, "Blue", 0L).text(teams))
    }
    val refusals = (Arena.Refusal.NotHere to Arena.Refusal.NoKind).map { why =>
      s"pit refusal $why" -> new Pits.Notice(Arena.Word.Refused, why, 0, 0, 0, 0, "", 0L).text(shown)
    }
    val kinds = Seq(Arena.Duel, Arena.Teams, Arena.Brawl).map(k => s"kind $k" -> Pits.kindText(k))
    val odds = Arena.Ladder.indices.map(o => s"odds $o" -> Pits.oddsText(o))
    words ++ refusals ++ kinds ++ odds :+ ("Blue" -> teams.sideName(0)) :+ ("Red" -> teams.sideName(1))
  }

  @Test def everyNoticeOfOurQuestsAndEscortsAndARefusedCrossingIsInEveryLanguage(): Unit = inEvery {
    val quests = QuestDef.all.flatMap { q =>
      val kinds = if (q.isEscort) Seq(Quests.EscortWith, Quests.EscortLost, Quests.EscortHome, Quests.Escorting, Quests.Taken)
                  else Seq(Quests.Accepted, Quests.Ready, Quests.Completed, Quests.Abandoned, Quests.TooFar, Quests.NotReady)
      kinds.map(k => s"quest ${q.id} notice $k" -> new Quests.Notice(k, q, 0L).text)
    }
    val crossings = Seq(CrossingWord.IN_A_FIGHT, CrossingWord.FULL, CrossingWord.NO_ROOM, CrossingWord.TO_THE_HUB)
      .map(w => s"crossing $w" -> new ZoneChange.Notice(w, "wildwood", 0L).text)
    quests ++ crossings
  }

  @Test def theWavesPillSaysHowAnAdventuresWavesStandInEveryLanguage(): Unit = {
    inEvery((0 to 3).map(w => s"waves $w" -> RegionPainter.waveText(w, 3, 10, 6)))
    Messages.useForThisRun("en")
    assertEquals("Wave 4 in 6s", RegionPainter.waveText(WaveWord.COMING, 4, 0, 6))
    assertEquals("Wave 3: 10 left", RegionPainter.waveText(WaveWord.UNDER_WAY, 3, 10, 0))
    assertEquals("Wave 2 cleared: the next in 8s", RegionPainter.waveText(WaveWord.CLEARED, 2, 0, 8))
    assertEquals("Your party fell: the waves begin again in 9s", RegionPainter.waveText(WaveWord.FALLEN, 1, 0, 9))
  }

  @Test def aKeyNoCatalogHasIsHeard(): Unit = {
    // The ear itself: a word nobody wrote down is heard, in English too, and still said as its key
    Messages.useForThisRun("en")
    val heard = mutable.Buffer[String]()
    Messages.onMissing = k => heard += k
    try {
      assertEquals("No catalog has this", Messages.t("No catalog has this"))
      assertEquals("the default", Messages.tOr("no.such.key", "the default"))
      Messages.t("Not enough gold")
    } finally Messages.onMissing = null
    assertEquals(Seq("No catalog has this", "no.such.key"), heard.toSeq)
  }
}
