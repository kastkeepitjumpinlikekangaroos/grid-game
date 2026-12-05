package com.gridgame.client.game

import com.gridgame.client.diagnostics.Diagnostics
import com.gridgame.common.diagnostics.Recording.NoticedKind
import com.gridgame.client.audio.AudioManager
import com.gridgame.common.Constants
import com.gridgame.common.model._
import com.gridgame.common.protocol._

import java.util.UUID
import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.atomic.AtomicLong
import java.util.concurrent.atomic.AtomicReference

/**
 * Us: who we are and what we play as, where we are, our health, death and respawn, and the
 * effects on us. We move our own player and tell the server every step ([[sendPositionUpdate]]);
 * the server's word on us ([[handleOwnUpdate]]) sets our health and effects, and moves us only
 * when it is a server move we haven't taken yet (see Position authority in the server docs).
 */
trait LocalPlayer { this: GameClient =>
  // Written as we log in (the FX thread), read by the packet thread, the render thread and the
  // heartbeat's: a heartbeat under the id from before the login is one the server drops
  @volatile private[game] var localPlayerId: UUID = UUID.randomUUID()
  private[game] var localColorRGB: Int = Player.generateColorFromUUID(localPlayerId)
  private[game] val localPosition: AtomicReference[Position] = new AtomicReference(
    initialWorld.getValidSpawnPoint()
  )
  private[game] val localDirection: AtomicReference[Direction] = new AtomicReference(Direction.Down)
  // Which way we are drawn facing: the way we last stepped or attacked as the screen sees it
  // (SpriteSheet.facing), which is not localDirection, the world's own axes the rules go by
  private[game] val localFacing: AtomicReference[Direction] = new AtomicReference(Direction.Down)
  private[game] val localHealth: AtomicInteger = new AtomicInteger(100)
  @volatile var localTeamId: Byte = 0
  @volatile var selectedCharacterId: Byte = CharacterId.DEFAULT.id

  @volatile private[game] var isDead = false
  @volatile var isRespawning: Boolean = false
  private val localDeathTime: AtomicLong = new AtomicLong(0)
  @volatile private var rejoinListener: () => Unit = _

  // The effects on us, each until a time on our clock
  private val frozenUntil: AtomicLong = new AtomicLong(0)
  private[game] val phasedUntil: AtomicLong = new AtomicLong(0)
  private val burningUntil: AtomicLong = new AtomicLong(0)
  private val speedBoostUntil: AtomicLong = new AtomicLong(0)
  // When we last cast a haste of our own (hasteCast): the server's updates sent before it heard of
  // the cast still arrive without the boost for a round trip, and mustn't take it back off us
  private val hasteCastAt: AtomicLong = new AtomicLong(0)
  private val rootedUntil: AtomicLong = new AtomicLong(0)
  private val slowedUntil: AtomicLong = new AtomicLong(0)
  // A stun is a freeze the client draws differently, so it comes with the frozen flag set too
  private val stunnedUntil: AtomicLong = new AtomicLong(0)
  // Knocked up into the air by a Launch: from when we first heard of it until the stun under it ends
  private val airborneFrom: AtomicLong = new AtomicLong(0)
  private val airborneUntil: AtomicLong = new AtomicLong(0)
  private val poisonedUntil: AtomicLong = new AtomicLong(0)
  // How strong the slow we are under is (packet byte [52]). A Slow(_, 0.3f) really is 30% of
  // our pace; every slow used to be a flat half whatever its def said, which is what we assume
  // until the server tells us.
  private val DEFAULT_SLOW_MULTIPLIER = 0.5f
  // How long after casting a haste an update without the boost is taken to have been sent before the
  // server heard of it: a round trip and then some
  private val HASTE_PREDICTION_MS = 600L
  @volatile private[game] var slowMultiplier: Float = DEFAULT_SLOW_MULTIPLIER

  // Server moves we have taken (Player.getServerMoves): pulls, knockbacks, respawns, freezes,
  // corrections. Sent with every position; the server drops positions sent before a move we
  // hadn't seen yet. Reset each match, since each match counts its own.
  @volatile private[game] var serverMovesSeen: Int = 0
  // And how many of them were knockbacks (Player.getKnockbacks): a move one made is slid, not
  // jumped (KnockbackSlide). Reset with it.
  @volatile private[game] var knockbacksSeen: Int = 0

  def getSelectedCharacterDef: CharacterDef = CharacterDef.get(selectedCharacterId)

  def getSelectedCharacterMaxHealth: Int = getSelectedCharacterDef.maxHealth

  def getLocalPlayerId: UUID = localPlayerId
  def getLocalColorRGB: Int = localColorRGB
  def getLocalPosition: Position = localPosition.get()
  def getLocalDirection: Direction = localDirection.get()

  /** Which way we are drawn facing: the way we last stepped, or attacked, as the screen sees it. */
  def getLocalFacing: Direction = localFacing.get()
  def getLocalHealth: Int = localHealth.get()
  def getIsDead: Boolean = isDead
  def getLocalDeathTime: Long = localDeathTime.get()

  def isPhased: Boolean = System.currentTimeMillis() < phasedUntil.get()
  def isFrozen: Boolean = System.currentTimeMillis() < frozenUntil.get()
  def isBurning: Boolean = System.currentTimeMillis() < burningUntil.get()
  def hasSpeedBoost: Boolean = System.currentTimeMillis() < speedBoostUntil.get()
  def isRooted: Boolean = System.currentTimeMillis() < rootedUntil.get()
  def isSlowed: Boolean = System.currentTimeMillis() < slowedUntil.get()
  def isStunned: Boolean = System.currentTimeMillis() < stunnedUntil.get()
  def isAirborne: Boolean = System.currentTimeMillis() < airborneUntil.get()
  def getAirborneFrom: Long = airborneFrom.get()
  def getAirborneUntil: Long = airborneUntil.get()
  def isPoisoned: Boolean = System.currentTimeMillis() < poisonedUntil.get()
  def getSlowMultiplier: Float = slowMultiplier

  /**
   * We cast a haste of our own (a ground slam whose projectile speeds its caster up): we walk at its
   * pace from now, as a phase starts at our cast, rather than a round trip later when the server's
   * word of it comes back. The server's own boost (bytes [59-60] of its updates) takes over when it
   * does, and a cast it refused ends with the next update after the round trip.
   */
  private[game] def hasteCast(durationMs: Int): Unit = {
    val now = System.currentTimeMillis()
    hasteCastAt.set(now)
    if (now + durationMs > speedBoostUntil.get()) speedBoostUntil.set(now + durationMs)
  }

  /** None of the effects on us any more (a new life), and nothing of the death before it. */
  private[game] def clearEffects(): Unit = {
    frozenUntil.set(0)
    phasedUntil.set(0)
    burningUntil.set(0)
    speedBoostUntil.set(0)
    hasteCastAt.set(0)
    rootedUntil.set(0)
    slowedUntil.set(0)
    stunnedUntil.set(0)
    airborneFrom.set(0)
    airborneUntil.set(0)
    poisonedUntil.set(0)
    slowMultiplier = DEFAULT_SLOW_MULTIPLIER
    localDeathTime.set(0)
  }

  private def getEffectFlags: Int = {
    (if (hasShield) 0x01 else 0) | (if (hasGemBoost) 0x02 else 0) | (if (isFrozen) 0x04 else 0) | (if (isPhased) 0x08 else 0) | (if (isBurning) 0x10 else 0) | (if (hasSpeedBoost) 0x20 else 0) | (if (isRooted) 0x40 else 0) | (if (isSlowed) 0x80 else 0)
  }

  private def getEffectFlags2: Int =
    (if (isStunned) 0x01 else 0) | (if (isPoisoned) 0x02 else 0) | (if (hasBarrier) 0x04 else 0)

  private def getSlowPercent: Int = if (isSlowed) Math.round(slowMultiplier * 100f) else 0

  // When we last told the server where we are (resendPositionIfQuiet)
  private val positionSentAt = new java.util.concurrent.atomic.AtomicLong(0L)

  /** Has the server said where it put us in this match (our join echo)? Until it has, where we are is
    * wherever setWorld left us, which it mustn't be told (handleOwnJoin). */
  @volatile private[game] var placed = false

  /** Has the server put us somewhere in this match yet (our join echo)? Until then where we are drawn
    * is a stand-in: the HUD names no region of the MMO's world from it. */
  def isPlaced: Boolean = placed

  /**
   * Say where we are again when nothing has for POSITION_RESEND_MS. Every update is a datagram, and
   * we sent one only as we moved: the last step of a walk lost on the way, or a dash's landing,
   * left the server — and everyone it relays us to — with us somewhere else for as long as we stood
   * still. Called every frame of a match, last (GLKeyboardHandler.update). Not in a dash, which says
   * where it is every frame and then where it lands: said between the two after a frame that hitched,
   * a dash's last cell took the landing's place as the first update after it, and the landing was
   * judged as a step (PacketValidator.dashLanding; found by RosterSweepTest).
   */
  def resendPositionIfQuiet(): Unit =
    if (!isDead && !isSwooping && System.currentTimeMillis() - positionSentAt.get() >= Constants.POSITION_RESEND_MS)
      sendPositionUpdate(localPosition.get())

  /** Tell the server where we are, and everything else about us it relays: health, charge, our
    * effects, our barrier and which way it faces. */
  private[game] def sendPositionUpdate(position: Position): Unit = {
    // Nothing of where we are before the server has said where it put us: a key held as the match
    // began sent steps from wherever setWorld had left us, out of bounds or, near enough the real
    // spawn, taken as a step there (found by LossyNetworkFuzzTest)
    if (!placed) return
    positionSentAt.set(System.currentTimeMillis())
    // With a barrier up, where we aim is where it faces
    val barrierUp = hasBarrier
    val aim = if (barrierUp) getAimAngle else 0f
    send(new PlayerUpdatePacket(
      sequenceNumber.getAndIncrement(),
      localPlayerId,
      Packet.getCurrentTimestamp,
      position,
      localColorRGB,
      localHealth.get(),
      getChargeLevel,
      getEffectFlags,
      selectedCharacterId,
      localTeamId,
      serverMovesSeen,
      getEffectFlags2,
      if (barrierUp) PlayerUpdatePacket.encodeAimAngle(aim) else 0,
      getSlowPercent
    ))
    barrierAnnounced = barrierUp
    if (barrierUp) {
      lastBarrierSentAt.set(System.currentTimeMillis())
      lastBarrierSentAngle = aim
    }
  }

  /** The server's word on us: our health and the effects on us, and a position only when it is
    * a server move we haven't taken yet. Only the newest word counts (OtherPlayers.newWordOn): an
    * update that overtook another, or was overtaken by our death or respawn, is old news. */
  private[game] def handleOwnUpdate(updatePacket: PlayerUpdatePacket): Unit = {
    if (!newWordOn(localPlayerId, updatePacket.getSequenceNumber)) return
    val serverHealth = updatePacket.getHealth
    // Hurt: a fight a gate won't let us out of for a while (ZoneChange)
    if (serverHealth < localHealth.get() && placed) fought()
    localHealth.set(serverHealth)

    // Handle effect flags from server. A hold (a freeze or a stun), a root and a slow last as long
    // as the update says they have left (bytes [61-63]): with the flag alone, armed for 5s or 3s
    // when it first came and lifted by the next update without it, we were held until the server
    // next happened to say anything about us — a regeneration tick, up to most of a second after
    // a 400ms stun had ended, or at full health nothing at all, and a 2s snare held us for 3.
    val flags = updatePacket.getEffectFlags
    val now = System.currentTimeMillis()
    if ((flags & 0x04) != 0) {
      frozenUntil.set(GameClient.effectEnds(updatePacket.getHeldMs, frozenUntil.get(), now, 5000))
    } else {
      frozenUntil.set(0)
    }
    if ((flags & 0x10) != 0) {
      if (now >= burningUntil.get()) burningUntil.set(now + 1000)
    } else {
      burningUntil.set(0)
    }
    if ((flags & 0x20) != 0) {
      // For as long as the server says it has left. Only the flag used to come, and it was taken
      // as a second's boost re-armed by the next update to carry it, which at full health might
      // be the next hit: a 4s boost walked for one
      val left = updatePacket.getSpeedBoostMs
      if (left > 0) speedBoostUntil.set(now + left)
      else if (now >= speedBoostUntil.get()) speedBoostUntil.set(now + 1000)
    } else if (now - hasteCastAt.get() >= HASTE_PREDICTION_MS) {
      // An update sent before the server heard of a haste we have just cast says we have none
      speedBoostUntil.set(0)
    }
    if ((flags & 0x40) != 0) {
      rootedUntil.set(GameClient.effectEnds(updatePacket.getRootedMs, rootedUntil.get(), now, 3000))
    } else {
      rootedUntil.set(0)
    }
    if ((flags & 0x80) != 0) {
      slowedUntil.set(GameClient.effectEnds(updatePacket.getSlowedMs, slowedUntil.get(), now, 3000))
      // How hard: a slow only makes us step at its own rate if we know what that rate is
      if (updatePacket.getSlowPercent > 0) slowMultiplier = updatePacket.getSlowPercent / 100f
    } else {
      slowedUntil.set(0)
      slowMultiplier = DEFAULT_SLOW_MULTIPLIER
    }
    // A stun comes with the frozen flag as well: this only says which of the two to draw
    val flags2 = updatePacket.getEffectFlags2
    if ((flags2 & 0x01) != 0) {
      stunnedUntil.set(GameClient.effectEnds(updatePacket.getHeldMs, stunnedUntil.get(), now, 5000))
    } else {
      stunnedUntil.set(0)
    }
    // Knocked up (flags2 bit 3, only ever with the stun): up from when we first heard, down as it ends
    if ((flags2 & 0x08) != 0 && (flags2 & 0x01) != 0) {
      if (!isAirborne) airborneFrom.set(now)
      airborneUntil.set(stunnedUntil.get())
    } else {
      airborneUntil.set(0)
    }
    // Renewed by every update that carries it, not only the first. A poison stops regen, so
    // a player standing still hears nothing between its ticks, and a timer armed once ran
    // out between them and blinked the bubbles off. The update for its last tick clears it.
    if ((flags2 & 0x02) != 0) poisonedUntil.set(now + 3000)
    else poisonedUntil.set(0)
    // A town of the MMO's world wants us: we broke its peace, and its people are after us (Townsfolk)
    heardWanted((flags2 & Townsfolk.WantedFlag) != 0, now)
    // How drunk we are (Taverns): the world sways for us as much as we sway for everyone else
    heardDrunk(Tavern.levelIn(flags2), now)
    // Don't overwrite local phased state from server echo — local timer is authoritative
    // Server echoes phased flag to confirm it, but we don't reset the timer. The same goes
    // for a barrier (flags2 bit 2): we raise, turn and drop our own, and the server's view
    // of it lags ours by the time it takes an update to get there and back.

    // The position counts only when it is a server move we haven't taken yet (a pull, a
    // knockback, a freeze, a respawn, a correction). Any other update carries wherever the
    // server last heard we were, a step or two behind a player who is walking, and
    // snapping to that on every regen tick, burn tick or lifesteal rubber-banded us back.
    if (updatePacket.getServerMoves - serverMovesSeen > 0) {
      serverMovesSeen = updatePacket.getServerMoves
      dashing = false // the server's move ends a dash
      // A knockback among the moves: we are slid to where it put us, not jumped there
      val knockedBack = updatePacket.getKnockbacks > knockbacksSeen
      if (knockedBack) knockbacksSeen = updatePacket.getKnockbacks
      // Put somewhere we didn't walk to, by no push: a correction or a teleport, a player may mean it
      // when they report "it pulled me back"
      if (!knockedBack && !isDead) {
        val was = localPosition.get()
        val to = updatePacket.getPosition
        val cells = Math.hypot(to.getX - was.getX, to.getY - was.getY)
        if (cells >= 1.5) Diagnostics.noticed(NoticedKind.SnapBack, (cells * 100).toInt)
      }
      placedByServer(updatePacket.getPosition, knockedBack)
    }

    if (serverHealth <= 0) died()
  }

  /** We are dead: by an update that says so, or the server's word of the kill (GameEvent.KILL,
    * OtherPlayers.heardKilled), whichever comes first. Until the respawn puts us back. */
  /**
   * Does a town of the MMO's world want us (design/mmo.md, *Townsfolk*)? We broke its peace: its people
   * are after us, and anyone may strike us without breaking it. The server's word, a flag on every
   * update about us; dying ends it, and so does the time running out, which the server says.
   */
  @volatile var wantedByTown = false
  /** When the server last said we became wanted, on the system's clock (the HUD's notice), and the
    * town whose peace we broke: the region we were nearest then. */
  @volatile var wantedSince = 0L
  @volatile var wantedBy: Region = _

  private[game] def heardWanted(wanted: Boolean, now: Long): Unit = {
    if (wanted && !wantedByTown) {
      wantedSince = now
      val w = currentWorld.get()
      val at = localPosition.get()
      wantedBy = if (w != null && at != null) w.nearestRegion(at.getX, at.getY) else null
    }
    wantedByTown = wanted
  }

  /** A town's word on us is its zone's: forgotten with the match, and at a crossing's cut (the next
    * zone's server knows nothing of it, and says nothing). */
  private[game] def forgetWanted(): Unit = { wantedByTown = false; wantedBy = null }

  /**
   * How drunk we are, and look (design/mmo.md, *Taverns*): the server's word, two bits of every update about us
   * (`Tavern.levelIn`), eased by `drunk` as everyone else's is; and until when, as the server said as it poured
   * our last (a PURSE that DRANK: `drunkUntil`, the system's clock, 0 when we don't know), for the HUD's count.
   * Our death sobers us, and so does a new match; a gate or a door doesn't (the next zone says how drunk we came
   * in, as it carried it).
   */
  val drunk: Drunkenness = new Drunkenness
  @volatile var drunkUntil = 0L

  private[game] def heardDrunk(level: Int, now: Long): Unit = {
    drunk.heard(level, now)
    if (level == Tavern.Sober) drunkUntil = 0L
  }

  /** How drunk we are now (Tavern's level, 0 sober). */
  def drunkLevel: Int = drunk.current

  /** Sober at once: a death, a new match. */
  private[game] def forgetDrunk(): Unit = { drunk.reset(); drunkUntil = 0L }

  private[game] def died(): Unit = {
    localHealth.set(0)
    // A town wants us no longer: we have paid
    wantedByTown = false
    // And whatever we had drunk is gone with the life (Taverns)
    forgetDrunk()
    if (!isDead) {
      isDead = true
      isRespawning = true
      // The server dropped it with the killing blow; there is nothing to tell it
      clearBarrier()
      // And refuses whatever we fired after it: not lost, so not counted as lost
      pendingSpawns.dropWaiting(nanoClock())
      // And our run of kills is over (MatchProgress.killStreak)
      endStreak()
      localDeathTime.set(System.currentTimeMillis())
      println("GameClient: You have died! Auto-respawning in 3s...")
    }
  }

  /** Our own join echo, at the start of a match: our team (it colours our health bar), where the
    * server placed us, which it picked to keep players apart, and the character it has us play. We
    * used to keep a spawn setWorld had picked at random and send that instead, which the server
    * took: two players could start on one spawn, and everyone saw each other teleport. And the
    * character is the server's: one picked as the host started the match, or in the ranked queue as
    * it found the match, reached it too late to count, and we played the match as the one picked —
    * every shot and every cast refused as another character's, every step judged at another's pace. */
  private[game] def handleOwnJoin(join: PlayerJoinPacket): Unit = {
    localTeamId = join.getTeamId
    if (CharacterDef.isValid(join.getCharacterId)) selectedCharacterId = join.getCharacterId
    AudioManager.preloadCharacter(selectedCharacterId)
    noteOwnCharacter(selectedCharacterId)
    localPosition.set(join.getPosition)
    localHealth.set(join.getHealth)
    placed = true
    // Through a gate: in the next zone now (ZoneChange)
    if (zoneChange != null) arrivedThroughGate()
    AudioManager.playSpawn()
  }

  /** The server respawned us at (spawnX, spawnY) (GameEvent.RESPAWN). */
  private[game] def respawned(spawnX: Int, spawnY: Int): Unit = {
    AudioManager.playSpawn()
    isDead = false
    isRespawning = false
    localHealth.set(getSelectedCharacterMaxHealth)
    localPosition.set(new Position(spawnX, spawnY))
    newLife()
    if (rejoinListener != null) rejoinListener()
    println(s"GameClient: Auto-respawned at ($spawnX, $spawnY)")
  }

  def rejoin(): Unit = {
    if (!isDead) return

    // Reset local state
    isDead = false
    localHealth.set(getSelectedCharacterMaxHealth)

    // Get a new spawn point
    val world = currentWorld.get()
    val newSpawn = world.getValidSpawnPoint()
    localPosition.set(newSpawn)
    localDirection.set(Direction.Down)
    localFacing.set(Direction.Down)

    // Nothing of the last life's projectiles and traps, nor of the life itself
    forgetProjectiles()
    forgetTraps()
    newLife()

    // Send join packet to server
    sendJoinPacket()

    if (rejoinListener != null) rejoinListener()

    println(s"GameClient: Rejoined at $newSpawn")
  }

  def setRejoinListener(listener: () => Unit): Unit = {
    rejoinListener = listener
  }

  /** Distance in grid cells from the local player — drives sound attenuation. */
  private[game] def distanceFromLocal(x: Float, y: Float): Float = {
    val pos = localPosition.get()
    val dx = x - pos.getX
    val dy = y - pos.getY
    Math.sqrt((dx * dx + dy * dy).toDouble).toFloat
  }

  /** Stereo pan (-1 left .. +1 right) for a world position. Screen X in an
    * isometric projection is (wx - wy), so that — not world X — is the axis
    * that maps to left/right for the listener. */
  private[game] def panFromLocal(x: Float, y: Float): Float = {
    val pos = localPosition.get()
    val screenDx = (x - pos.getX) - (y - pos.getY)
    Math.max(-1f, Math.min(1f, screenDx / Constants.AUDIO_PAN_RANGE_CELLS))
  }
}
