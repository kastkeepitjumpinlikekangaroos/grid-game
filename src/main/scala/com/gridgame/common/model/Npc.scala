package com.gridgame.common.model

/**
 * Where one of the world's people stands in a zone of the MMO's world (worlds/realm/<zone>.json,
 * `npcs`; design/mmo.md, *Quests*): on the cell (x, y). `npc` is who, as the map names them, an
 * [[NpcDef]]'s key ("aldric": [[NpcDef.named]]). The map says where and the code says who, as a
 * [[Camp]] names its mob: someone the code doesn't know stands nowhere.
 *
 * Some stand in the zone's town, before the middle of its region; the rest out in its wilds, each in
 * one of its lands, beside a road or a trail through it. `area` is that land, by the name the map's
 * generator knows it by ("pasture", "icefield": scripts/generate_realm.py, `GIVERS`), as a camp's is,
 * or null for someone who stands in the town. It is the land their quest's mob lives in
 * (`WorldMapsTest` holds the maps to it): the game reads none of it.
 *
 * An NPC is no player of the zone's match: nothing strikes them, nothing is told of them, and they
 * stop no step and no shot. Both ends know where they are from the map, the client to draw them and
 * the server to judge whether whoever asks something of them is near enough ([[Quest.inReach]]).
 */
final case class Npc(npc: String, x: Int, y: Int, area: String = null) {
  /** Who stands here, or null if the code knows nobody of that name. Looked up once: the renderer
    * asks every frame. */
  val who: NpcDef = NpcDef.named(npc)

  /** Whether they stand out in the zone's wilds, in one of its lands, rather than in its town. */
  def inTheWilds: Boolean = area != null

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

  /**
   * Everyone, in id order: five in each zone, one for each of its lands' mobs (design/mmo.md, *Mobs*),
   * each with that mob's quest. The first nine are the zones' first givers, who stand in the towns
   * and ask for the zones' first mobs; then each zone's other four, in the order of the zones' first
   * givers: one more in its town, who asks for what lives in the land round the town, and three out
   * in the zone's wilds, each in the land whose mob they ask for (where each stands is the map's to
   * say: scripts/generate_realm.py, `GIVERS`). Then the nine travellers, one in each zone's town, who
   * ask to be taken home (design/mmo.md, *Escorts*). Then each zone added since, its people in a row,
   * its first giver first: the Hollow's five, 54 to 58; the Tangle's five, 59 to 63; the Aerie's six, 64 to
   * 69, its traveller Lady Vesper last; then the west column's other two travellers, written with the Aerie,
   * which closed their ring (`Escort.ringless`): the Hollow's Hue, 70, and the Tangle's Skye, 71; the
   * Shogunate's five, 72 to 76; the Metropolis's six, 77 to 82, its traveller Kodama last; then the east column's
   * other traveller, written with the Metropolis, which closed their ring: the Shogunate's Meridian, 83. No two wear
   * one look, and none the Wizard's, which is the face of the game and the look a player is likeliest to be
   * wearing.
   */
  val all: Seq[NpcDef] = Seq(
    NpcDef(0, "aldric", "Captain Aldric", "Captain of the Watch", "citadel", Crusader),
    NpcDef(1, "rowan", "Rowan", "Forester of the Wildwood", "wildwood", Ranger),
    NpcDef(2, "bjorn", "Bjorn", "Hunter of the North", "tundra", Barbarian),
    NpcDef(3, "marlo", "Captain Marlo", "Harbourmaster", "archipelago", Pirate),
    NpcDef(4, "mort", "Old Mort", "Gravekeeper", "necropolis", Gravedigger),
    NpcDef(5, "kessa", "Kessa", "Colony Foreman", "colony", Pilot),
    NpcDef(6, "varga", "Varga", "Forgemaster", "cinderlands", Blacksmith),
    NpcDef(7, "zahir", "Zahir", "Caravan Master", "dunes", Sandstorm),
    NpcDef(8, "thalia", "Thalia", "Oracle of the Acropolis", "acropolis", Cleric),
    // The Citadel: the reeve in the town; the goosegirl, the knight and the woodcutter out in its wilds
    NpcDef(9, "hollis", "Reeve Hollis", "Reeve of the Fields", "citadel", Druid),
    NpcDef(10, "elsie", "Elsie", "Goosegirl", "citadel", Musician),
    NpcDef(11, "edric", "Sir Edric", "Knight Errant", "citadel", Paladin),
    NpcDef(12, "hew", "Hew", "Woodcutter", "citadel", Berserker),
    // The Wildwood
    NpcDef(13, "briony", "Mother Briony", "Herbwife", "wildwood", Alchemist),
    NpcDef(14, "corwin", "Corwin", "Warden of the Old Wood", "wildwood", Warden),
    NpcDef(15, "pike", "Old Pike", "Fisherman", "wildwood", Earthshaker),
    NpcDef(16, "morwen", "Morwen", "Witch of the Mire", "wildwood", Warlock),
    // The Tundra
    NpcDef(17, "ingrid", "Ingrid", "Frost-Seer", "tundra", Cryomancer),
    NpcDef(18, "olaf", "Olaf", "Ice Fisher", "tundra", Chef),
    NpcDef(19, "sigrun", "Sigrun", "Guide of the Crags", "tundra", Valkyrie),
    NpcDef(20, "yuki", "Yuki", "Keeper of the Springs", "tundra", Samurai),
    // The Archipelago
    NpcDef(21, "tobias", "Tobias", "Hide Trader", "archipelago", Gambler),
    NpcDef(22, "quill", "Professor Quill", "Naturalist", "archipelago", Astronomer),
    NpcDef(23, "jan", "Salty Jan", "Smuggler", "archipelago", Rogue),
    NpcDef(24, "pip", "Pip", "Mudlark", "archipelago", Mudslinger),
    // The Necropolis
    NpcDef(25, "anselm", "Brother Anselm", "Chaplain of the Barrows", "necropolis", Inquisitor),
    NpcDef(26, "hester", "Hester", "Bat Hunter", "necropolis", Assassin),
    NpcDef(27, "elspeth", "Lady Elspeth", "Ghost of the Fen", "necropolis", Wraith),
    NpcDef(28, "roland", "Sir Roland", "Last Knight of the Old Town", "necropolis", Deathknight),
    // The Colony
    NpcDef(29, "okoro", "Marshal Okoro", "Colony Marshal", "colony", Railgunner),
    NpcDef(30, "tamsin", "Tamsin", "Mining Engineer", "colony", MechPilot),
    NpcDef(31, "rook", "Rook", "Colony Scout", "colony", Sentinel),
    NpcDef(32, "lin", "Doctor Lin", "Crystallographer", "colony", Hacker),
    // The Cinderlands
    NpcDef(33, "drogan", "Captain Drogan", "Captain of the Ashguard", "cinderlands", MagmaKnight),
    NpcDef(34, "sabine", "Sabine", "Glasswright", "cinderlands", Runesmith),
    NpcDef(35, "pyrrha", "Pyrrha", "Firewalker", "cinderlands", Ember),
    NpcDef(36, "zoltan", "Zoltan", "Demonologist", "cinderlands", Necromancer),
    // The Dunes
    NpcDef(37, "nefret", "Nefret", "Keeper of the Lost City", "dunes", Sphinx),
    NpcDef(38, "wiley", "Old Wiley", "Prospector", "dunes", Bombardier),
    NpcDef(39, "azhar", "Azhar", "Spirit of the Oases", "dunes", Djinn),
    NpcDef(40, "sekhem", "Sekhem", "Warden of the Boneyard", "dunes", Anubis),
    // The Acropolis
    NpcDef(41, "melissa", "Melissa", "Beekeeper", "acropolis", Bard),
    NpcDef(42, "theron", "Theron", "Hero of the Hills", "acropolis", Gladiator),
    NpcDef(43, "pholus", "Pholus", "Archer of the Temples", "acropolis", Centaur),
    NpcDef(44, "dione", "Dione", "Vintner of the Terraces", "acropolis", Enchantress),
    // The travellers (design/mmo.md, *Escorts*): one in each zone's town, a long way from home, who
    // asks to be taken there. Each wears the look of a character of another zone's ground (one of
    // that town's own people's looks: Townsfolk.zones), and that zone is home (their quest's `to`):
    // each zone sends one and takes one in, round the world in a ring
    NpcDef(45, "nessa", "Nessa", "Lost Banshee", "citadel", Banshee),
    NpcDef(46, "brand", "Brand", "Pyromancer of the Forges", "necropolis", Pyromancer),
    NpcDef(47, "akhet", "Akhet", "Mummy Far From His Tomb", "cinderlands", Mummy),
    NpcDef(48, "asterion", "Asterion", "Minotaur Without a Maze", "dunes", Minotaur),
    NpcDef(49, "unitseven", "Unit Seven", "Stray Android", "acropolis", Android),
    NpcDef(50, "marina", "Marina", "Tidecaller Far From the Sea", "colony", Tidecaller),
    NpcDef(51, "oakheart", "Old Oakheart", "Treant Adrift", "archipelago", Treant),
    NpcDef(52, "rime", "Rime", "Ice Elemental, Thawing", "wildwood", Glacier),
    NpcDef(53, "merriweather", "Merriweather", "Jester to the Court", "tundra", Jester),
    // Each zone added since the nine has its six in a row: its first giver, its town's second, the three
    // out in its wilds, and its traveller; but a zone written before the zone its traveller goes home to has
    // its traveller written with the last zone of their ring, after that zone's six (the west column's: Hue
    // and Skye, after the Aerie's). The Hollow
    NpcDef(54, "grimm", "Burgomaster Grimm", "Burgomaster of the Hollow", "hollow", Lich),
    NpcDef(55, "barnaby", "Farmer Barnaby", "Reaper of the Pumpkin Fields", "hollow", Reaper),
    NpcDef(56, "wren", "Wren", "Scarecrow Maker", "hollow", Puppeteer),
    NpcDef(57, "graves", "Mr. Graves", "Butler of the Manor", "hollow", Poltergeist),
    NpcDef(58, "hazel", "Hazel", "Hedge Witch", "hollow", Shade),
    // The Tangle
    NpcDef(59, "elders", "The Elders", "Three Heads of the Stilt-Town", "tangle", Hydra),
    NpcDef(60, "orchid", "Madame Orchid", "Flower Seller", "tangle", Mantis),
    NpcDef(61, "bodo", "Bodo", "Fruit Gatherer", "tangle", Gorilla),
    NpcDef(62, "fenwick", "Doctor Fenwick", "Fever Doctor", "tangle", PlagueDoctor),
    NpcDef(63, "sura", "Sura", "Keeper of the Sunken Temple", "tangle", Serpent),
    // The Aerie, and its traveller, Lady Vesper, who goes home to the Hollow
    NpcDef(64, "altair", "Wingmaster Altair", "Wingmaster of the Aerie", "aerie", Raptor),
    NpcDef(65, "celeste", "Magister Celeste", "Keeper of the Star Court", "aerie", Stormcaller),
    NpcDef(66, "aella", "Aella", "Warden of the Nests", "aerie", Harpy),
    NpcDef(67, "gale", "Gale", "Kite Flyer", "aerie", Windwalker),
    NpcDef(68, "fulmar", "Captain Fulmar", "Storm Chaser", "aerie", Cloudrunner),
    NpcDef(69, "vesper", "Lady Vesper", "Vampire, Sunburnt", "aerie", Vampire),
    // ...and the west column's other two travellers, written with it, its ring's last zone: the Hollow's Hue, who
    // goes home to the Tangle, and the Tangle's Skye, who goes home to the Aerie (each the last of their zone's
    // people in id order, as every traveller is)
    NpcDef(70, "hue", "Hue", "Chameleon, Stuck on Orange", "hollow", Chameleon),
    NpcDef(71, "skye", "Skye", "Griffin with a Sprained Wing", "tangle", Griffin),
    // The Shogunate (its traveller, Meridian, waits on the Metropolis, the zone she goes home to: the east column's
    // ring, whole once its last zone is built)
    NpcDef(72, "daichi", "Master Daichi", "Master of the Dojo", "shogunate", Monk),
    NpcDef(73, "hana", "Hana", "Keeper of the Groves", "shogunate", Thornweaver),
    NpcDef(74, "kuma", "Kuma", "Bamboo Cutter", "shogunate", Bear),
    NpcDef(75, "suzaku", "Suzaku", "Guardian of the Shrine Steps", "shogunate", Phoenix),
    NpcDef(76, "shiro", "Shiro", "White Wolf of the Springs", "shogunate", Wolf),
    // The Metropolis, its traveller Kodama last; then the east column's other traveller, the Shogunate's Meridian, who
    // goes home to the Metropolis (written with it, the ring's last zone)
    NpcDef(77, "volta", "Chief Volta", "Chief Engineer of the Grid", "metropolis", Tesla),
    NpcDef(78, "dax", "Officer Dax", "Street Patrol", "metropolis", Cyborg),
    NpcDef(79, "juniper", "Juniper", "Groundskeeper", "metropolis", Spaceman),
    NpcDef(80, "flux", "Doctor Flux", "Reactor Physicist", "metropolis", Graviton),
    NpcDef(81, "sal", "Big Sal", "Dockmaster", "metropolis", Soldier),
    NpcDef(82, "kodama", "Kodama", "Spirit Lost in the Lights", "metropolis", Yokai),
    NpcDef(83, "meridian", "Meridian", "Chronomancer, Four Centuries Early", "shogunate", Chronomancer)
  )

  private val byId: Array[NpcDef] = all.toArray

  /** Whoever has this id, or null. */
  def get(id: Byte): NpcDef = if (id >= 0 && id < byId.length) byId(id) else null

  /** Whoever a map calls `key` (whatever its case), or null. */
  def named(key: String): NpcDef = if (key == null) null else all.find(_.key.equalsIgnoreCase(key)).orNull

  /** Whoever stands in `zone`, in id order. */
  def in(zone: String): Seq[NpcDef] = all.filter(_.zone == zone)

  /** A zone's first giver: the first of its people in id order, who stands straight in front of the
    * middle of its town and asks for its first mob (design/mmo.md, *Quests*); null for a zone with
    * nobody. (The nine's are ids 0 to 8, each zone added since has its people in a row, its first giver
    * first, but for a traveller written with the last zone of its ring: the question, not the ids, is what
    * holds for all of them.) */
  def firstGiverOf(zone: String): NpcDef = all.find(_.zone == zone).orNull
}
