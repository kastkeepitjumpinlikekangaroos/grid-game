package com.gridgame.common.protocol

import com.gridgame.common.Constants

/**
 * A datagram from the server: the packets one player is sent in one tick of their match, under one
 * signature (design/networking.md, *One datagram a tick*). Every datagram the server sends is one of
 * these, even for a single packet; a packet never travels by UDP alone.
 *
 * {{{
 * [0]               Marker (0xB0): a batch
 * [1]               n, how many packets it carries: 1 or more
 * [2, 2 + body)     the packets, in the order they were sent: each its 64-byte payload as it
 *                   serializes, or, a step in a world told by range, its eleven (PlayerStepPacket)
 * [2 + body, + 16)  HMAC-SHA256 of everything before it under the recipient's session token,
 *                   truncated to 16 bytes (zeros for a recipient who has no token yet)
 * }}}
 *
 * A packet's first byte is its type, which says how long it is: every type's 64 bytes, but a
 * step's eleven. Opened ([[verify]]), every packet comes out as its 64 bytes, a step's written out
 * in full, so whatever reads a datagram's packets reads each as it reads any packet.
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

  /** How many whole packets one datagram carries at most: 18. A tick with more for a player sends them more. */
  val MaxPackets: Int = (MaxBytes - HeaderSize - Constants.HMAC_SIZE) / Payload

  /** The most bytes of packets one datagram carries: 18 packets' worth, or more of them where some
    * are a step's eleven. */
  val MaxBody: Int = MaxPackets * Payload

  /** The most packets one datagram can say it carries (a byte's worth): steps alone would be 104. */
  val MaxCount = 255

  /** How big a batch of `n` whole packets is. */
  def sizeOf(n: Int): Int = HeaderSize + n * Payload + Constants.HMAC_SIZE

  /**
   * How many of `payloads(from)` onward, up to `payloads(until - 1)`, one datagram carries: as many
   * as fit in [[MaxBody]], one at least.
   */
  def fitting(payloads: Array[Array[Byte]], from: Int, until: Int): Int = {
    var bytes = 0
    var n = 0
    while (from + n < until && n < MaxCount && bytes + payloads(from + n).length <= MaxBody) {
      bytes += payloads(from + n).length
      n += 1
    }
    Math.max(1, n)
  }

  /**
   * The datagram carrying `payloads(from)` to `payloads(from + n - 1)`, signed with `token` (left
   * unsigned, the signature zeros, if it is null). Each payload is a packet's 64 bytes.
   */
  def sign(payloads: Array[Array[Byte]], from: Int, n: Int, token: Array[Byte]): Array[Byte] = {
    require(n >= 1 && n <= MaxCount, s"a batch carries 1 to $MaxCount packets, not $n")
    var body = 0
    var i = 0
    while (i < n) {
      val p = payloads(from + i)
      require(p.length == PlayerStepPacket.entrySize(p(0)),
        s"a packet of type ${p(0)} is ${PlayerStepPacket.entrySize(p(0))} bytes, not ${p.length}")
      body += p.length
      i += 1
    }
    require(body <= MaxBody, s"a batch carries $MaxBody bytes of packets, not $body")
    val out = new Array[Byte](HeaderSize + body + Constants.HMAC_SIZE)
    out(0) = Marker
    out(1) = n.toByte
    var at = HeaderSize
    i = 0
    while (i < n) {
      val p = payloads(from + i)
      System.arraycopy(p, 0, out, at, p.length)
      at += p.length
      i += 1
    }
    if (token != null) PacketSigner.signRange(out, 0, at, token, out, at)
    out
  }

  /** The packets of a datagram `token` signed, each a 64-byte array of its own (a step's written
    * out in full), in order; null for anything else: not a batch, cut short or padded, or signed
    * with another key. */
  def verify(data: Array[Byte], length: Int, token: Array[Byte]): Array[Array[Byte]] = {
    val n = countIn(data, length)
    if (n == 0) return null
    val signed = length - Constants.HMAC_SIZE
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
    * of that many, each as long as its type says; 0 if they aren't one. */
  private def countIn(data: Array[Byte], length: Int): Int = {
    if (data == null || length > data.length || length > MaxBytes) return 0
    if (length < HeaderSize + PlayerStepPacket.ShortSize + Constants.HMAC_SIZE || data(0) != Marker) return 0
    val n = data(1) & 0xFF
    if (n < 1) return 0
    val end = length - Constants.HMAC_SIZE
    var at = HeaderSize
    var i = 0
    while (i < n) {
      if (at >= end) return 0
      at += PlayerStepPacket.entrySize(data(at))
      i += 1
    }
    if (at == end) n else 0
  }

  private def split(data: Array[Byte], n: Int): Array[Array[Byte]] = {
    val out = new Array[Array[Byte]](n)
    var at = HeaderSize
    var i = 0
    while (i < n) {
      val size = PlayerStepPacket.entrySize(data(at))
      if (size == Payload) {
        val p = new Array[Byte](Payload)
        System.arraycopy(data, at, p, 0, Payload)
        out(i) = p
      } else out(i) = PlayerStepPacket.expand(data, at)
      at += size
      i += 1
    }
    out
  }
}
