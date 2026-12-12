package com.gridgame.common.model

import com.gridgame.common.Constants

/**
 * Gold, the money of the MMO's world (design/mmo.md, *Gold*): what a mob drops as it dies, what a
 * quest pays as it is handed in, and what the zone's chest holds. For now it is only gathered: a
 * player's purse is a number their zone's server keeps (server/game `Gold`), carried through a gate
 * and lost with the visit, and there is nothing to spend it on. What a mob drops lies on the ground
 * where it fell, for whoever walks over it first, and whoever dies drops all they carry the same
 * way: gold is fought over.
 *
 * What each thing is worth is worked out here from how hard it is, so a mob made tougher or a quest
 * made longer pays more without anyone remembering to say so, and both ends agree on it: the server
 * pays it, and the client says what a quest will pay before it is taken.
 */
object Gold {
  /** A mob drops a coin for every this much of its health... */
  val HealthACoin: Float = 10f
  /** ...and one for every this much its blow does: what it is to stand in front of. */
  val DamageACoin: Float = 5f
  /** A quest pays what all its kills dropped, times this, to the nearest [[QuestRound]]. */
  val QuestShare: Float = 1f
  val QuestRound: Int = 10

  /** The most a purse holds: what is earned past it is lost. */
  val Most: Int = 999999999

  /** How near gold lying on the ground a player comes to take it, in cells: as near as an item. */
  val PickupCells: Int = Constants.ITEM_PICKUP_RADIUS

  /** How long gold lies before anyone can take it: it is seen to fall first, and whoever stood on
    * the mob as it died has it no sooner than someone a step away. */
  val SettleMs: Long = 400L

  /** How long gold lies before it is gone: long enough for whoever dropped it by dying to come back
    * from the region for it, and for someone else to get there first. */
  val LiesMs: Long = 60000L

  /** How many piles lie in a zone at the most: one more, and the one that has lain longest goes. */
  val MostPiles: Int = 300

  private def worthOf(mob: CharacterDef): Int = {
    val blow = ProjectileDef.get(mob.primaryProjectileType)
    Math.max(1, Math.round(mob.maxHealth / HealthACoin + blow.damage / DamageACoin))
  }

  // What each mob drops, by its character id as an unsigned byte: asked at every mob's death
  private val byMob: Array[Int] = {
    val a = new Array[Int](256)
    CharacterDef.mobs.foreach(m => a(m.id.id & 0xFF) = worthOf(m))
    a
  }

  /**
   * What a mob drops when it is killed: more the harder it is to kill, by its health, and the
   * harder it hits. Nothing for a character that is no mob. Allocates nothing.
   */
  def droppedBy(mobCharacter: Byte): Int = byMob(mobCharacter & 0xFF)

  def droppedBy(mob: CharacterDef): Int = if (mob == null) 0 else droppedBy(mob.id.id)

  /**
   * What a quest pays when it is handed in: more the harder it was, which for a quest to kill so
   * many of a mob is how many and what each is worth. As much again as its kills dropped on the way.
   */
  def paidFor(mob: CharacterId, count: Int): Int = {
    val all = droppedBy(mob.id).toLong * Math.max(0, count) * QuestShare
    (Math.round(all / QuestRound) * QuestRound).toInt
  }

  /** An escort pays this for every gate between where its giver waits and home: what the minutes of the walk
    * would bring in questing (a gate is some three minutes from town to town in zones 2,880 cells across, and
    * the seventy quests come to about a hundred gold a minute, their pay and what their kills drop together).
    * It was 200 while a zone was 720 across and a gate under a minute away. */
  val EscortGate: Int = 300

  /**
   * What an escort pays as its giver is brought home (design/mmo.md, *Escorts*): more the further
   * home is, by the gates between the zone they wait in and theirs ([[Escort.gatesBetween]]): a walk
   * through each zone between, and back for them from wherever they fall. Nothing for two zones that
   * are one, or none of the nine.
   */
  def paidForEscort(from: String, to: String): Int = Math.max(0, Escort.gatesBetween(from, to)) * EscortGate

  /** `purse` with `earned` more in it, and never more than a purse holds or less than it had. */
  def plus(purse: Int, earned: Int): Int =
    if (earned <= 0) purse else Math.min(Most.toLong, purse.toLong + earned).toInt
}
