package com.gridgame.server.cluster

import com.gridgame.common.{GameClock, WorldRegistry}
import com.gridgame.common.model.{Arena, ArenaBook, ArenaPayout, Player}
import com.gridgame.common.observability.{Attrs, Metrics}
import com.gridgame.common.protocol.ArenaAction
import com.gridgame.server.game.{ArenaView, Arenas, MatchOutcome}
import com.gridgame.server.lobby.{Lobby, LobbyManager, RemoteMatch, RemoteMatches}
import com.google.gson.JsonObject

import java.util.UUID
import java.util.concurrent.{Executors, TimeUnit}
import scala.collection.mutable

/** What the pits' director needs of the central server: its players. */
trait ArenaHost {
  def getConnectedPlayer(playerId: UUID): Player
}

/** Where the pits find their players and send them: the zones' director (ZoneDirector). */
trait ArenaZones {
  def whereabouts(playerId: UUID): ZoneDirector.Whereabouts
  def sendToArena(playerId: UUID, tavern: String, role: Byte): Boolean
  def calledOffArena(playerId: UUID): Unit
  def wentToArena(server: RegisteredServer, msg: JsonObject): UUID
  def backFromArena(playerId: UUID): Boolean
  def tellPlayer(playerId: UUID, w: ArenaSpec.Word, notArrival: Long = -1L): Int
  def tellCopies(name: String, m: UUID => JsonObject): Unit
  def nameOfZone(zone: UUID): String
}

/**
 * The central server's side of the taverns' pits (design/mmo.md, *The tavern's pit*): a pit a tavern, whichever copy
 * of it its players are in, one challenge at a time, and its book (common/model `ArenaBook`). It hears every request
 * from the taverns' zones (`arena`, any stake already out of the purse), judges it against the pit and its book, and
 * answers the player (the book's word: `ZoneDirector.tellPlayer`, routed to wherever they are, a refusal's gold given
 * back with it); it tells every open copy of the tavern the pit as it changes (`arena-state`); it plays the bout: the
 * fighters taken out of the tavern as the betting closes (`ZoneDirector.sendToArena`, their belongings held while they
 * are away), the match launched on a match server as any lobby's (`RemoteMatches.launch`, a lobby of the arenas'
 * of its own, `LobbyManager.createArenaLobby`), whoever asks watching it (`RemoteMatch.watch`), the book settled on
 * its outcome (`Arena.winnerOf`, `ArenaBook.settle`: every payout to wherever its player is) and everyone back in the
 * tavern a moment after (`ZoneDirector.backFromArena`).
 *
 * A challenge's life: posted (GATHERING, its challenger in the first seat), its seats taken (a duel's and three a
 * side's all, a free-for-all's three or more as its challenger says), the book open for `Arena.BettingMs` (BETTING),
 * the fighters out and the bout started (STARTING), fought (FIGHTING), and its result shown (SETTLED) until another is
 * posted or `Arena.SettledMs` is over. **Called off** (everything back) as its challenger says before the seats are
 * fixed, as it lapses unfilled, as a fighter leaves the tavern while the book is open, as too few of its fighters can
 * be taken out, and as its bout fails or is lost; a fighter leaving the tavern before then just gives up their seat
 * (the challenger's calls it off).
 *
 * Everything here is under one lock, which is taken before the zones' director's own and never after (the zones'
 * director tells the central server what it decided once it has let its own go).
 */
final class ArenaDirector(zones: ArenaZones, bouts: RemoteMatches, lobbies: LobbyManager, host: ArenaHost,
                          random: java.util.Random = new java.security.SecureRandom(), clocked: Boolean = true)
    extends ArenaMessages {
  import ArenaDirector._

  /** A tavern's pit: its challenge and book, and its bout. */
  private final class Pit(val tavern: String) {
    var phase: Int = Arena.Idle
    var book: ArenaBook = _
    // When its phase ends (GameClock): a challenge lapses, the book closes, the fighters stop being waited for, a
    // result comes down
    var endsAt = 0L
    // When the fighters stop being waited for, going out to the bout
    var outBy = 0L
    var version = 0
    var winner: Int = -1
    var map = 0
    var lobby: Lobby = _
    var bout: RemoteMatch = _
    var boutStarted = false
    // Fighters asked out to the bout and not yet gone, those gone (in it, or on their way to it), and those gone from it
    val asked = mutable.LinkedHashSet.empty[UUID]
    val out = mutable.LinkedHashSet.empty[UUID]
    val left = mutable.Set.empty[UUID]
    // Watchers asked out and not yet gone, and those away watching
    val askedToWatch = mutable.Set.empty[UUID]
    val watching = mutable.LinkedHashSet.empty[UUID]
    override def toString: String = s"the pit of $tavern"
  }

  /** How long the book is open (`Arena.BettingMs`), and how long a bout's end is shown before its fighters and
    * watchers go back (`Arena.ResultMs`): a test's to shorten. */
  @volatile private[server] var bettingMs: Long = Arena.BettingMs
  @volatile private[server] var resultMs: Long = Arena.ResultMs

  private val lock = new Object
  private val pits = mutable.Map.empty[String, Pit]
  // A bout's lobby, to its pit
  private val byLobby = mutable.Map.empty[Short, Pit]
  // Whoever is away at a bout and to be sent back into its tavern, and when (GameClock)
  private val returning = mutable.LinkedHashMap.empty[UUID, Long]
  // The book's words for whoever was on their way somewhere, or away at a bout, as they were said (their gold went
  // into what they carry): told them once they have arrived
  private val waitingWords = mutable.LinkedHashMap.empty[UUID, List[ArenaSpec.Word]]

  private val timer =
    if (!clocked) null
    else {
      val t = Executors.newSingleThreadScheduledExecutor { r =>
        val th = new Thread(r, "ArenaDirector")
        th.setDaemon(true)
        th
      }
      t.scheduleAtFixedRate(() => try tick() catch { case e: Throwable => System.err.println(s"Pits: $e") },
        TickMs, TickMs, TimeUnit.MILLISECONDS)
      t
    }

  def stop(): Unit = if (timer != null) timer.shutdownNow()

  // ── What tests and the log read ────────────────────────────────────────────

  /** The phase of the pit of `tavern` (Arena.Idle if it has none). */
  def phaseOf(tavern: String): Int = lock.synchronized(pits.get(tavern).map(_.phase).getOrElse(Arena.Idle))

  /** The book of the pit of `tavern`, or null: read it under no illusions, it changes under the director's lock. */
  def bookOf(tavern: String): ArenaBook = lock.synchronized(pits.get(tavern).map(_.book).orNull)

  /** The lobby of the bout of the pit of `tavern`, or null. */
  def boutLobbyOf(tavern: String): Lobby = lock.synchronized(pits.get(tavern).map(_.lobby).orNull)

  /** Is `playerId` to go back to a tavern from a bout, or away at one? */
  def isAway(playerId: UUID): Boolean = lock.synchronized(returning.contains(playerId) ||
    pits.values.exists(p => p.out.contains(playerId) || p.watching.contains(playerId)))

  private def who(id: UUID): String = id.toString.take(8)

  // ── The control link (MatchDirector hands it every "arena..." message) ─────

  def onMessage(server: RegisteredServer, msg: JsonObject): Unit = ControlLink.kindOf(msg) match {
    case "arena" => request(ArenaSpec.requestFrom(msg))
    case "arena-gone" =>
      val pid = zones.wentToArena(server, msg)
      if (pid != null) gone(pid)
    case "arena-stay" =>
      val pid = ZoneSpec.playerOf(msg)
      if (pid != null) stayed(pid)
    case "arena-unpaid" =>
      val pid = ZoneSpec.playerOf(msg)
      val w = ArenaSpec.wordFrom(msg)
      // Sent on to wherever they are now; nowhere (the arrival it was sent by is still theirs, and they weren't there)
      if (pid != null) lock.synchronized(tellNow(pid, w, ZoneSpec.arrivalOf(msg)))
    case other => System.err.println(s"Pits: '$other' from $server, ignored")
  }

  // ── Requests ───────────────────────────────────────────────────────────────

  private[cluster] def request(r: ArenaSpec.Request): Unit = lock.synchronized {
    val now = GameClock.now()
    // A tavern's zone speaks for its own players: the zone it names is the tavern it says
    val named = if (r.zone == null) null else zones.nameOfZone(r.zone)
    if (named == null || named != r.tavern || WorldRegistry.mmoBuildingOf(r.tavern) != "tavern") {
      refuse(r, Arena.Refusal.NotHere)
      return
    }
    val pit = pits.getOrElseUpdate(r.tavern, new Pit(r.tavern))
    val book = pit.book
    r.ask.act match {
      case ArenaAction.POST =>
        if (pit.phase != Arena.Idle && pit.phase != Arena.Settled) refuse(r, Arena.Refusal.Busy)
        else if (!Arena.isKind(r.ask.kind)) refuse(r, Arena.Refusal.NoKind)
        else {
          val fresh = new ArenaBook(r.ask.kind.toByte, r.player)
          fresh.seat(r.player, r.name, r.character, 0)
          pit.book = fresh
          pit.phase = Arena.Gathering
          pit.endsAt = now + Arena.GatherMs
          pit.winner = -1
          pit.lobby = null
          pit.bout = null
          pit.boutStarted = false
          pit.asked.clear(); pit.out.clear(); pit.left.clear(); pit.askedToWatch.clear(); pit.watching.clear()
          println(s"Pits: ${who(r.player)} ('${r.name}') challenges ${r.tavern} to a ${Arena.kindName(r.ask.kind)}")
          changed(pit)
        }

      case ArenaAction.JOIN =>
        if (pit.phase != Arena.Gathering || book == null) refuse(r, if (pit.phase == Arena.Idle) Arena.Refusal.NoChallenge else Arena.Refusal.Closed)
        else book.seat(r.player, r.name, r.character, r.ask.side) match {
          case Left(why) => refuse(r, why)
          case Right(_) =>
            if (book.full) openBetting(pit, now) else changed(pit)
        }

      case ArenaAction.UNSEAT =>
        if (pit.phase != Arena.Gathering || book == null) refuse(r, Arena.Refusal.Closed)
        else if (book.challenger.equals(r.player)) callOff(pit, "its challenger gave up their seat")
        else if (book.unseat(r.player)) changed(pit)
        else refuse(r, Arena.Refusal.NotSeated)

      case ArenaAction.CALL_OFF =>
        if (book == null || !book.challenger.equals(r.player)) refuse(r, Arena.Refusal.NotYours)
        else if (pit.phase != Arena.Gathering) refuse(r, Arena.Refusal.Closed)
        else callOff(pit, "its challenger called it off")

      case ArenaAction.BEGIN =>
        if (book == null || !book.challenger.equals(r.player)) refuse(r, Arena.Refusal.NotYours)
        else if (pit.phase != Arena.Gathering) refuse(r, Arena.Refusal.Closed)
        else if (!book.enough) refuse(r, Arena.Refusal.TooFew)
        else openBetting(pit, now)

      case ArenaAction.OFFER =>
        if (pit.phase != Arena.Betting || book == null) refuse(r, Arena.Refusal.Closed)
        else book.offer(r.player, r.name, r.ask.side, r.ask.odds, r.ask.gold) match {
          case Left(why) => refuse(r, why)
          case Right(o) =>
            Metrics.arenaGold.add(r.ask.gold.toLong)
            println(s"Pits: ${who(r.player)} offers ${Arena.Ladder(o.odds)} on side ${o.outcome} in ${r.tavern}, ${o.posted} gold behind it")
            tell(r.player, ArenaSpec.Word(Arena.Word.Offered, side = o.outcome, odds = o.odds, gold = o.posted))
            changed(pit)
        }

      case ArenaAction.BACK =>
        if (pit.phase != Arena.Betting || book == null) refuse(r, Arena.Refusal.Closed)
        else book.back(r.player, r.name, r.ask.offer, r.ask.gold) match {
          case Left(why) => refuse(r, why)
          case Right(b) =>
            val o = book.offerOf(b.offer)
            Metrics.arenaGold.add(r.ask.gold.toLong)
            println(s"Pits: ${who(r.player)} backs offer #${b.offer} in ${r.tavern}: ${b.stake} to win ${b.profit}")
            tell(r.player, ArenaSpec.Word(Arena.Word.Backed, side = o.outcome, odds = o.odds, gold = b.stake, net = b.profit))
            changed(pit)
        }

      case ArenaAction.WITHDRAW =>
        if (pit.phase != Arena.Betting || book == null) refuse(r, Arena.Refusal.Closed)
        else {
          val back = book.withdraw(r.player, r.ask.offer)
          if (back < 0) refuse(r, Arena.Refusal.Gone)
          else {
            val o = book.offerOf(r.ask.offer)
            tell(r.player, ArenaSpec.Word(Arena.Word.Withdrawn, side = o.outcome, odds = o.odds, gold = back, pay = back))
            changed(pit)
          }
        }

      case ArenaAction.WATCH =>
        if (pit.phase != Arena.Fighting || pit.bout == null || !pit.boutStarted) refuse(r, Arena.Refusal.NoBout)
        else if (book != null && book.seatOf(r.player) != null) refuse(r, Arena.Refusal.NoBout)
        else if (pit.askedToWatch.contains(r.player) || pit.watching.contains(r.player)) ()
        else if (zones.sendToArena(r.player, r.tavern, Arenas.Watcher)) pit.askedToWatch += r.player
        else refuse(r, Arena.Refusal.Away)

      case _ => refuse(r, Arena.Refusal.Closed)
    }
  }

  /** `r` refused: its player told why, and any gold taken from their purse for it given back with the word. */
  private def refuse(r: ArenaSpec.Request, why: Byte): Unit = {
    Metrics.validationFailed.add(1L, Attrs.VfArena)
    tell(r.player, ArenaSpec.Word(Arena.Word.Refused, why = why, gold = r.ask.gold, pay = r.ask.gold))
  }

  /** The book's word to `pid`, and any gold it pays them, wherever they are. */
  private def tell(pid: UUID, w: ArenaSpec.Word): Unit = tellNow(pid, w, -1L)

  private def tellNow(pid: UUID, w: ArenaSpec.Word, notArrival: Long): Unit =
    zones.tellPlayer(pid, w, notArrival) match {
      case ZoneDirector.Carried =>
        // Their gold is in what they carry: the word waits for them to arrive (a refusal's needs no telling then)
        if (w.word != Arena.Word.Refused) waitingWords(pid) = waitingWords.getOrElse(pid, Nil) :+ w.copy(pay = 0)
      case ZoneDirector.Nowhere =>
        if (w.pay > 0) System.err.println(s"Pits: ${w.pay} gold for ${who(pid)} found nobody to have it " +
          s"(${Arena.Word.nameOf(w.word)}): they are out of the world")
      case _ =>
    }

  /** `pid` has arrived in a zone: whatever the book said to them while they were on their way, now. */
  def arrived(pid: UUID): Unit = lock.synchronized {
    waitingWords.remove(pid).foreach(_.foreach(w => tell(pid, w)))
  }

  // ── A challenge's life ─────────────────────────────────────────────────────

  private def openBetting(pit: Pit, now: Long): Unit =
    if (pit.book.openBetting()) {
      pit.phase = Arena.Betting
      pit.endsAt = now + bettingMs
      println(s"Pits: $pit's book is open: ${pit.book.fighters.map(_.name).mkString(", ")}")
      changed(pit)
    }

  /** Called off: everything in the book back to whoever put it in, whoever is away back in the tavern, and the pit
    * idle (or its last result's, if it has one: none, for this one). */
  private def callOff(pit: Pit, why: String): Unit = {
    val book = pit.book
    if (book != null && !book.isSettled) payOut(pit, book.settle(-1), void = true)
    pit.asked.foreach(zones.calledOffArena)
    println(s"Pits: $pit's ${if (book != null) Arena.kindName(book.kind) else "challenge"} called off: $why")
    // Its bout stopped without a result, if it has one (a match let go of twice is let go of once), and its lobby gone
    if (pit.bout != null) pit.bout.abandon()
    if (pit.lobby != null && byLobby.get(pit.lobby.id).exists(_ eq pit)) lobbies.removeLobby(pit.lobby.id)
    sendBack(pit, GameClock.now())
    forgetBout(pit)
    pit.phase = Arena.Idle
    pit.book = null
    pit.winner = -1
    changed(pit)
  }

  /** The bout's lobby forgotten here (the lobby itself comes down with its match: MatchEnd, GameServer). */
  private def forgetBout(pit: Pit): Unit = {
    if (pit.lobby != null) byLobby.remove(pit.lobby.id)
    pit.bout = null
    pit.boutStarted = false
  }

  /** Whoever is away at the pit's bout, or asked to go to it, back into the tavern `at` (now, or after the result's
    * moment), and nobody more asked. */
  private def sendBack(pit: Pit, at: Long): Unit = {
    (pit.out ++ pit.watching).foreach(pid => if (!returning.contains(pid)) returning(pid) = at)
    pit.asked.clear()
    pit.askedToWatch.clear()
  }

  /** The book's payouts, each to its player with its word: won, lost, even, or everything back from a bout with no
    * winner. */
  private def payOut(pit: Pit, payouts: Map[UUID, ArenaPayout], void: Boolean): Unit =
    payouts.foreach { case (pid, p) =>
      val word = if (void) Arena.Word.Void else if (p.net > 0) Arena.Word.Won else if (p.net < 0) Arena.Word.Lost else Arena.Word.Even
      tell(pid, ArenaSpec.Word(word, side = math.max(0, pit.winner), gold = if (word == Arena.Word.Lost) -p.net else p.paid,
        net = p.net, name = winnerName(pit), pay = p.paid))
    }

  /** Whoever won the pit's bout, by the name the room knows them by: a duel's or a free-for-all's fighter, three a
    * side's team ("Blue", "Red"). */
  private def winnerName(pit: Pit): String = {
    val book = pit.book
    if (book == null || pit.winner < 0) ""
    else if (book.kind == Arena.Teams) if (pit.winner == 0) "Blue" else "Red"
    else book.fighters.find(_.side == pit.winner).map(_.name).getOrElse("")
  }

  /** The book closes and the bout begins: what nobody backed of each offer back to whoever offered it, the bout's map
    * picked, and every fighter asked out of the tavern (those not there to go are out of it). */
  private def startBout(pit: Pit, now: Long): Unit = {
    val book = pit.book
    book.closeBetting().foreach { case (pid, back) =>
      tell(pid, ArenaSpec.Word(Arena.Word.Returned, gold = back, pay = back))
    }
    pit.phase = Arena.Starting
    pit.endsAt = now + Arena.StartingMs
    pit.outBy = now + OutMs
    pit.map = Arena.mapIndexOf(book.kind, n => random.nextInt(n))
    book.fighters.foreach { s =>
      if (zones.sendToArena(s.player, pit.tavern, Arenas.Fighter)) pit.asked += s.player
      else {
        pit.left += s.player
        println(s"Pits: ${who(s.player)} ('${s.name}') isn't in ${pit.tavern} to fight: out of the bout")
      }
    }
    println(s"Pits: $pit's book closed (${book.bets.size} bet(s), ${book.held} gold in it); ${pit.asked.size} fighter(s) going out")
    if (pit.asked.isEmpty) callOff(pit, "none of its fighters could go to it")
    else changed(pit)
  }

  /** A player is out of their tavern on their way to a bout ("arena-gone"): a fighter in it, a watcher sent to watch,
    * or, gone to nothing (the bout over or called off as they went), straight back. */
  private def gone(pid: UUID): Unit = lock.synchronized {
    val now = GameClock.now()
    pits.values.find(p => p.asked.contains(pid)) match {
      case Some(pit) =>
        pit.asked -= pid
        pit.out += pid
        println(s"Pits: ${who(pid)} out of ${pit.tavern} to fight")
        if (pit.phase == Arena.Starting && pit.bout == null && pit.asked.isEmpty) launch(pit)
        else changed(pit)
      case None => pits.values.find(p => p.askedToWatch.contains(pid)) match {
        case Some(pit) =>
          pit.askedToWatch -= pid
          val p = host.getConnectedPlayer(pid)
          if (pit.phase == Arena.Fighting && pit.bout != null && p != null && pit.bout.watch(p)) {
            pit.watching += pid
            println(s"Pits: ${who(pid)} out of ${pit.tavern} to watch its bout (${pit.watching.size} watching)")
          } else returning(pid) = now
        case None =>
          // Asked by nobody now: back where they came from
          returning(pid) = now
      }
    }
  }

  /** One asked out of their tavern couldn't be taken ("arena-stay": not there by the arrival they were asked by). */
  private def stayed(pid: UUID): Unit = lock.synchronized {
    pits.values.foreach { pit =>
      if (pit.asked.remove(pid)) {
        pit.left += pid
        println(s"Pits: ${who(pid)} couldn't be taken out of ${pit.tavern} to fight: out of the bout")
        if (pit.phase == Arena.Starting && pit.bout == null && pit.asked.isEmpty) launch(pit)
      }
      if (pit.askedToWatch.remove(pid))
        tell(pid, ArenaSpec.Word(Arena.Word.Refused, why = Arena.Refusal.Away))
    }
  }

  /** The bout launched on a match server, with whoever of its fighters is out (two sides at least, or it is called
    * off): a lobby of the arenas' of its own, its players the fighters in seat order, each as the character they
    * play, three a side's on the teams they sat on. */
  private def launch(pit: Pit): Unit = {
    val book = pit.book
    // Asked out and not gone by now (dead and waiting to go, say): out of the bout
    pit.asked.foreach { pid => zones.calledOffArena(pid); pit.left += pid }
    pit.asked.clear()
    val fighters = book.fighters.filter(s => pit.out.contains(s.player))
    if (fighters.map(_.side).distinct.size < 2) {
      callOff(pit, s"too few of its fighters went out to it (${fighters.size})")
      return
    }
    val name = WorldRegistry.mmoZoneTitle(pit.tavern)
    val lobby = lobbies.createArenaLobby(book.challenger, name, pit.map, Arena.minutesOf(book.kind), fighters.size)
    if (lobby == null) {
      callOff(pit, "the server has as many lobbies as it keeps")
      return
    }
    lobby.gameMode = Arena.gameModeOf(book.kind)
    lobby.teamSize = Arena.teamSizeOf(book.kind)
    fighters.foreach { s =>
      lobby.players.add(s.player)
      lobby.setCharacter(s.player, s.character)
      if (book.kind == Arena.Teams) lobby.fixedTeams.put(s.player, java.lang.Byte.valueOf((s.side + 1).toByte))
    }
    pit.lobby = lobby
    byLobby(lobby.id) = pit
    try {
      pit.bout = bouts.launch(lobby, false)
      println(s"Pits: $pit's bout launched (lobby ${lobby.id}, ${WorldRegistry.getFilename(pit.map)}, ${fighters.size} fighters)")
      changed(pit)
    } catch {
      case e: Exception =>
        System.err.println(s"Pits: $pit's bout couldn't be launched: $e")
        lobbies.removeLobby(lobby.id)
        callOff(pit, "no match server would play it")
    }
  }

  // ── The bout (GameServer hands these on from the match servers' director) ──

  /** The pit of a bout's lobby, or none. */
  private def pitOf(lobby: Lobby): Option[Pit] = byLobby.get(lobby.id).filter(_.lobby eq lobby)

  /** Its match server has started the bout, and its fighters are told where to play it. */
  def boutStarted(lobby: Lobby): Unit = lock.synchronized {
    pitOf(lobby).foreach { pit =>
      pit.boutStarted = true
      pit.phase = Arena.Fighting
      pit.endsAt = GameClock.now() + Arena.minutesOf(pit.book.kind) * 60000L + com.gridgame.common.Constants.MATCH_OPENING_MS
      println(s"Pits: $pit's bout under way")
      changed(pit)
    }
  }

  /** `pid` is out of the bout (left it, lost their connection to it, never came): a fighter's a forfeit, and either
    * goes back into the tavern now. A bout one side alone is left standing in is over, won by that side. */
  def leftBout(lobby: Lobby, pid: UUID): Unit = lock.synchronized {
    pitOf(lobby).foreach { pit =>
      if (pit.out.contains(pid) && !pit.left.contains(pid)) {
        pit.left += pid
        returning(pid) = GameClock.now()
        println(s"Pits: ${who(pid)} left $pit's bout")
        val standing = pit.book.fighters.filter(s => pit.out.contains(s.player) && !pit.left.contains(s.player)).map(_.side).distinct
        if (standing.isEmpty) callOff(pit, "every fighter left its bout")
        else {
          if (standing.size == 1 && pit.bout != null) pit.bout.endNow()
          changed(pit)
        }
      } else if (pit.watching.remove(pid)) returning(pid) = GameClock.now()
    }
  }

  /** The bout is over, scored: the book settled on who won (`Arena.winnerOf`), each payout to its player, the result
    * shown in the tavern, and its fighters and watchers back in it in a moment. */
  def boutEnded(lobby: Lobby, outcome: MatchOutcome): Unit = lock.synchronized {
    pitOf(lobby).foreach { pit =>
      val book = pit.book
      val seats = book.fighters.filter(s => pit.out.contains(s.player)).map(s => s.player -> s.side)
      pit.winner = Arena.winnerOf(book.kind, seats, id => !pit.left.contains(id), outcome.results)
      val void = pit.winner < 0
      payOut(pit, book.settle(pit.winner), void)
      Metrics.arenaBouts.add(1L, if (void) Attrs.ArenaVoid else Attrs.ArenaWon)
      println(s"Pits: $pit's bout over after ${outcome.playedSeconds}s: " +
        (if (void) "no winner, everything back" else s"side ${pit.winner} (${winnerName(pit)}) won"))
      val now = GameClock.now()
      sendBack(pit, now + resultMs)
      forgetBout(pit)
      pit.phase = Arena.Settled
      pit.endsAt = now + Arena.SettledMs
      changed(pit)
    }
  }

  /** The bout couldn't be started, or its match server went away with it: no winner, everything back, everyone back. */
  def boutLost(lobby: Lobby, why: String): Unit = lock.synchronized {
    pitOf(lobby).foreach { pit =>
      Metrics.arenaBouts.add(1L, Attrs.ArenaVoid)
      callOff(pit, s"its bout was lost: $why")
    }
  }

  // ── The taverns' zones ─────────────────────────────────────────────────────

  /** A copy of the zone `name` has opened: if it is a tavern with a pit, told it. */
  def zoneOpened(name: String): Unit = lock.synchronized {
    pits.get(name).foreach(pit => if (pit.version > 0) tellPit(pit))
  }

  // ── The clock ──────────────────────────────────────────────────────────────

  /**
   * Every `TickMs`: a challenge lapsed, a fighter gone from the tavern (a seat given up while the seats aren't fixed,
   * the whole called off once the book is open), the book closed and the bout begun, the fighters stopped being waited
   * for, a result taken down; and whoever is due back from a bout sent back.
   */
  private[cluster] def tick(now: Long = GameClock.now()): Unit = lock.synchronized {
    pits.values.toList.foreach { pit =>
      pit.phase match {
        case Arena.Gathering =>
          if (now > pit.endsAt) callOff(pit, "its seats weren't taken in time")
          else {
            val gone = pit.book.fighters.filter(s => !inTavern(s.player, pit.tavern))
            if (gone.exists(_.player.equals(pit.book.challenger))) callOff(pit, "its challenger left the tavern")
            else if (gone.nonEmpty) {
              gone.foreach(s => pit.book.unseat(s.player))
              changed(pit)
            }
          }
        case Arena.Betting =>
          val gone = pit.book.fighters.filter(s => !inTavern(s.player, pit.tavern))
          if (gone.nonEmpty) callOff(pit, s"${gone.map(_.name).mkString(", ")} left the tavern as the book was open")
          else if (now > pit.endsAt) startBout(pit, now)
        case Arena.Starting =>
          if (pit.bout == null && now > pit.outBy) launch(pit)
          else if (pit.bout != null && !pit.boutStarted && now > pit.endsAt)
            callOff(pit, "no match server started its bout in time")
        case Arena.Fighting =>
          // Far past its end and never ended (its match server hung): let go of, everything back
          if (now > pit.endsAt + OverdueMs) callOff(pit, "its bout never ended")
        case Arena.Settled =>
          if (now > pit.endsAt) {
            pit.phase = Arena.Idle
            pit.book = null
            pit.winner = -1
            changed(pit)
          }
        case _ =>
      }
    }
    returning.toList.foreach { case (pid, at) =>
      if (at <= now) {
        returning.remove(pid)
        pits.values.foreach { p => p.out -= pid; p.watching -= pid }
        zones.backFromArena(pid)
      }
    }
  }

  /** Is `pid` in the tavern `tavern` (arrived there, or on their way into it from somewhere in it)? */
  private def inTavern(pid: UUID, tavern: String): Boolean = {
    val w = zones.whereabouts(pid)
    w != null && !w.away && w.zone == tavern
  }

  // ── Telling the tavern ─────────────────────────────────────────────────────

  private def changed(pit: Pit): Unit = {
    pit.version += 1
    tellPit(pit)
  }

  private def tellPit(pit: Pit): Unit = {
    val view = viewOf(pit, GameClock.now())
    zones.tellCopies(pit.tavern, zone => ArenaSpec.stateJson(zone, pit.tavern, view))
  }

  /** The pit as its tavern's players are told it. */
  private def viewOf(pit: Pit, now: Long): ArenaView = {
    val book = pit.book
    val ms = if (pit.phase == Arena.Idle) 0 else math.max(0L, math.min(Int.MaxValue.toLong, pit.endsAt - now)).toInt
    if (book == null) ArenaView(pit.phase, 0, -1, pit.map, ms, pit.version, false, Nil, Nil, Nil)
    else ArenaView(pit.phase, book.kind, pit.winner, pit.map, ms, pit.version, pit.phase == Arena.Fighting && pit.boutStarted,
      book.fighters.map { s =>
        val flags = (if (s.player.equals(book.challenger)) com.gridgame.common.protocol.ArenaPacket.Challenger else 0) |
          (if (pit.out.contains(s.player) && !pit.left.contains(s.player)) com.gridgame.common.protocol.ArenaPacket.InTheBout else 0) |
          (if (pit.left.contains(s.player) && pit.phase >= Arena.Starting) com.gridgame.common.protocol.ArenaPacket.GoneFromIt else 0)
        ArenaView.Seat(s.player, s.seat, s.side, s.character, flags, s.name)
      },
      book.offers.map(o => ArenaView.Offer(o.id, o.layer, o.outcome, o.odds, o.withdrawn, o.posted, o.left, o.matched, o.name)),
      book.bets.map(b => ArenaView.Bet(b.backer, b.offer, b.stake, b.profit, b.name)))
  }
}

object ArenaDirector {
  private val TickMs = 250L
  /** How long the fighters are waited for, going out to the bout, before it is launched with whoever went: a fighter
    * who was dead as the book closed goes once they are back, a few seconds on. */
  val OutMs = 15000L
  /** How long past its end a bout is waited for before it is let go of as lost. */
  val OverdueMs = 60000L
}
