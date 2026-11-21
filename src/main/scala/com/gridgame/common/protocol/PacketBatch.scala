package com.gridgame.common.protocol

import com.gridgame.common.Constants

/**
 * A datagram from the server: the packets one player is sent in one tick of their match, under one
 * signature (design/networking.md, *One datagram a tick*). Every datagram the server sends is one of
 * these, even for a single packet; a packet never travels by UDP alone.
 *
 * {{{
 * [0]               Marker (0xB0): a batch
 * [1]               n, how many packets it carries: 1 to MaxPackets
 * [2, 2 + 64n)      their 64-byte payloads, each a packet as it serializes, in the order they were sent
 * [2 + 64n, + 16)   HMAC-SHA256 of everything before it under the recipient's session token,
 *                   truncated to 16 bytes (zeros for a recipient who has no token yet)
 * }}}
 *
 * The packets inside are read as any packet is (PacketSerializer), each still carrying its own
 * number (`Outbox.nextSeq`) and, a projectile's, its tick: nothing about a packet changes by being
 * batched. What a batch saves is the per-datagram work, which was the whole cost of telling a match
 * what happens in it: a signature, a system call and 28 bytes of UDP and IP headers for every packet
 * to every player, where now there are one each for a player's whole tick.
 */
object PacketBatch {
  /** The first byte of every batch. Not a packet type: what a datagram carries is never read as a
    * packet until it has been opened as a batch. */
  val Marker: Byte = 0xB0.toByte

  private val HeaderSize = 2
  private val Payload = Constants.PACKET_PAYLOAD_SIZE

  /** The most a datagram may be: within any path's MTU on the internet (IPv6 guarantees 1280; a
    * tunnel or a VPN takes its headers out of Ethernet's 1500), so none is broken into fragments, of
    * which losing any one loses the whole datagram. QUIC holds itself to the same. */
  val MaxBytes = 1200

  /** How many packets one datagram carries at most: 18. A tick with more for a player sends them more. */
  val MaxPackets: Int = (MaxBytes - HeaderSize - Constants.HMAC_SIZE) / Payload

  /** How big a batch of `n` packets is. */
  def sizeOf(n: Int): Int = HeaderSize + n * Payload + Constants.HMAC_SIZE

  /**
   * The datagram carrying `payloads(from)` to `payloads(from + n - 1)`, signed with `token` (left
   * unsigned, the signature zeros, if it is null). Each payload is a packet's 64 bytes.
   */
  def sign(payloads: Array[Array[Byte]], from: Int, n: Int, token: Array[Byte]): Array[Byte] = {
    require(n >= 1 && n <= MaxPackets, s"a batch carries 1 to $MaxPackets packets, not $n")
    val out = new Array[Byte](sizeOf(n))
    out(0) = Marker
    out(1) = n.toByte
    var i = 0
    while (i < n) {
      val p = payloads(from + i)
      require(p.length == Payload, s"a packet is $Payload bytes, not ${p.length}")
      System.arraycopy(p, 0, out, HeaderSize + i * Payload, Payload)
      i += 1
    }
    val signed = HeaderSize + n * Payload
    if (token != null) PacketSigner.signRange(out, 0, signed, token, out, signed)
    out
  }

  /** The packets of a datagram `token` signed, each a 64-byte array of its own, in order; null for
    * anything else: not a batch, cut short or padded, or signed with another key. */
  def verify(data: Array[Byte], length: Int, token: Array[Byte]): Array[Array[Byte]] = {
    val n = countIn(data, length)
    if (n == 0) return null
    val signed = HeaderSize + n * Payload
    if (!PacketSigner.verifyRange(data, 0, signed, token, signed)) return null
    split(data, n)
  }

  /** The packets of a batch, its signature unchecked: for a test, or a tool reading what was sent.
    * Null if it isn't one. Never for what arrives from the network: that is `verify`'s. */
  def payloadsOf(data: Array[Byte], length: Int): Array[Array[Byte]] = {
    val n = countIn(data, length)
    if (n == 0) null else split(data, n)
  }

  /** How many packets the first `length` bytes of `data` say they carry, if they are exactly a batch
    * of that many; 0 if they aren't one. */
  private def countIn(data: Array[Byte], length: Int): Int = {
    if (data == null || length < sizeOf(1) || length > data.length || data(0) != Marker) return 0
    val n = data(1) & 0xFF
    if (n < 1 || n > MaxPackets || length != sizeOf(n)) 0 else n
  }

  private def split(data: Array[Byte], n: Int): Array[Array[Byte]] = {
    val out = new Array[Array[Byte]](n)
    var i = 0
    while (i < n) {
      val p = new Array[Byte](Payload)
      System.arraycopy(data, HeaderSize + i * Payload, p, 0, Payload)
      out(i) = p
      i += 1
    }
    out
  }
}
