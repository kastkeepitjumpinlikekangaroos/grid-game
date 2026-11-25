package com.gridgame.common.model

/**
 * A quest of the MMO's world (design/mmo.md, *Quests*): something one of its people asks of a
 * player, taken from them where they stand, done out in the world, and handed in to them again. For
 * now every quest is the same kind: kill `count` of the zone's mob.
 *
 * What its giver says is here in English, as a character's description is; the client's catalogs
 * have it in each language (`quest.<id>.title` and the rest: client/i18n `I18n`).
 *
 * @param id       its number on the wire, in a quest log and in the catalogs
 * @param giver    who gives it, and whom it is handed in to
 * @param mob      the mob to kill (a mob's character: `CharacterDef.isMob`)
 * @param count    how many of it
 * @param offer    what the giver says to someone who hasn't taken it
 * @param underway ...to someone who has, and isn't done
 * @param ready    ...to someone who has killed them all and come back
 * @param thanks   ...to someone who handed it in before
 */
final case class QuestDef(id: Byte, title: String, giver: NpcDef, mob: CharacterId, count: Int,
                          offer: String, underway: String, ready: String, thanks: String) {
  /** The zone it is given in, where its mob lives. */
  def zone: String = giver.zone

  /** What is to be killed. */
  def target: CharacterDef = CharacterDef.get(mob)

  /** The gold it pays as it is handed in: more the more it asks for and the harder its mob is to
    * kill ([[Gold.paidFor]]; design/mmo.md, *Gold*). Worked out once: the HUD asks every frame. */
  val reward: Int = Gold.paidFor(mob, count)
}

object QuestDef {
  import CharacterId._

  private def giver(key: String): NpcDef = NpcDef.named(key)

  /**
   * Every quest, in id order: one for each zone, its giver's. How many to kill is by the kind of mob
   * (design/mmo.md, *Mobs*): the ones that run die to a blow or two and come five to a camp, the
   * ones that lumber take a fight each and come in twos and threes; either way a quest is a dozen
   * camps or so, a while out in the wilds, and never more than the zone has of its mob at once.
   */
  val all: Seq[QuestDef] = Seq(
    QuestDef(0, "Rats in the Wheat", giver("aldric"), GiantRat, 60,
      offer = "The fields beyond the walls are overrun. Giant rats, big as hounds, and they have a taste for our wheat. " +
        "Take the road out past the trail and thin them out for me.",
      underway = "The rats nest out in the fields, past the trail. Come back when you have thinned them out.",
      ready = "The farmers will sleep tonight. You have the thanks of the Watch.",
      thanks = "The fields are quiet, thanks to you."),
    QuestDef(1, "Tusks in the Downs", giver("rowan"), WildBoar, 50,
      offer = "The boars have gone mad this season. They charge anything that walks the downs, and they have torn up half the old wood. " +
        "Cull them before they drive everything else out.",
      underway = "You will hear the boars before you see them, out past the trail. Keep at it.",
      ready = "That is a cull to be proud of. The wood can mend now.",
      thanks = "The downs are peaceful again. Walk them while it lasts."),
    QuestDef(2, "The White Hunters", giver("bjorn"), Yeti, 25,
      offer = "Yetis. They came down off the crags when the cold deepened, and no trapper has come back from the ice fields since. " +
        "One blow from those fists is most of a life, so keep moving. Bring them down.",
      underway = "The yetis keep to the snow beyond the trail. Do not stand still near one.",
      ready = "You are still standing, and they are not. The north owes you a drink.",
      thanks = "The trappers are back on the ice. Good hunting."),
    QuestDef(3, "Claws on the Strand", giver("marlo"), ReefCrab, 25,
      offer = "Reef crabs, the size of a rowing boat. They have taken the beaches and nobody can land a catch. " +
        "They are slow, but do not let one close its claw on you. Clear the strand.",
      underway = "The crabs sit on the beaches past the trail. Slow going, I know.",
      ready = "The boats can land again. You have a berth here whenever you want one.",
      thanks = "The strand is ours again. Fair winds."),
    QuestDef(4, "The Restless Dead", giver("mort"), Shambler, 25,
      offer = "I bury them and they get up again. The shamblers wander the burial fields and maul whoever they catch. " +
        "Put them back in the ground for me, and I will see that they stay there.",
      underway = "The shamblers walk the fields past the trail. They are slow. Do not let that fool you.",
      ready = "Back in the ground, every one. I will fetch my shovel.",
      thanks = "Quiet graves. That is all I ever wanted."),
    QuestDef(5, "Scrap Run", giver("kessa"), ScrapDrone, 50,
      offer = "Half our survey drones have slipped their orders and gone feral out in the badlands. They zap anything that moves. " +
        "Knock them out of the air and I can salvage what is left.",
      underway = "The drones hunt in packs out past the trail. They are quick, so pick your ground.",
      ready = "That is a hold full of salvage. The colony runs another month on that.",
      thanks = "The salvage crews are still hauling in what you left. Nice work."),
    QuestDef(6, "Cooling the Slag", giver("varga"), MagmaBrute, 25,
      offer = "The slag has started walking. Magma brutes, crawling out of the lava fields toward my forge. " +
        "Their fists leave a burn that keeps on burning. Break them before they get here.",
      underway = "The brutes rise from the fields past the trail. Mind the burn.",
      ready = "Cold slag makes good iron. I will put it to use.",
      thanks = "The forge burns steady. My thanks again."),
    QuestDef(7, "Jackals on the Road", giver("zahir"), Jackal, 60,
      offer = "No caravan has crossed the sands in a week. The jackals hunt in packs now, and they have a taste for my camels. " +
        "Hunt them down and the road is open again.",
      underway = "The packs roam the sands beyond the trail. Where there is one there are five.",
      ready = "The road is open. The caravans leave at dawn, thanks to you.",
      thanks = "The caravans are moving. May your road be short."),
    QuestDef(8, "Statues That Walk", giver("thalia"), MarbleColossus, 20,
      offer = "The old statues have woken, and they do not know us. A marble colossus strikes like a falling temple. " +
        "Nothing in the world is slower, so do not be where its fist lands. Lay them to rest.",
      underway = "The colossi stand among the groves past the trail. Patience, and quick feet.",
      ready = "They sleep again. The oracle will remember your name.",
      thanks = "The marble is still. Go with our blessing.")
  )

  private val byId: Array[QuestDef] = all.toArray

  /** How many quests there are: their ids are 0 until this. */
  val Count: Int = byId.length

  /** The quest with this id, or null. */
  def get(id: Int): QuestDef = if (id >= 0 && id < byId.length) byId(id) else null

  // Each giver's quests, by the giver's id: the renderer asks every frame which mark hangs over them
  private val byGiver: Array[IndexedSeq[QuestDef]] = NpcDef.all.map(n => all.filter(_.giver eq n).toIndexedSeq).toArray

  /** The quests `npc` gives, in id order. Allocates nothing. */
  def givenBy(npc: NpcDef): IndexedSeq[QuestDef] =
    if (npc == null || npc.id < 0 || npc.id >= byGiver.length) Vector.empty else byGiver(npc.id)

  // By the mob's character id as an unsigned byte: what a kill of it counts toward. Asked at every
  // mob's death, so found by an index, with nothing made to answer
  private val byMob: Array[Array[QuestDef]] = {
    val a = Array.fill(256)(new Array[QuestDef](0))
    all.foreach(q => a(q.mob.id & 0xFF) = a(q.mob.id & 0xFF) :+ q)
    a
  }

  /** The quests a kill of the mob with this character id counts toward. Allocates nothing. */
  def countingKillsOf(mobCharacter: Byte): Array[QuestDef] = byMob(mobCharacter & 0xFF)
}

/** Where a player is with a quest ([[QuestLog]]): on the wire as written here. */
object QuestState {
  /** Not taken (or given up): its giver offers it. */
  val None: Byte = 0
  /** Taken, and not handed in yet: kills count, up to its `count`. */
  val Active: Byte = 1
  /** Handed in. */
  val Done: Byte = 2

  def isOne(state: Byte): Boolean = state >= None && state <= Done
}

/** The rules of a quest that both ends keep (design/mmo.md, *Quests*): the server holds a player to
  * them (server/game `Quests`), the client offers only what they allow (client/game `Quests`). */
object Quest {
  /** How near its giver a player stands to take a quest or hand one in, in cells. */
  val TalkCells: Double = 4.0

  /** How much further off the server still takes it: where it has a player is a step or two behind
    * where their client has walked them (design/networking.md, *Bad networks*). */
  val TalkSlackCells: Double = 2.5

  /** Is (px, py) near enough to `npc` to talk to them, with `slack` cells to spare? */
  def inReach(npc: Npc, px: Double, py: Double, slack: Double = 0.0): Boolean =
    npc != null && npc.cellsFrom(px, py) <= TalkCells + slack
}

/**
 * A player's quests: where they are with each ([[QuestState]]) and how many kills each has. The
 * server keeps one a player of a world (and carries it through a gate: server/game `Carried`); the
 * client keeps its copy of ours, set by what the server says. Its changes are the rules: a quest is
 * taken once, counts kills of its mob while it is active and no further than its count, is handed in
 * only with them all, and given up only while it is active (its kills lost).
 *
 * Every method is under its own lock: the server changes one from the tick's thread (a kill) and a
 * connection's (a request), the client from its packet thread while the renderer reads. None of the
 * readers allocates.
 */
final class QuestLog {
  private val states = new Array[Byte](QuestDef.Count)
  private val counts = new Array[Int](QuestDef.Count)

  private def has(id: Int): Boolean = id >= 0 && id < states.length

  /** Where its player is with quest `id` ([[QuestState]]): None for a quest there isn't. */
  def state(id: Int): Byte = synchronized(if (has(id)) states(id) else QuestState.None)

  /** How many kills quest `id` has. */
  def progress(id: Int): Int = synchronized(if (has(id)) counts(id) else 0)

  def isActive(id: Int): Boolean = state(id) == QuestState.Active
  def isDone(id: Int): Boolean = state(id) == QuestState.Done

  /** Taken, and every kill made: its giver takes it back. */
  def isReady(q: QuestDef): Boolean = synchronized(q != null && has(q.id) && states(q.id) == QuestState.Active && counts(q.id) >= q.count)

  /** How many are taken and not handed in. */
  def active: Int = synchronized { var n = 0; var i = 0; while (i < states.length) { if (states(i) == QuestState.Active) n += 1; i += 1 }; n }

  /** Nothing taken, nothing handed in. */
  def isEmpty: Boolean = synchronized { var i = 0; while (i < states.length) { if (states(i) != QuestState.None) return false; i += 1 }; true }

  /** Take `q`: whether it was there to take (never taken, or given up). */
  def accept(q: QuestDef): Boolean = synchronized {
    if (q == null || !has(q.id) || states(q.id) != QuestState.None) false
    else { states(q.id) = QuestState.Active; counts(q.id) = 0; true }
  }

  /** A mob with this character id was killed by the log's player: one more for each active quest
    * that counts it and isn't full, each handed to `counted`. Allocates nothing. */
  def killed(mobCharacter: Byte, counted: QuestDef => Unit): Unit = synchronized {
    val quests = QuestDef.countingKillsOf(mobCharacter)
    var i = 0
    while (i < quests.length) {
      val q = quests(i)
      if (states(q.id) == QuestState.Active && counts(q.id) < q.count) {
        counts(q.id) += 1
        counted(q)
      }
      i += 1
    }
  }

  /** Hand `q` in: whether it was active with every kill made. */
  def turnIn(q: QuestDef): Boolean = synchronized {
    if (q == null || !has(q.id) || states(q.id) != QuestState.Active || counts(q.id) < q.count) false
    else { states(q.id) = QuestState.Done; true }
  }

  /** Give `q` up, its kills with it: whether it was active. */
  def abandon(q: QuestDef): Boolean = synchronized {
    if (q == null || !has(q.id) || states(q.id) != QuestState.Active) false
    else { states(q.id) = QuestState.None; counts(q.id) = 0; true }
  }

  /** Quest `id` as someone else says it is (the server to a client, a zone to the next): nothing for
    * a quest there isn't or a state there isn't, and no more kills than it asks for. */
  def set(id: Int, state: Byte, progress: Int): Unit = synchronized {
    if (has(id) && QuestState.isOne(state)) {
      states(id) = state
      counts(id) = if (state == QuestState.None) 0 else Math.max(0, Math.min(progress, QuestDef.get(id).count))
    }
  }

  /** Nothing taken, nothing handed in. */
  def clear(): Unit = synchronized {
    java.util.Arrays.fill(states, QuestState.None)
    java.util.Arrays.fill(counts, 0)
  }

  /** Every quest taken or handed in, in id order: what is carried through a gate, and what an
    * arrival's client is sent. */
  def entries: Seq[QuestLog.Entry] = synchronized {
    states.indices.filter(i => states(i) != QuestState.None).map(i => QuestLog.Entry(i.toByte, states(i), counts(i)))
  }

  /** As `entries` say, and nothing else. */
  def restore(entries: Seq[QuestLog.Entry]): Unit = synchronized {
    clear()
    entries.foreach(e => set(e.quest, e.state, e.progress))
  }

  override def toString: String = entries.map(e => s"#${e.quest} ${if (e.state == QuestState.Done) "done" else e.progress.toString}").mkString("QuestLog{", ", ", "}")
}

object QuestLog {
  /** A quest in a log: which, where its player is with it, how many kills it has. */
  final case class Entry(quest: Byte, state: Byte, progress: Int)
}
