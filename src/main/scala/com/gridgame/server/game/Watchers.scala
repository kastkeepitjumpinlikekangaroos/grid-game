package com.gridgame.server.game

import com.gridgame.common.model.Player
import com.gridgame.common.protocol.{ItemAction, ItemPacket, PlayerJoinPacket, WorldInfoPacket}
import io.netty.channel.Channel

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap

/**
 * Whoever watches a match without playing in it: a bout of a tavern's pit in the MMO's world, watched by whoever in
 * the tavern asked to (design/mmo.md, *The tavern's pit*). A watcher is told everything the match's players are told,
 * by either transport (`Broadcasts`), and is nobody in it: not in its registry, so nothing strikes, counts, scores or
 * draws them. Admitted by the match server they were sent to with a ticket (cluster/MatchServer), sent the match as it
 * stands, and let go as they leave, lose their connection or the match ends.
 */
trait Watchers { this: GameInstance =>
  /** Whoever watches this match, by id: their connection (a Player only to the Outbox: its channel and address). */
  private[server] val watchers = new ConcurrentHashMap[UUID, Player]()

  def watcherCount: Int = watchers.size()

  def isWatcher(id: UUID): Boolean = watchers.containsKey(id)

  /** The watcher `id`, or null. */
  def watcher(id: UUID): Player = watchers.get(id)

  /**
   * `watcher` has come to watch, on `ch`: from now on told everything the players are, and sent the match as it
   * stands, as a rejoiner is (which match, its map, everyone in it with their kills and deaths so far, which a
   * watcher's client reads off each join as a world told by range has them, what lies on the ground, the traps, the
   * changed tiles, the opening and the clock), with no join of their own.
   */
  def admitWatcher(watcher: Player, ch: Channel): Unit = {
    watcher.setTcpChannel(ch)
    watcher.updateHeartbeat()
    watchers.put(watcher.getId, watcher)
    outbox.sendVia(matchInfoPacket(), ch)
    if (worldFile.nonEmpty) outbox.sendVia(new WorldInfoPacket(outbox.nextSeq(), worldInfoName), ch)
    registry.forEachPlayer { p =>
      outbox.send(PlayerJoinPacket.inWorld(outbox.nextSeq(), p.getId, p.getPosition, p.getColorRGB, p.getName,
        p.getHealth, p.getCharacterId, p.getTeamId, killTracker.getKills(p.getId), killTracker.getDeaths(p.getId)), watcher)
    }
    val nobody = new UUID(0L, 0L)
    itemManager.getAll.foreach { item =>
      outbox.send(new ItemPacket(outbox.nextSeq(), nobody, item.x, item.y, item.itemType.id, item.id, ItemAction.SPAWN), watcher)
    }
    sendTrapsTo(watcher)
    sendModifiedTiles(watcher)
    sendOpeningTo(watcher)
    outbox.send(timeSyncPacket(), watcher)
    journal.note(s"${watcher.getId.toString.take(8)} ('${watcher.getName}') came to watch")
  }

  /** `id` watches no more: told nothing more. The watcher they were, or null. */
  def unwatch(id: UUID): Player = {
    val w = watchers.remove(id)
    if (w != null) journal.note(s"${id.toString.take(8)} ('${w.getName}') watches no more")
    w
  }

  /** Each watcher, allocating nothing (Broadcasts). */
  private[game] def forEachWatcher(fn: Player => Unit): Unit =
    if (!watchers.isEmpty) {
      val it = watchers.values().iterator()
      while (it.hasNext) fn(it.next())
    }
}
