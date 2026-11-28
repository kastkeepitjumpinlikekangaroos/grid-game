package com.gridgame.common.model

import java.util.UUID

/**
 * The MMO's own bots (design/mmo.md, *Bots*): characters nobody plays who walk a zone as its players
 * do, so a world nobody else is in doesn't feel empty. Each is a [[Player]] of the zone's match
 * wearing a character a player could pick and a name a player could have, taking quests, fighting the
 * zone's mobs, picking up their gold and dropping it all at a death; most of them leave everyone be
 * unless struck, and some set upon whoever they see. The server runs them (server/bots `WorldBots`).
 *
 * Nothing on the client tells one from a player, and nothing is meant to: what is here is how the
 * server tells them apart, by their ids alone.
 */
object WorldBot {
  // A lobby's bots are UUID(0, n) from 1 up (TeamAssignment.isBot) and mobs from 2^40 (Mob.id); the
  // world's bots are lobby bots' ids from 2^39, below every mob's, so TeamAssignment.isBot holds for
  // them and Mob.is doesn't: they are counted, scored and struck as players are
  private val IdBase: Long = 1L << 39
  private val IdTop: Long = 1L << 40

  /** The id of the `n`th bot a server has made for its worlds. */
  def id(n: Long): UUID = new UUID(0L, IdBase + Math.floorMod(n, IdTop - IdBase))

  /** Is this the id of one of the world's bots? Allocates nothing: the projectile tick asks it of
    * whoever is nearest a pile of gold (server/game `Gold`). */
  def is(id: UUID): Boolean = id != null && id.getMostSignificantBits == 0L && {
    val n = id.getLeastSignificantBits
    n >= IdBase && n < IdTop
  }
}
