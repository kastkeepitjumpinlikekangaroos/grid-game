package com.gridgame.server.game

import com.gridgame.common.model.{Player, QuestLog}

/**
 * What a player takes with them through a gate into the next zone of the MMO's world (design/mmo.md,
 * *Crossing*; plans/mmo-scale-3-regions.md, *What is carried*): their character and health, every timed
 * effect on them, what they carry, each attack's clock and R's, their kills and deaths, their quests
 * (every one taken or handed in, with its kills: design/mmo.md, *Quests*), their gold (*Gold*), whoever
 * walks with them on an escort, by their health (*Escorts*), what they have drunk (*Taverns*), whoever walks
 * with them for hire (*Hirelings*), and the pets that follow them (*Pets*). Made by the
 * zone they leave as they step onto its pad (`Crossings.carry`), sent across the control link as JSON
 * (cluster/ZoneSpec), and put back on them by the zone they arrive in (`Carried.restore`).
 *
 * Every time is how far from the moment they crossed, so it means the same on a server whose clock
 * says another time: `...Ms` how long an effect had left (0: none), `...AgoMs` how long before it
 * something happened (-1: never). A burn or a poison goes on, and is nobody's: whatever it kills is
 * nobody's kill. A barrier comes down; its cooldown, and a phase's, go with them.
 */
final case class Carried(
    character: Byte,
    health: Int,
    kills: Int = 0,
    deaths: Int = 0,
    // Item types, one entry an item carried
    items: Seq[Byte] = Nil,
    frozenMs: Long = 0L,
    stunnedMs: Long = 0L,
    airborneMs: Long = 0L,
    airborneAgoMs: Long = -1L,
    ccImmuneMs: Long = 0L,
    rootedMs: Long = 0L,
    slowedMs: Long = 0L,
    slowMultiplier: Float = 1f,
    speedBoostMs: Long = 0L,
    shieldMs: Long = 0L,
    gemBoostMs: Long = 0L,
    // A blood drop's life steal (ItemEffects), how long it has left
    lifeStealMs: Long = 0L,
    // A burn: how long it has left, what a tick takes, how often, and when its last tick was
    burnMs: Long = 0L,
    burnPerTick: Int = 0,
    burnTickMs: Int = 0,
    burnTickAgoMs: Long = 0L,
    // A poison: its ticks and damage left, how often, and when its next tick falls due
    poisonTicks: Int = 0,
    poisonDamage: Int = 0,
    poisonTickMs: Int = 0,
    poisonNextMs: Long = 0L,
    // How long a phase has left (as a negative number, how long since it ended: a phase's cooldown
    // runs from its start), and when a barrier was last raised
    phasedMs: Long = Long.MinValue,
    barrierRaisedAgoMs: Long = -1L,
    // When the fight they were last in was (Crossing.FightMs)
    foughtAgoMs: Long = -1L,
    clocks: AttackClocks = AttackClocks.Fresh,
    // Their quest log: each quest taken or handed in, and its kills
    quests: Seq[QuestLog.Entry] = Nil,
    // The gold in their purse
    gold: Int = 0,
    // The health of the traveller walking with them, taking them home (design/mmo.md, *Escorts*: the
    // escort itself is among their quests); 0 for nobody
    escort: Int = 0,
    // How long they are drunk for yet (design/mmo.md, *Taverns*); 0, sober
    drunkMs: Long = 0L,
    // Whoever walks with them for hire (design/mmo.md, *Hirelings*): each by their place in the party, the look
    // they wear, how long their hire has left and their health; none for nobody
    hires: Seq[CarriedHire] = Nil,
    // The pets following them (design/mmo.md, *Pets*): a pet's id a place (Pet.MostAtOnce of them), 0 for an empty
    // one; none for nobody
    pets: Seq[Byte] = Nil) {

  override def toString: String =
    s"Carried{character $character, health $health, ${kills}k/${deaths}d, ${items.size} item(s)" +
      s"${if (quests.nonEmpty) s", ${quests.size} quest(s)" else ""}${if (gold > 0) s", $gold gold" else ""}" +
      s"${if (escort > 0) s", someone walking with them ($escort health)" else ""}" +
      s"${if (drunkMs > 0) s", drunk for ${drunkMs / 1000}s" else ""}" +
      s"${if (hires.nonEmpty) hires.mkString(", ", ", ", "") else ""}" +
      s"${if (pets.exists(_ != 0)) s", pets ${pets.mkString("/")}" else ""}}"
}

/** One of a player's hirelings as they cross with them (design/mmo.md, *Hirelings*): their place in the party
  * (Hireling.isPlace), the look they wear (a character's id), how long the hire has left and their health. */
final case class CarriedHire(place: Int, look: Int, ms: Long, health: Int) {
  override def toString: String = s"a hireling #$place ($health health, ${ms / 60000} minutes of hire left)"
}

/**
 * A player's attack clocks as they cross a gate (PacketValidator): for each of the four attacks
 * (AttackSlot: primary, Q, E, the burst), when its latest cast and the one before it were, how many
 * projectiles that cast had fired, and where its cooldown counts from; when their life began (a charge
 * is timed from it); and their last R. Each `...AgoMs` before the crossing, -1 for never.
 */
final case class AttackClocks(castAgoMs: Seq[Long], prevCastAgoMs: Seq[Long], fired: Seq[Int],
                              cooldownFromAgoMs: Seq[Long], lifeAgoMs: Long, lastResetAgoMs: Long)

object AttackClocks {
  /** Nothing cast, a life that began as they arrived, no R yet. */
  val Fresh: AttackClocks = AttackClocks(Seq.fill(4)(-1L), Seq.fill(4)(-1L), Seq.fill(4)(0), Seq.fill(4)(-1L), -1L, -1L)

  /** `at` as how long before `now` (-1 for 0, never). */
  private[game] def ago(at: Long, now: Long): Long = if (at <= 0L) -1L else Math.max(0L, now - at)

  /** How long before `now` back to a time (0 for -1, never). */
  private[game] def at(ago: Long, now: Long): Long = if (ago < 0L) 0L else now - ago
}

object Carried {
  /** How long from `now` an effect running until `until` has left (0 if none). */
  private def left(until: Long, now: Long): Long = Math.max(0L, until - now)

  /** What `p` carries through a gate at `now`, with these items, clocks, tally, quests, gold, whoever
    * walks with them (their health), how long they are drunk for, whoever walks with them for hire, and their
    * pets. */
  private[game] def of(p: Player, now: Long, items: Seq[Byte], clocks: AttackClocks, kills: Int, deaths: Int,
                       quests: Seq[QuestLog.Entry] = Nil, gold: Int = 0, escort: Int = 0, drunkMs: Long = 0L,
                       hires: Seq[CarriedHire] = Nil, pets: Seq[Byte] = Nil): Carried =
    Carried(
      character = p.getCharacterId,
      health = p.getHealth,
      kills = kills,
      deaths = deaths,
      items = items,
      frozenMs = left(p.getFrozenUntil, now),
      stunnedMs = left(p.getStunnedUntil, now),
      airborneMs = left(p.getAirborneUntil, now),
      airborneAgoMs = AttackClocks.ago(p.getAirborneFrom, now),
      ccImmuneMs = left(p.getCcImmuneUntil, now),
      rootedMs = left(p.getRootedUntil, now),
      slowedMs = left(p.getSlowedUntil, now),
      slowMultiplier = p.getSlowMultiplier,
      speedBoostMs = left(p.getSpeedBoostUntil, now),
      shieldMs = left(p.getShieldUntil, now),
      gemBoostMs = left(p.getGemBoostUntil, now),
      lifeStealMs = left(p.getLifeStealUntil, now),
      burnMs = left(p.getBurnUntil, now),
      burnPerTick = p.getBurnDamagePerTick,
      burnTickMs = p.getBurnTickMs,
      burnTickAgoMs = Math.max(0L, now - p.getLastBurnTick),
      poisonTicks = p.getPoisonTicksLeft,
      poisonDamage = p.getPoisonDamageLeft,
      poisonTickMs = p.getPoisonTickMs,
      poisonNextMs = p.getNextPoisonTickAt - now,
      phasedMs = if (p.getPhasedUntil == 0L) Long.MinValue else p.getPhasedUntil - now,
      barrierRaisedAgoMs = AttackClocks.ago(p.getBarrierRaisedAt, now),
      foughtAgoMs = AttackClocks.ago(p.getLastFoughtAt, now),
      clocks = clocks,
      quests = quests,
      gold = gold,
      escort = escort,
      drunkMs = drunkMs,
      hires = hires,
      pets = pets)

  /** Put what `c` says back on `p` at `now`: its effects, as long as each had left, on this server's
    * clock. Items, clocks, the tally, the quests, the gold and the drink are the zone's to put back
    * (Arrivals.arrive). */
  private[game] def restore(c: Carried, p: Player, now: Long): Unit = {
    def until(ms: Long): Long = if (ms > 0L) now + ms else 0L
    p.setHealth(c.health)
    p.setFrozenUntil(until(c.frozenMs))
    p.setStunnedUntil(until(c.stunnedMs))
    if (c.airborneMs > 0L) p.setAirborne(AttackClocks.at(c.airborneAgoMs, now), now + c.airborneMs)
    p.setCcImmuneUntil(until(c.ccImmuneMs))
    p.setRootedUntil(until(c.rootedMs))
    p.setSlowedUntil(until(c.slowedMs))
    p.setSlowMultiplier(c.slowMultiplier)
    p.setSpeedBoostUntil(until(c.speedBoostMs))
    p.setShieldUntil(until(c.shieldMs))
    p.setGemBoostUntil(until(c.gemBoostMs))
    p.setLifeStealUntil(until(c.lifeStealMs))
    if (c.burnMs > 0L && c.burnTickMs > 0) p.restoreBurn(now + c.burnMs, c.burnPerTick, c.burnTickMs, now - c.burnTickAgoMs)
    if (c.poisonTicks > 0) p.restorePoison(c.poisonTicks, c.poisonDamage, c.poisonTickMs, now + c.poisonNextMs)
    p.setPhasedUntil(if (c.phasedMs == Long.MinValue) 0L else now + c.phasedMs)
    p.setBarrierRaisedAt(AttackClocks.at(c.barrierRaisedAgoMs, now))
    p.setLastFoughtAt(AttackClocks.at(c.foughtAgoMs, now))
  }
}
