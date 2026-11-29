package com.gridgame.common.model

/**
 * A drink a tavern pours (design/mmo.md, *Taverns*): drunk on the spot, at the bar, for gold.
 *
 * @param id    its number on the wire (a GOLD DRINK's [39]) and in the catalogs (`drink.<id>.name`)
 * @param key   what the code calls it
 * @param name  what it is called, in English (the catalogs have the rest)
 * @param price what it costs, in gold
 * @param desc  what its row on the barkeep's card says of it
 */
final case class Drink(id: Byte, key: String, name: String, price: Int, desc: String)

/**
 * A town's tavern in the MMO's world (design/mmo.md, *Taverns*): its barkeep stands behind its bar and
 * pours, for a little gold, a beer, drunk there and then. The rules both ends keep: what a tavern pours,
 * for how much, who pours it, and how drunk it makes whoever drinks it and for how long. The server holds a
 * player to them (server/game `Taverns`), the client offers only what they allow and draws what they say
 * (client/game `Gold`, render `QuestPanel`, `world/DrunkPainter`).
 *
 * **Drunk is a time**: each drink puts [[MsPerDrink]] more of it in a player, counted from now or from when
 * the last would have worn off, whichever is later; what is in them wears off as the time passes, a death
 * takes all of it away, and it is carried through a gate or a door as their effects are. **How drunk** is the
 * drinks still in them, [[drinksIn]] (the time left over [[MsPerDrink]], up), told to everyone as one of
 * four levels ([[levelOf]]: sober, tipsy at one, drunk at two or three, smashed at four and more), two bits of
 * every PLAYER_UPDATE ([[DrunkShift]]). **Six in a player at once is enough** ([[MostDrinks]]): no barkeep
 * pours a seventh until one has worn off.
 *
 * It is all for the fun of it (the owner's ask: "cheap beer ... some fun visuals when you drink to make it
 * fun"): the world sways and doubles on the drinker's own screen, and everyone sees them sway and hiccup,
 * but nothing in the game is changed by it, not a step, a shot or a blow.
 */
object Tavern {
  /** The building a barkeep keeps (WorldRegistry.MmoBuildings' second). A constant, so NpcDef's list,
    * which names it, never waits on this object. */
  final val Building = "tavern"

  /** A beer: cheap, the ask. Five gold, a fifth of a heart and what the least of the mobs drops. */
  val Beer: Drink = Drink(1, "beer", "Beer", 5, "Cheap, cold and frothy. The room sways a little.")

  /** What a tavern pours, in the order its card lists them. */
  val Drinks: IndexedSeq[Drink] = IndexedSeq(Beer)

  /** The drink with this id, if a tavern pours it; else null (an id a client made up). */
  def drinkOf(id: Byte): Drink = {
    var i = 0
    while (i < Drinks.size) {
      if (Drinks(i).id == id) return Drinks(i)
      i += 1
    }
    null
  }

  /** How long a drink stays in whoever drinks it. */
  final val MsPerDrink = 40000L

  /** The most drinks in a player at once: a barkeep pours none past this. */
  final val MostDrinks = 6

  // How drunk: the levels everyone is told, and what each is called
  final val Sober = 0
  final val Tipsy = 1
  final val Drunk = 2
  final val Smashed = 3

  /** How many drinks are still in whoever has `msLeft` of drunk left (the time over MsPerDrink, up). */
  def drinksIn(msLeft: Long): Int =
    if (msLeft <= 0L) 0 else Math.min(Int.MaxValue.toLong, (msLeft + MsPerDrink - 1) / MsPerDrink).toInt

  /** How drunk whoever has `msLeft` of it left is: sober, tipsy at one drink, drunk at two or three, smashed
    * at four and more. */
  def levelOf(msLeft: Long): Int = {
    val n = drinksIn(msLeft)
    if (n <= 0) Sober else if (n == 1) Tipsy else if (n <= 3) Drunk else Smashed
  }

  /** Whether whoever has `msLeft` of drunk left may be poured another: fewer than MostDrinks in them. */
  def mayPour(msLeft: Long): Boolean = drinksIn(msLeft) < MostDrinks

  /** When whoever would be sober at `soberAt` (a time; nothing, or a time past, for someone sober) is sober
    * once they drink another at `now`. */
  def soberAfterOneMore(soberAt: Long, now: Long): Long = Math.max(now, soberAt) + MsPerDrink

  // Where the level is in a PLAYER_UPDATE: bits 5 and 6 of its effect flags 2 (common/protocol/CLAUDE.md)
  final val DrunkShift = 5
  final val DrunkMask = 0x60

  /** A level as the bits of an update's effect flags 2 that say it. */
  def flagsOf(level: Int): Int = (Math.max(Sober, Math.min(Smashed, level)) << DrunkShift) & DrunkMask

  /** The level an update's effect flags 2 say. */
  def levelIn(flags2: Int): Int = (flags2 & DrunkMask) >>> DrunkShift

  /**
   * Whoever of `world`'s people keeps a tavern and stands near enough (px, py) to order from (as near as a
   * talk: `Quest.TalkCells`, and `slack` more), the nearest of them; else null. Allocates nothing.
   */
  def barkeepNear(world: WorldData, px: Double, py: Double, slack: Double = 0.0): Npc = {
    if (world == null) return null
    var best: Npc = null
    var least = Quest.TalkCells + slack
    var i = 0
    while (i < world.npcCount) {
      val n = world.npcAt(i)
      val who = n.who
      if (who != null && who.keepsTavern) {
        val d = n.cellsFrom(px, py)
        if (d <= least) { least = d; best = n }
      }
      i += 1
    }
    best
  }
}

/**
 * How drunk someone looks, on a client (design/mmo.md, *Taverns*; client/render `world/DrunkPainter`): the
 * level the server last said of them (`Tavern`'s, two bits of every update about them) and how far the look
 * has come toward it. A level said eases the look over to its own ([[intensity]]: in over a few seconds as a
 * drink takes hold, out more slowly as it wears off), so nothing in it switches from one frame to the next; and
 * when they last drank ([[drankAt]], a GOLD DRANK heard), which their drinking is drawn from. Written by the
 * packet thread, read by the render thread: each field alone, and a frame that reads two of a change apart
 * draws one frame a little off, which nobody sees. Times are the system's (a client's animations: common/CLAUDE.md).
 */
final class Drunkenness {
  @volatile private var level = Tavern.Sober
  @volatile private var from = 0f
  @volatile private var to = 0f
  @volatile private var changedAt = 0L
  /** When they last drank (System.currentTimeMillis), or 0: never in this life. */
  @volatile var drankAt = 0L

  /** The level the server last said. */
  def current: Int = level

  /** The server says they are `lvl` drunk, at `now`: eased over to it from wherever the look is. */
  def heard(lvl: Int, now: Long): Unit = {
    val l = Math.max(Tavern.Sober, Math.min(Tavern.Smashed, lvl))
    if (l == level) return
    from = intensity(now)
    to = Drunkenness.lookOf(l)
    changedAt = now
    level = l
  }

  /** Sober at once (a death, a new match): nothing to ease out of. */
  def reset(): Unit = { level = Tavern.Sober; from = 0f; to = 0f; changedAt = 0L; drankAt = 0L }

  /** How drunk they look at `now`: 0 sober to 1 as drunk as anyone gets. Allocates nothing. */
  def intensity(now: Long): Float = {
    val target = to
    val start = from
    if (start == target) return target
    val over = if (target > start) Drunkenness.InMs else Drunkenness.OutMs
    val t = (now - changedAt).toFloat / over
    if (t >= 1f) target
    else if (t <= 0f) start
    else start + (target - start) * (t * t * (3f - 2f * t))
  }
}

object Drunkenness {
  /** How drunk each level looks, 0 to 1. */
  def lookOf(level: Int): Float = level match {
    case Tavern.Tipsy => 0.38f
    case Tavern.Drunk => 0.70f
    case Tavern.Smashed => 1f
    case _ => 0f
  }

  /** How long a drink takes to take hold, and drunk to wear off, from one level to the next. */
  final val InMs = 2600f
  final val OutMs = 4500f
}
