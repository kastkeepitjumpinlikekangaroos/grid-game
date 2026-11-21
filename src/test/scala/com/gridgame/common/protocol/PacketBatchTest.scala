package com.gridgame.common.protocol

import com.gridgame.common.Constants
import com.gridgame.common.model.{Position, ProjectileType}
import org.junit.Assert._
import org.junit.Test

import java.util.UUID

/**
 * A datagram from the server (PacketBatch): a tick's packets for one player under one signature.
 * The packets come out as they went in, in order; a datagram is taken only whole, exactly as the
 * session signed it; and whatever arrives is opened or refused, never thrown on.
 */
class PacketBatchTest {
  private val rnd = new scala.util.Random(20261115)
  private def token(): Array[Byte] = { val t = new Array[Byte](32); rnd.nextBytes(t); t }
  private val me = UUID.randomUUID()

  /** n packets of every kind that goes by UDP, each its own. */
  private def payloads(n: Int): Array[Array[Byte]] = Array.tabulate(n) { i =>
    if (i % 2 == 0) new PlayerUpdatePacket(i + 1, me, new Position(i, i + 1), 0xFF112233).serialize()
    else new ProjectilePacket(i + 1, me, i, i.toFloat, 2f, 0xFF445566, i, 1f, 0f, ProjectileAction.MOVE, null,
      0.toByte, ProjectileType.ARROW).serialize()
  }

  @Test def aDatagramCarriesUpToEighteenPacketsWithinTwelveHundredBytes(): Unit = {
    assertEquals(18, PacketBatch.MaxPackets)
    assertTrue(PacketBatch.sizeOf(PacketBatch.MaxPackets) <= PacketBatch.MaxBytes)
    assertTrue("one more would not fit", PacketBatch.sizeOf(PacketBatch.MaxPackets + 1) > PacketBatch.MaxBytes)
    assertEquals(2 + 64 + 16, PacketBatch.sizeOf(1))
  }

  @Test def thePacketsComeOutAsTheyWentInInOrder(): Unit = {
    val key = token()
    for (n <- 1 to PacketBatch.MaxPackets) {
      val in = payloads(n)
      val datagram = PacketBatch.sign(in, 0, n, key)
      assertEquals(PacketBatch.sizeOf(n), datagram.length)
      val out = PacketBatch.verify(datagram, datagram.length, key)
      assertNotNull(s"$n packets", out)
      assertEquals(n, out.length)
      for (i <- 0 until n) assertArrayEquals(s"packet $i of $n", in(i), out(i))
      // And each is the packet it was
      assertEquals((1 to n).toList, out.map(PacketSerializer.deserialize(_).getSequenceNumber).toList)
    }
  }

  @Test def aStepGoesInElevenBytesAndComesOutAsThePacketItIs(): Unit = {
    // A world told by range tells a plain step in eleven bytes (PlayerStepPacket), among whole packets
    val key = token()
    val whole = payloads(2)
    val in = Array(whole(0), PlayerStepPacket.short(7, 513, 300, 959), whole(1), PlayerStepPacket.short(8, 65535, 0, 999))
    val datagram = PacketBatch.sign(in, 0, in.length, key)
    assertEquals("two packets, two steps, the header and the signature", 2 + 64 + 11 + 64 + 11 + 16, datagram.length)
    val out = PacketBatch.verify(datagram, datagram.length, key)
    assertNotNull(out)
    assertEquals(4, out.length)
    assertArrayEquals(whole(0), out(0))
    assertArrayEquals(whole(1), out(2))
    // Opened, a step is the 64 bytes of the packet it is: read, recorded and handled as any other
    assertArrayEquals(new PlayerStepPacket(7, 513, new Position(300, 959)).serialize(), out(1))
    val step = PacketSerializer.deserialize(out(3)).asInstanceOf[PlayerStepPacket]
    assertEquals(8, step.getSequenceNumber)
    assertEquals(65535, step.getAlias)
    assertEquals((0, 999), (step.getPosition.getX, step.getPosition.getY))
    // Changed anywhere in a step, the datagram is refused whole, as with any byte of it
    for (i <- 2 + 64 until 2 + 64 + 11) {
      val bad = datagram.clone()
      bad(i) = (bad(i) ^ 0x40).toByte
      assertNull(s"byte $i changed", PacketBatch.verify(bad, bad.length, key))
    }
  }

  @Test def aDatagramCarriesAsManyStepsAsFitItsEighteenPackets(): Unit = {
    val key = token()
    val steps = Array.tabulate(300)(i => PlayerStepPacket.short(i + 1, i + 1, i, i))
    val n = PacketBatch.fitting(steps, 0, steps.length)
    assertEquals("eleven bytes each, in the room of eighteen packets", PacketBatch.MaxBody / PlayerStepPacket.ShortSize, n)
    val datagram = PacketBatch.sign(steps, 0, n, key)
    assertTrue(datagram.length <= PacketBatch.MaxBytes)
    assertEquals((1 to n).toList, PacketBatch.verify(datagram, datagram.length, key).map(PacketSerializer.deserialize(_).getSequenceNumber).toList)
    try { PacketBatch.sign(steps, 0, n + 1, key); fail("one more than fits") } catch { case _: IllegalArgumentException => }
    // Whole packets and steps together: as many as fit, never a packet cut in two
    val mixed = payloads(17) ++ steps.take(20)
    assertEquals("seventeen packets leave room for five steps", 17 + 5, PacketBatch.fitting(mixed, 0, mixed.length))
    assertEquals("from where it starts: all twenty steps", 20, PacketBatch.fitting(mixed, 17, mixed.length))
    assertEquals("one at least, and no more than there are", 1, PacketBatch.fitting(mixed, mixed.length - 1, mixed.length))
    // A step cut short, or run on into the next, is no batch
    val cut = java.util.Arrays.copyOf(datagram, datagram.length - 1)
    assertNull(PacketBatch.payloadsOf(cut, cut.length))
    val miscounted = datagram.clone()
    miscounted(1) = (n - 1).toByte
    assertNull(PacketBatch.payloadsOf(miscounted, miscounted.length))
  }

  @Test def aSliceOfTheKeptPacketsIsBatchedFromWhereItStarts(): Unit = {
    val key = token()
    val in = payloads(30)
    val out = PacketBatch.verify(PacketBatch.sign(in, 18, 12, key), PacketBatch.sizeOf(12), key)
    assertEquals((19 to 30).toList, out.map(PacketSerializer.deserialize(_).getSequenceNumber).toList)
  }

  @Test def aBatchOfNoneOrOfTooManyIsNeverMade(): Unit = {
    for (n <- Seq(0, -1, PacketBatch.MaxPackets + 1)) {
      try { PacketBatch.sign(payloads(20), 0, n, token()); fail(s"a batch of $n") }
      catch { case _: IllegalArgumentException => }
    }
    try { PacketBatch.sign(Array(new Array[Byte](80)), 0, 1, token()); fail("a payload of 80 bytes") }
    catch { case _: IllegalArgumentException => }
  }

  @Test def aDatagramChangedAnywhereIsRefusedWhole(): Unit = {
    val key = token()
    val datagram = PacketBatch.sign(payloads(5), 0, 5, key)
    for (i <- datagram.indices; bit <- 0 until 8) {
      val tampered = datagram.clone()
      tampered(i) = (tampered(i) ^ (1 << bit)).toByte
      assertNull(s"byte $i bit $bit", PacketBatch.verify(tampered, tampered.length, key))
    }
    assertNull("signed by another session", PacketBatch.verify(datagram, datagram.length, token()))
  }

  @Test def aDatagramCutShortOrPaddedIsRefused(): Unit = {
    val key = token()
    val datagram = PacketBatch.sign(payloads(3), 0, 3, key)
    for (len <- 0 until datagram.length) assertNull(s"$len bytes", PacketBatch.verify(datagram, len, key))
    val padded = datagram ++ new Array[Byte](64)
    assertNull("a packet's worth more than it says", PacketBatch.verify(padded, padded.length, key))
    // A buffer bigger than the datagram is fine: only `length` of it is read
    assertNotNull(PacketBatch.verify(padded, datagram.length, key))
    assertNull("longer than the buffer", PacketBatch.verify(datagram, datagram.length + 1, key))
  }

  @Test def aLonePacketIsNoBatch(): Unit = {
    // What the server sent by UDP before 2026-11-15: a packet and its signature
    val key = token()
    val alone = PacketSigner.sign(payloads(1)(0), key)
    assertNull(PacketBatch.verify(alone, alone.length, key))
    assertNull(PacketBatch.payloadsOf(alone, alone.length))
  }

  @Test def anUnsignedBatchIsReadOnlyUnchecked(): Unit = {
    // Sent to a player who has no token yet: no session takes it, a test can read it
    val in = payloads(2)
    val datagram = PacketBatch.sign(in, 0, 2, null)
    assertNull(PacketBatch.verify(datagram, datagram.length, token()))
    val out = PacketBatch.payloadsOf(datagram, datagram.length)
    assertEquals(2, out.length)
    assertArrayEquals(in(1), out(1))
  }

  @Test def whateverArrivesIsOpenedOrRefusedAndNeverThrownOn(): Unit = {
    val key = token()
    for (_ <- 0 until 20000) {
      val n = rnd.nextInt(6) match {
        case 0 => rnd.nextInt(2000)
        case 1 => PacketBatch.sizeOf(1 + rnd.nextInt(PacketBatch.MaxPackets))
        case _ => rnd.nextInt(PacketBatch.MaxBytes + 1)
      }
      val bytes = new Array[Byte](n)
      rnd.nextBytes(bytes)
      if (n > 1 && rnd.nextBoolean()) {
        bytes(0) = PacketBatch.Marker
        if (rnd.nextBoolean()) bytes(1) = ((n - 18) / 64).toByte // the count its length would have
      }
      // Random bytes carry a valid signature once in 2^128
      assertNull(PacketBatch.verify(bytes, n, key))
      val unchecked = PacketBatch.payloadsOf(bytes, n)
      if (unchecked != null) {
        assertEquals(PacketBatch.sizeOf(unchecked.length), n)
        unchecked.foreach(p => assertEquals(Constants.PACKET_PAYLOAD_SIZE, p.length))
      }
    }
    assertNull(PacketBatch.verify(null, 0, key))
    assertNull(PacketBatch.payloadsOf(null, 0))
  }
}
