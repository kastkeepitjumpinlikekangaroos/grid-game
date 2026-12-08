package com.gridgame.server.cluster

import com.gridgame.common.GameClock
import com.gridgame.common.model.Parties
import com.gridgame.common.observability.{Attrs, Metrics}
import com.gridgame.common.protocol.PartyAction
import com.google.gson.JsonObject

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap
import scala.collection.mutable

/**
 * The central server's keeper of the parties of players in the MMO's world (design/mmo.md, *Parties*; common/model
 * `Parties`). A party's players cross from zone to zone, from one zone server to another, so the parties are kept here,
 * and every zone server is told each as it changes ("party", PartySpec) and all of them as it registers ("parties"):
 * what each zone asks of a blow (server/game `Fellows`), and what it tells each member of theirs in it.
 *
 *  - **Asking** (a zone's "party-ask": the zone has held an ask to someone it has, within reach, and the asker not a
 *    member of a party they don't lead or of a full one): refused if either is out of the world (NOBODY), whoever is
 *    asked is in a party already (IN_A_PARTY), or the asker's party is full (FULL), they don't lead it (NOT_LEADER) or
 *    has them (ALREADY); otherwise the ask stands `Parties.AskStandsMs`, the asked told who asks (WORD ASKED) and the
 *    asker that it went (ASK_SENT). One asker's ask of one player at a time; several may ask one player.
 *  - **Answered**: no, the asker is told (DECLINED); yes, while the ask stands and the asker's party (or the one made
 *    for the two of them, the asker leading it) has room, the asked leaves any party they are in and joins it: the
 *    party told to every zone server, each of it told who joined (JOINED; the joiner, whose: YOU_JOINED).
 *  - **Leaving**, and **put out** by its leader: out of it, each still in it told who (LEFT, PUT_OUT), whoever was put
 *    out told so; a leader leaving hands it to whoever came in after them first (LEADS). A party of one is none.
 *  - **Out of the world** (by any way out of it: `outOfTheWorld`, from the zones' director), a player leaves their party
 *    and every ask to or from them lapses: nothing outlives a visit, as their hirelings and their purse don't.
 *  - **Crossing**: a member arriving in another zone has the party told again, saying where they are now (`arrived`).
 *
 * Its lock is taken before the zones' director's and never after: the director reads who is whose fellow (`fellowsOf`,
 * which a copy of a zone is picked by) from a table of its own without it, and tells this of a player out of the world
 * or arrived only once its own lock is let go.
 */
final class PartyDirector(zones: PartyZones, everyServer: JsonObject => Unit) extends PartyMessages {
  /** One party: its number, never used again, and its members in the order they came in; its leader among them. */
  private final class Band(val number: Long) {
    val members = mutable.ArrayBuffer.empty[UUID]
    var leader: UUID = _
    // What the zone servers were last told of it
    var told: Parties.Shown = Parties.Nobody
  }

  private val lock = new Object
  private val bandOf = mutable.HashMap.empty[UUID, Band]
  // Each ask standing, by whom it asks and who asks, and until when (GameClock)
  private val asks = mutable.HashMap.empty[(UUID, UUID), Long]
  private var numbers = 0L
  // Each player in a party, and their fellows: what the zones' director reads without this lock
  private val fellowTable = new ConcurrentHashMap[UUID, Vector[UUID]]()

  /** `playerId`'s fellows (the others of their party), or none. Lock-free: the zones' director asks it under its own. */
  def fellowsOf(playerId: UUID): Seq[UUID] = {
    val f = if (playerId == null) null else fellowTable.get(playerId)
    if (f == null) Nil else f
  }

  /** The party `playerId` is in as the zone servers were last told it, or none (the tests'). */
  def partyOf(playerId: UUID): Parties.Shown = lock.synchronized {
    bandOf.get(playerId).map(_.told).getOrElse(Parties.Nobody)
  }

  /** How many parties there are. */
  def count: Int = lock.synchronized(bandOf.values.toSet.size)

  // ── The zone servers' word ─────────────────────────────────────────────────

  def onMessage(server: RegisteredServer, msg: JsonObject): Unit = ControlLink.kindOf(msg) match {
    case "party-ask" =>
      val ask = try PartySpec.askFrom(msg) catch { case e: IllegalArgumentException => System.err.println(s"Parties: $e"); null }
      if (ask != null && ask.player != null) request(ask.player, ask.action, ask.whom, ask.yes)
    case other => System.err.println(s"Parties: '$other' from $server, ignored")
  }

  /** A zone server has registered: told every party there is. */
  def registered(server: RegisteredServer): Unit = lock.synchronized {
    if (server.zones > 0 && server.link.isOpen) server.link.send(PartySpec.partiesJson(bandOf.values.toSet.map((b: Band) => b.told)))
  }

  // ── Requests ───────────────────────────────────────────────────────────────

  /** `player` asks `action` (PartyAction: ASK, ANSWER, LEAVE, PUT_OUT) about `whom`, `yes` an answer's. */
  private[cluster] def request(player: UUID, action: Byte, whom: UUID, yes: Boolean): Unit = lock.synchronized {
    if (!zones.isInTheWorld(player)) return
    action match {
      case PartyAction.ASK => ask(player, whom)
      case PartyAction.ANSWER => answer(player, whom, yes)
      case PartyAction.LEAVE => leave(player, why = Parties.Word.Left)
      case PartyAction.PUT_OUT => putOut(player, whom)
      case other =>
        Metrics.validationFailed.add(1L, Attrs.VfParty)
        System.err.println(s"Parties: ${who(player)} asked ${PartyAction.nameOf(other)}, which is no request")
    }
  }

  private def ask(asker: UUID, whom: UUID): Unit = {
    val them = if (whom == null || whom.equals(asker)) null else zones.profileOf(whom)
    if (them == null) { refuse(asker, Parties.Refusal.Nobody, whom); return }
    val band = bandOf.get(asker).orNull
    if (band != null) {
      if (band.members.contains(whom)) { refuse(asker, Parties.Refusal.Already, whom, them.name); return }
      if (!asker.equals(band.leader)) { refuse(asker, Parties.Refusal.NotLeader, whom, them.name); return }
      if (band.members.size >= Parties.MostPlayers) { refuse(asker, Parties.Refusal.Full, whom, them.name); return }
    }
    if (bandOf.contains(whom)) { refuse(asker, Parties.Refusal.InAParty, whom, them.name); return }
    val me = zones.profileOf(asker)
    if (me == null) return
    // (asks nobody answered in time forgotten as another is made: a few at a time, never many)
    val now = GameClock.now()
    asks.filterInPlace { case (_, until) => now <= until }
    asks.put((whom, asker), now + Parties.AskStandsMs)
    word(whom, PartySpec.Word(Parties.Word.Asked, asker, me.name, character = me.character))
    word(asker, PartySpec.Word(Parties.Word.AskSent, whom, them.name))
    println(s"Parties: ${who(asker)} asks ${who(whom)} to join their party")
  }

  private def answer(me: UUID, asker: UUID, yes: Boolean): Unit = {
    val until = if (asker == null) None else asks.remove((me, asker))
    val them = if (asker == null) null else zones.profileOf(asker)
    if (until.isEmpty || GameClock.now() > until.get || them == null) {
      refuse(me, Parties.Refusal.NoAsk, asker, if (them != null) them.name else "")
      return
    }
    val mine = zones.profileOf(me)
    if (mine == null) return
    if (!yes) {
      word(asker, PartySpec.Word(Parties.Word.Declined, me, mine.name))
      return
    }
    val theirs = bandOf.get(asker).orNull
    if (theirs != null && theirs.members.contains(me)) return
    // An ask is its asker's party's leader's word: one made from no party by someone who has joined another since (or
    // led one and doesn't now) asks nobody into that one, whose leader never asked them
    if (theirs != null && !asker.equals(theirs.leader)) { refuse(me, Parties.Refusal.NoAsk, asker, them.name); return }
    if (theirs != null && theirs.members.size >= Parties.MostPlayers) { refuse(me, Parties.Refusal.Full, asker, them.name); return }
    // Out of any party they are in, into the asker's (made for the two of them, the asker leading it)
    if (bandOf.contains(me)) leave(me, why = Parties.Word.Left)
    val band = if (theirs != null) theirs else {
      numbers += 1
      val b = new Band(numbers)
      b.members += asker
      b.leader = asker
      bandOf.put(asker, b)
      b
    }
    // Every other ask of theirs lapses: they are in a party now
    asks.keys.filter(_._1.equals(me)).toList.foreach(asks.remove)
    band.members += me
    bandOf.put(me, band)
    tellBand(band, Nil)
    val leaderName = Option(zones.profileOf(band.leader)).map(_.name).getOrElse("")
    word(me, PartySpec.Word(Parties.Word.YouJoined, band.leader, leaderName))
    band.members.foreach(m => if (!m.equals(me)) word(m, PartySpec.Word(Parties.Word.Joined, me, mine.name)))
    println(s"Parties: ${who(me)} joined party ${band.number} (${band.members.size} in it)")
  }

  private def putOut(leader: UUID, whom: UUID): Unit = {
    val band = bandOf.get(leader).orNull
    if (band == null || whom == null || whom.equals(leader) || !band.members.contains(whom)) {
      refuse(leader, Parties.Refusal.Nobody, whom); return
    }
    if (!leader.equals(band.leader)) { refuse(leader, Parties.Refusal.NotLeader, whom); return }
    leave(whom, why = Parties.Word.PutOut)
  }

  /** `player` out of their party: by their own leaving (LEFT), their leader's putting them out (PUT_OUT), or the world's
    * (LEFT): each still in it told, whoever was put out told so, a leader's party handed on; a party left with one in
    * it is none. Under the lock. */
  private def leave(player: UUID, why: Int): Unit = {
    val band = bandOf.remove(player).orNull
    if (band == null) return
    band.members -= player
    fellowTable.remove(player)
    val name = Option(zones.profileOf(player)).map(_.name).getOrElse(band.told.members.find(_.id.equals(player)).map(_.name).getOrElse(""))
    if (why == Parties.Word.PutOut) word(player, PartySpec.Word(Parties.Word.PutOut))
    val gone = mutable.ArrayBuffer(player)
    if (band.members.size <= 1) {
      // A party of one is none
      band.members.foreach { last =>
        bandOf.remove(last)
        fellowTable.remove(last)
        gone += last
        word(last, PartySpec.Word(why, player, name))
      }
      band.members.clear()
      println(s"Parties: party ${band.number} is no more (${who(player)} ${if (why == Parties.Word.PutOut) "put out" else "left"})")
    } else {
      if (player.equals(band.leader)) {
        band.leader = band.members.head
        word(band.leader, PartySpec.Word(Parties.Word.Leads))
      }
      band.members.foreach(m => word(m, PartySpec.Word(why, player, name)))
      println(s"Parties: ${who(player)} ${if (why == Parties.Word.PutOut) "put out of" else "left"} party ${band.number} " +
        s"(${band.members.size} in it)")
    }
    tellBand(band, gone.toList)
  }

  /** `band` as it stands told to every zone server (and `gone`, whoever is out of it now), if it changed since they were
    * last told; the fellows' table made the same. */
  private def tellBand(band: Band, gone: Seq[UUID]): Unit = {
    val shown = shownOf(band)
    band.members.foreach(m => fellowTable.put(m, band.members.filterNot(_.equals(m)).toVector))
    if (shown == band.told && gone.isEmpty) return
    band.told = shown
    everyServer(PartySpec.partyJson(shown, gone))
  }

  private def shownOf(band: Band): Parties.Shown =
    Parties.Shown(band.number, band.members.toIndexedSeq.map { id =>
      val p = zones.profileOf(id)
      val was = band.told.members.find(_.id.equals(id))
      Parties.Member(id, if (p != null) p.name else was.map(_.name).getOrElse(""),
        if (p != null) p.character else was.map(_.character).getOrElse(0.toByte), if (p != null) p.zone else -1,
        id.equals(band.leader))
    })

  /** `to` told `w`, in the zone they are in (lost if they are on their way: a notice, nothing more). */
  private def word(to: UUID, w: PartySpec.Word): Unit =
    zones.sendToPlayer(to)((zone, arrival) => PartySpec.wordJson(zone, to, arrival, w))

  private def refuse(to: UUID, why: Int, about: UUID, name: String = ""): Unit = {
    Metrics.validationFailed.add(1L, Attrs.VfParty)
    word(to, PartySpec.Word(Parties.Word.Refused, about, name, why))
  }

  private def who(id: UUID): String = if (id == null) "nobody" else id.toString.take(8)

  // ── The zones' director's word ─────────────────────────────────────────────

  /** `playerId` is out of the world: out of their party, and every ask to or from them lapses. */
  def outOfTheWorld(playerId: UUID): Unit = lock.synchronized {
    asks.keys.filter { case (a, b) => a.equals(playerId) || b.equals(playerId) }.toList.foreach(asks.remove)
    leave(playerId, why = Parties.Word.Left)
  }

  /** `playerId` has arrived in a zone: their party told again if where they are (or the character they play) changed. */
  def arrived(playerId: UUID): Unit = lock.synchronized {
    bandOf.get(playerId).foreach(b => tellBand(b, Nil))
  }
}

/** What the parties' keeper asks of the zones' director (ZoneDirector; a test's own): who is in the world and who they
  * are, and a message to the server of the zone a player is in. */
trait PartyZones {
  def isInTheWorld(playerId: UUID): Boolean
  def profileOf(playerId: UUID): ZoneDirector.Profile
  def sendToPlayer(playerId: UUID)(m: (UUID, Long) => JsonObject): Boolean
}

/** Where the zone servers' word about parties goes (every message whose kind begins "party"), and who is told every
  * party as a zone server registers. */
trait PartyMessages {
  def onMessage(server: RegisteredServer, msg: JsonObject): Unit
  def registered(server: RegisteredServer): Unit
}
