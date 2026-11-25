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

# The MMO's mobs, in id order (112-120): characters nobody plays, a sheet each as the roster's have
# (generate_mobs.py). The tools walk them after the roster.
MOBS = [
    ("GiantRat", "mob_rat"), ("WildBoar", "mob_boar"), ("Yeti", "mob_yeti"),
    ("ReefCrab", "mob_crab"), ("Shambler", "mob_shambler"), ("ScrapDrone", "mob_drone"),
    ("MagmaBrute", "mob_brute"), ("Jackal", "mob_jackal"), ("MarbleColossus", "mob_colossus"),
]
ROSTER = ROSTER + MOBS
