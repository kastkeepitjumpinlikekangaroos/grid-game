package com.gridgame.server

import com.gridgame.common.Constants
import com.gridgame.common.model.{Gold => Coin, _}
import com.gridgame.common.protocol._
import com.gridgame.server.game.{Carried, Townsperson, ZoneRules}
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import scala.collection.mutable

/**
 * A party of players in a zone of the MMO's world (design/mmo.md, *Parties*; server/game `Fellows`), with the party
 * table the central server keeps given by a `ZoneRules` of the test's (`Rules`: what it holds, and every request the
 * zone sent on to it). A `SimMatch` made `persistent` on a map of the test's own with a town round its hub (its people
 * settled as a zone's are, for hiring) and a camp of rats out in its wilds; requests sent as a client's bytes and the
 * answers read off `tcpSent`, a blow said to have landed told straight to `registry.struck`.
 *
 * Fellows on one side whichever way round (and their hirelings, both ways), their shots flying through one another;
 * out of the party, struck again; a fellow's hirelings going after whoever strikes them, whom they strike and a mob in a
 * fight with them; a cross healing fellows and their hirelings; an ask held here (nobody, too far, one of ours, not the
 * leader, full) and the rest sent on; with nobody keeping parties, refused; a world's bot saying no a moment later; and
 * an arrival told their party.
 */
class PartiesTest {
  private val Size = 260
  private val Tx = 60
  private val Ty = 60
  private val Town = Region("Testville", "sky", Tx, Ty, 40, hub = true)
  private val Wx = 150
  private val Wy = 60
  private val Cx = 190
  private val Cy = 190

  private def map(): WorldData = {
    val tiles = Array.fill[Tile](Size, Size)(Tile.Grass)
    val spawns = Seq(new Position(Tx, Ty + 30), new Position(Tx + 30, Ty), new Position(Tx - 30, Ty))
    new WorldData("parties", Size, Size, tiles, spawns, "sky", Seq(Town), Nil, null, Seq(Camp(Cx, Cy, 6, "GiantRat", 3)), Nil)
  }

  /** The central server as a zone sees it: the parties it last said, and what was sent on to it. */
  private final class Rules(keeps: Boolean = true) extends ZoneRules {
    val parties = mutable.Map.empty[UUID, Parties.Shown]
    val asked = mutable.Buffer.empty[(UUID, Byte, UUID, Boolean)]
    def shut(zone: String): Byte = 0
    def crossed(player: Player, g: Gate, carried: Carried): Unit = ()
    def moved(player: Player, carried: Carried): Unit = ()
    def killedFromAfar(killerId: UUID, victimId: UUID, victimCharacter: Byte): Unit = ()
    override def anyParty: Boolean = parties.nonEmpty
    override def partyOf(playerId: UUID): Parties.Shown = parties.getOrElse(playerId, null)
    override def party(player: Player, action: Byte, whom: UUID, yes: Boolean): Boolean =
      keeps && { asked += ((player.getId, action, whom, yes)); true }
    /** `ps` one party, the first leading it. */
    def band(ps: Player*): Unit = {
      val shown = Parties.Shown(1L, ps.toIndexedSeq.zipWithIndex.map { case (p, i) =>
        Parties.Member(p.getId, p.getName, p.getCharacterId, 0, i == 0) })
      ps.foreach(p => parties(p.getId) = shown)
    }
    def disband(): Unit = parties.clear()
  }

  private def zone(clock: com.gridgame.common.GameClock.Manual, rules: ZoneRules): SimMatch = {
    val m = new SimMatch(clock, map(), persistent = true)
    m.instance.mobRandom = new java.util.Random(7)
    m.instance.townRandom = new java.util.Random(7)
    m.instance.zone = rules
    m
  }

  private def at(p: Player, x: Int, y: Int): Unit = p.setPosition(new Position(x, y))
  private def tough(p: Player): Player = { p.setMaxHealth(100000); p.setHealth(100000); p }
  private def folk(m: SimMatch): Seq[Townsperson] = m.instance.townStates.flatMap(_.folk).toSeq

  private var seq = 0
  private def send(m: SimMatch, p: Player, packet: Packet): Seq[Packet] = {
    m.clearSent()
    m.instance.handler.processPacket(PacketSerializer.deserialize(packet.serialize()), null, null)
    m.tcpSent(p)
  }
  private def ask(m: SimMatch, p: Player, whom: UUID): Seq[Packet] = { seq += 1; send(m, p, PartyPacket.ask(seq, p.getId, whom)) }
  private def words(sent: Seq[Packet]): Seq[PartyPacket] =
    sent.collect { case w: PartyPacket if w.getAction == PartyAction.WORD => w }
  private def refusal(sent: Seq[Packet]): Int = {
    val w = words(sent)
    assertEquals(s"one word: $w", 1, w.size)
    assertEquals(Parties.Word.Refused, w.head.getWord)
    w.head.getWhy
  }

  /** `p` hires the townsperson nearest the town's middle: whoever walks with them now that didn't. */
  private def hired(m: SimMatch, p: Player): Player = {
    val w = p.getPosition
    m.instance.layGold(w.getX, w.getY, Hireling.Price)
    m.clock.advance(Coin.SettleMs)
    m.tick()
    val t = folk(m).minBy(t => Math.hypot(t.homeX - Tx, t.homeY - Ty))
    at(p, t.player.getPosition.getX + 2, t.player.getPosition.getY)
    val had = m.instance.hirelingsOf(p.getId).toSet
    seq += 1
    send(m, p, GoldPacket.hire(seq, p.getId, t.player.getId, Hireling.Price))
    val now = m.instance.hirelingsOf(p.getId).filterNot(had)
    assertEquals("hired", 1, now.size)
    now.head
  }

  @Test def fellowsAreOnOneSideAndTheirHirelingsToo(): Unit = Sim() { clock =>
    val rules = new Rules
    val m = zone(clock, rules)
    val p = m.join(CharacterId.Wizard, Tx, Ty + 30)
    val q = m.join(CharacterId.Spaceman, Tx + 3, Ty + 30)
    val r = m.join(CharacterId.Monk, Wx, Wy + 20)
    val hp = hired(m, p)
    val hq = hired(m, q)
    val gi = m.instance
    // Strangers to begin with: each other's blows land, and their hirelings' on nobody they aren't fighting
    assertFalse(gi.isTeammate(p.getId, q.getId))
    assertFalse("p's blows land on q's hireling", gi.isTeammate(p.getId, hq.getId))
    rules.band(p, q)
    // Asked as (whose blow, on whom), every way round
    for ((a, b) <- Seq(p -> q, q -> p, p -> hq, hq -> p, q -> hp, hp -> q, hp -> hq, hq -> hp))
      assertTrue(s"${a.getName} on ${b.getName}: fellows", gi.isTeammate(a.getId, b.getId))
    assertFalse("a stranger is struck", gi.isTeammate(p.getId, r.getId))
    assertFalse("and strikes", gi.isTeammate(r.getId, q.getId))
    assertFalse("and their hirelings too", gi.isTeammate(r.getId, hp.getId))
    // A shot of q's flies through p
    at(q, Wx - 3, Wy); at(p, Wx, Wy); at(hp, Wx, Wy + 8); at(hq, Wx - 3, Wy + 8)
    val before = p.getHealth
    m.tickUntilGone(m.launch(q, ProjectileType.NORMAL, 1f, 0f))
    assertEquals("untouched", before, p.getHealth)
    // Out of the party, struck as anyone is
    rules.disband()
    assertFalse(gi.isTeammate(q.getId, p.getId))
    m.tickUntilGone(m.launch(q, ProjectileType.NORMAL, 1f, 0f))
    assertTrue(s"struck: ${p.getHealth} of $before", p.getHealth < before)
  }

  @Test def aFellowsHirelingsGoAfterWhoeverIsInAFightWithAnyOfTheParty(): Unit = Sim() { clock =>
    val rules = new Rules
    val m = zone(clock, rules)
    val p = m.join(CharacterId.Wizard, Tx, Ty + 30)
    val hp = hired(m, p)
    val q = tough(m.join(CharacterId.Spaceman, Wx + 2, Wy))
    val striker = tough(m.join(CharacterId.Ranger, Wx + 6, Wy))
    val struckByQ = tough(m.join(CharacterId.Monk, Wx - 6, Wy))
    val bystander = tough(m.join(CharacterId.Ranger, Wx, Wy - 6))
    rules.band(p, q)
    at(p, Wx, Wy)
    at(hp, Wx + 1, Wy + 1)
    val gi = m.instance
    m.advance(300)
    assertNull("after nobody", gi.hireStateOf(p.getId).target)
    // A blow on q, p's fellow: the striker is a fight of p's hireling's
    gi.registry.struck(striker.getId, q, 5)
    m.advance(150)
    assertSame("p's hireling goes after q's striker", striker, gi.hireStateOf(p.getId).target)
    assertFalse("and their blows land", gi.isTeammate(hp.getId, striker.getId))
    // Whom q strikes is a fight of theirs too; a bystander is still nobody's
    gi.registry.struck(q.getId, struckByQ, 5)
    assertFalse("whom q struck", gi.isTeammate(hp.getId, struckByQ.getId))
    assertTrue("a bystander", gi.isTeammate(hp.getId, bystander.getId))
    // A rat in a fight with q: p's hireling is after it
    val rat = gi.mobCamps.flatMap(_.mobs).head.player
    at(rat, Wx + 3, Wy + 3)
    gi.registry.struck(rat.getId, q, 5)
    assertSame("the rat", rat, gi.hireStateOf(p.getId).foe)
    // A fellow is never a quarrel, whatever struck whom before they joined
    rules.disband()
    gi.registry.struck(q.getId, hp, 5)
    assertFalse("a stranger who struck them is a foe", gi.isTeammate(hp.getId, q.getId))
    rules.band(p, q)
    assertTrue("joined, no longer", gi.isTeammate(hp.getId, q.getId))
  }

  @Test def aCrossHealsFellowsAndTheirHirelings(): Unit = Sim() { clock =>
    val rules = new Rules
    val m = zone(clock, rules)
    val p = m.join(CharacterId.Wizard, Tx, Ty + 30)
    val q = m.join(CharacterId.Spaceman, Tx + 3, Ty + 30)
    val stranger = m.join(CharacterId.Monk, Wx, Wy + 2)
    val hq = hired(m, q)
    rules.band(p, q)
    at(p, Wx, Wy); at(q, Wx + 2, Wy); at(hq, Wx + 1, Wy + 2); at(stranger, Wx - 2, Wy + 1)
    for (x <- Seq(p, q, hq, stranger)) x.setHealth(10)
    m.useItem(p, ItemType.Cross)
    def healed(x: Player): Int = Math.min(x.getMaxHealth, 10 + Math.round(x.getMaxHealth * Constants.CROSS_HEAL_SHARE))
    assertEquals("its user", healed(p), p.getHealth)
    assertEquals("a fellow", healed(q), q.getHealth)
    assertEquals("a fellow's hireling", healed(hq), hq.getHealth)
    assertEquals("not a stranger", 10, stranger.getHealth)
  }

  @Test def anAskIsHeldHereAndTheRestSentOn(): Unit = Sim() { clock =>
    val rules = new Rules
    val m = zone(clock, rules)
    val p = m.join(CharacterId.Wizard, Wx, Wy)
    val near = m.join(CharacterId.Spaceman, Wx + Parties.AskCells.toInt, Wy)
    val far = m.join(CharacterId.Monk, Wx, Wy + (Parties.AskCells + Parties.AskSlackCells).toInt + 1)
    val rat = m.instance.mobCamps.flatMap(_.mobs).head.player
    // Nobody: no one this world has, ourselves, a mob
    assertEquals(Parties.Refusal.Nobody, refusal(ask(m, p, UUID.randomUUID())))
    assertEquals(Parties.Refusal.Nobody, refusal(ask(m, p, p.getId)))
    assertEquals(Parties.Refusal.Nobody, refusal(ask(m, p, rat.getId)))
    // Too far (past the reach and the server's slack)
    assertEquals(Parties.Refusal.TooFar, refusal(ask(m, p, far.getId)))
    assertTrue("none of it sent on", rules.asked.isEmpty)
    // Near enough: sent on, nothing said here
    assertTrue(words(ask(m, p, near.getId)).isEmpty)
    assertEquals(Seq((p.getId, PartyAction.ASK, near.getId, false)), rules.asked.toSeq)
    // One of ours already; and not the leader
    rules.band(p, near)
    assertEquals(Parties.Refusal.Already, refusal(ask(m, p, near.getId)))
    val third = m.join(CharacterId.Ranger, Wx + 1, Wy + 1)
    assertEquals(Parties.Refusal.NotLeader, refusal(ask(m, near, third.getId)))
    // A full party
    val five = (0 until 4).map(i => m.join(CharacterId.Ranger, Wx - 1 - i, Wy))
    rules.band((p +: near +: five): _*)
    assertEquals(Parties.MostPlayers, rules.partyOf(p.getId).size)
    assertEquals(Parties.Refusal.Full, refusal(ask(m, p, third.getId)))
    // An answer, a leave and a putting out go on as they are
    rules.asked.clear()
    seq += 1
    send(m, third, PartyPacket.answer(seq, third.getId, p.getId, yes = true))
    seq += 1
    send(m, near, PartyPacket.leave(seq, near.getId))
    seq += 1
    send(m, p, PartyPacket.putOut(seq, p.getId, five.head.getId))
    assertEquals(Seq((third.getId, PartyAction.ANSWER, p.getId, true), (near.getId, PartyAction.LEAVE, null, false),
      (p.getId, PartyAction.PUT_OUT, five.head.getId, false)), rules.asked.toSeq)
  }

  @Test def withNobodyKeepingPartiesAnAskIsRefused(): Unit = Sim() { clock =>
    val m = zone(clock, new Rules(keeps = false))
    val p = m.join(CharacterId.Wizard, Wx, Wy)
    val q = m.join(CharacterId.Spaceman, Wx + 2, Wy)
    assertEquals(Parties.Refusal.NotHere, refusal(ask(m, p, q.getId)))
  }

  @Test def aWorldsOwnBotSaysNoAMomentLater(): Unit = Sim() { clock =>
    val rules = new Rules
    val m = zone(clock, rules)
    val p = m.join(CharacterId.Wizard, Wx, Wy)
    val bot = m.join(CharacterId.Spaceman, Wx + 3, Wy, id = WorldBot.id(5), connected = false)
    val sent = ask(m, p, bot.getId)
    assertEquals("told it went", Seq(Parties.Word.AskSent), words(sent).map(_.getWord))
    assertTrue("nothing sent on: the bot is this world's", rules.asked.isEmpty)
    m.clearSent()
    m.advance(Parties.BotAnswersLeastMs - 100)
    assertTrue("not yet", words(m.tcpSent(p)).isEmpty)
    m.advance(Parties.BotAnswersMostMs - Parties.BotAnswersLeastMs + 200)
    val no = words(m.tcpSent(p))
    assertEquals("a no, naming the bot", Seq((Parties.Word.Declined, bot.getId, bot.getName)), no.map(w => (w.getWord, w.getWho, w.getName)))
  }

  @Test def anArrivalAndEveryMemberIsToldTheirParty(): Unit = Sim() { clock =>
    val rules = new Rules
    val m = zone(clock, rules)
    val p = m.join(CharacterId.Wizard, Wx, Wy)
    val q = m.join(CharacterId.Spaceman, Wx + 2, Wy)
    rules.band(p, q)
    m.clearSent()
    m.instance.tellParty(q.getId)
    val told = m.tcpSent(q).collect { case w: PartyPacket => w }
    assertEquals(Seq(PartyAction.MEMBER, PartyAction.MEMBER, PartyAction.END), told.map(_.getAction))
    assertEquals(Seq((p.getId, true), (q.getId, false)), told.take(2).map(w => (w.getWho, w.leads)))
    assertEquals(2, told.last.getCount)
    // An arrival through a gate is told theirs as they come in (none: an END alone)
    val r = m.arrive(CharacterId.Monk)
    val toldR = m.tcpSent(r).collect { case w: PartyPacket => w }
    assertEquals(Seq((PartyAction.END, 0)), toldR.map(w => (w.getAction, w.getCount)))
  }
}
