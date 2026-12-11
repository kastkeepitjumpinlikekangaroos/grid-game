package com.gridgame.server.game

import com.gridgame.common.Constants
import com.gridgame.common.model.Mob
import com.gridgame.common.model.Player
import com.gridgame.common.model.WorldBot
import com.gridgame.common.observability.Attrs
import com.gridgame.common.observability.Metrics
import io.netty.channel.Channel

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap
import scala.jdk.CollectionConverters._

class ClientRegistry {
  private val players = new ConcurrentHashMap[UUID, Player]()
  // Everyone in it but those asleep (`sleeps`): the mobs of a camp nobody is near and the people of a town
  // nobody is near (Mobs, Towns), each at home, whole, and further from everyone than anyone is told of or
  // could strike. What a tick walks is these (`forEachAwake`, `getAwake`): a zone four times as wide has
  // 2,500 mobs in it, nearly all of them asleep, and five walks a tick over all of them was two
  // milliseconds of every thirty with nobody in the zone at all
  private val awake = new ConcurrentHashMap[UUID, Player]()
  private val channelToPlayer = new ConcurrentHashMap[Channel, UUID]()
  // The character each player who has left was playing: a leaver is still scored at the end of
  // the match (MatchEnd), and saved with the character they played
  private val departed = new ConcurrentHashMap[UUID, java.lang.Byte]()

  def add(player: Player): Unit = {
    departed.remove(player.getId)
    val isNew = players.put(player.getId, player) == null
    awake.put(player.getId, player)
    val ch = player.getTcpChannel
    if (ch != null) channelToPlayer.put(ch.asInstanceOf[Channel], player.getId)
    // Count each fresh entry into an instance registry — covers human joins through
    // LobbyHandler/RankedQueue, bot setup, and (re)connects through ClientHandler.
    // (not a mob: nobody picked it, and a zone's sixty of them at every opening would bury the roster's;
    // nor one of the world's own bots, whose characters are drawn at random, a dozen a zone and more as
    // they come and go: what the count is for is what players pick)
    if (isNew && !Mob.is(player.getId) && !WorldBot.is(player.getId))
      Metrics.characterPlayed.add(1L, Attrs.character(player.getCharacterId))
  }

  /** The player's client has come back on another connection: it is theirs now, so a disconnect of
    * it takes them out, and the old one is forgotten. */
  def rebind(player: Player, channel: Channel): Unit = {
    if (channel == null) return
    val old = player.getTcpChannel
    if (old != null) channelToPlayer.remove(old.asInstanceOf[Channel], player.getId)
    player.setTcpChannel(channel)
    channelToPlayer.put(channel, player.getId)
  }

  def remove(playerId: UUID): Unit = {
    val player = players.remove(playerId)
    awake.remove(playerId)
    if (player != null) {
      // (Not a mob's: a traveller who walked with someone and is gone was never a player of the match,
      // and a world has thousands of them over its life: Escorts; nor one of the world's own bots, which
      // come and go by the hundred over a day: server.bots WorldBots)
      if (!Mob.is(playerId) && !WorldBot.is(playerId)) departed.put(playerId, player.getCharacterId)
      val ch = player.getTcpChannel
      if (ch != null) channelToPlayer.remove(ch.asInstanceOf[Channel])
    }
  }

  def get(playerId: UUID): Player = {
    players.get(playerId)
  }

  /** `playerId` dealt damage now, if they are here: a gate won't let them out of that fight for a
    * while (Crossing.FightMs). Whoever took it is noted by Player.damage. */
  def dealtDamage(playerId: UUID): Unit = if (playerId != null) {
    val p = players.get(playerId)
    if (p != null) p.fought()
  }

  /** Who is told of every blow that lands, if anyone is: who struck, whom, and how hard (the match's
    * towns, which keep their peace by it: Towns.blowLanded). Called on whatever thread the blow
    * landed on: the projectile tick's, or a connection's for a trap walked onto. */
  @volatile var witness: (UUID, Player, Int) => Unit = _

  /** A blow of `ownerId`'s has landed on `victim` for `damage` (0: one that only holds, slows or
    * moves): the fight is noted against whoever dealt it (`dealtDamage`), and whoever is watching
    * is told. Every place a blow lands says so here. */
  def struck(ownerId: UUID, victim: Player, damage: Int): Unit = {
    if (damage > 0) dealtDamage(ownerId)
    val w = witness
    if (w != null && ownerId != null && victim != null) w(ownerId, victim, damage)
  }

  /** The character the player is playing, or was when they left; None for someone never here. */
  def characterOf(playerId: UUID): Option[Byte] = {
    val player = players.get(playerId)
    if (player != null) Some(player.getCharacterId) else Option(departed.get(playerId)).map(_.byteValue)
  }

  /** Returns a snapshot copy of all players. Use only when a genuine snapshot is needed. */
  def getAll: java.util.List[Player] = {
    new java.util.ArrayList[Player](players.values())
  }

  /** Returns the live values collection — no copy. Safe for iteration but reflects concurrent changes.
    * Everyone, those asleep too (`sleeps`): for what must find them all, not for a tick's walk (`getAwake`). */
  def getPlayerValues: java.util.Collection[Player] = players.values()

  /** Iterate all players without allocating a collection: those asleep too (a tick walks `forEachAwake`). */
  def forEachPlayer(fn: Player => Unit): Unit = {
    val iter = players.values().iterator()
    while (iter.hasNext) {
      fn(iter.next())
    }
  }

  /**
   * `player` is asleep: at home and whole, with nobody near enough to be told of them or to strike them (a
   * mob of a camp asleep, one of a town asleep: Mobs, Towns). They stay in the registry, found by their id
   * and counted, and are passed over by whatever walks those awake until they `wakes`. Whoever puts someone
   * to sleep answers for that being so: nothing here checks it.
   */
  def sleeps(player: Player): Unit = awake.remove(player.getId, player)

  /** `player` is awake again: walked by the ticks as anyone is. Nothing for someone no longer here. */
  def wakes(player: Player): Unit = {
    val id = player.getId
    if (players.get(id) eq player) {
      awake.put(id, player)
      // (Taken out on another thread between the two: not left behind among those awake)
      if (players.get(id) ne player) awake.remove(id, player)
    }
  }

  /** Is the player `playerId` here and asleep? */
  def isAsleep(playerId: UUID): Boolean = players.containsKey(playerId) && !awake.containsKey(playerId)

  /** Everyone here who is not asleep: the live values, no copy, as `getPlayerValues` is. **What a tick or a
    * look walks**: who can be struck, told, burnt, picked up by, stood on a trap, or seen by anyone. */
  def getAwake: java.util.Collection[Player] = awake.values()

  /** Everyone here who is not asleep, without allocating a collection. */
  def forEachAwake(fn: Player => Unit): Unit = {
    val iter = awake.values().iterator()
    while (iter.hasNext) {
      fn(iter.next())
    }
  }

  /** How many here are not asleep. */
  def awakeCount: Int = awake.size()

  def contains(playerId: UUID): Boolean = {
    players.containsKey(playerId)
  }

  def getByChannel(channel: Channel): Player = {
    val playerId = channelToPlayer.get(channel)
    if (playerId != null) players.get(playerId) else null
  }

  def size: Int = players.size()

  def clear(): Unit = {
    players.clear()
    awake.clear()
    departed.clear()
  }
}
