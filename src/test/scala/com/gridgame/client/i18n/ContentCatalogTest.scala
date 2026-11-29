package com.gridgame.client.i18n

import com.google.gson.JsonParser
import com.gridgame.common.model.{CharacterDef, ItemType, NpcDef, QuestDef, Tavern}
import org.junit.Assert._
import org.junit.Test

import java.io.InputStreamReader
import java.nio.charset.StandardCharsets
import scala.jdk.CollectionConverters._

/**
 * The roster's English text lives in two places: CharacterDef, which the server and the
 * gameplay code read, and the English message catalog, which is what the player actually sees
 * (I18n.tOr prefers the catalog and only falls back to CharacterDef when a key is missing).
 *
 * So renaming an ability in CharacterDef alone leaves the old name on every screen, silently.
 * This ties the two together: the catalog's char.* entries must be word for word what
 * CharacterDef says, and every character must have all six of them.
 *
 * Regenerate the entries with:
 *   bazel run //src/main/scala/com/gridgame/tools:gencontent 2>/dev/null
 */
class ContentCatalogTest {
  private val english: Map[String, String] = {
    val in = getClass.getResourceAsStream("/i18n/messages_en.json")
    assertNotNull("the English catalog", in)
    try JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject
      .entrySet().asScala.map(e => e.getKey -> e.getValue.getAsString).toMap
    finally in.close()
  }

  /** Every char.* key the roster should produce, and the English text it should carry. */
  private val expected: Map[String, String] = CharacterDef.all.flatMap { d =>
    val id = d.id.id
    Seq(
      s"char.$id.name" -> d.displayName,
      s"char.$id.desc" -> d.description,
      s"char.$id.q.name" -> d.qAbility.name,
      s"char.$id.q.desc" -> d.qAbility.description,
      s"char.$id.e.name" -> d.eAbility.name,
      s"char.$id.e.desc" -> d.eAbility.description
    )
  }.toMap ++
    // A mob of the MMO's world has a name and no more: nothing else of one is ever shown
    CharacterDef.mobs.map(d => s"char.${d.id.id & 0xFF}.name" -> d.displayName)

  @Test def everyCharacterAndAbilityHasItsEntries(): Unit = {
    assertEquals("six keys per character, and a name for each mob", CharacterDef.all.size * 6 + CharacterDef.mobs.size, expected.size)
    val missing = expected.keys.filterNot(english.contains).toSeq.sorted
    assertTrue(s"not in the catalog: ${missing.take(12).mkString(", ")}", missing.isEmpty)
  }

  @Test def theCatalogSaysWhatTheRosterSays(): Unit = {
    // A rename in CharacterDef that stops here shows the old text in game, since the catalog wins
    for ((key, text) <- expected.toSeq.sortBy(_._1)) {
      english.get(key).foreach(shown => assertEquals(key, text, shown))
    }
  }

  /** The MMO's people and their quests (design/mmo.md, *Quests*): a name and what they are (and a
    * shopkeeper's word as their card comes up: *Shops*), and a quest's name and what its giver says of it at
    * each stage (an escort's traveller says nothing under way, walking with whoever has them, and has no
    * thanks: they are home, and gone: *Escorts*). */
  private val questText: Map[String, String] =
    NpcDef.all.flatMap(n => Seq(s"npc.${n.id}.name" -> n.name, s"npc.${n.id}.role" -> n.role)).toMap ++
      NpcDef.all.filter(_.greeting != null).map(n => s"npc.${n.id}.greeting" -> n.greeting) ++
      QuestDef.all.flatMap(q => Seq(s"quest.${q.id}.title" -> q.title, s"quest.${q.id}.offer" -> q.offer,
        s"quest.${q.id}.ready" -> q.ready) ++
        (if (q.isEscort) Nil else Seq(s"quest.${q.id}.underway" -> q.underway, s"quest.${q.id}.thanks" -> q.thanks)))

  @Test def everyQuestGiverAndQuestHasItsEntriesAndTheySayWhatTheGameSays(): Unit = {
    val escorts = QuestDef.all.count(_.isEscort)
    assertTrue("there are escorts", escorts > 0)
    assertTrue("none says anything under way, nor thanks", QuestDef.all.filter(_.isEscort).forall(q => q.underway == null && q.thanks == null))
    val greetings = NpcDef.all.count(_.greeting != null)
    assertEquals("every shopkeeper and barkeep says a word, and nobody else", NpcDef.keepers.size, greetings)
    assertEquals(NpcDef.all.size * 2 + greetings + QuestDef.Count * 5 - escorts * 2, questText.size)
    for ((key, text) <- questText.toSeq.sortBy(_._1)) assertEquals(key, Some(text), english.get(key))
    val stale = english.keys.filter(k => k.startsWith("npc.") || k.startsWith("quest.")).filterNot(questText.contains).toSeq.sorted
    assertTrue(s"no longer in the game: ${stale.mkString(", ")}", stale.isEmpty)
  }

  @Test def everyLanguageHasEveryQuestGiverAndQuest(): Unit = {
    // A quest half in English is worse than one all in English: every language has all of it or none
    for (lang <- Messages.supported if lang.tag != "en") {
      val in = getClass.getResourceAsStream(s"/i18n/messages_${lang.tag}.json")
      val catalog = try JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject
        .entrySet().asScala.map(e => e.getKey -> e.getValue.getAsString).toMap finally in.close()
      val missing = questText.keys.filterNot(catalog.contains).toSeq.sorted
      assertTrue(s"${lang.tag} has no ${missing.take(8).mkString(", ")}", missing.isEmpty)
      for (key <- questText.keys) assertTrue(s"${lang.tag}: $key says something", catalog(key).trim.nonEmpty)
    }
  }

  /** The items: a name each, and what each does, which a shop's card says beside it (design/mmo.md,
    * *Shops*): in English as the model says, and in every language. */
  private val itemText: Map[String, String] =
    ItemType.all.flatMap(t => Seq(s"item.${t.id}" -> t.name, s"item.${t.id}.desc" -> t.description)).toMap

  @Test def everyItemHasItsNameAndWhatItDoesInEveryLanguage(): Unit = {
    for ((key, text) <- itemText.toSeq.sortBy(_._1)) assertEquals(key, Some(text), english.get(key))
    val stale = english.keys.filter(_.startsWith("item.")).filterNot(itemText.contains).toSeq.sorted
    assertTrue(s"no longer in the game: ${stale.mkString(", ")}", stale.isEmpty)
    for (lang <- Messages.supported if lang.tag != "en") {
      val in = getClass.getResourceAsStream(s"/i18n/messages_${lang.tag}.json")
      val catalog = try JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject
        .entrySet().asScala.map(e => e.getKey -> e.getValue.getAsString).toMap finally in.close()
      for (key <- itemText.keys) assertTrue(s"${lang.tag} says nothing for $key", catalog.get(key).exists(_.trim.nonEmpty))
    }
  }

  /** What a tavern pours: a name each, and what its row on the barkeep's card says of it (design/mmo.md,
    * *Taverns*): in English as the model says, and in every language. */
  private val drinkText: Map[String, String] =
    Tavern.Drinks.flatMap(d => Seq(s"drink.${d.id}.name" -> d.name, s"drink.${d.id}.desc" -> d.desc)).toMap

  @Test def everyDrinkHasItsNameAndWhatItIsInEveryLanguage(): Unit = {
    for ((key, text) <- drinkText.toSeq.sortBy(_._1)) assertEquals(key, Some(text), english.get(key))
    val stale = english.keys.filter(_.startsWith("drink.")).filterNot(drinkText.contains).toSeq.sorted
    assertTrue(s"no longer in the game: ${stale.mkString(", ")}", stale.isEmpty)
    for (lang <- Messages.supported if lang.tag != "en") {
      val in = getClass.getResourceAsStream(s"/i18n/messages_${lang.tag}.json")
      val catalog = try JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject
        .entrySet().asScala.map(e => e.getKey -> e.getValue.getAsString).toMap finally in.close()
      for (key <- drinkText.keys) assertTrue(s"${lang.tag} says nothing for $key", catalog.get(key).exists(_.trim.nonEmpty))
    }
  }

  @Test def theCatalogHasNoCharacterEntriesTheRosterDoesNot(): Unit = {
    // A leftover from a character that was renumbered or removed: it would translate nothing
    val stale = english.keys.filter(_.startsWith("char.")).filterNot(expected.contains).toSeq.sorted
    assertTrue(s"no longer in the roster: ${stale.take(12).mkString(", ")}", stale.isEmpty)
  }
}
