package com.gridgame.server.game

import com.gridgame.common.model.Player

import java.util.UUID

/** The bots playing in a match (server.bots): a lobby's act on a timer of their own, and stop with it.
  * A world's own (server.bots WorldBots, the MMO's zones': design/mmo.md, *Bots*) are run on the
  * world's mobs' clock instead, after its mobs, townsfolk and travellers (Mobs.tickMobs), and are told
  * of every blow that lands in it (the registry's witness), as its towns and travellers are. */
trait MatchBots {
  def stop(): Unit

  /** A world's own bots' turn on the mobs' clock: every step that has fallen due, and with `look`
    * (every Mobs.ThinkMs) a look round. A lobby's bots have a clock of their own: nothing here. */
  def onMobsClock(now: Long, look: Boolean): Unit = ()

  /** A blow of `by`'s has landed on `victim` for `damage` (ClientRegistry.struck), on whatever thread
    * it landed on. */
  def sawBlow(by: UUID, victim: Player, damage: Int): Unit = ()

  /** How many of the match's players are bots of the world's own, which `playerCount` leaves out. */
  def worldBotCount: Int = 0
}
