package com.gridgame.server.cluster

import com.gridgame.common.model.Parties
import com.google.gson.{JsonArray, JsonObject}

import java.util.UUID
import scala.jdk.CollectionConverters._

/**
 * What crosses the control link about the parties of players in the MMO's world (design/mmo.md, *Parties*;
 * design/networking.md, *The MMO's zones*). Every message's kind begins "party", which is how the control port hands it
 * to the parties' keeper (PartyDirector) rather than the zones' director.
 *
 * From a zone server: `party-ask` (a player there asks something of a party: ASK, ANSWER, LEAVE, PUT_OUT, by the arrival
 * they are there by). To every zone server: `party` (one party as it stands: its number and members, each their id,
 * name, character, the zone they are in by its place in the world's list and whether they lead it; with none, the party
 * is no more; `gone`, whoever was in it and isn't now), and, as one registers, `parties` (every one). To one: `party-word`
 * (a notice to one player in one of its zones: what happened, about whom, why).
 */
object PartySpec {
  /** A player's request about a party, as their zone sends it on. */
  final case class Ask(zone: UUID, player: UUID, arrival: Long, action: Byte, whom: UUID, yes: Boolean)

  /** A notice to one player (a PARTY WORD): what happened (`Parties.Word`), about whom (null: nobody), their name, why
    * (a refusal's) and their character (an ask's). */
  final case class Word(word: Int, about: UUID = null, name: String = "", why: Int = 0, character: Byte = 0)

  def askJson(zone: UUID, player: UUID, arrival: Long, action: Byte, whom: UUID, yes: Boolean): JsonObject = {
    val m = ZoneSpec.about("party-ask", zone, player, arrival)
    m.addProperty("action", action)
    if (whom != null) m.addProperty("whom", whom.toString)
    m.addProperty("yes", yes)
    m
  }

  /** Read a `party-ask`; throws IllegalArgumentException if it isn't one. */
  def askFrom(m: JsonObject): Ask =
    try Ask(ZoneSpec.zoneOf(m), ZoneSpec.playerOf(m), ZoneSpec.arrivalOf(m), m.get("action").getAsByte,
      MatchSpec.uuidOf(m, "whom"), m.has("yes") && m.get("yes").getAsBoolean)
    catch { case e: Exception => throw new IllegalArgumentException(s"not a request about a party: $e", e) }

  private def partyObject(p: Parties.Shown, gone: Iterable[UUID]): JsonObject = {
    val o = new JsonObject
    o.addProperty("number", p.number)
    val ms = new JsonArray
    p.members.foreach { mem =>
      val e = new JsonObject
      e.addProperty("id", mem.id.toString)
      e.addProperty("name", mem.name)
      e.addProperty("character", mem.character)
      e.addProperty("zone", mem.zone)
      e.addProperty("leads", mem.leads)
      ms.add(e)
    }
    o.add("members", ms)
    if (gone.nonEmpty) {
      val g = new JsonArray
      gone.foreach(id => g.add(id.toString))
      o.add("gone", g)
    }
    o
  }

  private def partyFromObject(o: JsonObject): Parties.Shown = {
    val ms = if (o.has("members") && o.get("members").isJsonArray) o.getAsJsonArray("members").asScala.toIndexedSeq else IndexedSeq.empty
    Parties.Shown(o.get("number").getAsLong, ms.flatMap { e =>
      val m = e.getAsJsonObject
      val id = MatchSpec.uuidOf(m, "id")
      if (id == null) None
      else Some(Parties.Member(id, if (m.has("name")) m.get("name").getAsString else "?",
        if (m.has("character")) m.get("character").getAsByte else 0, if (m.has("zone")) m.get("zone").getAsInt else -1,
        m.has("leads") && m.get("leads").getAsBoolean))
    }.take(Parties.MostPlayers))
  }

  /** One party as it stands (no members: it is no more), and whoever was in it and isn't now. */
  def partyJson(p: Parties.Shown, gone: Iterable[UUID]): JsonObject = {
    val m = ControlLink.message("party")
    m.add("party", partyObject(p, gone))
    m
  }

  /** Read a `party`: the party, and whoever left it. Throws IllegalArgumentException if it isn't one. */
  def partyFrom(m: JsonObject): (Parties.Shown, Seq[UUID]) =
    try {
      val o = m.getAsJsonObject("party")
      val gone = if (o.has("gone") && o.get("gone").isJsonArray)
        o.getAsJsonArray("gone").asScala.toSeq.flatMap(e => try Some(UUID.fromString(e.getAsString)) catch { case _: Exception => None })
      else Nil
      (partyFromObject(o), gone)
    } catch { case e: Exception => throw new IllegalArgumentException(s"not a party: $e", e) }

  /** Every party there is. */
  def partiesJson(all: Iterable[Parties.Shown]): JsonObject = {
    val m = ControlLink.message("parties")
    val a = new JsonArray
    all.foreach(p => a.add(partyObject(p, Nil)))
    m.add("all", a)
    m
  }

  /** Read a `parties`. Throws IllegalArgumentException if it isn't one. */
  def partiesFrom(m: JsonObject): Seq[Parties.Shown] =
    try m.getAsJsonArray("all").asScala.toSeq.map(e => partyFromObject(e.getAsJsonObject))
    catch { case e: Exception => throw new IllegalArgumentException(s"not every party: $e", e) }

  def wordJson(zone: UUID, player: UUID, arrival: Long, w: Word): JsonObject = {
    val m = ZoneSpec.about("party-word", zone, player, arrival)
    m.addProperty("word", w.word)
    if (w.about != null) m.addProperty("about", w.about.toString)
    m.addProperty("name", w.name)
    m.addProperty("why", w.why)
    m.addProperty("character", w.character)
    m
  }

  /** Read a `party-word`. Throws IllegalArgumentException if it isn't one. */
  def wordFrom(m: JsonObject): Word =
    try Word(m.get("word").getAsInt, MatchSpec.uuidOf(m, "about"), if (m.has("name")) m.get("name").getAsString else "",
      if (m.has("why")) m.get("why").getAsInt else 0, if (m.has("character")) m.get("character").getAsByte else 0)
    catch { case e: Exception => throw new IllegalArgumentException(s"not a word about a party: $e", e) }
}
