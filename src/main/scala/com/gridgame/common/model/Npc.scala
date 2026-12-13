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
 * to give ([[QuestDef.givenBy]]), or keeps one of a town's buildings (`keeps`: the shop's keeper,
 * behind its counter, who sells for gold: *Shops*, [[Shop]]; the tavern's barkeep, behind its bar, who
 * pours a beer for a little: *Taverns*, [[Tavern]]). `look` is the character whose sheet they are drawn
 * with: they wear a roster character's look, for now, and are told from a player by their plate (their
 * own name in gold, what they are under it, no health) and the mark over their head.
 *
 * @param id       their number in the catalogs (`npc.<id>.name`) and in a traveller's id ([[Escort.id]], a byte of it
 *                 read unsigned), 0 to [[NpcDef.MostIds]] - 1: past 127, as more zones bring more people (eight a
 *                 zone), it is no signed byte anywhere
 * @param key      what a map calls them ([[Npc.npc]])
 * @param role     what they are, under their name ("Captain of the Watch")
 * @param zone     the zone they stand in (WorldRegistry.MmoZones; a keeper's, the inside of the building
 *                 they keep: WorldRegistry.MmoInteriors)
 * @param keeps    the building they keep (one of WorldRegistry.MmoBuildings: "shop", "tavern"), or null
 *                 for someone with a quest
 * @param greeting what a keeper says as their card comes up (`npc.<id>.greeting`), or null
 */
final case class NpcDef(id: Int, key: String, name: String, role: String, zone: String, look: CharacterId,
                        keeps: String = null, greeting: String = null) {
  /** Do they keep a shop, and sell its goods ([[Shop]])? */
  def keepsShop: Boolean = keeps == Shop.Building

  /** Do they keep a tavern, and pour its drinks ([[Tavern]])? */
  def keepsTavern: Boolean = keeps == Tavern.Building
}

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
   * other traveller, written with the Metropolis, which closed their ring: the Shogunate's Meridian, 83. Then the
   * fourteen towns' shopkeepers, 84 to 97, each in the inside of their town's shop (design/mmo.md, *Shops*), in the
   * order the insides are (WorldRegistry.MmoInteriors); and their fourteen barkeeps, 98 to 111, each behind the bar
   * of their town's tavern (*Taverns*), in the same order. None wears the Wizard's look, which is the face of the
   * game and the look a player is likeliest to be wearing, and no two wear one, but for one barkeep: 112 of the
   * world's people and 111 looks for them, so the Wildwood's Mother Burl wears the Treant's, as her brother Old
   * Oakheart, adrift in the Archipelago, does (QuestTest: a barkeep's look is nobody else's in their own town).
   * Then each zone added since the keepers (plans/mmo-bigger-world-8-zones.md), from 112: its people in a row as the
   * Hollow's were, its first giver first and its traveller last, and its shopkeeper and barkeep after them; a traveller
   * written with the last zone of their ring comes after that zone's people, as Hue and Skye did. Nothing here ever
   * moves (ShopTest, TavernTest: the fourteen's keepers are 84 to 111 for good), and an id goes to 255 (`MostIds`).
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
    NpcDef(83, "meridian", "Meridian", "Chronomancer, Four Centuries Early", "shogunate", Chronomancer),
    // The shopkeepers (design/mmo.md, *Shops*): one behind the counter of each town's shop, selling the items
    // that lie on the ground for gold (Shop), each wearing a look of the town's ground or its legends (my picks)
    NpcDef(84, "grizzle", "Grizzle", "Trapper and Trader", "tundra_shop", Avalanche, Shop.Building,
      "Furs, traps and the odd miracle. Gold first, mind."),
    NpcDef(85, "burdock", "Burdock", "Forager and Peddler", "wildwood_shop", Beetle, Shop.Building,
      "Everything here was found under a log. Mostly."),
    NpcDef(86, "finn", "Finn", "Ship's Chandler", "archipelago_shop", Shark, Shop.Building,
      "Fresh stock off every ship that sinks nearby. Have a look."),
    NpcDef(87, "rattles", "Old Rattles", "Bone Merchant", "necropolis_shop", SkeletonKing, Shop.Building,
      "Bones are free. The good stuff costs gold."),
    NpcDef(88, "flint", "Flint", "Provisioner of the Guildhall", "citadel_shop", Golem, Shop.Building,
      "Provisions for the road. Fair prices, and no haggling."),
    NpcDef(89, "nanette", "Nanette", "Depot Quartermaster", "colony_shop", Nanoswarm, Shop.Building,
      "Requisition approved, pending payment."),
    NpcDef(90, "kiln", "Kiln", "Forge Merchant", "cinderlands_shop", Inferno, Shop.Building,
      "Forged hot, sold cold. Mind your fingers."),
    NpcDef(91, "selket", "Selket", "Bazaar Trader", "dunes_shop", Scorpion, Shop.Building,
      "Look all you like. Touch, and you pay."),
    NpcDef(92, "stheno", "Stheno", "Merchant of the Agora", "acropolis_shop", Medusa, Shop.Building,
      "Look at the goods, darling, not at me."),
    NpcDef(93, "ebenezer", "Ebenezer", "Collector of Curios", "hollow_shop", Phantom, Shop.Building,
      "Every curio has a story. And a price."),
    NpcDef(94, "anansi", "Anansi", "Trader of the Floating Market", "tangle_shop", Spider, Shop.Building,
      "Eight hands, and every one of them honest. Mostly."),
    NpcDef(95, "kestrel", "Kestrel", "Fletcher", "aerie_shop", Hawk, Shop.Building,
      "Light, quick and true, like my arrows. Like my prices."),
    NpcDef(96, "mujina", "Mujina", "Lantern Seller", "shogunate_shop", Shapeshifter, Shop.Building,
      "Whatever you need, I am exactly the shop for it."),
    NpcDef(97, "patch", "Patch", "Parts Dealer", "metropolis_shop", Glitcher, Shop.Building,
      "New stock. Barely used. Don't ask where from."),
    // The barkeeps (design/mmo.md, *Taverns*): one behind the bar of each town's tavern, pouring a beer for a little
    // gold (Tavern), each wearing a look of the tavern's name, its town's ground or its legends (my picks)
    NpcDef(98, "ulfa", "Ulfa", "Keeper of the Mead Hall", "tundra_tavern", Fenrir, Tavern.Building,
      "Sit by the fire. The mead's off, but the beer's cold enough to bite."),
    NpcDef(99, "burl", "Mother Burl", "Brewer of the Stump", "wildwood_tavern", Treant, Tavern.Building,
      "Brewed it myself, from my own sap. Mostly."),
    NpcDef(100, "barnacle", "Barnacle", "Landlord of the Salty Gull", "archipelago_tavern", Kraken, Tavern.Building,
      "Eight arms, no waiting. What'll it be?"),
    NpcDef(101, "grimsby", "Grimsby", "Undertaker and Barkeep", "necropolis_tavern", Ghoul, Tavern.Building,
      "Drink up. Nobody here is getting any younger. Or older."),
    NpcDef(102, "garrick", "Old Garrick", "Landlord, Once a Knight", "citadel_tavern", Revenant, Tavern.Building,
      "Thirty years a knight and ten a landlord. The ale's kinder than the wars were."),
    NpcDef(103, "zed", "Zed", "Cantina Bartender", "colony_tavern", Voidwalker, Tavern.Building,
      "Fresh from the hydroponics vat. Do not ask which vat."),
    NpcDef(104, "cinder", "Ash, Char and Cinder", "Keepers of the Hearth", "cinderlands_tavern", Cerberus, Tavern.Building,
      "One of us pours, one froths it, and one keeps an eye on you."),
    NpcDef(105, "zahra", "Zahra", "Innkeeper of the Caravans", "dunes_tavern", Chimera, Tavern.Building,
      "Three heads, three opinions, one beer. Drink it before it's warm."),
    NpcDef(106, "brontes", "Brontes", "Keeper of the Laurel Cup", "acropolis_tavern", Cyclops, Tavern.Building,
      "I've only the one eye, and it's on your cup. Empty already?"),
    NpcDef(107, "hal", "Headless Hal", "Landlord of the Horseman", "hollow_tavern", Dullahan, Tavern.Building,
      "Can't drink it myself, so I pour it for you. Bottoms up."),
    NpcDef(108, "glimmer", "Glimmer", "Barkeep of the Frog", "tangle_tavern", Jellyfish, Tavern.Building,
      "Swamp ale, fresh from the swamp. It glows a little. That's normal."),
    NpcDef(109, "hoarfrost", "Hoarfrost", "Barkeep of the Thunderhead", "aerie_tavern", Frostbite, Tavern.Building,
      "Ice in every glass. Lightning in some. Pick one."),
    NpcDef(110, "kage", "Kage", "Master of the Teahouse", "shogunate_tavern", Shadowfiend, Tavern.Building,
      "The tea is for the monks. You look like you want a beer."),
    NpcDef(111, "lumen", "Lumen", "Noodle-Bar Cook", "metropolis_tavern", Photon, Tavern.Building,
      "Noodles are off. The beer is cold and the lights are bright."),
    // Each zone added since the keepers (plans/mmo-bigger-world-8-zones.md), its people in a row from 112. The Arcanum's
    // five; its traveller is written with the Reef's, which closes their ring (Escort.ringless); then its shopkeeper and
    // its barkeep (plans/mmo-bigger-world-zone-arcanum.md, half b: the apothecary's a plague doctor, the refectory's a
    // monk, as a cloister's cellarer brews)
    NpcDef(112, "vellum", "Archivist Vellum", "Keeper of the Collegium's Library", "arcanum", Enchantress),
    NpcDef(113, "ogham", "Master Ogham", "Warden of the Rune Fields", "arcanum", Runesmith),
    NpcDef(114, "hex", "Hex", "Warlock, Third Year", "arcanum", Warlock),
    NpcDef(115, "phial", "Mistress Phial", "Alchemist of the Marsh", "arcanum", Alchemist),
    NpcDef(116, "azimuth", "Azimuth", "Stargazer of the Heights", "arcanum", Astronomer),
    NpcDef(117, "mortar", "Doctor Mortar", "Apothecary of the Collegium", "arcanum_shop", PlagueDoctor, Shop.Building,
      "A tonic for every ailment, and an ailment for every tonic. Gold first."),
    NpcDef(118, "wort", "Brother Wort", "Cellarer of the Refectory", "arcanum_tavern", Monk, Tavern.Building,
      "The scholars drink ink all day. In here, they drink this."),
    // The Carnival's five (plans/mmo-bigger-world-zone-carnival.md); its traveller is written with the Ironpeaks', which
    // closes their ring (Escort.ringless); then its shopkeeper and its barkeep (half b: the prize booth's a jester, the
    // cook tent's a fire-eater, who lights its stoves)
    NpcDef(119, "calliope", "Calliope", "Keeper of the Carousel", "carnival", Bard),
    NpcDef(120, "bellamy", "Bellamy Brass", "Barker of the Midway", "carnival", Gambler),
    NpcDef(121, "ottokar", "The Great Ottokar", "Retired Strongman", "carnival", Gladiator),
    NpcDef(122, "mortimer", "Mortimer", "Ghost Train Operator", "carnival", Phantom),
    NpcDef(123, "floss", "Floss", "Spinner of Sugar", "carnival", Chef),
    NpcDef(124, "motley", "Motley", "Keeper of the Prize Booth", "carnival_shop", Jester, Shop.Building,
      "Step up, step up! No tickets here, friend: every prize is paid for in gold."),
    NpcDef(125, "fiametta", "Fiametta", "Fire-Eater of the Cook Tent", "carnival_tavern", Pyromancer, Tavern.Building,
      "Mind your eyebrows. The beer is cold; nothing else in here is."),
    // The Ironpeaks' five and the two travellers of the ring it closes with the Carnival (plans/mmo-bigger-world-zone-
    // ironpeaks.md): Rosin, the Carnival's fiddler, waits in Anvilgate, the last of its people; Old Ingot, the Ironpeaks'
    // miner, in the Ringside, the last of the Carnival's. Then its shopkeeper and its barkeep (half b: the ironmonger's a
    // minotaur, who works his iron as well as sells it; the mead hall's a berserker, who pours as he fights)
    NpcDef(126, "hulda", "Captain Hulda", "Warden of the Mines", "ironpeaks", Warden),
    NpcDef(127, "gunnar", "Gunnar", "Forgemaster of Anvilgate", "ironpeaks", Blacksmith),
    NpcDef(128, "mags", "Blaster Mags", "Powder Hand of the Slag Heaps", "ironpeaks", Bombardier),
    NpcDef(129, "sigge", "Old Sigge", "Woodcutter of the Steeps", "ironpeaks", Barbarian),
    NpcDef(130, "cairn", "Cairn", "Mason of the Giants' Causeway", "ironpeaks", Golem),
    NpcDef(131, "rosin", "Rosin", "Fiddler Off the Road", "ironpeaks", Musician),
    NpcDef(132, "ingot", "Old Ingot", "Miner on Holiday", "carnival", Earthshaker),
    NpcDef(133, "torvald", "Torvald Horn", "Ironmonger of Anvilgate", "ironpeaks_shop", Minotaur, Shop.Building,
      "Every nail in the Ironpeaks went over this counter once. Gold, and it's yours."),
    NpcDef(134, "haldor", "Haldor", "Mead-Warden of the Hammer and Horn", "ironpeaks_tavern", Berserker, Tavern.Building,
      "Drink up. The forges never stop, and neither does the tap."),
    // The Reef's five and the two travellers of the ring it closes with the Arcanum, the last (plans/mmo-bigger-world-zone-
    // reef.md): Magister Proteus, the Arcanum's transmuter, waits in Low Water, the last of its people; Wobble, the Reef's
    // jellyfish, in the Collegium, the last of the Arcanum's. Then its shopkeeper and its barkeep (half b: the
    // beachcomber's an old digger with his spade and his lantern, who has picked up everything the sea forgot; the diving
    // bell's a diver in her brass helmet)
    NpcDef(135, "brine", "Captain Brine", "Harbourmaster of Low Water", "reef", Pirate),
    NpcDef(136, "gorgo", "Aunt Gorgo", "Keeper of the Forum's Statues", "reef", Medusa),
    NpcDef(137, "marram", "Old Marram", "Kelp-Cutter of the Woods", "reef", Tidecaller),
    NpcDef(138, "fathom", "Fathom", "Salvager of the Wreck Field", "reef", Shark),
    NpcDef(139, "mudge", "Mother Mudge", "Clam-Digger of the Flats", "reef", Mudslinger),
    NpcDef(140, "proteus", "Magister Proteus", "Transmuter Ashore", "reef", Shapeshifter),
    NpcDef(141, "wobble", "Wobble", "Jelly Washed Inland", "arcanum", Jellyfish),
    NpcDef(142, "flotsam", "Flotsam", "Beachcomber of Low Water", "reef_shop", Gravedigger, Shop.Building,
      "Everything the sea forgot when it went out, I picked up. Gold, and it's yours."),
    NpcDef(143, "bettany", "Bettany", "Keeper of the Diving Bell", "reef_tavern", Spaceman, Tavern.Building,
      "Mind your head on the hatch. The beer's kept cold where the sea used to be.")
  )

  private val byId: Array[NpcDef] = all.toArray

  /** How many ids there may be: an id goes in a byte of a traveller's id (Escort.id), read unsigned. 144 are taken
    * (2026-12-13, the Arcanum's seven, the Carnival's seven, the Ironpeaks' seven and two travellers and the Reef's seven and
    * two travellers among them) and a zone brings eight (five givers, a traveller, a shopkeeper, a barkeep): room for
    * fourteen zones more. Until 2026-12-12 an id was a signed byte, room for two. */
  val MostIds: Int = 256

  /** Whoever has this id, or null. */
  def get(id: Int): NpcDef = if (id >= 0 && id < byId.length) byId(id) else null

  /** Whoever a map calls `key` (whatever its case), or null. */
  def named(key: String): NpcDef = if (key == null) null else all.find(_.key.equalsIgnoreCase(key)).orNull

  /** Whoever stands in `zone`, in id order. */
  def in(zone: String): Seq[NpcDef] = all.filter(_.zone == zone)

  /** A zone's first giver: the first of its people in id order, who stands straight in front of the
    * middle of its town and asks for its first mob (design/mmo.md, *Quests*); null for a zone with
    * nobody. (The nine's are ids 0 to 8, each zone added since has its people in a row, its first giver
    * first, but for a traveller written with the last zone of its ring: the question, not the ids, is what
    * holds for all of them.) */
  def firstGiverOf(zone: String): NpcDef = all.find(n => n.zone == zone && n.keeps == null).orNull

  /** Who keeps the building whose inside is `zone` ("citadel_shop", "citadel_tavern"), or null: nobody keeps
    * it yet (a bank's: design/mmo.md, *Not built yet*). */
  def keeperOf(zone: String): NpcDef = all.find(n => n.zone == zone && n.keeps != null).orNull

  /** Everyone who keeps a building, in id order. */
  val keepers: Seq[NpcDef] = all.filter(_.keeps != null)
}
