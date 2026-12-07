package com.gridgame.server.game

import com.gridgame.common.GameClock
import com.gridgame.common.model._
import com.gridgame.common.observability.Attrs
import com.gridgame.common.observability.Metrics
import com.gridgame.common.protocol._

import java.util.UUID

/** Telling everyone in the match: each packet serialized once and sent to every player, over the
  * transport its type names. By TCP at once, or from a tick buffered and flushed as it ends
  * (`flushTcp`). By UDP it is kept for the player's datagram of this tick (`datagrams`), which the
  * projectile tick sends as it ends (`sendDatagrams`): a player is sent one signed datagram a tick
  * with everything the match said to them by UDP since the last (design/networking.md, *One
  * datagram a tick*).
  *
  * A world told by range (`nearby`, the MMO's: design/mmo.md, *Told only what is near*) tells of
  * each thing only who is near it, all of it as the tick ends, by either transport: every broadcast
  * here is handed to it, and only what has no place in the world (the clock) still goes to everyone. */
trait Broadcasts { this: GameInstance =>
  /**
   * What the rest of the match is told about a packet the match took from a player. A position
   * update goes out as the server now has that player, not as the client claimed: where it held
   * them (frozen, rooted) it held them, and every status effect is on it. Relaying the claim with
   * four of the eight flags showed a rooted player walking away, and turned a burning, rooted,
   * slowed or sped-up player's effects off on every step they took.
   */
  def relayed(packet: Packet): Packet = packet match {
    case update: PlayerUpdatePacket =>
      val player = registry.get(update.getPlayerId)
      if (player != null) stateUpdate(player) else packet
    case _ => packet
  }

  def broadcastToInstance(packet: Packet): Unit = {
    broadcastToInstanceExcluding(packet, null)
  }

  def broadcastToInstanceExcluding(packet: Packet, excludePlayerId: UUID): Unit = {
    val near = nearby
    if (near != null && near.tell(packet, excludePlayerId)) return
    val data = packet.serialize()
    val isTcp = packet.getType.tcp
    registry.forEachPlayer { player =>
      if (excludePlayerId == null || !player.getId.equals(excludePlayerId)) {
        try {
          if (isTcp) outbox.sendRaw(data, true, player) else datagrams.keep(player, data)
        } catch {
          case _: Exception => // Skip disconnected player; don't crash broadcast loop
        }
      }
    }
    // And whoever watches (Watchers): told all of it
    forEachWatcher { w =>
      try {
        if (isTcp) outbox.sendRaw(data, true, w) else datagrams.keep(w, data)
      } catch { case _: Exception => }
    }
  }

  /** Buffered broadcast, from a tick: by TCP written without flushing, so call flushTcp() after the
    * batch; by UDP kept for the tick's datagrams, as any broadcast is. */
  private[game] def broadcastBuffered(packet: Packet): Unit = {
    val near = nearby
    if (near != null && near.tell(packet, null)) return
    val data = packet.serialize()
    val isTcp = packet.getType.tcp
    registry.forEachPlayer { player =>
      try {
        if (isTcp) outbox.sendRawBuffered(data, true, player) else datagrams.keep(player, data)
      } catch {
        case _: Exception =>
      }
    }
    forEachWatcher { w =>
      try {
        if (isTcp) outbox.sendRawBuffered(data, true, w) else datagrams.keep(w, data)
      } catch { case _: Exception => }
    }
  }

  /** Flush every player's TCP channel after a batch of buffered broadcasts. (A world told by range
    * flushes whoever it wrote to, as its pass ends.) */
  private[game] def flushTcp(): Unit = {
    if (nearby != null) return
    registry.forEachPlayer { player =>
      try { outbox.flush(player) } catch { case _: Exception => }
    }
    forEachWatcher { w => try { outbox.flush(w) } catch { case _: Exception => } }
  }

  /** Send every player of the match what was kept for them by UDP since the last tick: one signed
    * datagram each (UdpBatches.flush). The projectile tick's last act; a player who has left is
    * sent nothing more. */
  private[server] def sendDatagrams(): Unit = {
    val near = nearby
    // A world told by range: everything said since the last tick, to whoever is near it (Nearby.pass)
    if (near != null) near.pass()
    // (A watcher's too: Watchers)
    datagrams.flush(id => { val p = registry.get(id); if (p != null) p else watchers.get(id) })
  }

  def broadcastPlayerUpdate(packet: PlayerUpdatePacket): Unit = {
    broadcastToInstance(packet)
  }

  def broadcastItemPickup(item: Item, playerId: UUID): Unit = {
    val packet = new ItemPacket(
      outbox.nextSeq(),
      playerId,
      item.x, item.y,
      item.itemType.id,
      item.id,
      ItemAction.PICKUP
    )
    broadcastToInstance(packet)
    Metrics.itemsPickedUp.add(1L, Attrs.itemTypeAttrs(item.itemType.id))
  }

  def broadcastTileUpdate(playerId: UUID, x: Int, y: Int, tileId: Int): Unit = {
    modifiedTiles.put((x, y), tileId)
    tileChangedAt.put((x, y), GameClock.now())
    val packet = new TileUpdatePacket(
      outbox.nextSeq(),
      playerId,
      x, y,
      tileId
    )
    broadcastToInstance(packet)
    Metrics.tilesModified.add(1L, io.opentelemetry.api.common.Attributes.of(Attrs.ItemType, "tile_" + tileId))
  }

  def sendModifiedTiles(player: Player): Unit = {
    val zeroUUID = new UUID(0L, 0L)
    modifiedTiles.forEach { (pos, tileId) =>
      val packet = new TileUpdatePacket(
        outbox.nextSeq(),
        zeroUUID,
        pos._1, pos._2,
        tileId
      )
      outbox.send(packet, player)
    }
  }
}
