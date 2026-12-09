package com.gridgame.server.game

import com.gridgame.common.model.Player

import java.util.UUID
import java.util.concurrent.atomic.AtomicInteger

/**
 * What a world's pass said in one tick, in the order it decided it: the cut between the world, which
 * decides who is told what ([[Nearby]]), and its listeners, who are handed it ([[Listeners]]):
 * plans/mmo-scale-2-relays.md, *The cut*. The world writes a tape a tick; every listener half plays
 * the whole of it, each to its own share of the players, in the order written, and a tick's tape
 * never before the one before it. That order is the correctness of every player's picture: what comes
 * into their sight is sent before anything said since (Nearby).
 *
 * Six kinds of entry, each a few numbers (sight cells), the ids of the players it names and the bytes
 * of the packets it carries, each packet as it is sent and numbered by the world's one count (a half
 * numbers nothing, so every half sends exactly the bytes the world decided):
 *
 * | Entry | Written by the world's | A half, for its own listeners |
 * |---|---|---|
 * | `Left(player)` | `place`, `standDownTheGone`: a listener gone | forgets them: out of their cell's row, told nothing more |
 * | `Turned(player, from, cell)` | `place`: a listener's cell changed (`from` Nowhere: they arrived) | moves them to `cell`, notes they turned this tick |
 * | `ToPlayer(player, bytes, tcp)` | `showWhatCameIntoSight`: a turned listener's SIGHT, then what came into their sight (who stands there, what lies there); and `alsoTo` | sends it to them by the transport named |
 * | `Introduce(subject, here, was, who, how, pets)` | `makeKnown`: `subject` stepped from `was` to `here` | `who` then `how` (a join, a state), and `pets` if any follow them (a GOLD PETS), to whoever is in sight of `here` and not `was`, and to whoever turned this tick from a cell that didn't see `was` and now sees both |
 * | `Gone(subject, was, here, bytes)` | `makeKnown`: the OUT_OF_SIGHT | to whoever is in sight of `was` and not `here`, unless they turned this tick from a cell that didn't see `was` |
 * | `ToCell(cell, bytes, tcp, except, notTo, notTo2)` | `sayAgain`, `handOut`: everything said, where it was said | to whoever is in sight of `cell` but `except`; by datagram never to `notTo` or `notTo2`, who have it by TCP (`ToPlayer`) |
 *
 * Who-and-how, a SIGHT, an OUT_OF_SIGHT are made by the world only when someone will be sent them, as
 * the pass made them before it was cut in two: what each player is sent is byte for byte what one
 * pass on the tick's thread sent them (NearbyTest, and its fuzz with the halves on threads of their own).
 *
 * Nothing in an entry is a reference into the world but the bytes, which never change once made, and
 * (in this process) the player a `Turned` names, which is the connection their half sends by: a tape
 * sent over a link to a relay (plan 2's phase 2) carries each id, and the relay finds its own
 * connection for it. The half an entry about one listener is for (`half`) is this process's routing:
 * a link sends those only to the relay that has the player.
 *
 * A tape is used again once every half has played it ([[done]]): its arrays are kept, so a world's
 * tick allocates nothing to write one.
 */
private[server] final class Tape {
  import Tape._

  /** The world's pass that wrote it. */
  @volatile var round = 0
  /** How many entries. */
  var size = 0
  /** What it would come to on a link to a relay (plan 2's phase 2), each entry's kind, cells, ids and
    * packets, with nothing shared between entries: what every relay would be sent (`toEvery`), and
    * what only the relay that has the player would (`toOne`: `ToPlayer`, `Turned`, `Left`). An upper
    * bound: who and how someone is, made once a tick, would go once and be named by the entries. */
  var toEvery = 0L
  var toOne = 0L

  // An entry's fields, one array each (what each kind keeps in each: the writers below)
  private[game] var kinds = new Array[Byte](Start)
  private[game] var cell = new Array[Int](Start)
  private[game] var other = new Array[Int](Start)
  private[game] var half = new Array[Int](Start)
  private[game] var id = new Array[UUID](Start)
  private[game] var notTo = new Array[UUID](Start)
  private[game] var notTo2 = new Array[UUID](Start)
  private[game] var data = new Array[Array[Byte]](Start)
  private[game] var data2 = new Array[Array[Byte]](Start)
  private[game] var data3 = new Array[Array[Byte]](Start)
  private[game] var tcp = new Array[Boolean](Start)
  private[game] var player = new Array[Player](Start)

  /** How many halves are still to play it; and where it goes back to once none are. */
  private val readers = new AtomicInteger()
  private var pool: java.util.Queue[Tape] = _

  // ── Written by the world, on the tick's thread ───────────────────────────

  /** Said in `cell`: to whoever is in sight of it but `except`, and by datagram never to `notTo`,
    * `notTo2` (null: anyone), whom it reaches by TCP instead. */
  def toCell(cell: Int, bytes: Array[Byte], byTcp: Boolean, except: UUID, notTo: UUID, notTo2: UUID): Unit = {
    val i = next(ToCell)
    this.cell(i) = cell
    data(i) = bytes
    tcp(i) = byTcp
    id(i) = except
    this.notTo(i) = notTo
    this.notTo2(i) = notTo2
    toEvery += 1 + 4 + 1 + 2 + bytes.length + (if (except != null) 16 else 0) + (if (notTo != null) 16 else 0) + (if (notTo2 != null) 16 else 0)
  }

  /** To one listener, whom half `half` has. */
  def toPlayer(listener: UUID, half: Int, bytes: Array[Byte], byTcp: Boolean): Unit = {
    val i = next(ToPlayer)
    id(i) = listener
    this.half(i) = half
    data(i) = bytes
    tcp(i) = byTcp
    toOne += 1 + 16 + 1 + 2 + bytes.length
  }

  /** A listener the world has in another cell (`from` Nowhere: arrived). */
  def turned(listener: UUID, half: Int, who: Player, from: Int, cell: Int): Unit = {
    val i = next(Turned)
    id(i) = listener
    this.half(i) = half
    player(i) = who
    other(i) = from
    this.cell(i) = cell
    toOne += 1 + 16 + 4 + 4
  }

  /** A listener gone from the world. */
  def left(listener: UUID, half: Int): Unit = {
    val i = next(Left)
    id(i) = listener
    this.half(i) = half
    toOne += 1 + 16
  }

  /** `subject` stepped from `was` into `here`: who and how they are, and the pets that follow them (null: none). */
  def introduce(subject: UUID, here: Int, was: Int, who: Array[Byte], how: Array[Byte], pets: Array[Byte] = null): Unit = {
    val i = next(Introduce)
    id(i) = subject
    cell(i) = here
    other(i) = was
    data(i) = who
    data2(i) = how
    data3(i) = pets
    toEvery += 1 + 16 + 4 + 4 + 2 + who.length + 2 + how.length + (if (pets != null) 2 + pets.length else 0)
  }

  /** `subject` stepped out of `was` into `here`: that they are out of sight. */
  def gone(subject: UUID, was: Int, here: Int, bytes: Array[Byte]): Unit = {
    val i = next(Gone)
    id(i) = subject
    cell(i) = was
    other(i) = here
    data(i) = bytes
    toEvery += 1 + 16 + 4 + 4 + 2 + bytes.length
  }

  private def next(kind: Byte): Int = {
    if (size == kinds.length) grow()
    val i = size
    kinds(i) = kind
    half(i) = -1
    size += 1
    i
  }

  private def grow(): Unit = {
    val n = kinds.length * 2
    kinds = java.util.Arrays.copyOf(kinds, n)
    cell = java.util.Arrays.copyOf(cell, n)
    other = java.util.Arrays.copyOf(other, n)
    half = java.util.Arrays.copyOf(half, n)
    id = java.util.Arrays.copyOf(id, n)
    notTo = java.util.Arrays.copyOf(notTo, n)
    notTo2 = java.util.Arrays.copyOf(notTo2, n)
    data = java.util.Arrays.copyOf(data, n)
    data2 = java.util.Arrays.copyOf(data2, n)
    data3 = java.util.Arrays.copyOf(data3, n)
    tcp = java.util.Arrays.copyOf(tcp, n)
    player = java.util.Arrays.copyOf(player, n)
  }

  // ── Handed to the halves ─────────────────────────────────────────────────

  /** About to be handed to `halves` halves, each of which says [[done]] once it has played it; then
    * it goes back to `pool`, emptied. */
  private[game] def handedTo(halves: Int, pool: java.util.Queue[Tape]): Unit = {
    this.pool = pool
    readers.set(halves)
  }

  /** One half has played it (or will never: closed). The last lets go of what it says and puts it
    * back, to be written again. */
  private[game] def done(): Unit = if (readers.decrementAndGet() == 0) {
    forget()
    val back = pool
    pool = null
    if (back != null) back.offer(this)
  }

  /** Nothing in it: the references let go (the packets were sent), the arrays kept. */
  private[game] def forget(): Unit = {
    java.util.Arrays.fill(id.asInstanceOf[Array[AnyRef]], 0, size, null)
    java.util.Arrays.fill(notTo.asInstanceOf[Array[AnyRef]], 0, size, null)
    java.util.Arrays.fill(notTo2.asInstanceOf[Array[AnyRef]], 0, size, null)
    java.util.Arrays.fill(data.asInstanceOf[Array[AnyRef]], 0, size, null)
    java.util.Arrays.fill(data2.asInstanceOf[Array[AnyRef]], 0, size, null)
    java.util.Arrays.fill(data3.asInstanceOf[Array[AnyRef]], 0, size, null)
    java.util.Arrays.fill(player.asInstanceOf[Array[AnyRef]], 0, size, null)
    size = 0
    toEvery = 0L
    toOne = 0L
  }
}

private[server] object Tape {
  val ToCell: Byte = 0
  val ToPlayer: Byte = 1
  val Turned: Byte = 2
  val Left: Byte = 3
  val Introduce: Byte = 4
  val Gone: Byte = 5

  private val Start = 1024
}
