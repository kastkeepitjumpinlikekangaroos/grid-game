package com.gridgame.server.cluster

import com.gridgame.common.model.{Arena, Player}
import com.gridgame.server.game.{ArenaAsk, ArenaView, Carried}
import com.google.gson.{JsonArray, JsonObject}

import java.util.UUID
import scala.jdk.CollectionConverters._

/**
 * What crosses the control link about the taverns' pits (design/mmo.md, *The tavern's pit*; design/networking.md,
 * *The MMO's zones*). Every message's kind begins "arena", which is how the control port hands it to the pits'
 * director (ArenaDirector) rather than the zones'; each carries the zone it is about (`zone`) and the player and their
 * arrival where it is about one, as a zone's messages do.
 *
 * From a zone server: `arena` (a player in a tavern asks something of its pit: [[Request]], any stake already out of
 * their purse), `arena-gone` (a player taken out of the tavern to a bout, carrying what they carry: as a crossing's),
 * `arena-stay` (one the central server asked out who isn't there to go), `arena-unpaid` (the book's word and gold for
 * a player who wasn't there to have it: to be sent on to wherever they are now). To one: `arena-state` (the pit as it
 * stands, to tell everyone in that copy of the tavern), `arena-word` (the book's word to one player, and the gold it
 * pays them), `arena-out` (take this player to a bout, to fight or watch it).
 */
object ArenaSpec {
  /** A player's request about a tavern's pit, as its zone sends it on: whose (their name and the character they play
    * there, for the pit to show), in which tavern, and what (with any gold taken from their purse for it). */
  final case class Request(zone: UUID, player: UUID, arrival: Long, tavern: String, name: String, character: Byte,
                           ask: ArenaAsk)

  /** The book's word to one player: what happened (`Arena.Word`), why (a refusal's), the side and odds it is about,
    * the gold the notice speaks of, what it comes to for them, a name it names; and what goes into their purse with it
    * (`pay`: 0 for nothing). */
  final case class Word(word: Int, why: Int = 0, side: Int = 0, odds: Int = 0, gold: Int = 0, net: Int = 0,
                        name: String = "", pay: Int = 0)

  def requestJson(zone: UUID, player: Player, arrival: Long, tavern: String, ask: ArenaAsk): JsonObject = {
    val m = ZoneSpec.about("arena", zone, player.getId, arrival)
    m.addProperty("tavern", tavern)
    m.addProperty("name", player.getName)
    m.addProperty("character", player.getCharacterId)
    m.addProperty("act", ask.act)
    m.addProperty("kind", ask.kind)
    m.addProperty("side", ask.side)
    m.addProperty("odds", ask.odds)
    m.addProperty("offer", ask.offer)
    m.addProperty("gold", ask.gold)
    m
  }

  /** Read an `arena`; throws IllegalArgumentException if it isn't one. */
  def requestFrom(m: JsonObject): Request =
    try {
      def int(k: String): Int = if (m.has(k)) m.get(k).getAsInt else 0
      Request(ZoneSpec.zoneOf(m), ZoneSpec.playerOf(m), ZoneSpec.arrivalOf(m), m.get("tavern").getAsString,
        if (m.has("name")) m.get("name").getAsString else "?", if (m.has("character")) m.get("character").getAsByte else 0,
        ArenaAsk(m.get("act").getAsByte, int("kind"), int("side"), int("odds"), int("offer"), Math.max(0, int("gold"))))
    } catch { case e: Exception => throw new IllegalArgumentException(s"not a request about a pit: $e", e) }

  def stateJson(zone: UUID, tavern: String, v: ArenaView): JsonObject = {
    val m = ZoneSpec.about("arena-state", zone)
    m.addProperty("tavern", tavern)
    m.addProperty("phase", v.phase)
    m.addProperty("kind", v.kind)
    m.addProperty("winner", v.winner)
    m.addProperty("map", v.map)
    m.addProperty("ms", v.msLeft)
    m.addProperty("version", v.version)
    m.addProperty("watchable", v.watchable)
    val seats = new JsonArray
    v.seats.foreach { t =>
      val o = new JsonObject
      o.addProperty("id", t.player.toString); o.addProperty("seat", t.seat); o.addProperty("side", t.side)
      o.addProperty("character", t.character); o.addProperty("flags", t.flags); o.addProperty("name", t.name)
      seats.add(o)
    }
    m.add("seats", seats)
    val offers = new JsonArray
    v.offers.foreach { t =>
      val o = new JsonObject
      o.addProperty("id", t.id); o.addProperty("layer", t.layer.toString); o.addProperty("side", t.side)
      o.addProperty("odds", t.odds); o.addProperty("withdrawn", t.withdrawn); o.addProperty("posted", t.posted)
      o.addProperty("left", t.left); o.addProperty("matched", t.matched); o.addProperty("name", t.name)
      offers.add(o)
    }
    m.add("offers", offers)
    val bets = new JsonArray
    v.bets.foreach { t =>
      val o = new JsonObject
      o.addProperty("backer", t.backer.toString); o.addProperty("offer", t.offer); o.addProperty("stake", t.stake)
      o.addProperty("profit", t.profit); o.addProperty("name", t.name)
      bets.add(o)
    }
    m.add("bets", bets)
    m
  }

  /** Read an `arena-state`; throws IllegalArgumentException if it isn't one. */
  def viewFrom(m: JsonObject): ArenaView =
    try {
      def objs(k: String): Seq[JsonObject] =
        if (m.has(k) && m.get(k).isJsonArray) m.getAsJsonArray(k).asScala.map(_.getAsJsonObject).toSeq else Nil
      ArenaView(m.get("phase").getAsInt, m.get("kind").getAsInt, m.get("winner").getAsInt, m.get("map").getAsInt,
        Math.max(0, m.get("ms").getAsInt), m.get("version").getAsInt, m.get("watchable").getAsBoolean,
        objs("seats").take(Arena.seatsOf(Arena.Brawl)).map(o => ArenaView.Seat(UUID.fromString(o.get("id").getAsString),
          o.get("seat").getAsInt, o.get("side").getAsInt, o.get("character").getAsByte, o.get("flags").getAsInt,
          o.get("name").getAsString)),
        objs("offers").take(Arena.MostOffers).map(o => ArenaView.Offer(o.get("id").getAsInt,
          UUID.fromString(o.get("layer").getAsString), o.get("side").getAsInt, o.get("odds").getAsInt,
          o.get("withdrawn").getAsBoolean, o.get("posted").getAsInt, o.get("left").getAsInt, o.get("matched").getAsInt,
          o.get("name").getAsString)),
        objs("bets").take(Arena.MostBets).map(o => ArenaView.Bet(UUID.fromString(o.get("backer").getAsString),
          o.get("offer").getAsInt, o.get("stake").getAsInt, o.get("profit").getAsInt, o.get("name").getAsString)))
    } catch { case e: Exception => throw new IllegalArgumentException(s"not a pit's state: $e", e) }

  def wordJson(kind: String, zone: UUID, player: UUID, arrival: Long, w: Word): JsonObject = {
    val m = ZoneSpec.about(kind, zone, player, arrival)
    m.addProperty("word", w.word)
    if (w.why != 0) m.addProperty("why", w.why)
    m.addProperty("side", w.side)
    m.addProperty("odds", w.odds)
    m.addProperty("gold", w.gold)
    m.addProperty("net", w.net)
    if (w.name.nonEmpty) m.addProperty("name", w.name)
    if (w.pay > 0) m.addProperty("pay", w.pay)
    m
  }

  /** Read an `arena-word` (or an `arena-unpaid`, which carries the same); throws IllegalArgumentException if it isn't. */
  def wordFrom(m: JsonObject): Word =
    try {
      def int(k: String): Int = if (m.has(k)) m.get(k).getAsInt else 0
      Word(int("word"), int("why"), int("side"), int("odds"), int("gold"), int("net"),
        if (m.has("name")) m.get("name").getAsString else "", Math.max(0, int("pay")))
    } catch { case e: Exception => throw new IllegalArgumentException(s"not the book's word: $e", e) }

  def outJson(zone: UUID, player: UUID, arrival: Long, role: Byte): JsonObject = {
    val m = ZoneSpec.about("arena-out", zone, player, arrival)
    m.addProperty("role", role)
    m
  }

  def goneJson(zone: UUID, player: UUID, arrival: Long, carried: Carried, role: Byte): JsonObject = {
    val m = ZoneSpec.about("arena-gone", zone, player, arrival)
    m.addProperty("role", role)
    m.add("carried", ZoneSpec.carriedJson(carried))
    m
  }

  def roleOf(m: JsonObject): Byte = if (m.has("role")) m.get("role").getAsByte else 0.toByte
}
