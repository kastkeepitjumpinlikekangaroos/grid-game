package com.gridgame.server.cluster

import com.google.gson.JsonObject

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
 * instance's id, a zone server hosting several by it, and later several copies of one), the zone's
 * name (phase 1 has one, the whole Realm), the map it is played on, the central server's lobby of
 * the world (`Lobby.Mmo`: its id is what the zone's players are told the match is in) and its seats.
 * The zone server opens its world as the central server once did (MatchLauncher.openWorld).
 */
final case class ZoneSpec(zone: UUID, name: String, map: String, lobbyId: Short, seats: Int) {
  def toJson: JsonObject = {
    val m = ZoneSpec.about("open", zone)
    m.addProperty("name", name)
    m.addProperty("map", map)
    m.addProperty("lobbyId", lobbyId)
    m.addProperty("seats", seats)
    m
  }
}

/**
 * Someone a zone server is to expect ("expect"): who, by which arrival of theirs (a number the
 * central server gives each time it sends a player anywhere, which every answer about them carries,
 * so an answer about an arrival since replaced is known for what it is), as which character, the
 * ticket their client logs in with (once: it is used up), where they come in (`at`: the hub; a gate,
 * once zones have gates) and what they carry (nothing yet: once zones are crossed, their life).
 */
final class ZoneArrival(val zone: UUID, val playerId: UUID, val arrival: Long, val name: String, val colorRGB: Int,
                        val characterId: Byte, val ticket: Array[Byte], val at: String, val carried: JsonObject) {
  def toJson: JsonObject = {
    val m = ZoneSpec.about("expect", zone, playerId, arrival)
    m.addProperty("name", name)
    m.addProperty("color", colorRGB)
    m.addProperty("character", characterId)
    m.addProperty("ticket", Base64.getEncoder.encodeToString(ticket))
    m.addProperty("at", at)
    m.add("carried", if (carried != null) carried else new JsonObject)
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
 * close. From one: opened, failed (it couldn't open the zone), expecting, arrived, left (a player is out
 * of it: they left, lost their connection, never came), closed.
 */
object ZoneSpec {
  /** Where everyone comes in, for now: the world's hub. */
  val AtHub = "hub"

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

  /** Read an "open"; throws IllegalArgumentException if it isn't one. */
  def fromJson(m: JsonObject): ZoneSpec =
    try ZoneSpec(UUID.fromString(m.get("zone").getAsString), m.get("name").getAsString, m.get("map").getAsString,
      m.get("lobbyId").getAsShort, m.get("seats").getAsInt)
    catch { case e: Exception => throw new IllegalArgumentException(s"not a zone: $e", e) }

  /** Read an "expect"; throws IllegalArgumentException if it isn't one. */
  def arrivalFromJson(m: JsonObject): ZoneArrival =
    try {
      val ticket = Base64.getDecoder.decode(m.get("ticket").getAsString)
      require(ticket.length == com.gridgame.common.protocol.MatchAssignPacket.TicketSize, "a ticket of the wrong size")
      new ZoneArrival(UUID.fromString(m.get("zone").getAsString), UUID.fromString(m.get("playerId").getAsString),
        m.get("arrival").getAsLong, m.get("name").getAsString, m.get("color").getAsInt, m.get("character").getAsByte,
        ticket, if (m.has("at")) m.get("at").getAsString else AtHub,
        if (m.has("carried") && m.get("carried").isJsonObject) m.getAsJsonObject("carried") else new JsonObject)
    } catch { case e: Exception => throw new IllegalArgumentException(s"not an arrival: $e", e) }
}
