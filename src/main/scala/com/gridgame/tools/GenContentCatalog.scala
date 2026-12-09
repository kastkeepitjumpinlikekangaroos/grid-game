package com.gridgame.tools

import com.google.gson.{GsonBuilder, JsonObject}
import com.gridgame.common.model.{CharacterDef, ItemType, NpcDef, Pet, QuestDef, Tavern}

/**
 * Dev tool: emits the English i18n catalog entries for shared game content
 * (character names/descriptions, ability names/descriptions, the mobs' names, item names and what
 * each does, what a tavern pours, the MMO's people and what each says of their quest, or as their shop's or
 * their tavern's card comes up) as a flat JSON object on stdout, keyed to match [[com.gridgame.client.i18n.I18n]].
 *
 * Run:  bazel run //src/main/scala/com/gridgame/tools:gencontent 2>/dev/null
 *
 * The output is the authoritative English source that the zh_CN / ko catalogs
 * are translated from; regenerate whenever CharacterDef changes.
 */
object GenContentCatalog {
  def main(args: Array[String]): Unit = {
    val obj = new JsonObject()
    CharacterDef.all.foreach { d =>
      val id = d.id.id
      obj.addProperty(s"char.$id.name", d.displayName)
      obj.addProperty(s"char.$id.desc", d.description)
      obj.addProperty(s"char.$id.q.name", d.qAbility.name)
      obj.addProperty(s"char.$id.q.desc", d.qAbility.description)
      obj.addProperty(s"char.$id.e.name", d.eAbility.name)
      obj.addProperty(s"char.$id.e.desc", d.eAbility.description)
    }
    // The MMO's mobs: a name each, which is all of one that is ever shown (over its head, in the
    // kill feed when it kills someone); it has no abilities to name. By its id as a number from 0
    // to 255, as I18n looks it up: past 127 a mob's id is a negative byte
    CharacterDef.mobs.foreach(d => obj.addProperty(s"char.${d.id.id & 0xFF}.name", d.displayName))
    ItemType.all.foreach { t =>
      obj.addProperty(s"item.${t.id}", t.name)
      // What each does, in a line: a shop's card says it (design/mmo.md, *Shops*)
      obj.addProperty(s"item.${t.id}.desc", t.description)
    }
    // What a tavern pours, and what its row on the barkeep's card says of it (design/mmo.md, *Taverns*)
    Tavern.Drinks.foreach { d =>
      obj.addProperty(s"drink.${d.id}.name", d.name)
      obj.addProperty(s"drink.${d.id}.desc", d.desc)
    }
    // The pets a town's shop sells, and what each one's row on its card says of it (design/mmo.md, *Pets*)
    Pet.all.foreach { p =>
      obj.addProperty(s"pet.${p.id}.name", p.name)
      obj.addProperty(s"pet.${p.id}.desc", p.desc)
    }
    // The MMO's people and their quests (design/mmo.md, *Quests*), and its shopkeepers (*Shops*) and barkeeps
    // (*Taverns*), who say a word as their card comes up
    NpcDef.all.foreach { n =>
      obj.addProperty(s"npc.${n.id}.name", n.name)
      obj.addProperty(s"npc.${n.id}.role", n.role)
      if (n.greeting != null) obj.addProperty(s"npc.${n.id}.greeting", n.greeting)
    }
    QuestDef.all.foreach { q =>
      obj.addProperty(s"quest.${q.id}.title", q.title)
      obj.addProperty(s"quest.${q.id}.offer", q.offer)
      // (An escort says nothing under way, its traveller walking with whoever has it and standing nowhere
      // to be talked to, and has no thanks: they are home, and gone: design/mmo.md, *Escorts*)
      if (q.underway != null) obj.addProperty(s"quest.${q.id}.underway", q.underway)
      obj.addProperty(s"quest.${q.id}.ready", q.ready)
      if (q.thanks != null) obj.addProperty(s"quest.${q.id}.thanks", q.thanks)
    }
    val gson = new GsonBuilder().setPrettyPrinting().disableHtmlEscaping().create()
    println(gson.toJson(obj))
  }
}
