package com.gridgame.server.net

import com.gridgame.common.model.Player

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap

/**
 * What each player of one match is to be sent by datagram, kept until the match's tick ends and
 * then sent as one signed datagram a player ([[flush]], PacketBatch; design/networking.md, *One
 * datagram a tick*). Everything a match says by UDP is kept here: the steps it relays (the bots'
 * among them), the shots it spawns, burns and regeneration, a respawn, and the tick's own
 * projectiles' moves and hits. Kept from any thread — the UDP loop relaying a step, a TCP loop, the
 * match's clocks, the bots' — and sent by the projectile tick.
 *
 * A payload is kept by reference, one array for everyone a broadcast goes to, so nothing may change
 * one once it is kept.
 */
final class UdpBatches(outbox: Outbox) {
  /** One player's packets since the last flush, in the order they were kept. */
  private final class Kept {
    var payloads = new Array[Array[Byte]](16)
    var count = 0
    /** What they come to: what the socket's backlog is measured in. */
    var bytes = 0
  }

  private val kept = new ConcurrentHashMap[UUID, Kept]()
  // The flusher's copy of one player's packets, so they are signed and sent outside that player's lock
  private var sending = new Array[Array[Byte]](64)

  /** Keep a packet for the player's next datagram. Nobody without a UDP address (a bot, a client not
    * yet heard from) is kept anything: nothing could reach them. */
  def keep(player: Player, payload: Array[Byte]): Unit = {
    if (player.getUdpAddress == null) return
    val k = kept.computeIfAbsent(player.getId, _ => new Kept)
    k.synchronized {
      if (k.count == k.payloads.length) k.payloads = java.util.Arrays.copyOf(k.payloads, k.count * 2)
      k.payloads(k.count) = payload
      k.count += 1
      k.bytes += payload.length
    }
  }

  /**
   * Send everyone what was kept for them since the last flush — a datagram each, more for anyone
   * with more than one carries — and flush the socket once. `current` is who is in the match now:
   * what was kept for anyone it no longer has (they left) is dropped, not sent.
   */
  def flush(current: UUID => Player): Unit = synchronized {
    var wrote = false
    val it = kept.entrySet().iterator()
    while (it.hasNext) {
      val e = it.next()
      val player = current(e.getKey)
      if (player == null) it.remove()
      else {
        val k = e.getValue
        var bytes = 0
        val n = k.synchronized {
          val n = k.count
          if (n > 0) {
            if (sending.length < n) sending = new Array[Array[Byte]](Math.max(n, sending.length * 2))
            System.arraycopy(k.payloads, 0, sending, 0, n)
            forget(k.payloads, n)
            bytes = k.bytes
            k.count = 0
            k.bytes = 0
          }
          n
        }
        if (n > 0) {
          try outbox.sendBatch(player, sending, n, bytes)
          finally forget(sending, n)
          wrote = true
        }
      }
    }
    if (wrote) outbox.flushUdp()
  }

  /** What is kept for the player now, oldest first: what the tick's end will send them. */
  def waiting(playerId: UUID): Seq[Array[Byte]] = {
    val k = kept.get(playerId)
    if (k == null) Nil else k.synchronized(k.payloads.take(k.count).toSeq)
  }

  /** Is anything kept for anyone? */
  def isEmpty: Boolean = {
    val it = kept.values().iterator()
    while (it.hasNext) {
      val k = it.next()
      if (k.synchronized(k.count) > 0) return false
    }
    true
  }

  /** Let go of the first `n` packets in `a` (sent, or handed to the sender). */
  private def forget(a: Array[Array[Byte]], n: Int): Unit = {
    var i = 0
    while (i < n) { a(i) = null; i += 1 }
  }

  /** Forget everything kept: the match is over. */
  def clear(): Unit = kept.clear()
}
