package com.gridgame.common.observability

import io.opentelemetry.api.common.AttributeKey
import io.opentelemetry.api.common.Attributes
import com.gridgame.common.protocol.AttackSlot
import com.gridgame.common.protocol.PacketType

import java.util.concurrent.ConcurrentHashMap

/**
 * Pre-built AttributeKey constants and small caches for combos we hit in hot paths.
 *
 * Why this exists:
 *   - Allocating a fresh `Attributes` per packet/event would dominate CPU in tick loops.
 *   - `Attributes` is immutable and hash-equal — we cache one per known label combination
 *     and reuse it forever.
 *   - Keys are interned by OTel as well, but creating them once still avoids string ops.
 */
object Attrs {

  // Common keys
  val Type: AttributeKey[String] = AttributeKey.stringKey("type")
  val Transport: AttributeKey[String] = AttributeKey.stringKey("transport")
  val Direction: AttributeKey[String] = AttributeKey.stringKey("direction")
  val Reason: AttributeKey[String] = AttributeKey.stringKey("reason")
  val Outcome: AttributeKey[String] = AttributeKey.stringKey("outcome")
  val Slot: AttributeKey[String] = AttributeKey.stringKey("slot")
  val Action: AttributeKey[String] = AttributeKey.stringKey("action")
  val Mode: AttributeKey[String] = AttributeKey.stringKey("mode")
  val MatchType: AttributeKey[String] = AttributeKey.stringKey("match_type")
  val Kind: AttributeKey[String] = AttributeKey.stringKey("kind")
  val Op: AttributeKey[String] = AttributeKey.stringKey("op")
  val Scope: AttributeKey[String] = AttributeKey.stringKey("scope")
  val Phase: AttributeKey[String] = AttributeKey.stringKey("phase")
  val Cause: AttributeKey[String] = AttributeKey.stringKey("cause")
  val Status: AttributeKey[String] = AttributeKey.stringKey("status")
  val Character: AttributeKey[String] = AttributeKey.stringKey("character")
  val KillerCharacter: AttributeKey[String] = AttributeKey.stringKey("killer_character")
  val ProjectileType: AttributeKey[String] = AttributeKey.stringKey("projectile_type")
  val ItemType: AttributeKey[String] = AttributeKey.stringKey("item_type")
  val TrapType: AttributeKey[String] = AttributeKey.stringKey("trap_type")
  val LobbyId: AttributeKey[java.lang.Long] = AttributeKey.longKey("lobby.id")
  val InstanceId: AttributeKey[java.lang.Long] = AttributeKey.longKey("instance.id")
  val PlayerId: AttributeKey[String] = AttributeKey.stringKey("player.id")
  val Map: AttributeKey[String] = AttributeKey.stringKey("map")

  // ---------- Pre-built attribute sets ----------

  /** Attributes(type=<packetType>, transport=tcp|udp) per packet type. */
  // By the type's id: asked for every packet sent, so no key is made and nothing hashed to answer
  private val packetAttrCache = new java.util.concurrent.atomic.AtomicReferenceArray[Attributes](256)

  /** Returns cached Attributes with packet type + transport label. */
  def packet(pt: PacketType): Attributes = {
    val i = pt.id & 0xFF
    var attrs = packetAttrCache.get(i)
    if (attrs == null) {
      attrs = Attributes.of(Type, pt.toString, Transport, if (pt.tcp) "tcp" else "udp")
      packetAttrCache.set(i, attrs)
    }
    attrs
  }

  // Special "unknown" sentinel for cases where the type byte didn't deserialize
  val UnknownPacket: Attributes = Attributes.of(Type, "UNKNOWN", Transport, "tcp")
  val UnknownPacketUdp: Attributes = Attributes.of(Type, "UNKNOWN", Transport, "udp")

  // ---------- Drop reason attrs (no transport) ----------
  private def reason(label: String): Attributes = Attributes.of(Reason, label)
  val ReasonHmacFail: Attributes = reason("hmac_fail")
  val ReasonReplay: Attributes = reason("replay")
  val ReasonRateLimit: Attributes = reason("rate_limit")
  val ReasonUdpSpoof: Attributes = reason("udp_spoof")
  val ReasonExpired: Attributes = reason("expired")
  val ReasonMalformed: Attributes = reason("malformed")
  /** Datagrams not sent because the UDP socket had too much waiting to go already (Outbox). */
  val ReasonUdpBacklog: Attributes = reason("udp_backlog")
  val ReasonNoToken: Attributes = reason("no_token")
  val ReasonUnauthenticated: Attributes = reason("unauthenticated")
  val ReasonTooShort: Attributes = reason("too_short")
  val ReasonUuidMismatch: Attributes = reason("uuid_mismatch")
  val ReasonTcpOnlyOverUdp: Attributes = reason("tcp_only_over_udp")

  // ---------- Rate-limit kinds ----------
  private def kind(label: String): Attributes = Attributes.of(Kind, label)
  val RlUdp: Attributes = kind("udp")
  val RlTcp: Attributes = kind("tcp")
  val RlChat: Attributes = kind("chat")
  val RlConnection: Attributes = kind("connection")
  val RlAuth: Attributes = kind("auth")
  val RlPreAuth: Attributes = kind("pre_auth")
  val RlMalformed: Attributes = kind("malformed_packets")

  // ---------- Validation failure kinds ----------
  val VfMovementSpeed: Attributes = kind("movement_speed")
  val VfMovementBounds: Attributes = kind("movement_bounds")
  val VfMovementWalkable: Attributes = kind("movement_walkable")
  val VfProjectileVelocity: Attributes = kind("projectile_velocity")
  val VfProjectilePosition: Attributes = kind("projectile_position")
  val VfProjectileFireRate: Attributes = kind("projectile_fire_rate")
  val VfProjectileCharge: Attributes = kind("projectile_charge")
  val VfCharacter: Attributes = kind("character")
  val VfWorldMissing: Attributes = kind("world_missing")
  val VfTrapPlacement: Attributes = kind("trap_placement")
  // A cast during the opening of a free-for-all, when abilities are holstered (MatchOpening)
  val VfOpening: Attributes = kind("match_opening")
  // R refused: too soon, or pressed by someone who couldn't cast (CooldownResetRequests)
  val VfCooldownReset: Attributes = kind("cooldown_reset")
  val VfQuest: Attributes = kind("quest")
  val VfChest: Attributes = kind("chest")
  // Buying at a shop of the MMO's world refused (server/game Shops)
  val VfShop: Attributes = kind("shop")
  // A drink at a tavern of the MMO's world refused (server/game Taverns)
  val VfTavern: Attributes = kind("tavern")
  // Hiring one of a town's people in the MMO's world refused (server/game Hires)
  val VfHire: Attributes = kind("hire")
  // Adopting a pet at a shop of the MMO's world refused, or letting one go of a place there is none of (server/game Pets)
  val VfPet: Attributes = kind("pet")
  // A request about a party of players in the MMO's world refused, by its zone (server/game Fellows) or the central
  // server (cluster PartyDirector)
  val VfParty: Attributes = kind("party")
  // A request about a tavern's pit refused, by its zone (server/game Arenas) or the central server (cluster ArenaDirector)
  val VfArena: Attributes = kind("arena")

  // ---------- A tavern's pit: how a bout ended (cluster ArenaDirector) ----------
  val ArenaWon: Attributes = Attributes.of(Outcome, "won")
  val ArenaVoid: Attributes = Attributes.of(Outcome, "void")

  // ---------- Auth outcomes ----------
  val AuthLoginSuccess: Attributes = Attributes.of(Action, "login", Outcome, "success")
  val AuthLoginFail: Attributes = Attributes.of(Action, "login", Outcome, "fail")
  val AuthLoginRateLimited: Attributes = Attributes.of(Action, "login", Outcome, "rate_limited")
  val AuthSignupSuccess: Attributes = Attributes.of(Action, "signup", Outcome, "success")
  val AuthSignupFail: Attributes = Attributes.of(Action, "signup", Outcome, "fail")
  val AuthSignupRateLimited: Attributes = Attributes.of(Action, "signup", Outcome, "rate_limited")
  // Logging in again with a refresh token (server/account/RefreshTokens); "reused" is a token that
  // came back after it was exchanged, which ends its login
  val AuthRefreshSuccess: Attributes = Attributes.of(Action, "refresh", Outcome, "success")
  val AuthRefreshFail: Attributes = Attributes.of(Action, "refresh", Outcome, "fail")
  val AuthRefreshRateLimited: Attributes = Attributes.of(Action, "refresh", Outcome, "rate_limited")
  val AuthRefreshReused: Attributes = Attributes.of(Action, "refresh", Outcome, "reused")
  val AuthLogout: Attributes = Attributes.of(Action, "logout", Outcome, "success")

  // ---------- Connection events ----------
  val ConnTcpOpen: Attributes = Attributes.of(Transport, "tcp", Action, "open")
  val ConnTcpClose: Attributes = Attributes.of(Transport, "tcp", Action, "close")
  val ConnUdpAccept: Attributes = Attributes.of(Transport, "udp", Action, "accept")
  val ConnTcpRejectedRateLimit: Attributes = Attributes.of(Transport, "tcp", Reason, "rate_limit")

  // ---------- Chat scopes ----------
  val ChatLobby: Attributes = Attributes.of(Scope, "lobby")
  val ChatGame: Attributes = Attributes.of(Scope, "game")
  val ChatTeam: Attributes = Attributes.of(Scope, "team")
  val ChatRateLimited: Attributes = Attributes.of(Scope, "rate_limited")

  // ---------- Direction / bandwidth ----------
  val DirIn: Attributes = Attributes.of(Direction, "in")
  val DirOut: Attributes = Attributes.of(Direction, "out")

  // ---------- Lobby actions ----------
  // A problem report's outcome (gridgame.problem_reports): stored, duplicate, refused_*, failed_*,
  // bad_ticket. A few names, so a few combinations.
  private val problemReportCache = new ConcurrentHashMap[String, Attributes]()
  def problemReportOutcome(outcome: String): Attributes =
    problemReportCache.computeIfAbsent(outcome, o => Attributes.of(Outcome, o))

  private val lobbyActionCache = new ConcurrentHashMap[Byte, Attributes]()
  def lobbyAction(action: Byte): Attributes =
    lobbyActionCache.computeIfAbsent(action, a => Attributes.of(Action, lobbyActionName(a)))

  private def lobbyActionName(b: Byte): String = b match {
    case 0 => "create" case 1 => "join" case 2 => "leave" case 3 => "start"
    case 4 => "list_request" case 5 => "list_entry" case 6 => "list_end"
    case 7 => "joined" case 8 => "player_joined" case 9 => "player_left"
    case 10 => "game_starting" case 11 => "lobby_closed" case 12 => "config_update"
    case 13 => "character_select" case 14 => "add_bot" case 15 => "remove_bot"
    case 16 => "practice_start" case 17 => "action_failed" case 18 => "member"
    case 19 => "mmo_join" case _ => s"unknown_$b"
  }

  // ---------- Modes ----------
  val ModeFfa: Attributes = Attributes.of(Mode, "ffa")
  val ModeTeams: Attributes = Attributes.of(Mode, "teams")
  val ModeDuel: Attributes = Attributes.of(Mode, "duel")
  def modeOf(byte: Byte): Attributes = byte match {
    case 0 => ModeFfa
    case 1 => ModeTeams
    case _ => Attributes.of(Mode, s"mode_$byte")
  }

  val MatchCasual: Attributes = Attributes.of(MatchType, "casual")
  val MatchMmo: Attributes = Attributes.of(MatchType, "mmo")
  val MatchRanked: Attributes = Attributes.of(MatchType, "ranked")
  val MatchPractice: Attributes = Attributes.of(MatchType, "practice")
  val MatchArena: Attributes = Attributes.of(MatchType, "arena")
  def matchTypeOf(byte: Byte): Attributes = byte match {
    case 0 => MatchCasual
    case 1 => MatchRanked
    case 2 => MatchPractice
    case 7 => MatchArena
    case _ => Attributes.of(MatchType, s"type_$byte")
  }

  // ---------- DB ops ----------
  private val dbCache = new ConcurrentHashMap[String, Attributes]()
  def dbOp(op: String): Attributes =
    dbCache.computeIfAbsent(op, o => Attributes.of(Op, o))

  // ---------- Tick phases ----------
  def tickPhase(label: String): Attributes = Attributes.of(Phase, label)

  // ---------- Character / projectile / item caches ----------
  private val characterCache = new ConcurrentHashMap[Byte, Attributes]()
  def character(id: Byte): Attributes =
    characterCache.computeIfAbsent(id, b => Attributes.of(Character, characterName(b)))

  private val projectileCache = new ConcurrentHashMap[Byte, Attributes]()
  def projectileType(id: Byte): Attributes =
    projectileCache.computeIfAbsent(id, b => Attributes.of(ProjectileType, projectileTypeName(b)))

  private val itemCache = new ConcurrentHashMap[Byte, Attributes]()
  def itemTypeAttrs(id: Byte): Attributes =
    itemCache.computeIfAbsent(id, b => Attributes.of(ItemType, itemTypeName(b)))

  private val trapCache = new ConcurrentHashMap[Byte, Attributes]()
  def trapType(id: Byte): Attributes =
    trapCache.computeIfAbsent(id, b => Attributes.of(TrapType, trapTypeName(b)))

  // Who killed, and with what: a few hundred combinations. With the victim's character as well, as
  // it was, they ran to tens of thousands, and once a long-running server had seen 2000 of them the
  // SDK put every new one in an overflow series with no labels at all (its cap per metric).
  private val killCache = new ConcurrentHashMap[(Byte, Byte), Attributes]()
  def killCombo(killerCharId: Byte, projType: Byte): Attributes = {
    killCache.computeIfAbsent((killerCharId, projType), _ =>
      Attributes.of(
        KillerCharacter, characterName(killerCharId),
        ProjectileType, projectileTypeName(projType)
      )
    )
  }

  // ---------- Item action breakdown ----------
  val ItemSpawn: Attributes = Attributes.of(Action, "spawn")
  val ItemPickup: Attributes = Attributes.of(Action, "pickup")
  val ItemUse: Attributes = Attributes.of(Action, "use")

  // ---------- The client's spawn requests: attack slot x whether the server answered ----------
  private val slotNames = Array("primary", "q", "e", "burst") // AttackSlot's order
  private val spawnAnswered = slotNames.map(s => Attributes.of(Slot, s, Outcome, "answered"))
  private val spawnUnanswered = slotNames.map(s => Attributes.of(Slot, s, Outcome, "unanswered"))
  def spawnRequest(slot: Int, answered: Boolean): Attributes = {
    val i = if (slot >= AttackSlot.PRIMARY && slot <= AttackSlot.BURST) slot else AttackSlot.PRIMARY
    if (answered) spawnAnswered(i) else spawnUnanswered(i)
  }

  // ---------- Cause of death ----------
  val CauseProjectile: Attributes = Attributes.of(Cause, "projectile")
  val CauseAoe: Attributes = Attributes.of(Cause, "aoe")
  val CauseBurn: Attributes = Attributes.of(Cause, "burn")
  val CausePoison: Attributes = Attributes.of(Cause, "poison")
  val CauseTrap: Attributes = Attributes.of(Cause, "trap")

  // ---------- Bot action kinds ----------
  val BotMove: Attributes = Attributes.of(Action, "move")
  val BotStrafe: Attributes = Attributes.of(Action, "strafe")
  val BotWander: Attributes = Attributes.of(Action, "wander")
  val BotPickup: Attributes = Attributes.of(Action, "pickup_item")
  val BotUseItem: Attributes = Attributes.of(Action, "use_item")
  val BotAbility: Attributes = Attributes.of(Action, "use_ability")
  val BotPlaceFence: Attributes = Attributes.of(Action, "place_fence")

  // ---------- Empty ----------
  val Empty: Attributes = Attributes.empty()

  // ----- name lookups (cheap; called once per (key) and cached) -----

  private def characterName(id: Byte): String = {
    // Best-effort lookup; falls back to numeric id if CharacterDef registry isn't ready.
    try {
      val cd = com.gridgame.common.model.CharacterDef.get(id)
      if (cd != null && cd.displayName != null) cd.displayName else s"char_$id"
    } catch { case _: Throwable => s"char_$id" }
  }

  private def projectileTypeName(id: Byte): String = {
    try {
      val pd = com.gridgame.common.model.ProjectileDef.get(id)
      if (pd != null && pd.name != null) pd.name else s"proj_$id"
    } catch { case _: Throwable => s"proj_$id" }
  }

  private def trapTypeName(id: Byte): String = {
    try {
      val td = com.gridgame.common.model.TrapDef.get(id)
      if (td != null && td.name != null) td.name else s"trap_$id"
    } catch { case _: Throwable => s"trap_$id" }
  }

  private def itemTypeName(id: Byte): String = id match {
    case 0 => "gem"
    case 1 => "heart"
    case 2 => "star"
    case 3 => "shield"
    case 4 => "fence"
    case _ => s"item_$id"
  }
}
