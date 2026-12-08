package com.gridgame.server.game

import com.gridgame.common.GameClock
import com.gridgame.common.model.{Escort, Hireling, Mob, Parties, Player, WorldBot}
import com.gridgame.common.observability.{Attrs, Metrics}
import com.gridgame.common.protocol.{PartyAction, PartyPacket}

import java.util.UUID
import java.util.concurrent.ConcurrentLinkedQueue

/**
 * The parties of a world that doesn't end, the zone's side (the MMO's: design/mmo.md, *Parties*; common/model
 * `Parties`). The central server keeps every party (server/cluster `PartyDirector`), since its players cross from zone
 * to zone; each zone server holds what it last said of them (`ZoneRules.partyOf`), which this reads.
 *
 *  - **Fellows of a party are on one side** (`areFellows`, which `GameInstance.isTeammate` asks first of every blow):
 *    no blow, splash, burn or trap of one lands on another, nor on another's hirelings or traveller, nor theirs on
 *    them; a cross held up heals them (`ItemEffects.healsAlongside`). Whose side a hireling or a traveller is on is
 *    their player's (`sideOf`).
 *  - **A fight of one of them is every one's hirelings'** (Hires.hireSawBlow): whoever strikes one of them, or one
 *    of their hirelings, and whoever one of them strikes, is a quarrel of every fellow's hirelings here; a mob in a
 *    fight with one of them is one every fellow's hirelings go after.
 *  - **Asking** (`partyRequest`, from ClientHandler: PARTY): an ask to join is held here to someone this world has
 *    (a player, or one of its own bots, who play players: neither a mob nor anyone's companion), not the asker, and
 *    within `Parties.AskCells` and the server's slack of them; then sent on to the central server, as an answer, a
 *    leave and a putting out are, which judges the rest and answers (a WORD to whoever it concerns, and the party as
 *    it stands to each of its members wherever they are). With no central server keeping parties, refused NOT_HERE.
 *    **A world's own bot joins nobody's party**: asked, it says no a moment later, as a player would who didn't want
 *    to (`botAnswers`, on the mobs' clock).
 *  - **Told the party as it stands** (`tellParty`: a MEMBER each, then END): an arrival, and every member here as it
 *    changes (cluster/ZoneHosting).
 */
trait Fellows { this: GameInstance =>
  // Asks of the world's own bots, to be said no to once their moment is up: (when, the asker, the bot)
  private val botAnswers = new ConcurrentLinkedQueue[(Long, UUID, UUID)]()

  /** Whose side `id` is on: a player's own, a hireling's or a traveller's player's; null for anyone else (a mob, a
    * town's people, a companion whose player is gone). Allocates nothing. */
  private[game] def sideOf(id: UUID): UUID =
    if (id == null) null
    else if (!Mob.is(id)) id
    else if (Hireling.is(id)) hireOwnerOf(id)
    else if (Escort.is(id)) escortOwnerOf(id)
    else null

  /** Are `id1` and `id2` on one party's side: two of a party, or one of them and the other's hireling or traveller,
    * or their hirelings or travellers? Never anyone and themselves (whose own are their own rules). Allocates nothing:
    * asked of every blow (GameInstance.isTeammate). */
  private[game] def areFellows(id1: UUID, id2: UUID): Boolean = {
    val z = zone
    if (z == null || !z.anyParty) return false
    val a = sideOf(id1)
    if (a == null) return false
    val b = sideOf(id2)
    if (b == null || a.equals(b)) return false
    val p = z.partyOf(a)
    p != null && p.has(b)
  }

  /** The party `playerId` is one of here, as the central server last said, or null. */
  private[server] def partyHere(playerId: UUID): Parties.Shown = {
    val z = zone
    if (z == null) null else z.partyOf(playerId)
  }

  // ── Asking ─────────────────────────────────────────────────────────────

  /** What `player`'s client asks of a party (PARTY ASK, ANSWER, LEAVE, PUT_OUT), judged as far as this world can. */
  private[game] def partyRequest(player: Player, packet: PartyPacket): Unit = {
    // Parties are the world's: a match has none, and says nothing of them
    if (!persistent) return
    val z = zone
    val id = player.getId
    val action = packet.getAction
    if (!PartyAction.isRequest(action)) {
      Metrics.validationFailed.add(1L, Attrs.VfParty)
      journal.refused(player, s"party: ${PartyAction.nameOf(action)} is no request")
      return
    }
    val whom = packet.getWho
    if (action == PartyAction.ASK) {
      val other = if (whom == null || whom.equals(id)) null else registry.get(whom)
      // Someone this world has who plays a player: a player, or one of its own bots (whose ids are no mob's)
      if (other == null || Mob.is(whom) || other.isCrossing) { refuseParty(player, Parties.Refusal.Nobody, whom); return }
      val at = player.getPosition
      val there = other.getPosition
      if (!Parties.inReach(there.getX, there.getY, at.getX, at.getY, Parties.AskSlackCells)) {
        refuseParty(player, Parties.Refusal.TooFar, whom, other.getName); return
      }
      val mine = partyHere(id)
      if (mine != null && mine.has(whom)) { refuseParty(player, Parties.Refusal.Already, whom, other.getName); return }
      if (mine != null && mine.size >= Parties.MostPlayers) { refuseParty(player, Parties.Refusal.Full, whom, other.getName); return }
      if (mine != null && !id.equals(mine.leader)) { refuseParty(player, Parties.Refusal.NotLeader, whom, other.getName); return }
      // One of the world's own bots says no in a moment, as a player who didn't want to would (they join nobody's)
      if (WorldBot.is(whom)) {
        val wait = Parties.BotAnswersLeastMs +
          java.util.concurrent.ThreadLocalRandom.current().nextLong(Parties.BotAnswersMostMs - Parties.BotAnswersLeastMs + 1)
        botAnswers.add((GameClock.now() + wait, id, whom))
        tellPartyWord(player, Parties.Word.AskSent, whom, other.getName)
        journal.note(player, s"asked ${other.getName} (one of the world's own) to join their party")
        return
      }
    }
    if (z == null || !z.party(player, action, whom, packet.isYes)) { refuseParty(player, Parties.Refusal.NotHere, whom); return }
    journal.note(player, s"party: ${PartyAction.nameOf(action)}${if (whom != null) s" ${whom.toString.take(8)}" else ""}" +
      s"${if (action == PartyAction.ANSWER) (if (packet.isYes) " yes" else " no") else ""}")
  }

  /** `player`'s request refused here (`why`, a `Parties.Refusal`): they are told, and so are the journal and the
    * metrics. */
  private def refuseParty(player: Player, why: Int, about: UUID, name: String = ""): Unit = {
    Metrics.validationFailed.add(1L, Attrs.VfParty)
    journal.refused(player, s"party refused (${Parties.Refusal.nameOf(why)})${if (about != null) s": ${about.toString.take(8)}" else ""}")
    tellPartyWord(player, Parties.Word.Refused, about, name, why)
  }

  private def tellPartyWord(player: Player, word: Int, about: UUID, name: String, why: Int = 0, character: Byte = 0): Unit =
    try outbox.sendRaw(PartyPacket.word(outbox.nextSeq(), player.getId, word, about, name, why, character).serialize(), true, player)
    catch { case _: Exception => }

  /** The central server's word to `playerId` about their party (a WORD), if they are in this world: whether they were. */
  private[server] def partyWord(playerId: UUID, word: Int, about: UUID, name: String, why: Int, character: Byte): Boolean = {
    val p = registry.get(playerId)
    if (p == null || p.getTcpChannel == null || p.isCrossing) false
    else { tellPartyWord(p, word, about, name, why, character); true }
  }

  /** `playerId` told the party they are one of as this world has it (a MEMBER each, then END; none, an END alone), if
    * they are in it: an arrival, and each of a party here as it changes. */
  private[server] def tellParty(playerId: UUID): Unit = {
    val p = registry.get(playerId)
    if (p == null || p.getTcpChannel == null || p.isCrossing) return
    val party = partyHere(playerId)
    val n = if (party == null) 0 else party.size
    var i = 0
    while (i < n) {
      val m = party.members(i)
      try outbox.sendRaw(PartyPacket.member(outbox.nextSeq(), playerId, m.id, m.name, m.character, m.zone, m.leads).serialize(), true, p)
      catch { case _: Exception => }
      i += 1
    }
    try outbox.sendRaw(PartyPacket.end(outbox.nextSeq(), playerId, n).serialize(), true, p) catch { case _: Exception => }
  }

  /** An arrival is told their party (Arrivals.arrive), whatever it is: none, too, so a client never keeps one the
    * world no longer has. */
  private[game] def partyArrives(player: Player): Unit = if (persistent) tellParty(player.getId)

  /** On the mobs' clock: each world's bot asked a moment ago says no now (Parties.Word.Declined to its asker). */
  private[game] def tickFellows(now: Long): Unit = {
    if (botAnswers.isEmpty) return
    val it = botAnswers.iterator()
    while (it.hasNext) {
      val (at, asker, bot) = it.next()
      if (now >= at) {
        it.remove()
        val p = registry.get(asker)
        val b = registry.get(bot)
        if (p != null) {
          tellPartyWord(p, Parties.Word.Declined, bot, if (b != null) b.getName else "")
          journal.note(p, s"${if (b != null) b.getName else "one of the world's own"} said no to their party")
        }
      }
    }
  }
}
