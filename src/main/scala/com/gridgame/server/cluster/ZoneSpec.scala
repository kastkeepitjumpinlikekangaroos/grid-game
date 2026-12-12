package com.gridgame.server.cluster

import com.gridgame.common.model.Hireling
import com.gridgame.server.game.{AttackClocks, Carried, CarriedHire}
import com.google.gson.{JsonArray, JsonObject}

import java.net.InetAddress
import java.util.{Base64, UUID}

/** A server registered on the central server's control port (MatchDirector), as the MMO's zones'
  * director sees it: where its players reach it, the key it shows them, and how much it may host. */
private[server] trait RegisteredServer {
  def link: ControlLink
  def address: InetAddress
  def port: Int
  def keyHash: Array[Byte]
  /** How many of the MMO's zones it may host at once: none for a server that only plays matches. */
  def zones: Int
  /** The slots of matches it plays now. */
  def used: Int
  def draining: Boolean
  /** When it registered, among the others: the earlier first, all else equal. */
  def order: Long
}

/**
 * A zone of the MMO as the central server has a zone server open it ("open"): which zone (its
 * instance's id, a zone server hosting several by it, and the copies of one zone told apart by it), the
 * zone's name (WorldRegistry.MmoAllZones: a building's inside among them), the map it is played on (realm/<name>.json), the central server's
 * lobby of the world (`Lobby.Mmo`: its id is what the zone's players are told the match is in), its seats,
 * and which copy of the zone it is (1, 2, ...: the lowest number none of the zone's others open has, for
 * log lines and status lines alone: a copy is a zone as any other). The zone server opens its world as the
 * central server once did (MatchLauncher.openWorld).
 */
final case class ZoneSpec(zone: UUID, name: String, map: String, lobbyId: Short, seats: Int, copy: Int = 1) {
  /** How a log or status line names it: its name, and its copy's number after the first ("citadel#2"). */
  def label: String = ZoneSpec.label(name, copy)

  def toJson: JsonObject = {
    val m = ZoneSpec.about("open", zone)
    m.addProperty("name", name)
    m.addProperty("map", map)
    m.addProperty("lobbyId", lobbyId)
    m.addProperty("seats", seats)
    m.addProperty("copy", copy)
    m
  }
}

/**
 * Someone a zone server is to expect ("expect"): who, by which arrival of theirs (a number the
 * central server gives each time it sends a player anywhere, which every answer about them carries,
 * so an answer about an arrival since replaced is known for what it is), as which character, the
 * ticket their client logs in with (once: it is used up), where they come in (`at`: the hub, the name
 * of the gate they come through, or the cell they stood on in the zone they were moved out of, its server
 * draining, ZoneSpec.atCell) and what they carry (`carried`: nothing, going in afresh; their life, through
 * a gate or moved: ZoneSpec.carriedJson).
 */
final class ZoneArrival(val zone: UUID, val playerId: UUID, val arrival: Long, val name: String, val colorRGB: Int,
                        val characterId: Byte, val ticket: Array[Byte], val at: String, val carried: JsonObject,
                        val fresh: Boolean = false) {
  def toJson: JsonObject = {
    val m = ZoneSpec.about("expect", zone, playerId, arrival)
    m.addProperty("name", name)
    m.addProperty("color", colorRGB)
    m.addProperty("character", characterId)
    m.addProperty("ticket", Base64.getEncoder.encodeToString(ticket))
    m.addProperty("at", at)
    // Its own JSON: the link writes it on its own thread, and what they carry may yet grow (a kill made behind them)
    m.add("carried", if (carried != null) carried.deepCopy() else new JsonObject)
    // Back from a bout of a tavern's pit: their client starts the world afresh (GAME_STARTING), carrying what they had
    if (fresh) m.addProperty("fresh", true)
    m
  }

  // Never the ticket: this is what a log line prints
  override def toString: String = s"ZoneArrival{${playerId.toString.take(8)} #$arrival into $zone at $at}"
}

/**
 * What crosses the control link about the MMO's zones (design/networking.md, *Match servers*; server/
 * CLAUDE.md, *cluster*). Every message about a zone carries it (`zone`, its instance's id), which is
 * how the control port tells them from a match's.
 *
 * To a zone server: open (a ZoneSpec), expect (a ZoneArrival), remove (a player, by their arrival),
 * credit (a kill of a player there, or on their way there, made by a shot they left in a zone behind
 * them: by their arrival, the victim and who they played), move (its server is draining: everyone in
 * the zone to be sent to where it moves, another copy of it on another server, which is open now), close;
 * and, about no zone, ways
 * (which ways into zones are shut, and why: every gate into one refuses at its pad). From one: opened,
 * failed (it couldn't open the zone), expecting, arrived, left (a player is out of it: they left, lost
 * their connection, never came), crossing (a player went through one of its gates: by their arrival, the
 * gate, the zone and gate across, what they carry), moving (a player of a zone being moved, sent out of
 * it: by their arrival, the cell they stood on, `x` and `y`, what they carry), credit (a kill by someone
 * no longer there), closed.
 */
object ZoneSpec {
  /** Where everyone going into the world comes in: the hub (a gate's name, for a crossing). */
  val AtHub = "hub"

  /** Where someone back from a bout of a tavern's pit comes into the tavern: one of its spawn points, as a death there
    * brings them back to (design/mmo.md, *The tavern's pit*). */
  val FromArena = "arena"

  /** Where someone moved out of a zone (its server draining) comes into the copy of it they are moved to:
    * the cell they stood on, "@x,y". */
  def atCell(x: Int, y: Int): String = s"@$x,$y"

  /** The cell an `at` of [[atCell]]'s names, or null: the hub, a gate's name, or nothing of the kind. */
  def cellOf(at: String): (Int, Int) =
    if (at == null || !at.startsWith("@")) null
    else at.substring(1).split(",", -1) match {
      case Array(x, y) => try (x.trim.toInt, y.trim.toInt) catch { case _: NumberFormatException => null }
      case _ => null
    }

  // ── What a player carries through a gate (server/game Carried), as JSON ──

  /** `c` as the control link carries it: only what isn't as nothing would have it. */
  def carriedJson(c: Carried): JsonObject = {
    val m = new JsonObject
    m.addProperty("character", c.character)
    m.addProperty("health", c.health)
    m.addProperty("kills", c.kills)
    m.addProperty("deaths", c.deaths)
    val items = new com.google.gson.JsonArray()
    c.items.foreach(t => items.add(t))
    m.add("items", items)
    def ms(k: String, v: Long): Unit = if (v != 0L) m.addProperty(k, v)
    ms("frozen", c.frozenMs); ms("stunned", c.stunnedMs); ms("airborne", c.airborneMs)
    if (c.airborneMs > 0L) m.addProperty("airborneAgo", c.airborneAgoMs)
    ms("ccImmune", c.ccImmuneMs); ms("rooted", c.rootedMs); ms("slowed", c.slowedMs)
    if (c.slowedMs > 0L) m.addProperty("slow", c.slowMultiplier)
    ms("speedBoost", c.speedBoostMs); ms("shield", c.shieldMs); ms("gemBoost", c.gemBoostMs)
    ms("lifeSteal", c.lifeStealMs)
    if (c.burnMs > 0L) {
      m.addProperty("burn", c.burnMs); m.addProperty("burnPerTick", c.burnPerTick)
      m.addProperty("burnTick", c.burnTickMs); m.addProperty("burnTickAgo", c.burnTickAgoMs)
    }
    if (c.poisonTicks > 0) {
      m.addProperty("poisonTicks", c.poisonTicks); m.addProperty("poisonDamage", c.poisonDamage)
      m.addProperty("poisonTick", c.poisonTickMs); m.addProperty("poisonNext", c.poisonNextMs)
    }
    if (c.phasedMs != Long.MinValue) m.addProperty("phased", c.phasedMs)
    if (c.barrierRaisedAgoMs >= 0L) m.addProperty("barrierAgo", c.barrierRaisedAgoMs)
    if (c.foughtAgoMs >= 0L) m.addProperty("foughtAgo", c.foughtAgoMs)
    val k = c.clocks
    def longs(xs: Seq[Long]): com.google.gson.JsonArray = { val a = new com.google.gson.JsonArray(); xs.foreach(x => a.add(x)); a }
    val clocks = new JsonObject
    clocks.add("cast", longs(k.castAgoMs))
    clocks.add("prevCast", longs(k.prevCastAgoMs))
    clocks.add("fired", longs(k.fired.map(_.toLong)))
    clocks.add("cooldownFrom", longs(k.cooldownFromAgoMs))
    clocks.addProperty("life", k.lifeAgoMs)
    clocks.addProperty("reset", k.lastResetAgoMs)
    m.add("clocks", clocks)
    // Their quests, each as [its id, its state, its kills]: none said for a player with none
    if (c.quests.nonEmpty) {
      val quests = new com.google.gson.JsonArray()
      c.quests.foreach { e =>
        val q = new com.google.gson.JsonArray()
        q.add(e.quest); q.add(e.state); q.add(e.progress)
        quests.add(q)
      }
      m.add("quests", quests)
    }
    // ...and their gold: none said for an empty purse
    if (c.gold > 0) m.addProperty("gold", c.gold)
    // ...and whoever walks with them on an escort, by their health: nothing said for nobody
    if (c.escort > 0) m.addProperty("escort", c.escort)
    // ...and how long they are drunk for yet: nothing said for someone sober
    if (c.drunkMs > 0L) m.addProperty("drunk", c.drunkMs)
    // ...and whoever walks with them for hire, each by their place in the party: the look, how long is left,
    // their health; nothing for nobody
    if (c.hires.nonEmpty) {
      val hires = new JsonArray
      c.hires.foreach { h =>
        val o = new JsonObject
        o.addProperty("place", h.place)
        o.addProperty("look", h.look)
        o.addProperty("ms", h.ms)
        o.addProperty("health", h.health)
        hires.add(o)
      }
      m.add("hires", hires)
    }
    // ...and the pets that follow them, a pet's id a place (0 for an empty one): nothing for none
    if (c.pets.exists(_ != 0)) {
      val pets = new JsonArray
      c.pets.foreach(p => pets.add(p & 0xFF))
      m.add("pets", pets)
    }
    m
  }

  /** What a player carries, from the control link's JSON; null if it carries nothing (going in at the
    * hub afresh) or isn't what [[carriedJson]] writes. */
  def carriedFrom(m: JsonObject): Carried =
    if (m == null || !m.has("character") || !m.has("health")) null
    else try {
      def long(k: String, or: Long = 0L): Long = if (m.has(k)) m.get(k).getAsLong else or
      def int(k: String): Int = if (m.has(k)) m.get(k).getAsInt else 0
      def longs(a: com.google.gson.JsonArray): Seq[Long] = (0 until a.size()).map(a.get(_).getAsLong)
      // Whoever walks with them for hire, each by their place in the party: no more than walk with anyone, each
      // place once (the zone across holds them to the rest: Hires.hireArrives)
      val hires =
        if (!m.has("hires") || !m.get("hires").isJsonArray) Nil
        else {
          val a = m.getAsJsonArray("hires")
          val all = (0 until a.size()).map { i =>
            val o = a.get(i).getAsJsonObject
            def at(k: String, or: Long): Long = if (o.has(k)) o.get(k).getAsLong else or
            CarriedHire(at("place", -1L).toInt, at("look", -1L).toInt, Math.max(0L, at("ms", 0L)),
              Math.max(0L, at("health", 0L)).toInt)
          }
          all.filter(h => Hireling.isPlace(h.place)).distinctBy(_.place).take(Hireling.MostAtOnce)
        }
      // The pets that follow them, a place each: no more than follow anyone, and an id that is no pet's an empty place
      // (Pet.cleaned; the zone across holds them to it again: Pets.petsArrive)
      val pets: Seq[Byte] =
        if (!m.has("pets") || !m.get("pets").isJsonArray) Nil
        else {
          val a = m.getAsJsonArray("pets")
          com.gridgame.common.model.Pet.cleaned((0 until a.size()).map(i => (a.get(i).getAsInt & 0xFF).toByte)).toSeq
        }
      val clocks =
        if (!m.has("clocks") || !m.get("clocks").isJsonObject) AttackClocks.Fresh
        else {
          val k = m.getAsJsonObject("clocks")
          val casts = longs(k.getAsJsonArray("cast"))
          require(casts.size == 4, "four attacks' clocks")
          AttackClocks(casts, longs(k.getAsJsonArray("prevCast")), longs(k.getAsJsonArray("fired")).map(_.toInt),
            longs(k.getAsJsonArray("cooldownFrom")), k.get("life").getAsLong, k.get("reset").getAsLong)
        }
      val items = if (m.has("items")) { val a = m.getAsJsonArray("items"); (0 until a.size()).map(a.get(_).getAsByte) } else Nil
      val quests =
        if (!m.has("quests")) Nil
        else {
          val a = m.getAsJsonArray("quests")
          (0 until a.size()).map { i =>
            val q = a.get(i).getAsJsonArray
            // (its id 0 to 255: a build before 2026-12-12 wrote it as a signed byte, which the low byte reads the same)
            com.gridgame.common.model.QuestLog.Entry(q.get(0).getAsInt & 0xFF, q.get(1).getAsByte, q.get(2).getAsInt)
          }
        }
      Carried(
        character = m.get("character").getAsByte,
        health = m.get("health").getAsInt,
        kills = int("kills"),
        deaths = int("deaths"),
        items = items,
        frozenMs = long("frozen"), stunnedMs = long("stunned"), airborneMs = long("airborne"),
        airborneAgoMs = long("airborneAgo", -1L), ccImmuneMs = long("ccImmune"), rootedMs = long("rooted"),
        slowedMs = long("slowed"), slowMultiplier = if (m.has("slow")) m.get("slow").getAsFloat else 1f,
        speedBoostMs = long("speedBoost"), shieldMs = long("shield"), gemBoostMs = long("gemBoost"),
        lifeStealMs = long("lifeSteal"),
        burnMs = long("burn"), burnPerTick = int("burnPerTick"), burnTickMs = int("burnTick"),
        burnTickAgoMs = long("burnTickAgo"),
        poisonTicks = int("poisonTicks"), poisonDamage = int("poisonDamage"), poisonTickMs = int("poisonTick"),
        poisonNextMs = long("poisonNext"),
        phasedMs = long("phased", Long.MinValue), barrierRaisedAgoMs = long("barrierAgo", -1L),
        foughtAgoMs = long("foughtAgo", -1L),
        clocks = clocks,
        quests = quests,
        gold = if (m.has("gold")) Math.max(0, m.get("gold").getAsInt) else 0,
        escort = if (m.has("escort")) Math.max(0, m.get("escort").getAsInt) else 0,
        drunkMs = if (m.has("drunk")) Math.max(0L, m.get("drunk").getAsLong) else 0L,
        hires = hires,
        pets = pets)
    } catch { case e: Exception => throw new IllegalArgumentException(s"not what a player carries: $e", e) }

  /** One more kill in what `m` (carriedJson's) says they carry: a shot they left behind killed someone
    * while they were on their way. */
  def creditCarried(m: JsonObject): Unit =
    if (m != null && m.has("kills")) m.addProperty("kills", m.get("kills").getAsInt + 1)

  /** `gold` more in the purse of what `m` (carriedJson's) says they carry: a tavern's pit paid them while they were on
    * their way, or away at a bout. Whether there was a purse to put it in (not for someone going in afresh). */
  def goldCarried(m: JsonObject, gold: Int): Boolean =
    if (m == null || !m.has("character") || gold <= 0) false
    else {
      val had = if (m.has("gold")) m.get("gold").getAsInt else 0
      m.addProperty("gold", com.gridgame.common.model.Gold.plus(had, gold))
      true
    }

  /** A message about a zone: `kind`, its id, and a player's (with their arrival) if it is about one. */
  def about(kind: String, zone: UUID, playerId: UUID = null, arrival: Long = -1L): JsonObject = {
    val m = ControlLink.message(kind)
    m.addProperty("zone", zone.toString)
    if (playerId != null) m.addProperty("playerId", playerId.toString)
    if (arrival >= 0) m.addProperty("arrival", arrival)
    m
  }

  def zoneOf(m: JsonObject): UUID = MatchSpec.uuidOf(m, "zone")
  def playerOf(m: JsonObject): UUID = MatchSpec.playerIdOf(m)
  def arrivalOf(m: JsonObject): Long =
    try if (m.has("arrival")) m.get("arrival").getAsLong else -1L catch { case _: Exception => -1L }

  /** How a log or status line names copy `copy` of the zone `name`: "citadel", "citadel#2". */
  def label(name: String, copy: Int): String = if (copy > 1) s"$name#$copy" else name

  /** Read an "open"; throws IllegalArgumentException if it isn't one. (No `copy`, from a central server
    * before copies: the first.) */
  def fromJson(m: JsonObject): ZoneSpec =
    try ZoneSpec(UUID.fromString(m.get("zone").getAsString), m.get("name").getAsString, m.get("map").getAsString,
      m.get("lobbyId").getAsShort, m.get("seats").getAsInt, if (m.has("copy")) m.get("copy").getAsInt else 1)
    catch { case e: Exception => throw new IllegalArgumentException(s"not a zone: $e", e) }

  /** Read an "expect"; throws IllegalArgumentException if it isn't one. */
  def arrivalFromJson(m: JsonObject): ZoneArrival =
    try {
      val ticket = Base64.getDecoder.decode(m.get("ticket").getAsString)
      require(ticket.length == com.gridgame.common.protocol.MatchAssignPacket.TicketSize, "a ticket of the wrong size")
      new ZoneArrival(UUID.fromString(m.get("zone").getAsString), UUID.fromString(m.get("playerId").getAsString),
        m.get("arrival").getAsLong, m.get("name").getAsString, m.get("color").getAsInt, m.get("character").getAsByte,
        ticket, if (m.has("at")) m.get("at").getAsString else AtHub,
        if (m.has("carried") && m.get("carried").isJsonObject) m.getAsJsonObject("carried") else new JsonObject,
        m.has("fresh") && m.get("fresh").getAsBoolean)
    } catch { case e: Exception => throw new IllegalArgumentException(s"not an arrival: $e", e) }
}
