package com.gridgame.client.i18n

import com.gridgame.common.model.{AbilityDef, CharacterDef, Drink, ItemType, NpcDef, PetDef, QuestDef}

/**
 * Resolves translated display text for shared game-content models
 * ([[CharacterDef]], [[AbilityDef]], [[ItemType]]) that live in `common` and
 * still hold their English text.
 *
 * Keys are derived from stable numeric ids so the English strings baked into the
 * models remain the authoritative fallback (and the source the English catalog
 * is generated from). Server code is unaffected — this is purely client display.
 *
 * Key scheme:
 *   char.<charId>.name / .desc
 *   char.<charId>.q.name / .q.desc / .e.name / .e.desc
 *   item.<itemId>, item.<itemId>.desc
 *   drink.<drinkId>.name / .desc
 *   npc.<npcId>.name / .role / .greeting
 *   quest.<questId>.title / .offer / .underway / .ready / .thanks
 */
object I18n {

  // By the id as a number from 0 to 255: a mob's can be past 127 (a negative byte)
  def characterName(d: CharacterDef): String = Messages.tOr(s"char.${d.id.id & 0xFF}.name", d.displayName)

  def characterDesc(d: CharacterDef): String = Messages.tOr(s"char.${d.id.id}.desc", d.description)

  def abilityName(charId: Byte, slot: String, a: AbilityDef): String =
    Messages.tOr(s"char.$charId.$slot.name", a.name)

  def abilityDesc(charId: Byte, slot: String, a: AbilityDef): String =
    Messages.tOr(s"char.$charId.$slot.desc", a.description)

  def qName(d: CharacterDef): String = abilityName(d.id.id, "q", d.qAbility)
  def qDesc(d: CharacterDef): String = abilityDesc(d.id.id, "q", d.qAbility)
  def eName(d: CharacterDef): String = abilityName(d.id.id, "e", d.eAbility)
  def eDesc(d: CharacterDef): String = abilityDesc(d.id.id, "e", d.eAbility)

  def itemName(t: ItemType): String = Messages.tOr(s"item.${t.id}", t.name)
  def itemDesc(t: ItemType): String = Messages.tOr(s"item.${t.id}.desc", t.description)

  // What a tavern pours (design/mmo.md, *Taverns*)
  def drinkName(d: Drink): String = Messages.tOr(s"drink.${d.id}.name", d.name)
  def drinkDesc(d: Drink): String = Messages.tOr(s"drink.${d.id}.desc", d.desc)

  // The pets a town's shop sells (design/mmo.md, *Pets*)
  def petName(p: PetDef): String = Messages.tOr(s"pet.${p.id}.name", p.name)
  def petDesc(p: PetDef): String = Messages.tOr(s"pet.${p.id}.desc", p.desc)

  // The MMO's people and their quests (design/mmo.md, *Quests*)
  def npcName(n: NpcDef): String = Messages.tOr(s"npc.${n.id}.name", n.name)
  def npcRole(n: NpcDef): String = Messages.tOr(s"npc.${n.id}.role", n.role)
  /** What a shopkeeper or a barkeep says as their card comes up (design/mmo.md, *Shops*, *Taverns*); "" for anyone
    * who says nothing. */
  def npcGreeting(n: NpcDef): String = if (n.greeting == null) "" else Messages.tOr(s"npc.${n.id}.greeting", n.greeting)
  def questTitle(q: QuestDef): String = Messages.tOr(s"quest.${q.id}.title", q.title)
  def questOffer(q: QuestDef): String = Messages.tOr(s"quest.${q.id}.offer", q.offer)
  def questUnderway(q: QuestDef): String = Messages.tOr(s"quest.${q.id}.underway", q.underway)
  def questReady(q: QuestDef): String = Messages.tOr(s"quest.${q.id}.ready", q.ready)
  def questThanks(q: QuestDef): String = Messages.tOr(s"quest.${q.id}.thanks", q.thanks)
}
