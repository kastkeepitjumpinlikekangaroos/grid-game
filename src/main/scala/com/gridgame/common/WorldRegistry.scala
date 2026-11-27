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

  /** The MMO's world (design/mmo.md): one world of nine regions joined by wilderness, made by
    * scripts/generate_realm.py. Not a map a lobby can pick, so not in the list above. */
  val MmoWorld: String = "the_realm.json"

  /** The MMO's world cut into zones, a map each (`mmoZoneFile`), each the block of its grid a region
    * stands in, by the name its gates and the zones' director call it: north-west first, by rows
    * (design/mmo.md, *The world*). Made with the world by scripts/generate_realm.py; the world is
    * played as these, joined by their gates (*Crossing*), [[MmoWorld]] only cut into them. A zone's
    * place in this list is what a CROSSING names it by, so the list only ever grows at its end. */
  val MmoZones: Seq[String] =
    Seq("tundra", "wildwood", "archipelago", "necropolis", "citadel", "colony", "cinderlands", "dunes", "acropolis")

  /** The zone everyone arriving in the world comes into: the Citadel's. */
  val MmoHubZone: String = "citadel"

  /** The buildings every zone's town has a door into, each the inside of it a zone of its own
    * (design/mmo.md, *Buildings*): a shop, a tavern and a bank, by the names their doors are called. */
  val MmoBuildings: Seq[String] = Seq("shop", "tavern", "bank")

  /** The insides of the towns' buildings, a zone each (`<town>_<building>`: "citadel_tavern"), gone into
    * by a door in the town and left by the door back out: a map of its own each, played as any zone is,
    * on a zone server, with copies when full (design/mmo.md, *Buildings*). Made by
    * scripts/generate_interiors.py, not cut from the world. */
  val MmoInteriors: Seq[String] = for (town <- MmoZones; b <- MmoBuildings) yield s"${town}_$b"

  /** Every zone of the world, the nine cut from it and then the insides of their buildings: a zone's
    * place in this list is what a CROSSING names it by (`mmoZoneIndex`), so it only ever grows at its
    * end, as [[MmoZones]] does (the buildings after them, so the nine keep their places). */
  val MmoAllZones: Seq[String] = MmoZones ++ MmoInteriors

  /** Is `zone` the inside of one of the towns' buildings? */
  def isMmoInterior(zone: String): Boolean = zone != null && MmoInteriors.contains(zone)

  /** Which building an inside is ("tavern"), or null for any other zone. */
  def mmoBuildingOf(zone: String): String =
    if (!isMmoInterior(zone)) null else zone.substring(zone.lastIndexOf('_') + 1)

  /** The zone of the town a building stands in ("citadel" for "citadel_tavern"); a zone of the nine is its own. */
  def mmoTownOf(zone: String): String =
    if (!isMmoInterior(zone)) zone else zone.substring(0, zone.lastIndexOf('_'))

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
    "acropolis_shop" -> "The Agora Emporium", "acropolis_tavern" -> "The Laurel Cup", "acropolis_bank" -> "The Temple Treasury"
  )

  /** Each zone's region by the name its map gives it, which the HUD letters as it is entered: what a
    * zone is called before its map is loaded (the fade through a gate, a refusal). A building's inside
    * is its building's name ("The Crown and Tankard"). */
  def mmoZoneTitle(zone: String): String = interiorTitles.getOrElse(zone, zone match {
    case "tundra" => "The Tundra"
    case "wildwood" => "The Wildwood"
    case "archipelago" => "The Archipelago"
    case "necropolis" => "The Necropolis"
    case "citadel" => "The Citadel"
    case "colony" => "The Colony"
    case "cinderlands" => "The Cinderlands"
    case "dunes" => "The Dunes"
    case "acropolis" => "The Acropolis"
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
