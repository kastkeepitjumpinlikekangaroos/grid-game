package com.gridgame.common.model

import java.util.UUID

/**
 * What makes a character a mob (design/mmo.md, *Mobs*): a creature of the MMO's world that nobody
 * plays, which lives at a camp ([[Camp]]), strolls about it, and sets upon whoever comes too near.
 * It is a character like any other for everything else: a [[CharacterDef]] with a sheet, health, a
 * pace and a primary attack, a [[Player]] in its zone's match, struck, slowed, burnt and killed as
 * one. These are the numbers a player's character has no use for.
 *
 * @param aggroCells    how near a player comes before it sets upon them
 * @param attackEveryMs how long it waits between two blows
 * @param standOffCells how near its target it comes before it stops and strikes: beside them for the
 *                      ones that bite and smash, a few cells off for one that shoots
 */
final case class MobTraits(aggroCells: Float, attackEveryMs: Int, standOffCells: Float = 1.5f)

/** The rules every mob keeps (the server runs them: server/game `Mobs`), and how one is told from a
  * player. */
object Mob {
  /** How far from its camp's middle a player can stand and still be set upon: a mob turns on nobody
    * further out than this (so a camp is kept this far and its reach from another, and from where
    * anyone comes into a zone). */
  val LeashCells: Int = 30

  /** How far from its camp's middle a mob follows whoever it is already after, and goes itself: past
    * it, it gives them up and walks home. Twice its leash, so someone it has set upon is chased well
    * out of the camp before it turns back. */
  val ChaseCells: Int = 60

  /** How near a mob that has just been hurt looks for whoever did it: further than it sets upon
    * someone who has only walked by, since most of the roster strikes from further off than that. */
  val ProvokedCells: Int = 24

  /** How long a mob stays dead before it is back at its camp. */
  val RespawnMs: Long = 45000L

  /**
   * How near a camp's middle a player must be for its mobs to be awake: as far as anyone could be
   * and still be told of a mob that has chased someone as far as it goes ([[ChaseCells]],
   * [[Sight.Farthest]]), and a
   * little more, so a camp is up before anyone sees it. Further off than this from everyone, a camp
   * sleeps: its mobs stand at home, whole, and nothing is worked out or said about them.
   */
  val WakeCells: Int = Sight.Farthest + ChaseCells + 8

  /** How far a mob strolls from where it stood as its camp was made, at the most. */
  val StrollCells: Int = 4

  /** A mob walks at its character's pace (Movement) when it is after someone, and this many times
    * slower when it only strolls. */
  val StrollPace: Double = 2.6

  /** ...but a stroll is never slower than a step this often (unless the mob's own pace is): a client
    * draws nobody walking slower than three cells a second (the renderer's RemoteMotion), so a mob
    * stepping every 395ms, as the Colossus's stroll would be, was drawn taking a step and standing. */
  val StrollSlowestMs: Long = 300L

  // Bots are UUID(0, n) from 1 up (TeamAssignment.isBot); mobs are bots from here up, so a mob is
  // told from a player, and from a lobby's bot, by its id alone
  private val IdBase: Long = 1L << 40

  /** The id of the `n`th mob of a world. */
  def id(n: Int): UUID = new UUID(0L, IdBase + n)

  /** Is this the id of a mob? Allocates nothing: the match asks it of every blow (GameInstance.isTeammate). */
  def is(id: UUID): Boolean = id.getMostSignificantBits == 0L && id.getLeastSignificantBits >= IdBase
}
