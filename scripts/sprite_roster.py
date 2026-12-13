"""The roster the sprite tools walk: every character's display name and the sheet it is drawn on
(sprites/<slug>.png), in CharacterDef's order, and after them the MMO's mobs. The Spaceman's sheet is
character.png."""

# name -> sprite file, in CharacterDef order.
ROSTER = [
    ("Spaceman", "character"), ("Gladiator", "gladiator"), ("Wraith", "wraith"),
    ("Wizard", "wizard"), ("Tidecaller", "tidecaller"), ("Soldier", "soldier"),
    ("Raptor", "raptor"), ("Assassin", "assassin"), ("Warden", "warden"),
    ("Samurai", "samurai"), ("PlagueDoctor", "plaguedoctor"), ("Vampire", "vampire"),
    ("Pyromancer", "pyromancer"), ("Cryomancer", "cryomancer"), ("Stormcaller", "stormcaller"),
    ("Earthshaker", "earthshaker"), ("Windwalker", "windwalker"), ("MagmaKnight", "magmaknight"),
    ("Frostbite", "frostbite"), ("Sandstorm", "sandstorm"), ("Thornweaver", "thornweaver"),
    ("Cloudrunner", "cloudrunner"), ("Inferno", "inferno"), ("Glacier", "glacier"),
    ("Mudslinger", "mudslinger"), ("Ember", "ember"), ("Avalanche", "avalanche"),
    ("Necromancer", "necromancer"), ("SkeletonKing", "skeletonking"), ("Banshee", "banshee"),
    ("Lich", "lich"), ("Ghoul", "ghoul"), ("Reaper", "reaper"), ("Shade", "shade"),
    ("Revenant", "revenant"), ("Gravedigger", "gravedigger"), ("Dullahan", "dullahan"),
    ("Phantom", "phantom"), ("Mummy", "mummy"), ("Deathknight", "deathknight"),
    ("Shadowfiend", "shadowfiend"), ("Poltergeist", "poltergeist"),
    ("Paladin", "paladin"), ("Ranger", "ranger"), ("Berserker", "berserker"),
    ("Crusader", "crusader"), ("Druid", "druid"), ("Bard", "bard"), ("Monk", "monk"),
    ("Cleric", "cleric"), ("Rogue", "rogue"), ("Barbarian", "barbarian"),
    ("Enchantress", "enchantress"), ("Jester", "jester"), ("Valkyrie", "valkyrie"),
    ("Warlock", "warlock"), ("Inquisitor", "inquisitor"),
    ("Cyborg", "cyborg"), ("Hacker", "hacker"), ("MechPilot", "mechpilot"),
    ("Android", "android"), ("Chronomancer", "chronomancer"), ("Graviton", "graviton"),
    ("Tesla", "tesla"), ("Nanoswarm", "nanoswarm"), ("Voidwalker", "voidwalker"),
    ("Photon", "photon"), ("Railgunner", "railgunner"), ("Bombardier", "bombardier"),
    ("Sentinel", "sentinel"), ("Pilot", "pilot"), ("Glitcher", "glitcher"),
    ("Wolf", "wolf"), ("Serpent", "serpent"), ("Spider", "spider"), ("Bear", "bear"),
    ("Scorpion", "scorpion"), ("Hawk", "hawk"), ("Shark", "shark"), ("Beetle", "beetle"),
    ("Treant", "treant"), ("Phoenix", "phoenix"), ("Hydra", "hydra"), ("Mantis", "mantis"),
    ("Jellyfish", "jellyfish"), ("Gorilla", "gorilla"), ("Chameleon", "chameleon"),
    ("Minotaur", "minotaur"), ("Medusa", "medusa"), ("Cerberus", "cerberus"),
    ("Centaur", "centaur"), ("Kraken", "kraken"), ("Sphinx", "sphinx"),
    ("Cyclops", "cyclops"), ("Harpy", "harpy"), ("Griffin", "griffin"),
    ("Anubis", "anubis"), ("Yokai", "yokai"), ("Golem", "golem"), ("Djinn", "djinn"),
    ("Fenrir", "fenrir"), ("Chimera", "chimera"),
    ("Alchemist", "alchemist"), ("Puppeteer", "puppeteer"), ("Gambler", "gambler"),
    ("Blacksmith", "blacksmith"), ("Pirate", "pirate"), ("Chef", "chef"),
    ("Musician", "musician"), ("Astronomer", "astronomer"), ("Runesmith", "runesmith"),
    ("Shapeshifter", "shapeshifter"),
]

# The MMO's mobs, in id order (from 112): characters nobody plays, a sheet each as the roster's have
# (generate_mobs.py). The first nine are the nine zones' first mobs, one a zone; then the mobs of each of
# those zones' other four lands, four a zone in the same order of zones; then each zone added since, its
# five. The tools walk them after the roster.
MOBS = [
    ("GiantRat", "mob_rat"), ("WildBoar", "mob_boar"), ("Yeti", "mob_yeti"),
    ("ReefCrab", "mob_crab"), ("Shambler", "mob_shambler"), ("ScrapDrone", "mob_drone"),
    ("MagmaBrute", "mob_brute"), ("Jackal", "mob_jackal"), ("MarbleColossus", "mob_colossus"),
    # the Citadel, the Wildwood, the Tundra
    ("Scarecrow", "mob_scarecrow"), ("Goose", "mob_goose"), ("Badger", "mob_badger"), ("Ogre", "mob_ogre"),
    ("Stag", "mob_stag"), ("Sporeling", "mob_sporeling"), ("GiantToad", "mob_toad"), ("SnappingTurtle", "mob_turtle"),
    ("Penguin", "mob_penguin"), ("CragRam", "mob_ram"), ("SnowMonkey", "mob_monkey"), ("Snowman", "mob_snowman"),
    # the Archipelago, the Necropolis, the Colony
    ("Panther", "mob_panther"), ("Mudskipper", "mob_mudskipper"), ("MonitorLizard", "mob_monitor"), ("BullSeal", "mob_seal"),
    ("GiantBat", "mob_bat"), ("Skeleton", "mob_skeleton"), ("Wisp", "mob_wisp"), ("Gargoyle", "mob_gargoyle"),
    ("ScrubStalker", "mob_stalker"), ("Shardling", "mob_shardling"), ("DrillBot", "mob_drillbot"), ("Dustworm", "mob_dustworm"),
    # the Cinderlands, the Dunes, the Acropolis
    ("Salamander", "mob_salamander"), ("AshHound", "mob_hound"), ("CinderImp", "mob_imp"), ("Glasshorn", "mob_glasshorn"),
    ("Scarab", "mob_scarab"), ("Vulture", "mob_vulture"), ("Saguaro", "mob_saguaro"), ("Hippo", "mob_hippo"),
    ("GiantBee", "mob_bee"), ("Satyr", "mob_satyr"), ("StymphalianBird", "mob_stymphalian"), ("BronzeBull", "mob_bull"),
    # the zones added since the nine, five each: the Hollow, the Tangle, the Aerie, the Shogunate, the Metropolis
    ("Werewolf", "mob_werewolf"), ("LanternJack", "mob_lanternjack"), ("CarrionCrow", "mob_crow"), ("HauntedArmour", "mob_armour"),
    ("Mandrake", "mob_mandrake"),
    ("Caiman", "mob_caiman"), ("DartFrog", "mob_dartfrog"), ("GiantSloth", "mob_sloth"), ("Bloodfly", "mob_bloodfly"),
    ("ArmyAnt", "mob_ant"),
    ("CloudSheep", "mob_cloudsheep"), ("Squall", "mob_squall"), ("RocHatchling", "mob_hatchling"), ("Thunderling", "mob_thunderling"),
    ("Orrery", "mob_orrery"),
    ("Kappa", "mob_kappa"), ("Karakasa", "mob_karakasa"), ("Tanuki", "mob_tanuki"), ("Kitsune", "mob_kitsune"), ("Oni", "mob_oni"),
    ("Bitmite", "mob_bitmite"), ("Adbot", "mob_adbot"), ("Mowbot", "mob_mowbot"), ("CoolantOoze", "mob_ooze"),
    ("Crusher", "mob_crusher"),
    # ...and the zones added since the world was four times as wide: the Arcanum
    ("LivingTome", "mob_tome"), ("Runeguard", "mob_runeguard"), ("Familiar", "mob_familiar"), ("Homunculus", "mob_homunculus"),
    ("ArcaneSentry", "mob_sentry"),
    # ...the Carnival
    ("CarouselHorse", "mob_carousel_horse"), ("ClockworkMonkey", "mob_clockwork_monkey"), ("Fluff", "mob_fluff"),
    ("JackInTheBox", "mob_jack_in_the_box"), ("Strongman", "mob_strongman"),
    # ...the Ironpeaks
    ("KoboldMiner", "mob_kobold_miner"), ("RustWasp", "mob_rust_wasp"), ("RunawayCart", "mob_runaway_cart"),
    ("CaveBear", "mob_cave_bear"), ("RockTroll", "mob_rock_troll"),
    # ...the Reef
    ("Moray", "mob_moray"), ("SeaUrchin", "mob_sea_urchin"), ("Pufferfish", "mob_pufferfish"),
    ("Anglerfish", "mob_anglerfish"), ("GiantClam", "mob_giant_clam"),
]
ROSTER = ROSTER + MOBS
