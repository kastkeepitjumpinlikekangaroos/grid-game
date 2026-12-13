package com.gridgame.common

object WorldRegistry {
  private val worlds: Array[String] = Array(
    "the_cell.json",
    "the_hive.json",
    "the_nexus.json",
    "the_colony.json",
    "the_meadow.json",
    "the_lagoon.json",
    "the_snowglobe.json",
    // Added after: a map's index is kept with every match played on it, so new maps go on the end
    "the_crucible.json",
    "the_caldera.json",
    "the_cinderlands.json",
    "the_crypt.json",
    "the_graveyard.json",
    "the_necropolis.json",
    "the_tomb.json",
    "the_oasis.json",
    "the_dunes.json",
    "the_wildwood.json",
    "the_archipelago.json",
    "the_tundra.json"
  )

  /** The buildings every zone's town has a door into, each the inside of it a zone of its own
    * (design/mmo.md, *Buildings*): a shop, a tavern and a bank, by the names their doors are called. */
  val MmoBuildings: Seq[String] = Seq("shop", "tavern", "bank")

  /** Every zone of the MMO's world (design/mmo.md: made by scripts/generate_realm.py, none of them a map a lobby
    * can pick, so none is in the list above; the world is no map of its own, only its zones side by side), in the
    * order each was added: the nine first (north-west first, by
    * rows, as they were made), then the insides of their towns' buildings, then each zone added since,
    * followed by its town's three insides, then the adventures beneath the wonders of those fourteen (2026-12-08), and
    * after them each zone added since the adventures, followed by its town's three insides and then the adventures
    * beneath its own two wonders ([[zonesSinceTheAdventures]]). A zone's place in this list is what a CROSSING names it by
    * (`mmoZoneIndex`, a byte read unsigned: room for 255, `GameEventPacket.getZoneIndex`; and a PARTY's MEMBER, whose
    * 255 is "on their way"), so it only ever grows at its end and nothing in it moves (WorldRegistryTest has every place
    * there is as a number). Where a zone lies in the world is [[mmoZoneCell]]'s to say, not its place here. */
  val MmoAllZones: Seq[String] = Seq(
    "tundra", "wildwood", "archipelago", "necropolis", "citadel", "colony", "cinderlands", "dunes", "acropolis",
    "tundra_shop", "tundra_tavern", "tundra_bank", "wildwood_shop", "wildwood_tavern", "wildwood_bank",
    "archipelago_shop", "archipelago_tavern", "archipelago_bank", "necropolis_shop", "necropolis_tavern", "necropolis_bank",
    "citadel_shop", "citadel_tavern", "citadel_bank", "colony_shop", "colony_tavern", "colony_bank",
    "cinderlands_shop", "cinderlands_tavern", "cinderlands_bank", "dunes_shop", "dunes_tavern", "dunes_bank",
    "acropolis_shop", "acropolis_tavern", "acropolis_bank",
    // each zone added since: the zone, then its town's shop, tavern and bank
    "hollow", "hollow_shop", "hollow_tavern", "hollow_bank",
    "tangle", "tangle_shop", "tangle_tavern", "tangle_bank",
    "aerie", "aerie_shop", "aerie_tavern", "aerie_bank",
    "shogunate", "shogunate_shop", "shogunate_tavern", "shogunate_bank",
    "metropolis", "metropolis_shop", "metropolis_tavern", "metropolis_bank"
  ) ++ adventuresOf(z => !zonesSinceTheAdventures.contains(z)) ++
    zonesSinceTheAdventures.flatMap(z => (z +: MmoBuildings.map(b => s"${z}_$b")) ++ adventuresOf(_ == z))

  /**
   * Each zone added after the adventures were (2026-12-08), in the order added: in [[MmoAllZones]] each comes after
   * every place there was before it, followed by its town's shop, tavern and bank, then the adventures beneath its
   * two wonders, once [[adventureList]] has them (at that list's end). A zone added to the first list above would
   * have moved every adventure's place, which a CROSSING names it by. (A def: read as the object is made, before
   * the vals below it.)
   */
  private def zonesSinceTheAdventures: Seq[String] = Seq("arcanum", "carnival", "ironpeaks", "reef")

  /**
   * The zones added in two halves (plans/mmo-bigger-world-8-zones.md: a zone's ground and its people, then its sights and
   * its services) whose second half is still to come: such a zone has its ground, its town, its buildings' insides, its
   * mobs, its quest givers and its townsfolk, and not yet its two wonders (nor the adventures beneath them), its curios,
   * its shopkeeper, its barkeep or its shop's pet. The tests that hold every zone to having those pass over a zone here
   * and hold it to having none of them; the half that builds them takes it out, as the zone that closes a ring of
   * travellers empties `Escort.ringless`. Empty while every zone is whole. (The Arcanum's from row 8a to row 8b,
   * 2026-12-12; the Carnival's from row 9a to row 9b, the same day; the Ironpeaks' from row 10a to row 10b, 2026-12-13;
   * the Reef's from row 11a to row 11b, the same day; empty since, every zone whole.)
   */
  val MmoZonesAwaitingSights: Set[String] = Set.empty

  /** The adventures of the zones `of` says yes to, by their zones' names, in [[adventureList]]'s order. */
  private def adventuresOf(of: String => Boolean): Seq[String] =
    adventureList.collect { case (zone, wonder, _) if of(zone) => s"${zone}_$wonder" }

  /**
   * The adventures (design/mmo.md, *Adventures*): beneath each zone's two wonders a place of its own, gone into by
   * a door at the wonder, each a zone (`<zone>_<wonder>`, the wonder by its key in scripts/realm_wonders.py) played
   * one copy a party. In the order they were added, two a zone in the zones' order; each zone's in the order its
   * layout names its wonders. What each is called is its wonder's name, beneath. A zone added since the adventures
   * has its two rows at the end, as it is given its wonders (and its place in MmoAllZones is after its insides).
   */
  private def adventureList: Seq[(String, String, String)] = Seq(
    ("tundra", "frozen_leviathan", "The Frozen Leviathan"), ("tundra", "frostfall", "The Frostfall"),
    ("wildwood", "elder_oak", "The Elder Oak"), ("wildwood", "fairy_ring", "The Fairy Ring"),
    ("archipelago", "drowned_galleon", "The Drowned Galleon"), ("archipelago", "krakens_reach", "The Kraken's Reach"),
    ("necropolis", "wyrms_rest", "The Wyrm's Rest"), ("necropolis", "soul_well", "The Soul Well"),
    ("citadel", "kingsblade", "The Kingsblade"), ("citadel", "kings_game", "The King's Game"),
    ("colony", "fallen_ark", "The Fallen Ark"), ("colony", "singing_shards", "The Singing Shards"),
    ("cinderlands", "titans_forge", "The Titan's Forge"), ("cinderlands", "phoenix_roost", "The Phoenix Roost"),
    ("dunes", "sun_pyramid", "The Sun Pyramid"), ("dunes", "sky_arch", "The Sky Arch"),
    ("acropolis", "colossus", "The Colossus"), ("acropolis", "wooden_horse", "The Wooden Horse"),
    ("hollow", "old_jack", "Old Jack"), ("hollow", "rose_window", "The Rose Window"),
    ("tangle", "jaguar_gate", "The Jaguar Gate"), ("tangle", "moon_lotus", "The Moon Lotus"),
    ("aerie", "great_orrery", "The Great Orrery"), ("aerie", "drifting_isles", "The Drifting Isles"),
    ("shogunate", "nine_roof_pagoda", "The Nine-Roof Pagoda"), ("shogunate", "sea_gate", "The Sea Gate"),
    ("metropolis", "idol", "The Idol"), ("metropolis", "sun_engine", "The Sun Engine"),
    // each zone added since the adventures, as it is given its wonders (in MmoAllZones after its insides)
    ("arcanum", "unfinished_spell", "The Unfinished Spell"), ("arcanum", "the_stacks", "The Stacks"),
    ("carnival", "grand_wheel", "The Grand Wheel"), ("carnival", "laughing_gate", "The Laughing Gate"),
    ("ironpeaks", "sleeping_giant", "The Sleeping Giant"), ("ironpeaks", "great_lift", "The Great Lift"),
    ("reef", "maelstrom", "The Maelstrom"), ("reef", "the_pearl", "The Pearl"))

  /** Is `zone` the name of a building's inside, `<town>_<building>`? */
  private def namesAnInside(zone: String): Boolean = {
    val i = zone.lastIndexOf('_')
    i > 0 && MmoBuildings.contains(zone.substring(i + 1))
  }

  /** Each adventure by its zone's name: the zone whose wonder it is beneath, the wonder's key, and the wonder's name. */
  private val adventures: Map[String, (String, String, String)] =
    adventureList.map(a => s"${a._1}_${a._2}" -> a).toMap

  /** The MMO's world's zones, a map each (`mmoZoneFile`), each the block of its grid a region
    * stands in, by the name its gates and the zones' director call it, in the order they were added
    * ([[MmoAllZones]]' less the insides and the adventures). Made together by scripts/generate_realm.py;
    * the world is these, joined by their gates (*Crossing*): no map is all of it, and each zone's says where
    * it lies in the whole (`WorldData.originX`, `originY`). */
  val MmoZones: Seq[String] = MmoAllZones.filterNot(z => namesAnInside(z) || adventures.contains(z))

  /** The adventures beneath the wonders, a zone each (`<zone>_<wonder>`: "necropolis_wyrms_rest"), two a zone of
    * [[MmoZones]], gone into by a door at the wonder and left by the door back out (design/mmo.md, *Adventures*):
    * a map of its own each (a long hall its zone's mobs come down in waves), played on a zone server beside the
    * zone it is entered from, a copy a party. Made by scripts/generate_adventures.py. In [[MmoAllZones]]' order. */
  val MmoAdventures: Seq[String] = adventureList.map { case (zone, wonder, _) => s"${zone}_$wonder" }

  /** Is `zone` an adventure's? */
  def isMmoAdventure(zone: String): Boolean = zone != null && adventures.contains(zone)

  /** Is `zone` a place gone into by a door, a building's inside or an adventure: played beside the zone it is
    * entered from, taking none of a zone server's room (design/mmo.md, *Buildings*, *Adventures*)? */
  def isMmoBeyondADoor(zone: String): Boolean = isMmoInterior(zone) || isMmoAdventure(zone)

  /** The zone an adventure is beneath a wonder of, or null for any other zone. */
  def mmoAdventureZoneOf(zone: String): String = { val a = adventures.getOrElse(zone, null); if (a == null) null else a._1 }

  /** The key of the wonder an adventure is beneath ("wyrms_rest"), the name of its door in its zone; null for any other. */
  def mmoAdventureWonderOf(zone: String): String = { val a = adventures.getOrElse(zone, null); if (a == null) null else a._2 }

  /** The adventure beneath `wonder` (its key) in `zone`. */
  def mmoAdventure(zone: String, wonder: String): String = s"${zone}_$wonder"

  /** The zone everyone arriving in the world comes into: the Citadel's. */
  val MmoHubZone: String = "citadel"

  /** The insides of the towns' buildings, a zone each (`<town>_<building>`: "citadel_tavern"), gone into
    * by a door in the town and left by the door back out: a map of its own each, played as any zone is,
    * on a zone server, with copies when full (design/mmo.md, *Buildings*). Made by
    * scripts/generate_interiors.py, not cut from the world. In [[MmoAllZones]]' order: town by town. */
  val MmoInteriors: Seq[String] = MmoAllZones.filter(namesAnInside)

  /** Where each zone lies on the world's grid of blocks (design/mmo.md, *The world*): its column and
    * row, x east and y south, the Tundra's (0, 0) and the hub's (1, 1). The grid is any rectangle of
    * them, from the least column a zone has to the most and the same of rows: a zone added west of the
    * nine is in column -1, one east of them in column 3. A cell no zone has is empty (the sea). As
    * scripts/generate_realm.py's REGIONS places them: WorldMapsTest holds the two together (two zones
    * side by side here have a gate each to the other in their maps, and every gate leads to the zone
    * beside it on its side). */
  private val cells: Map[String, (Int, Int)] = Map(
    "tundra" -> (0, 0), "wildwood" -> (1, 0), "archipelago" -> (2, 0),
    "necropolis" -> (0, 1), "citadel" -> (1, 1), "colony" -> (2, 1),
    "cinderlands" -> (0, 2), "dunes" -> (1, 2), "acropolis" -> (2, 2),
    // each zone added since: its cell
    "hollow" -> (-1, 1), "tangle" -> (-1, 2), "aerie" -> (-1, 0), "shogunate" -> (3, 0), "metropolis" -> (3, 1),
    "arcanum" -> (3, 2), "carnival" -> (4, 1), "ironpeaks" -> (4, 0), "reef" -> (4, 2)
  )

  private val byCell: Map[(Int, Int), String] = cells.map(_.swap)

  /** Which way each side of a zone's block is on the grid. */
  private val steps: Map[String, (Int, Int)] = Map("north" -> (0, -1), "east" -> (1, 0), "south" -> (0, 1), "west" -> (-1, 0))

  /** A zone's cell on the world's grid of blocks, (column, row); null for no zone of the world (a
    * building's inside is in its town, whose cell this isn't asked of). */
  def mmoZoneCell(zone: String): (Int, Int) = cells.getOrElse(zone, null)

  /** The zone past that side ("north", "east", "south", "west") of a zone's block: null where the cell
    * there is empty or past the grid's end (the sea, the world's edge on that side), and for a side or a
    * zone of none. Two zones side by side are joined by a gate (design/mmo.md, *Crossing*). */
  def mmoNeighbour(zone: String, side: String): String = {
    val at = cells.getOrElse(zone, null)
    val step = steps.getOrElse(side, null)
    if (at == null || step == null) null else byCell.getOrElse((at._1 + step._1, at._2 + step._2), null)
  }

  /** Is `zone` the inside of one of the towns' buildings? */
  def isMmoInterior(zone: String): Boolean = zone != null && MmoInteriors.contains(zone)

  /** Which building an inside is ("tavern"), or null for any other zone. */
  def mmoBuildingOf(zone: String): String =
    if (!isMmoInterior(zone)) null else zone.substring(zone.lastIndexOf('_') + 1)

  /** The zone of the town a building stands in ("citadel" for "citadel_tavern"), or of the wonder an adventure is
    * beneath ("necropolis" for "necropolis_wyrms_rest"); a zone of the nine is its own. */
  def mmoTownOf(zone: String): String =
    if (isMmoAdventure(zone)) mmoAdventureZoneOf(zone)
    else if (!isMmoInterior(zone)) zone else zone.substring(0, zone.lastIndexOf('_'))

  /** The inside of `building` in `town`'s zone. */
  def mmoInterior(town: String, building: String): String = s"${town}_$building"

  /** The number a CROSSING names `zone` by (its place in [[MmoAllZones]]), or -1 for none. */
  def mmoZoneIndex(zone: String): Int = MmoAllZones.indexOf(zone)

  /** The zone a CROSSING's number names, or the hub's for a number of none. */
  def mmoZoneAt(index: Int): String = if (index >= 0 && index < MmoAllZones.size) MmoAllZones(index) else MmoHubZone

  /** A zone's map, under worlds/. */
  def mmoZoneFile(zone: String): String = s"realm/$zone.json"

  /** Is `file` (a map named relative to worlds/, as WORLD_INFO names it) a zone of the MMO's world, or
    * the inside of one of its buildings? The only names with a folder in them a client loads. */
  def isMmoZoneFile(file: String): Boolean = MmoAllZones.exists(z => mmoZoneFile(z) == file)

  /** The zone a zone's map is (a building's inside among them), or null for any other map. */
  def mmoZoneOf(file: String): String = MmoAllZones.find(z => mmoZoneFile(z) == file).orNull

  /** What each building of each town is called, as its inside's map names it (its one region): the
    * HUD names it as it is gone into, and the fade through its door letters it. */
  private val interiorTitles: Map[String, String] = Map(
    "tundra_shop" -> "The Trapper's Lodge", "tundra_tavern" -> "The Frosted Mead Hall", "tundra_bank" -> "The Ice Vault",
    "wildwood_shop" -> "The Forester's Store", "wildwood_tavern" -> "The Mossy Stump", "wildwood_bank" -> "The Oaken Vault",
    "archipelago_shop" -> "The Chandlery", "archipelago_tavern" -> "The Salty Gull", "archipelago_bank" -> "The Harbour Strongroom",
    "necropolis_shop" -> "The Bone Market", "necropolis_tavern" -> "The Last Rites", "necropolis_bank" -> "The Crypt Vault",
    "citadel_shop" -> "Guildhall Provisions", "citadel_tavern" -> "The Crown and Tankard", "citadel_bank" -> "The Citadel Treasury",
    "colony_shop" -> "The Supply Depot", "colony_tavern" -> "The Airlock Cantina", "colony_bank" -> "The Colony Credit Union",
    "cinderlands_shop" -> "The Forge Goods", "cinderlands_tavern" -> "The Ember Hearth", "cinderlands_bank" -> "The Obsidian Vault",
    "dunes_shop" -> "The Caravan Bazaar", "dunes_tavern" -> "The Thirsty Camel", "dunes_bank" -> "The Sandstone Treasury",
    "acropolis_shop" -> "The Agora Emporium", "acropolis_tavern" -> "The Laurel Cup", "acropolis_bank" -> "The Temple Treasury",
    "hollow_shop" -> "The Curio Cabinet", "hollow_tavern" -> "The Headless Horseman", "hollow_bank" -> "The Count's Coffers",
    "tangle_shop" -> "The Floating Market", "tangle_tavern" -> "The Croaking Frog", "tangle_bank" -> "The Sunken Hoard",
    "aerie_shop" -> "The Fletcher's Loft", "aerie_tavern" -> "The Thunderhead", "aerie_bank" -> "The Sky Vault",
    "shogunate_shop" -> "The Lantern Market", "shogunate_tavern" -> "The Jade Teahouse", "shogunate_bank" -> "The Rice Exchange",
    "metropolis_shop" -> "Byte and Bolt", "metropolis_tavern" -> "The Neon Noodle", "metropolis_bank" -> "The Data Vault",
    "arcanum_shop" -> "The Apothecary", "arcanum_tavern" -> "The Spilt Inkwell", "arcanum_bank" -> "The Vault Below",
    "carnival_shop" -> "The Prize Booth", "carnival_tavern" -> "The Greasepaint", "carnival_bank" -> "The Box Office",
    "ironpeaks_shop" -> "The Ironmonger's", "ironpeaks_tavern" -> "The Hammer and Horn", "ironpeaks_bank" -> "The Strongroom",
    "reef_shop" -> "The Beachcomber's", "reef_tavern" -> "The Diving Bell", "reef_bank" -> "The Counting House"
  )

  /** Each zone's region by the name its map gives it, which the HUD letters as it is entered: what a
    * zone is called before its map is loaded (the fade through a gate, a refusal). A building's inside
    * is its building's name ("The Crown and Tankard"); an adventure is beneath its wonder ("Beneath the Wyrm's
    * Rest", "Beneath Old Jack"). */
  def mmoZoneTitle(zone: String): String = if (isMmoAdventure(zone)) {
    val wonder = adventures(zone)._3
    "Beneath " + (if (wonder.startsWith("The ")) "the " + wonder.substring(4) else wonder)
  } else interiorTitles.getOrElse(zone, zone match {
    case "tundra" => "The Tundra"
    case "wildwood" => "The Wildwood"
    case "archipelago" => "The Archipelago"
    case "necropolis" => "The Necropolis"
    case "citadel" => "The Citadel"
    case "colony" => "The Colony"
    case "cinderlands" => "The Cinderlands"
    case "dunes" => "The Dunes"
    case "acropolis" => "The Acropolis"
    case "hollow" => "The Hollow"
    case "tangle" => "The Tangle"
    case "aerie" => "The Aerie"
    case "shogunate" => "The Shogunate"
    case "metropolis" => "The Metropolis"
    case "arcanum" => "The Arcanum"
    case "carnival" => "The Carnival"
    case "ironpeaks" => "The Ironpeaks"
    case "reef" => "The Reef"
    case other => other
  })

  def getFilename(index: Int): String = {
    if (index >= 0 && index < worlds.length) worlds(index) else worlds(0)
  }

  def getIndex(filename: String): Int = {
    val idx = worlds.indexOf(filename)
    if (idx >= 0) idx else 0
  }

  def getDisplayName(index: Int): String = {
    val filename = getFilename(index)
    filename.replace(".json", "").replace("_", " ").split(" ").map(_.capitalize).mkString(" ")
  }

  def displayNames: Array[String] = worlds.indices.map(getDisplayName).toArray

  def size: Int = worlds.length
}
