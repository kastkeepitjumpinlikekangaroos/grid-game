package com.gridgame.common.model

/**
 * Every kind of projectile, by the id that goes over the wire. What one does is its ProjectileDef
 * (registered from roster/), how it looks is GLProjectileRenderers', how it sounds AbilitySounds'.
 *
 * Ids are signed bytes: 128 and up are written as negative numbers, and every table keyed on them
 * reads `id & 0xFF`.
 */
object ProjectileType {
  val NORMAL: Byte = 0
  val TENTACLE: Byte = 1
  val ICE_BEAM: Byte = 2
  val AXE: Byte = 3
  val ROPE: Byte = 4
  val SPEAR: Byte = 5
  val SOUL_BOLT: Byte = 6
  val HAUNT: Byte = 7
  val ARCANE_BOLT: Byte = 8
  val FIREBALL: Byte = 9
  val SPLASH: Byte = 10
  val TIDAL_WAVE: Byte = 11
  val GEYSER: Byte = 12
  val BULLET: Byte = 13
  val GRENADE: Byte = 14
  val ROCKET: Byte = 15
  val TALON: Byte = 16
  val GUST: Byte = 17
  val SHURIKEN: Byte = 18
  val POISON_DART: Byte = 19
  val CHAIN_BOLT: Byte = 20
  val LOCKDOWN_CHAIN: Byte = 21
  val SNARE_MINE: Byte = 22
  val KATANA: Byte = 23
  val SWORD_WAVE: Byte = 24
  val PLAGUE_BOLT: Byte = 25
  val MIASMA: Byte = 26
  val BLIGHT_BOMB: Byte = 27
  val BLOOD_FANG: Byte = 28
  val BLOOD_SIPHON: Byte = 29
  val BAT_SWARM: Byte = 30

  // Batch 1: Elemental
  val FLAME_BOLT: Byte = 31
  val FROST_SHARD: Byte = 32
  val LIGHTNING: Byte = 33
  val CHAIN_LIGHTNING: Byte = 34
  val THUNDER_STRIKE: Byte = 35
  val BOULDER: Byte = 36
  val SEISMIC_SLAM: Byte = 37
  val WIND_BLADE: Byte = 38
  val MAGMA_BALL: Byte = 39
  val ERUPTION: Byte = 40
  val FROST_TRAP: Byte = 41
  val SAND_SHOT: Byte = 42
  val SAND_BLAST: Byte = 43
  val THORN: Byte = 44
  val VINE_WHIP: Byte = 45
  val THORN_WALL: Byte = 46
  val INFERNO_BLAST: Byte = 47
  val GLACIER_SPIKE: Byte = 48
  val MUD_GLOB: Byte = 49
  val MUD_BOMB: Byte = 50
  val EMBER_SHOT: Byte = 51
  val AVALANCHE_CRUSH: Byte = 52

  // Batch 2: Undead/Dark
  val DEATH_BOLT: Byte = 53
  val RAISE_DEAD: Byte = 54
  val BONE_AXE: Byte = 55
  val BONE_THROW: Byte = 56
  val WAIL: Byte = 57
  val SOUL_DRAIN: Byte = 58
  val CLAW_SWIPE: Byte = 59
  val DEVOUR: Byte = 60
  val SCYTHE: Byte = 61
  val REAP: Byte = 62
  val SHADOW_BOLT: Byte = 63
  val CURSED_BLADE: Byte = 64
  val LIFE_DRAIN: Byte = 65
  val SHOVEL: Byte = 66
  val HEAD_THROW: Byte = 67
  val BANDAGE_WHIP: Byte = 68
  val CURSE: Byte = 69

  // Batch 3: Medieval/Fantasy
  val HOLY_BLADE: Byte = 70
  val HOLY_BOLT: Byte = 71
  val ARROW: Byte = 72
  val POISON_ARROW: Byte = 73
  val SONIC_WAVE: Byte = 74
  val SONIC_BOOM: Byte = 75
  val FIST: Byte = 76
  val SMITE: Byte = 77
  val CHARM: Byte = 78
  val CARD: Byte = 79

  // Batch 4: Sci-Fi/Tech
  val DATA_BOLT: Byte = 80
  val VIRUS: Byte = 81
  val LASER: Byte = 82
  val GRAVITY_BALL: Byte = 83
  val GRAVITY_WELL: Byte = 84
  val TESLA_COIL: Byte = 85
  val NANO_BOLT: Byte = 86
  val VOID_BOLT: Byte = 87
  val RAILGUN: Byte = 88
  val CLUSTER_BOMB: Byte = 89

  // Batch 5: Nature/Beast
  val VENOM_BOLT: Byte = 90
  val WEB_SHOT: Byte = 91
  val STINGER: Byte = 92
  val ACID_BOMB: Byte = 93

  // AoE Root projectiles
  val SEISMIC_ROOT: Byte = 94
  val ROOT_GROWTH: Byte = 95
  val WEB_TRAP: Byte = 96
  val TREMOR_SLAM: Byte = 97
  val ENTANGLE: Byte = 98
  val STONE_GAZE: Byte = 99
  val INK_SNARE: Byte = 100
  val GRAVITY_LOCK: Byte = 101

  // Character-specific
  val KNIFE: Byte = 102
  val STING: Byte = 103
  val HAMMER: Byte = 104
  val HORN: Byte = 105
  val MYSTIC_BOLT: Byte = 106
  val PETRIFY: Byte = 107
  val GRAB: Byte = 108
  val JAW: Byte = 109
  val TONGUE: Byte = 110
  val ACID_FLASK: Byte = 111

  // Roster audit: new differentiation projectiles
  val BOOMERANG_BLADE: Byte = 112
  val VORTEX_BOMB: Byte = 113
  val CHAIN_LIGHTNING_FORK: Byte = 114
  val SNIPER_BEAM: Byte = 115
  val MOMENTUM_STRIKE: Byte = 116
  val LEECH_BOLT: Byte = 117
  val RICOCHET_SHARD: Byte = 118
  val FLAME_WAVE: Byte = 119
  val POISON_CLOUD: Byte = 120
  val BONE_BOOMERANG: Byte = 121
  val GRAVITY_LANCE: Byte = 122
  val SHADOW_HAUNT: Byte = 123
  val CHARGE_FIST: Byte = 124
  val ACID_SPRAY: Byte = 125
  val ECHO_BOLT: Byte = 126
  val FLAME_TRAIL: Byte = 127
  // Use Byte range carefully — these are signed (-128 to 127)
  // IDs 128+ must use negative bytes but & 0xFF handles lookup
  val STAR_BOLT: Byte = -128    // 128
  val RUNE_BOLT: Byte = -127    // 129
  val SOUL_HARVEST: Byte = -126 // 130
  val OVERCLOCK_BEAM: Byte = -125 // 131
  val NAPALM_STRIKE: Byte = -124  // 132
  val THROWN_BOULDER: Byte = -123  // 133
  val EYE_BEAM: Byte = -122       // 134

  // DPS balance variants (same visual, different damage)
  val SOUL_BOLT_HEAVY: Byte = -121   // 135
  val FROST_SHARD_LIGHT: Byte = -120 // 136
  val FLAME_BOLT_HEAVY: Byte = -119  // 137
  val FLAME_BOLT_LIGHT: Byte = -118  // 138
  val BULLET_HEAVY: Byte = -117      // 139
  val BULLET_LIGHT: Byte = -116      // 140
  val SONIC_WAVE_HEAVY: Byte = -115  // 141
  val SONIC_WAVE_MED: Byte = -114    // 142
  val THORN_LIGHT: Byte = -113       // 143
  val LASER_HEAVY: Byte = -112       // 144
  val LASER_LIGHT: Byte = -111       // 145
  val ARROW_HEAVY: Byte = -110       // 146
  val ARROW_LIGHT: Byte = -109       // 147
  val HOLY_BOLT_HEAVY: Byte = -108   // 148
  val VENOM_BOLT_LIGHT: Byte = -107  // 149

  // Plan 5a: the melee and skirmisher kits (variants reuse their base type's renderer)
  val SHOCKWAVE: Byte = -106          // 150: Crusader's Shield Bash: a knockback slam
  val ICE_QUAKE: Byte = -105          // 151: Avalanche's Ice Quake: a freezing slam
  val HOWL: Byte = -104               // 152: Wolf's Howl: a wide slowing slam
  val FERAL_ROAR: Byte = -103         // 153: Shapeshifter's Feral Roar: a slowing slam
  val EARTHSPLITTER: Byte = -102      // 154: Barbarian's travelling fissure: roots
  val GRASPING_DEAD: Byte = -101      // 155: Gravedigger's grasping hands: roots
  val DEATH_GRIP: Byte = -100         // 156: Death Knight's pull
  val TALON_GRAB: Byte = -99          // 157: Griffin's pull
  val PARALYTIC_STING: Byte = -98     // 158: Scorpion's stun
  val HAMMER_THROW: Byte = -97        // 159: Blacksmith's one heavy hammer: stuns
  val MEAT_HOOK: Byte = -96           // 160: Chef's pull
  val FLAMBE: Byte = -95              // 161: Chef's short-range exploding burn
  val HOLY_NOVA: Byte = -94           // 162: Paladin's Holy Nova bolts: HOLY_BOLT that stuns
  val AXE_SPIN: Byte = -93            // 163: Berserker's Axe Spin: AXE that slows
  val VENOM_DART: Byte = -92          // 164: Assassin's Poison Dart: poisons and slows
  val TOXIC_SHURIKEN: Byte = -91      // 165: Rogue's Knife Spray: poisons and slows
  val BLOOD_FRENZY: Byte = -90        // 166: Fenrir's Blood Frenzy: drains and slows
  val FLURRY: Byte = -89              // 167: Monk's Flurry: FIST that stuns
  val ROOTING_BOULDER: Byte = -88     // 168: Cyclops' Boulder Fan: BOULDER that roots
  val EMBER_FAN: Byte = -87           // 169: Ember's Ember Fan: burns and slows
  // Plan 5a: primaries given an identity of their own
  val FENRIR_CLAW: Byte = -86         // 170: CLAW_SWIPE that drains
  val GHOUL_CLAW: Byte = -85          // 171: CLAW_SWIPE that slows
  val SHARK_CLAW: Byte = -84          // 172: CLAW_SWIPE that bleeds (a poison)
  val ICE_BOULDER: Byte = -83         // 173: Avalanche's BOULDER: slows
  val DRAIN_BLADE: Byte = -82         // 174: Revenant's CURSED_BLADE: drains
  val CHILL_BLADE: Byte = -81         // 175: Death Knight's CURSED_BLADE: slows
  // Attacks of their own for a character whose primary or ability others throw too, so its
  // numbers can differ from theirs
  val MAUL: Byte = -80                // 176: Bear's Maul: a clawing slam
  val ARENA_AXE: Byte = -79           // 177: Gladiator's AXE
  val THROWING_STAR: Byte = -78       // 178: Assassin's SHURIKEN
  val MANTIS_SCYTHE: Byte = -77       // 179: Mantis' CLAW_SWIPE

  // The volleys' replacements (design/characters.md, *No volleys of more than three*): crowd
  // control, hastes and the like, on their throwers' looks where they are variants of a type
  val COMBUST: Byte = -76             // 180: Pyromancer's Combust: a burning slam that hastes him
  val FROST_NOVA: Byte = -75          // 181: Cryomancer's Frost Nova: a slowing slam
  val GALE: Byte = -74                // 182: Windwalker's Gale: GUST that hastes her on the hit
  val FROSTBITE: Byte = -73           // 183: Frostbite's Frostbite: FROST_SHARD that freezes
  val HAILSTORM: Byte = -72           // 184: Cloudrunner's Hailstorm: a cloud bursting into freezing hail
  val SHADOW_BIND: Byte = -71         // 185: Shade's Shadow Bind: SHADOW_BOLT that ricochets and roots
  val LULLABY: Byte = -70             // 186: Bard's Lullaby: SONIC_WAVE that stuns
  val DIVINE_JUDGMENT: Byte = -69     // 187: Cleric's Divine Judgment: a stunning burst of light
  val PINNING_SPEAR: Byte = -68       // 188: Valkyrie's Pinning Spear: SPEAR that roots
  val SHACKLES: Byte = -67            // 189: Inquisitor's Shackles: LOCKDOWN_CHAIN that roots two
  val ION_SHOT: Byte = -66            // 190: Android's Ion Shot: LASER that stuns
  val REPULSE: Byte = -65             // 191: Graviton's Repulse: a knockback slam
  val LAG_SPIKE: Byte = -64           // 192: Glitcher's Lag Spike: DATA_BOLT that stuns
  val PIN_DOWN: Byte = -63            // 193: Hawk's Pin Down: TALON that roots
  val SHOCK_BURST: Byte = -62         // 194: Jellyfish's Electric Burst: a stunning slam
  val RIDDLE: Byte = -61              // 195: Sphinx's Riddle: SONIC_WAVE that roots two
  val BINDING_TALISMAN: Byte = -60    // 196: Yokai's Binding Talisman: CURSE that roots
  val SERPENT_STRIKE: Byte = -59      // 197: Chimera's Serpent Strike: VENOM_BOLT that poisons
  val MARIONETTE: Byte = -58          // 198: Puppeteer's Marionette: CHAIN_BOLT that stuns
  val LUCKY_STREAK: Byte = -57        // 199: Gambler's Lucky Streak: a haste
  val WILD_CARD: Byte = -56           // 200: Gambler's Wild Card: CARD that ricochets and stuns
  val DEATH_COIL: Byte = -55          // 201: Warlock's Death Coil: a stunning bolt
  val METEOR: Byte = -54              // 202: Astronomer's Meteor: a falling star whose impact knocks back
  val FLING: Byte = -53               // 203: Poltergeist's Fling: a thrown keepsake that knocks back
  val WHIRLWIND: Byte = -52           // 204: Djinn's Whirlwind: MYSTIC_BOLT that drags everyone near together
  val HORN_FLIP: Byte = -51           // 205: Beetle's Horn Flip: a slam that throws back and stuns, where
                                      //      it slammed the Golem's very Tremor Slam
  // Of their own for their numbers, as the MAUL to the MANTIS_SCYTHE above: a primary whose thrower's
  // volley went, and with it a third of what it dealt, while somebody else throws the same type
  val CARD_HEAVY: Byte = -50          // 206: Gambler's CARD (the Jester's is still the CARD)
  val CHAIN_BOLT_HEAVY: Byte = -49    // 207: Puppeteer's CHAIN_BOLT (the Warden's is still the CHAIN_BOLT)
  // A fighter's pull holds whoever it brings in (design/characters.md, *A fighter can finish what it
  // starts*); the Puppeteer's and the Pirate's ROPE, a ranged character's, only pulls
  val LASSO: Byte = -48               // 208: Gladiator's ROPE, which stuns its catch

  // The MMO's mobs' blows (design/mmo.md, *Mobs*; roster/Mobs.scala): each a type the roster throws
  // already, its flight and look, with a damage of its own: light for the mobs that run, heavy for
  // the ones that lumber. No character a player picks throws any of them. A blow is named for what
  // it is, not whose: mobs that strike alike share one (there are seventy mobs and a type's id is
  // a byte), and each of the first nine was one mob's own until the lands had mobs of their own.
  val MOB_NIP: Byte = -47             // 209: CLAW_SWIPE, the smallest bite (the Giant Rat's, the Scarab's)
  val MOB_GORE: Byte = -46            // 210: HORN, a light gore or butt (the Wild Boar's, the Stag's, the Crag Ram's, the Satyr's)
  val MOB_ICE_SLAM: Byte = -45        // 211: HAMMER, a block of ice (the Yeti's, the Snowman's)
  val MOB_PINCH: Byte = -44           // 212: CLAW_SWIPE, a heavy claw (the Reef Crab's)
  val MOB_MAUL: Byte = -43            // 213: CLAW_SWIPE, heavy, and a second slowed (the Shambler's, the Giant Toad's)
  val MOB_ZAP: Byte = -42             // 214: LASER, a few cells long (the Scrap Drone's)
  val MOB_FIRE_SMASH: Byte = -41      // 215: HAMMER, a fist of fire that burns (the Magma Brute's, the Bronze Bull's)
  val MOB_BITE: Byte = -40            // 216: CLAW_SWIPE, a bite (the Jackal's, the Badger's, the Giant Bat's)
  val MOB_STONE_FIST: Byte = -39      // 217: HAMMER, a fist of stone (the Marble Colossus's)
  // The ones that came with the lands' own mobs (2026-11-26)
  val MOB_PECK: Byte = -38            // 218: TALON, a light jab of a beak (the Goose's, the Penguin's, the Vulture's)
  val MOB_CLAWS: Byte = -37           // 219: CLAW_SWIPE, a rake of claws (the Panther's, the Scrub Stalker's, the Skeleton's)
  val MOB_STING: Byte = -36           // 220: STINGER, light, and a little poison (the Giant Bee's)
  val MOB_SCORCH: Byte = -35          // 221: CLAW_SWIPE, a bite that burns a little (the Salamander's, the Ash Hound's)
  val MOB_SPORES: Byte = -34          // 222: a puff of spores from a few cells off, which poisons a little (the Sporeling's)
  val MOB_SPLASH: Byte = -33          // 223: a spit of water from a few cells off (the Mudskipper's)
  val MOB_SNOWBALL: Byte = -32        // 224: a snowball from a few cells off (the Snow Monkey's)
  val MOB_WISP: Byte = -31            // 225: a bolt of ghost light from a few cells off (the Wisp's)
  val MOB_SHARD: Byte = -30           // 226: FROST_SHARD, a sliver of crystal from a few cells off (the Shardling's)
  val MOB_QUILL: Byte = -29           // 227: ARROW, a bronze feather from a few cells off (the Stymphalian Bird's)
  val MOB_EMBER: Byte = -28           // 228: EMBER_SHOT, a thrown ember that burns a little (the Cinder Imp's)
  val MOB_SMASH: Byte = -27           // 229: HAMMER, a club, a flail, a fist (the Ogre's, the Scarecrow's, the Gargoyle's,
                                      //      the Drill Bot's, the Saguaro's, the Glasshorn's)
  val MOB_CHOMP: Byte = -26           // 230: CLAW_SWIPE, great jaws (the Snapping Turtle's, the Bull Seal's, the Dustworm's, the Hippo's)
  val MOB_VENOM_BITE: Byte = -25      // 231: CLAW_SWIPE, heavy, and a poison (the Monitor Lizard's)
  // What an item looses (2026-12-07): the server throws it for whoever used the item, whatever they play
  val ITEM_ARROW: Byte = -24          // 232: ARROW, a heavy one in a straight line (ItemType.Arrow)
}
