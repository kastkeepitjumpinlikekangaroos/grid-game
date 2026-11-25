package com.gridgame.common.model

import com.gridgame.common.model.roster.Roster

/**
 * One character: its abilities, its primary attack, its role and the numbers that come with it.
 * The characters themselves are in `roster/`, a file per category; this is where they are looked
 * up.
 */
case class CharacterDef(
    id: CharacterId,
    displayName: String,
    description: String,
    spriteSheet: String,
    qAbility: AbilityDef,
    eAbility: AbilityDef,
    primaryProjectileType: Byte,
    // Melee, skirmisher or ranged (CombatRole): the band the character's health sits in and the
    // pace they walk at. Named on every character rather than read off the primary's range.
    role: CombatRole,
    // Within the role's band: 60-80 ranged, 105-150 melee and skirmishers
    maxHealth: Int,
    // Multiplier on the base walking rate of 20 cells a second (Movement): the role's pace,
    // CombatRole.speed, which for ranged characters is the base rate itself
    moveSpeed: Float = 1.0f,
    // What makes it a mob of the MMO's world, if it is one (MobTraits; roster/Mobs.scala): null for
    // every character a player picks. A mob's health and pace are its own, outside its role's band
    mob: MobTraits = null
) {
  /** Is this a mob of the MMO's world, which nobody plays? */
  def isMob: Boolean = mob != null
}

object CharacterDef {
  // Every projectile definition is registered here, so once this object is initialized every lookup
  // finds them all; ProjectileDef.get makes sure it is. The variants copy their base's numbers from
  // the registry, so they come second.
  ProjectileDef.register(Roster.projectiles: _*)
  ProjectileDef.register(Roster.variants(ProjectileDef.get): _*)

  /** Every character a player can pick, in id order. */
  val all: Seq[CharacterDef] = Roster.characters

  /** The MMO's mobs, in id order (design/mmo.md, *Mobs*): characters nobody picks. `get` serves them
    * by id as it does the roster's, since a mob is drawn, struck and killed as a character is; `all`
    * and `isValid`, which say what a player may be, leave them out. */
  val mobs: Seq[CharacterDef] = Roster.mobs

  private val byId: Map[Byte, CharacterDef] = (all ++ mobs).map(d => d.id.id -> d).toMap

  // Which ids are mobs', by the id as an unsigned byte
  private val mobIds: Array[Boolean] = {
    val a = new Array[Boolean](256)
    mobs.foreach(d => a(d.id.id & 0xFF) = true)
    a
  }

  // What `get` answers for an id that isn't a character's
  private val fallback: CharacterDef = byId(CharacterId.DEFAULT.id)

  /** Does nothing but make sure this object, and with it every ProjectileDef, is initialized. */
  private[model] def ensureRegistered(): Unit = ()

  def get(id: CharacterId): CharacterDef = byId.getOrElse(id.id, fallback)

  def get(id: Byte): CharacterDef = byId.getOrElse(id, fallback)

  /** Is this the id of a character a player can pick? Never a mob's: this is what the server holds
    * a client's pick to. (`get` falls back to the Spaceman for an id that is nobody's.) */
  def isValid(id: Byte): Boolean = byId.contains(id) && !mobIds(id & 0xFF)

  /** Is this the id of a mob? Allocates nothing. */
  def isMob(id: Byte): Boolean = mobIds(id & 0xFF)

  /** Is this the id of anyone a match can have in it, a character or a mob: someone with a name, a
    * sheet and attacks of their own? */
  def isKnown(id: Byte): Boolean = byId.contains(id)

  /** The mob a map names (a [[Camp]]'s `mob`: its CharacterId's name, whatever its case), or null. */
  def mobNamed(name: String): CharacterDef =
    if (name == null) null else mobs.find(_.id.name.equalsIgnoreCase(name)).orNull
}
