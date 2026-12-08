package com.gridgame.common.model

import com.gridgame.common.GameClock
import java.net.InetSocketAddress
import java.util.Objects
import java.util.UUID

class Player(
    private val id: UUID,
    private var name: String,
    @volatile private var position: Position,
    private var colorRGB: Int,
    @volatile private var health: Int = 100,
    private var maxHealth: Int = 100
) {
  Objects.requireNonNull(id, "Player ID cannot be null")
  Objects.requireNonNull(position, "Position cannot be null")

  // When the player's client was last heard from: written by the network's threads, read by the
  // server's cleanup loop, which takes a player it hasn't heard from in CLIENT_TIMEOUT_MS for gone
  @volatile private var lastUpdateTime: Long = GameClock.now()
  // Stored as AnyRef to avoid Netty dependency in common module; cast to Channel in server code
  private var tcpChannel: AnyRef = _
  private var udpAddress: InetSocketAddress = _
  private var direction: Direction = Direction.Down
  private var shieldUntil: Long = 0
  private var gemBoostUntil: Long = 0
  // A blood drop's life steal (ItemType.BloodDrop): every point of damage they deal heals them, until
  @volatile private var lifeStealUntil: Long = 0
  private var _chargeLevel: Int = 0
  private var frozenUntil: Long = 0
  // A stun is a freeze that is drawn differently: frozenUntil holds it, this only says which
  // of the two it is, so every "is frozen" gate keeps working untouched.
  private var stunnedUntil: Long = 0
  // A launch is a stun that throws them in the air (OnHitEffect.Launch): when it went up and when
  // it comes down, which the client draws as an arc. It always ends with the stun under it.
  @volatile private var airborneFrom: Long = 0
  @volatile private var airborneUntil: Long = 0
  private var ccImmuneUntil: Long = 0
  @volatile private var phasedUntil: Long = 0
  private var characterId: Byte = CharacterId.DEFAULT.id
  private var teamId: Byte = 0

  // Burn (DoT) state
  private var burnUntil: Long = 0
  private var burnDamagePerTick: Int = 0
  private var burnTickMs: Int = 0
  private var lastBurnTick: Long = 0
  private var burnOwnerId: UUID = _

  // Poison (DoT) state — a slot of its own, so a poison and a burn run at once. Counted in
  // ticks rather than timed out: each tick falls due a whole tickMs after the one before was
  // due, and the poison lasts until its last tick has landed. Timed out on the clock like a
  // burn, every bite lands up to a server tick late, the last one falls after the deadline, and
  // the poison comes up a tick short of the damage its def promises.
  private var poisonTicksLeft: Int = 0
  private var poisonDamageLeft: Int = 0
  private var poisonTickMs: Int = 0
  private var nextPoisonTickAt: Long = 0
  private var poisonOwnerId: UUID = _

  // Speed boost state
  private var speedBoostUntil: Long = 0

  // Root state (can't move but CAN attack)
  private var rootedUntil: Long = 0

  // Slow state (reduced movement speed)
  private var slowedUntil: Long = 0
  private var slowMultiplier: Float = 1.0f

  // Barrier state (BarrierCast): a shield wall carried in front, facing barrierAngle (world
  // radians). Up until barrierUntil, its whole time whatever its holder does: only a death, or
  // its holder's client saying its own timer has run out, drops it sooner, moving that to the
  // moment it dropped, which is what a client fades it out from. The cooldown counts from the
  // raise, so that is kept apart.
  @volatile private var barrierRaisedAt: Long = 0
  @volatile private var barrierUntil: Long = 0
  @volatile private var barrierAngle: Float = 0f

  // Health regen accumulator
  private var _regenAccumulator: Double = 0.0

  def getId: UUID = id

  def getName: String = name

  def setName(name: String): Unit = {
    this.name = name
  }

  def getPosition: Position = position

  def setPosition(position: Position): Unit = {
    this.position = Objects.requireNonNull(position, "Position cannot be null")
    this.lastUpdateTime = GameClock.now()
  }

  def getColorRGB: Int = colorRGB

  def setColorRGB(colorRGB: Int): Unit = {
    this.colorRGB = colorRGB
  }

  def getLastUpdateTime: Long = lastUpdateTime

  def updateHeartbeat(): Unit = {
    this.lastUpdateTime = GameClock.now()
  }

  def getTcpChannel: AnyRef = tcpChannel

  def setTcpChannel(channel: AnyRef): Unit = {
    this.tcpChannel = channel
  }

  def getUdpAddress: InetSocketAddress = udpAddress

  def setUdpAddress(address: InetSocketAddress): Unit = {
    this.udpAddress = address
  }

  def getDirection: Direction = direction

  def setDirection(direction: Direction): Unit = {
    this.direction = direction
  }

  def getHealth: Int = health

  def getMaxHealth: Int = maxHealth

  def setMaxHealth(mh: Int): Unit = {
    this.maxHealth = mh
  }

  def setHealth(h: Int): Unit = {
    this.health = Math.max(0, Math.min(maxHealth, h))
  }

  /**
   * Take `amount` damage. True if this is the blow that killed the player: however many hits
   * land together, from whichever threads (projectile tick, burn tick), exactly one of them sees
   * the player go from alive to dead, so a death is scored and a respawn scheduled once.
   */
  def damage(amount: Int): Boolean = synchronized {
    val wasAlive = health > 0
    // A fight a gate won't let them out of for a while (Crossing.FightMs)
    if (amount > 0) lastFoughtAt = GameClock.now()
    setHealth(health - amount)
    val killed = wasAlive && health <= 0
    // The dead hold nothing up
    if (killed) dropBarrier()
    killed
  }

  // Server side: how many times the server has put this player somewhere their client didn't —
  // a pull, a knockback, a respawn, a freeze holding them in place. The client sends back the
  // count it has seen with every position, which is how the server tells a step sent before
  // the client knew about the move (drop it) from one sent after (apply it).
  @volatile private var serverMoves: Int = 0

  def getServerMoves: Int = serverMoves

  /** The server has just moved (or pinned) this player. Returns the new count. */
  def recordServerMove(): Int = synchronized {
    serverMoves += 1
    serverMoves
  }

  // How many of those moves were knockbacks (a Push), counted the same way and sent with every
  // update about the player, so each client can tell a shove from a teleport and draw it as one.
  // On a client, the count the server's latest word on this player carried.
  @volatile private var knockbacks: Int = 0

  def getKnockbacks: Int = knockbacks

  /** Server side: the server is knocking this player back. Returns the new count. */
  def recordKnockback(): Int = synchronized {
    knockbacks += 1
    knockbacks
  }

  /** Client side: the count the server's word on this player carried. */
  def setKnockbacks(n: Int): Unit = { knockbacks = n }

  def getShieldUntil: Long = shieldUntil

  def setShieldUntil(until: Long): Unit = {
    this.shieldUntil = until
  }

  /** A shield (the item's), or an arrival's safety through a gate, which nothing strikes either and
    * every client draws as one. */
  def hasShield: Boolean = GameClock.now() < shieldUntil || isSafe

  // Server side, the MMO's world: an arrival can't be hurt, nor hurt anyone, until then (Crossing.SafeMs),
  // unless they act first, which ends it; and when they last took or dealt damage (Crossing.FightMs)
  @volatile private var safeUntil: Long = 0
  @volatile private var lastFoughtAt: Long = 0
  @volatile private var crossing = false

  def getSafeUntil: Long = safeUntil
  def setSafeUntil(until: Long): Unit = { safeUntil = until }
  /** Just arrived through a gate (or at the hub), and not yet acted: nothing strikes them. */
  def isSafe: Boolean = GameClock.now() < safeUntil
  /** They acted: an arrival's safety, if any is left, is over. */
  def endSafety(): Unit = if (safeUntil != 0L) safeUntil = 0L

  // Client side, the MMO's world: the server says a town wants them (Townsfolk.WantedFlag, on every
  // update about them). The server keeps its own list (server/game Towns), not this
  @volatile private var wantedByTown = false
  def isWantedByTown: Boolean = wantedByTown
  def setWantedByTown(wanted: Boolean): Unit = wantedByTown = wanted

  /** Client side, the MMO's world: how drunk they look, as the server says (Tavern's level, on every update
    * about them) and since when they last drank (design/mmo.md, *Taverns*). The server keeps its own (server/game
    * Taverns), not this. */
  val drunk: Drunkenness = new Drunkenness

  def getLastFoughtAt: Long = lastFoughtAt
  def setLastFoughtAt(at: Long): Unit = { lastFoughtAt = at }
  /** They dealt damage (or took it: [[damage]] notes that itself) now. */
  def fought(): Unit = { lastFoughtAt = GameClock.now() }

  /** Have they stepped onto a gate's pad and gone (server side, once)? True for whoever asks first. */
  def startCrossing(): Boolean = synchronized { if (crossing) false else { crossing = true; true } }
  def isCrossing: Boolean = crossing

  def getGemBoostUntil: Long = gemBoostUntil

  def setGemBoostUntil(until: Long): Unit = {
    this.gemBoostUntil = until
  }

  def hasGemBoost: Boolean = GameClock.now() < gemBoostUntil

  def getLifeStealUntil: Long = lifeStealUntil

  def setLifeStealUntil(until: Long): Unit = {
    this.lifeStealUntil = until
  }

  /** Does every point of damage they deal heal them (a blood drop)? */
  def hasLifeSteal: Boolean = GameClock.now() < lifeStealUntil

  def getChargeLevel: Int = _chargeLevel

  def setChargeLevel(level: Int): Unit = {
    this._chargeLevel = Math.max(0, Math.min(100, level))
  }

  def getFrozenUntil: Long = frozenUntil

  def setFrozenUntil(until: Long): Unit = {
    this.frozenUntil = until
  }

  def isFrozen: Boolean = GameClock.now() < frozenUntil

  def isCCImmune: Boolean = GameClock.now() < ccImmuneUntil

  def getCcImmuneUntil: Long = ccImmuneUntil
  def setCcImmuneUntil(until: Long): Unit = { ccImmuneUntil = until }

  /** Try to freeze this player. Returns false if already frozen, CC immune, or phased. */
  def tryFreeze(durationMs: Long): Boolean = {
    if (isFrozen || isCCImmune || isPhased) return false
    val now = GameClock.now()
    frozenUntil = now + durationMs
    stunnedUntil = 0
    airborneUntil = 0
    ccImmuneUntil = frozenUntil + com.gridgame.common.Constants.CC_IMMUNITY_MS
    true
  }

  def getStunnedUntil: Long = stunnedUntil

  def setStunnedUntil(until: Long): Unit = {
    this.stunnedUntil = until
  }

  /** A stunned player is frozen too — this is only what the client draws over them. */
  def isStunned: Boolean = GameClock.now() < stunnedUntil

  /**
   * Try to stun this player: a freeze by another name, with the same rules, the same timer and
   * the same CC immunity after it, so everything that already refuses to move, fire or cast
   * while frozen refuses while stunned without knowing stuns exist.
   */
  def tryStun(durationMs: Long): Boolean = {
    if (isFrozen || isCCImmune || isPhased) return false
    val now = GameClock.now()
    frozenUntil = now + durationMs
    stunnedUntil = frozenUntil
    airborneUntil = 0
    ccImmuneUntil = frozenUntil + com.gridgame.common.Constants.CC_IMMUNITY_MS
    true
  }

  /** Try to knock this player up into the air: a stun (tryStun, the same rules), and in the air for
    * as long as it holds them. */
  def tryLaunch(durationMs: Long): Boolean = {
    if (!tryStun(durationMs)) return false
    airborneFrom = GameClock.now()
    airborneUntil = stunnedUntil
    true
  }

  /** In the air from a launch (only ever while stunned by it). */
  def isAirborne: Boolean = GameClock.now() < airborneUntil
  def getAirborneFrom: Long = airborneFrom
  def getAirborneUntil: Long = airborneUntil

  /** What a client heard of a launch: up at `from` (when it first heard), down at `until`; 0 is on
    * the ground. */
  def setAirborne(from: Long, until: Long): Unit = {
    airborneFrom = from
    airborneUntil = until
  }

  def getPhasedUntil: Long = phasedUntil

  def setPhasedUntil(until: Long): Unit = {
    this.phasedUntil = until
  }

  def isPhased: Boolean = GameClock.now() < phasedUntil

  def getCharacterId: Byte = characterId

  def setCharacterId(id: Byte): Unit = {
    this.characterId = id
    // The character's own, but for one of a town's people, a traveller walking with someone or a hireling,
    // who wear a character's look and are tougher than it (Townsfolk.healthOf, Escort.healthOf,
    // Hireling.healthOf): both ends ask here, so a health bar has the right whole
    val look = CharacterDef.get(id)
    this.maxHealth =
      if (Escort.is(this.id)) Escort.healthOf(look)
      else if (Hireling.is(this.id)) Hireling.healthOf(look)
      else Townsfolk.healthOf(this.id, look)
  }

  def getTeamId: Byte = teamId

  def setTeamId(id: Byte): Unit = {
    this.teamId = id
  }

  // Burn accessors
  def isBurning: Boolean = GameClock.now() < burnUntil

  def getBurnUntil: Long = burnUntil

  def getBurnDamagePerTick: Int = burnDamagePerTick

  def getBurnTickMs: Int = burnTickMs

  def getLastBurnTick: Long = lastBurnTick

  def setLastBurnTick(t: Long): Unit = { lastBurnTick = t }

  def getBurnOwnerId: UUID = burnOwnerId

  def applyBurn(totalDamage: Int, durationMs: Int, tickMs: Int, ownerId: UUID): Unit = {
    val now = GameClock.now()
    this.burnUntil = now + durationMs
    this.burnTickMs = tickMs
    val numTicks = durationMs / tickMs
    this.burnDamagePerTick = if (numTicks > 0) totalDamage / numTicks else totalDamage
    this.lastBurnTick = now
    this.burnOwnerId = ownerId
  }

  def clearBurn(): Unit = {
    this.burnUntil = 0
    this.burnDamagePerTick = 0
  }

  /** A burn carried through a gate (server/game Carried): as it was, until `until`, a tick every
    * `tickMs` taking `perTick`, its last at `lastTick`, and nobody's: whatever it kills is nobody's kill. */
  def restoreBurn(until: Long, perTick: Int, tickMs: Int, lastTick: Long): Unit = {
    this.burnUntil = until
    this.burnDamagePerTick = perTick
    this.burnTickMs = tickMs
    this.lastBurnTick = lastTick
    this.burnOwnerId = null
  }

  def getPoisonTicksLeft: Int = poisonTicksLeft
  def getPoisonDamageLeft: Int = poisonDamageLeft
  def getPoisonTickMs: Int = poisonTickMs

  /** A poison carried through a gate: its ticks and damage left, a tick every `tickMs`, the next at
    * `nextTickAt`, and nobody's. */
  def restorePoison(ticksLeft: Int, damageLeft: Int, tickMs: Int, nextTickAt: Long): Unit = synchronized {
    this.poisonTicksLeft = ticksLeft
    this.poisonDamageLeft = damageLeft
    this.poisonTickMs = Math.max(1, tickMs)
    this.nextPoisonTickAt = nextTickAt
    this.poisonOwnerId = null
  }

  // Poison accessors
  /** Poisoned until the last tick has landed. On the client, where nothing ticks it, until the
    * server's updates stop saying so (clearPoison). */
  def isPoisoned: Boolean = poisonTicksLeft > 0

  /** What the next tick will take: the damage left over the ticks left, so they add up to the
    * total exactly rather than losing the remainder of an uneven split. */
  def getPoisonDamagePerTick: Int = if (poisonTicksLeft > 0) poisonDamageLeft / poisonTicksLeft else 0

  def getNextPoisonTickAt: Long = nextPoisonTickAt

  def getPoisonOwnerId: UUID = poisonOwnerId

  /** Poison this player: `totalDamage` over `durationMs`, a tick every `tickMs`. A new poison
    * replaces the one running, as a new burn does. Under the lock the ticks are taken under, so
    * a tick can't read half of the old poison and half of the new. */
  def applyPoison(totalDamage: Int, durationMs: Int, tickMs: Int, ownerId: UUID): Unit = synchronized {
    val tick = Math.max(1, tickMs)
    this.poisonTickMs = tick
    this.poisonTicksLeft = Math.max(1, durationMs / tick)
    this.poisonDamageLeft = Math.max(0, totalDamage)
    this.nextPoisonTickAt = GameClock.now() + tick
    this.poisonOwnerId = ownerId
  }

  /** Take the poison's next tick if it has fallen due by `now`: the damage it does, or -1 when
    * none is due. Callers hold the player's lock, so two ticks can't both take the same one. */
  def takePoisonTick(now: Long): Int = {
    if (poisonTicksLeft <= 0 || now < nextPoisonTickAt) return -1
    val dmg = poisonDamageLeft / poisonTicksLeft
    poisonDamageLeft -= dmg
    poisonTicksLeft -= 1
    nextPoisonTickAt += poisonTickMs
    dmg
  }

  def clearPoison(): Unit = {
    this.poisonTicksLeft = 0
    this.poisonDamageLeft = 0
  }

  // Speed boost accessors
  def hasSpeedBoost: Boolean = GameClock.now() < speedBoostUntil

  def getSpeedBoostUntil: Long = speedBoostUntil

  def setSpeedBoostUntil(until: Long): Unit = { this.speedBoostUntil = until }

  // Root accessors
  def isRooted: Boolean = GameClock.now() < rootedUntil

  def getRootedUntil: Long = rootedUntil

  def setRootedUntil(until: Long): Unit = { this.rootedUntil = until }

  /** Try to root this player. Returns false if CC immune or phased. */
  def tryRoot(durationMs: Long): Boolean = {
    if (isCCImmune || isPhased) return false
    val now = GameClock.now()
    rootedUntil = now + durationMs
    ccImmuneUntil = rootedUntil + com.gridgame.common.Constants.CC_IMMUNITY_MS
    true
  }

  // Slow accessors
  def isSlowed: Boolean = GameClock.now() < slowedUntil

  def getSlowedUntil: Long = slowedUntil

  def getSlowMultiplier: Float = slowMultiplier

  def setSlowedUntil(until: Long): Unit = { this.slowedUntil = until }

  def setSlowMultiplier(m: Float): Unit = { this.slowMultiplier = m }

  /** Try to slow this player. Returns false if CC immune or phased. */
  def trySlow(durationMs: Long, multiplier: Float): Boolean = {
    if (isCCImmune || isPhased) return false
    val now = GameClock.now()
    slowedUntil = now + durationMs
    slowMultiplier = multiplier
    true
  }

  def clearSlow(): Unit = {
    this.slowedUntil = 0
    this.slowMultiplier = 1.0f
  }

  // Barrier accessors
  def hasBarrier: Boolean = GameClock.now() < barrierUntil

  def getBarrierUntil: Long = barrierUntil

  def setBarrierUntil(until: Long): Unit = { this.barrierUntil = until }

  def getBarrierRaisedAt: Long = barrierRaisedAt

  def setBarrierRaisedAt(at: Long): Unit = { this.barrierRaisedAt = at }

  def getBarrierAngle: Float = barrierAngle

  def setBarrierAngle(radians: Float): Unit = { this.barrierAngle = radians }

  /** Raise a barrier facing `angle` (world radians) for `durationMs` from `now`. */
  def raiseBarrier(now: Long, durationMs: Int, angle: Float): Unit = {
    this.barrierAngle = angle
    this.barrierRaisedAt = now
    this.barrierUntil = now + durationMs
  }

  /** Drop the barrier, if it is up: it ends now. */
  def dropBarrier(): Unit = {
    val now = GameClock.now()
    if (now < barrierUntil) barrierUntil = now
  }

  // Health regen accessors
  def getRegenAccumulator: Double = _regenAccumulator
  def addRegenAccumulator(amount: Double): Unit = { _regenAccumulator += amount }
  def subtractRegenAccumulator(amount: Double): Unit = { _regenAccumulator -= amount }
  def resetRegenAccumulator(): Unit = { _regenAccumulator = 0.0 }

  def isDead: Boolean = health <= 0

  override def equals(obj: Any): Boolean = {
    obj match {
      case that: Player => this.id.equals(that.id)
      case _ => false
    }
  }

  override def hashCode(): Int = id.hashCode()

  override def toString: String = {
    s"Player{id=${id.toString.substring(0, 8)}, name='$name', position=$position}"
  }
}

object Player {
  def generateColorFromUUID(id: UUID): Int = {
    val hash = id.getLeastSignificantBits
    val hue = (hash % 360) / 360.0f
    val saturation = 0.7f
    val brightness = 0.9f

    val rgb = java.awt.Color.HSBtoRGB(hue, saturation, brightness)
    0xFF000000 | (rgb & 0x00FFFFFF)
  }
}
