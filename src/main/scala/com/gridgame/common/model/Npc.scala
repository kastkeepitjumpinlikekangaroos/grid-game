package com.gridgame.common.model

/**
 * Where one of the world's people stands in a zone of the MMO's world (worlds/realm/<zone>.json,
 * `npcs`; design/mmo.md, *Quests*): on the cell (x, y), in the zone's region. `npc` is who, as the
 * map names them, an [[NpcDef]]'s key ("aldric": [[NpcDef.named]]). The map says where and the code
 * says who, as a [[Camp]] names its mob: someone the code doesn't know stands nowhere.
 *
 * An NPC is no player of the zone's match: nothing strikes them, nothing is told of them, and they
 * stop no step and no shot. Both ends know where they are from the map, the client to draw them and
 * the server to judge whether whoever asks something of them is near enough ([[Quest.inReach]]).
 */
final case class Npc(npc: String, x: Int, y: Int) {
  /** Who stands here, or null if the code knows nobody of that name. Looked up once: the renderer
    * asks every frame. */
  val who: NpcDef = NpcDef.named(npc)

  /** How far (px, py) is from where they stand, in cells. Allocates nothing. */
  def cellsFrom(px: Double, py: Double): Double = Math.hypot(px - x, py - y)
}

/**
 * One of the world's people (design/mmo.md, *Quests*): someone who stands in a zone and has quests
 * to give ([[QuestDef.givenBy]]). `look` is the character whose sheet they are drawn with: they wear
 * a roster character's look, for now, and are told from a player by their plate (their own name in
 * gold, what they are under it, no health) and the mark over their head.
 *
 * @param id   their number on the wire and in the catalogs (`npc.<id>.name`)
 * @param key  what a map calls them ([[Npc.npc]])
 * @param role what they are, under their name ("Captain of the Watch")
 * @param zone the zone they stand in (WorldRegistry.MmoZones)
 */
final case class NpcDef(id: Byte, key: String, name: String, role: String, zone: String, look: CharacterId)

object NpcDef {
  import CharacterId._

  /** Everyone, in id order: one for each zone of the world. */
  val all: Seq[NpcDef] = Seq(
    NpcDef(0, "aldric", "Captain Aldric", "Captain of the Watch", "citadel", Crusader),
    NpcDef(1, "rowan", "Rowan", "Forester of the Wildwood", "wildwood", Ranger),
    NpcDef(2, "bjorn", "Bjorn", "Hunter of the North", "tundra", Barbarian),
    NpcDef(3, "marlo", "Captain Marlo", "Harbourmaster", "archipelago", Pirate),
    NpcDef(4, "mort", "Old Mort", "Gravekeeper", "necropolis", Gravedigger),
    NpcDef(5, "kessa", "Kessa", "Colony Foreman", "colony", Pilot),
    NpcDef(6, "varga", "Varga", "Forgemaster", "cinderlands", Blacksmith),
    NpcDef(7, "zahir", "Zahir", "Caravan Master", "dunes", Sandstorm),
    NpcDef(8, "thalia", "Thalia", "Oracle of the Acropolis", "acropolis", Cleric)
  )

  private val byId: Array[NpcDef] = all.toArray

  /** Whoever has this id, or null. */
  def get(id: Byte): NpcDef = if (id >= 0 && id < byId.length) byId(id) else null

  /** Whoever a map calls `key` (whatever its case), or null. */
  def named(key: String): NpcDef = if (key == null) null else all.find(_.key.equalsIgnoreCase(key)).orNull

  /** Whoever stands in `zone`. */
  def in(zone: String): Seq[NpcDef] = all.filter(_.zone == zone)
}
