package com.gridgame.common.model

sealed trait ItemType {
  def id: Byte
  def name: String
  def colorRGB: Int // ARGB color for rendering
  /** What it does, in a line: a shop's card says it beside the item (design/mmo.md, *Shops*). */
  def description: String
}

object ItemType {
  case object Gem extends ItemType {
    val id: Byte = 1
    val name = "Gem"
    val colorRGB = 0xFF00BCD4 // Cyan
    val description = "Three shots at once, twice as fast, for five seconds"
  }

  case object Heart extends ItemType {
    val id: Byte = 2
    val name = "Heart"
    val colorRGB = 0xFFE91E63 // Pink
    val description = "Heals you to full health"
  }

  case object Star extends ItemType {
    val id: Byte = 3
    val name = "Star"
    val colorRGB = 0xFFFFEB3B // Yellow
    val description = "Jumps you to where you aim"
  }

  case object Shield extends ItemType {
    val id: Byte = 4
    val name = "Shield"
    val colorRGB = 0xFF9C27B0 // Purple
    val description = "Nothing can hurt you for five seconds"
  }

  case object Fence extends ItemType {
    val id: Byte = 5
    val name = "Fence"
    val colorRGB = 0xFFA1887F // Light brown
    val description = "A fence three cells wide where you aim"
  }

  /** Life steal (design/combat.md, *Item Types*): every point of damage dealt heals whoever dealt it, for
    * `Constants.LIFESTEAL_DURATION_MS`. */
  case object BloodDrop extends ItemType {
    val id: Byte = 6
    val name = "Blood Drop"
    val colorRGB = 0xFFC62834 // Crimson
    val description = "Heals you by the damage you deal, for five seconds"
  }

  /** A heal round its user: them and everyone on their side within `Constants.CROSS_HEAL_RADIUS`, their
    * traveller and their hirelings among them, each a share of their own health. */
  case object Cross extends ItemType {
    val id: Byte = 7
    val name = "Cross"
    val colorRGB = 0xFF5FD38A // Healing green
    val description = "Heals you and your side near you by half their health"
  }

  /** An arrow loosed in a straight line where its user aims (ProjectileType.ITEM_ARROW). */
  case object Arrow extends ItemType {
    val id: Byte = 8
    val name = "Arrow"
    val colorRGB = 0xFFFF7A45 // Its fletching's orange
    val description = "Looses a heavy arrow in a straight line where you aim"
  }

  val all: Seq[ItemType] = Seq(Gem, Heart, Star, Shield, Fence, BloodDrop, Cross, Arrow)
  val spawnable: Seq[ItemType] = Seq(Heart, Star, Gem, Shield, Fence, BloodDrop, Cross, Arrow)

  def fromId(id: Byte): ItemType = all.find(_.id == id).getOrElse(Heart)
}
