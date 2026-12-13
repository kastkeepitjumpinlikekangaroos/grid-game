package com.gridgame.common.model.roster

import com.gridgame.common.model._
import com.gridgame.common.model.CombatRole.Melee

/**
 * The MMO's mobs (character ids 112-201; design/mmo.md, *Mobs*): one for each land of each zone of
 * the world, a creature of its ground, five to a zone. A mob is a character nobody plays:
 * CharacterDef serves these by id, as it does the roster's, but never lists them among the
 * characters a player picks (CharacterDef.all). Which land each lives in is the map's to say
 * (scripts/generate_realm.py, `LANDS`: a land's `mob`), not this file's.
 *
 * Two kinds, by how they are fought. **The ones that lumber** walk at about a third of a player's
 * pace and strike very hard: nobody is caught by one who keeps moving, and nobody trades blows with
 * one for long. **The ones that run** keep up with a fighter and nearly with a ranged character, and
 * bite for little: they can't be walked away from, and are there to be killed. Some of the ones that
 * run stand a few cells off and throw something (`standOff`).
 *
 * Each blow is a type the roster throws already (its flight and its look), made here with a damage
 * of its own: no hit over 55, as for the roster (design/characters.md). Mobs that strike alike share
 * a blow: there are ninety of them and a type's id is a byte. A mob has no abilities yet: its Q and E
 * are placeholders nothing casts.
 */
private[model] object Mobs {
  import ProjectileType._

  /** The blows: each made from the registered base, as the roster's own variants are. */
  def variants(base: Byte => ProjectileDef): Seq[ProjectileDef] = {
    // What is thrown from a few cells off: the base's look, a short flight of its own
    def thrown(from: Byte, id: Byte, name: String, damage: Int, range: Int, speed: Float, effect: Option[OnHitEffect] = None) =
      base(from).copy(id = id, name = name, damage = damage, maxRange = range, speedMultiplier = speed, onHitEffect = effect,
        pierceCount = 0, ricochetCount = 0)
    Seq(
      // ── light: the ones that run ──
      base(CLAW_SWIPE).copy(id = MOB_NIP, name = "Nip", damage = 8, onHitEffect = None),
      base(CLAW_SWIPE).copy(id = MOB_BITE, name = "Bite", damage = 10, onHitEffect = None),
      base(CLAW_SWIPE).copy(id = MOB_CLAWS, name = "Claws", damage = 11, onHitEffect = None),
      base(HORN).copy(id = MOB_GORE, name = "Gore", damage = 12),
      base(TALON).copy(id = MOB_PECK, name = "Peck", damage = 9),
      // A sting and a bite of fire leave a little more behind them
      base(STINGER).copy(id = MOB_STING, name = "Sting", damage = 7, onHitEffect = Some(Poison(6, 2000, 500))),
      base(CLAW_SWIPE).copy(id = MOB_SCORCH, name = "Scorch", damage = 8, onHitEffect = Some(Burn(6, 2000, 500))),
      // The ones that shoot: a laser a few cells long, which stops at the first wall...
      base(LASER).copy(id = MOB_ZAP, name = "Zap", damage = 9, maxRange = 5, ricochetCount = 0),
      // ...and what is spat and thrown: slow enough to be stepped out of, from no further than six or seven cells
      thrown(MUD_GLOB, MOB_SPORES, "Spores", damage = 6, range = 5, speed = 0.55f, Some(Poison(6, 2000, 500))),
      thrown(EMBER_SHOT, MOB_SPLASH, "Spit", damage = 9, range = 6, speed = 0.75f),
      thrown(EMBER_SHOT, MOB_SNOWBALL, "Snowball", damage = 9, range = 6, speed = 0.75f, Some(Slow(700, 0.8f))),
      thrown(EMBER_SHOT, MOB_WISP, "Ghost Light", damage = 9, range = 6, speed = 0.7f),
      thrown(FROST_SHARD, MOB_SHARD, "Shard", damage = 10, range = 6, speed = 0.85f),
      thrown(ARROW, MOB_QUILL, "Bronze Feather", damage = 10, range = 7, speed = 0.9f),
      thrown(EMBER_SHOT, MOB_EMBER, "Ember", damage = 7, range = 6, speed = 0.8f, Some(Burn(5, 2000, 500))),
      // ── heavy: the ones that lumber ──
      // The hardest blows are the Hammer's swing (three cells, a wide circle hung back from it), each
      // drawn as what its mob strikes with: a block of ice, a fist of fire, a fist of stone, a club
      base(HAMMER).copy(id = MOB_ICE_SLAM, name = "Ice Slam", damage = 50),
      base(HAMMER).copy(id = MOB_FIRE_SMASH, name = "Fire Smash", damage = 44, onHitEffect = Some(Burn(12, 3000, 750))),
      base(HAMMER).copy(id = MOB_STONE_FIST, name = "Stone Fist", damage = 54),
      base(HAMMER).copy(id = MOB_SMASH, name = "Smash", damage = 48),
      base(CLAW_SWIPE).copy(id = MOB_PINCH, name = "Pinch", damage = 45, onHitEffect = None),
      base(CLAW_SWIPE).copy(id = MOB_CHOMP, name = "Chomp", damage = 50, onHitEffect = None),
      // A blow that leaves whoever it lands on slowed for a moment: the others are never far behind
      base(CLAW_SWIPE).copy(id = MOB_MAUL, name = "Maul", damage = 46, onHitEffect = Some(Slow(1000, 0.7f))),
      base(CLAW_SWIPE).copy(id = MOB_VENOM_BITE, name = "Venom Bite", damage = 42, onHitEffect = Some(Poison(12, 3000, 750)))
    )
  }

  // A mob has no abilities yet: its Q and E are its own blow under no name, so whatever looks an
  // ability's projectile up finds one, and nothing casts either
  private def none(key: String, blow: Byte): AbilityDef =
    AbilityDef(name = "", description = "", cooldownMs = 0, maxRange = 0, damage = 0, projectileType = blow, keybind = key)

  private def mob(id: CharacterId, name: String, description: String, sheet: String, blow: Byte, health: Int, pace: Float,
                  traits: MobTraits): CharacterDef =
    CharacterDef(id = id, displayName = name, description = description, spriteSheet = s"sprites/$sheet.png",
      qAbility = none("Q", blow), eAbility = none("E", blow), primaryProjectileType = blow, role = Melee,
      maxHealth = health, moveSpeed = pace, mob = traits)

  // The ones that run: a player's pace is 0.94 to 1.0. One that shoots stands a few cells off (`standOff`)
  private def runs(aggro: Float, every: Int, standOff: Float = 1.5f) = MobTraits(aggro, every, standOff)
  // The ones that lumber
  private def lumbers(aggro: Float, every: Int) = MobTraits(aggro, every)

  import CharacterId._

  /** Every mob, in id order: the nine zones' first nine, then four more of each of them, then each zone
    * added since, its five. */
  val characters: Seq[CharacterDef] = Seq(
    mob(GiantRat, "Giant Rat", "The Citadel's orchards are full of them. Quick, and its bite is small.",
      "mob_rat", MOB_NIP, health = 55, pace = 0.80f, runs(aggro = 9f, every = 900)),
    mob(WildBoar, "Wild Boar", "The Wildwood's own. It charges whoever comes near, and gores for little.",
      "mob_boar", MOB_GORE, health = 75, pace = 0.85f, runs(aggro = 10f, every = 1000)),
    mob(Yeti, "Yeti", "It lumbers through the Tundra's pines, and one blow of its fist is most of a life.",
      "mob_yeti", MOB_ICE_SLAM, health = 200, pace = 0.40f, lumbers(aggro = 7f, every = 1700)),
    mob(ReefCrab, "Reef Crab", "Slow on the Archipelago's sand, armoured, and its claw closes hard.",
      "mob_crab", MOB_PINCH, health = 180, pace = 0.36f, lumbers(aggro = 6f, every = 1500)),
    mob(Shambler, "Shambler", "The Necropolis's dead, up again. It shambles, and what it catches it mauls.",
      "mob_shambler", MOB_MAUL, health = 170, pace = 0.38f, lumbers(aggro = 8f, every = 1600)),
    mob(ScrapDrone, "Scrap Drone", "A machine of the Colony's gone astray. It darts in and zaps from a few cells off.",
      "mob_drone", MOB_ZAP, health = 50, pace = 0.90f, runs(aggro = 10f, every = 800, standOff = 3.5f)),
    mob(MagmaBrute, "Magma Brute", "Slag that walks, in the Cinderlands. Slow, and its fist leaves a burn.",
      "mob_brute", MOB_FIRE_SMASH, health = 210, pace = 0.35f, lumbers(aggro = 7f, every = 1800)),
    mob(Jackal, "Jackal", "The Dunes' packs. Lean, quick, and each bite is small.",
      "mob_jackal", MOB_BITE, health = 60, pace = 0.88f, runs(aggro = 11f, every = 850)),
    mob(MarbleColossus, "Marble Colossus", "A statue of the Acropolis that walks. Nothing in the world is slower or hits harder.",
      "mob_colossus", MOB_STONE_FIST, health = 230, pace = 0.33f, lumbers(aggro = 7f, every = 2000)),

    // ── The Citadel: the fields, the pastures, the woodlots, the heath ──
    mob(Scarecrow, "Scarecrow", "It came down off its pole in the Citadel's wheat. Stiff and slow, and its flail threshes whoever it reaches.",
      "mob_scarecrow", MOB_SMASH, health = 160, pace = 0.42f, lumbers(aggro = 7f, every = 1700)),
    mob(Goose, "Goose", "The pastures belong to the geese. A gaggle comes hissing at anyone, and each peck is small.",
      "mob_goose", MOB_PECK, health = 45, pace = 0.86f, runs(aggro = 10f, every = 850)),
    mob(Badger, "Badger", "Low, grizzled and bad-tempered, in the Citadel's woodlots. It will not be walked away from.",
      "mob_badger", MOB_BITE, health = 70, pace = 0.80f, runs(aggro = 9f, every = 900)),
    mob(Ogre, "Ogre", "It sits among the heath's standing stones until someone comes by. Its club is a tree.",
      "mob_ogre", MOB_SMASH, health = 220, pace = 0.36f, lumbers(aggro = 7f, every = 1800)),

    // ── The Wildwood: the old wood, the glades, the mire, the lakes ──
    mob(Stag, "Stag", "The old wood's. It lowers its antlers at whoever comes under its trees, and is quicker than a boar.",
      "mob_stag", MOB_GORE, health = 80, pace = 0.90f, runs(aggro = 10f, every = 1000)),
    mob(Sporeling, "Sporeling", "A toadstool of the glades that got up and walked. It puffs spores from a few cells off, and they linger.",
      "mob_sporeling", MOB_SPORES, health = 45, pace = 0.78f, runs(aggro = 9f, every = 1000, standOff = 3.5f)),
    mob(GiantToad, "Giant Toad", "It squats in the mire and waits. Its tongue hits like a mallet and leaves its catch slowed.",
      "mob_toad", MOB_MAUL, health = 170, pace = 0.40f, lumbers(aggro = 7f, every = 1600)),
    mob(SnappingTurtle, "Snapping Turtle", "Old as the lakes it lives by, and as hard to move. Nothing gets through its shell quickly, and its beak shuts once.",
      "mob_turtle", MOB_CHOMP, health = 240, pace = 0.32f, lumbers(aggro = 6f, every = 1900)),

    // ── The Tundra: the ice fields, the crags, the hot springs, the snowfields ──
    mob(Penguin, "Penguin", "They slide over the ice fields in crowds and peck at whatever is not a penguin.",
      "mob_penguin", MOB_PECK, health = 45, pace = 0.88f, runs(aggro = 10f, every = 850)),
    mob(CragRam, "Crag Ram", "Sure-footed on the Tundra's crags, and it butts whoever climbs them.",
      "mob_ram", MOB_GORE, health = 75, pace = 0.86f, runs(aggro = 10f, every = 1000)),
    mob(SnowMonkey, "Snow Monkey", "The hot springs are theirs. They keep a few cells off and throw snowballs that chill.",
      "mob_monkey", MOB_SNOWBALL, health = 55, pace = 0.84f, runs(aggro = 10f, every = 900, standOff = 4f)),
    mob(Snowman, "Snowman", "Somebody built it on the snowfields, and something got into it. It heaves ice at whoever comes close.",
      "mob_snowman", MOB_ICE_SLAM, health = 180, pace = 0.38f, lumbers(aggro = 7f, every = 1800)),

    // ── The Archipelago: the jungle, the tide flats, the dunes, the coves ──
    mob(Panther, "Panther", "The jungle's hunter. Nothing on the islands is quicker, and its claws are light.",
      "mob_panther", MOB_CLAWS, health = 70, pace = 0.92f, runs(aggro = 11f, every = 900)),
    mob(Mudskipper, "Mudskipper", "It hops about the tide flats on its fins and spits from a few cells off.",
      "mob_mudskipper", MOB_SPLASH, health = 50, pace = 0.80f, runs(aggro = 9f, every = 900, standOff = 4f)),
    mob(MonitorLizard, "Monitor Lizard", "It drags itself through the grass of the dunes. Its bite is slow to come and poisons.",
      "mob_monitor", MOB_VENOM_BITE, health = 190, pace = 0.44f, lumbers(aggro = 7f, every = 1600)),
    mob(BullSeal, "Bull Seal", "A ton of it, hauled out in the coves. It moves like a landslide, and lands like one.",
      "mob_seal", MOB_CHOMP, health = 220, pace = 0.36f, lumbers(aggro = 6f, every = 1800)),

    // ── The Necropolis: the dead wood, the burial fields, the fen, the broken town ──
    mob(GiantBat, "Giant Bat", "They hang in the dead wood and come down in a cloud. Each bite is small.",
      "mob_bat", MOB_BITE, health = 40, pace = 0.92f, runs(aggro = 11f, every = 850)),
    mob(Skeleton, "Skeleton", "The burial fields give them up. Quick for the dead, and their fingers rake.",
      "mob_skeleton", MOB_CLAWS, health = 60, pace = 0.82f, runs(aggro = 9f, every = 950)),
    mob(Wisp, "Wisp", "A light over the fen. It keeps its distance and throws a little of itself.",
      "mob_wisp", MOB_WISP, health = 40, pace = 0.80f, runs(aggro = 10f, every = 1000, standOff = 4.5f)),
    mob(Gargoyle, "Gargoyle", "It climbed down off the broken town's roofs. Stone, slow, and its fists break walls.",
      "mob_gargoyle", MOB_SMASH, health = 210, pace = 0.40f, lumbers(aggro = 8f, every = 1700)),

    // ── The Colony: the scrub, the crystal flats, the canyons, the dust plain ──
    mob(ScrubStalker, "Scrub Stalker", "Six legs and no patience, in the Colony's scrub. It runs its prey down and claws for little.",
      "mob_stalker", MOB_CLAWS, health = 70, pace = 0.92f, runs(aggro = 11f, every = 900)),
    mob(Shardling, "Shardling", "A crystal of the flats that moves. It flings slivers of itself from a few cells off.",
      "mob_shardling", MOB_SHARD, health = 50, pace = 0.78f, runs(aggro = 10f, every = 1000, standOff = 4f)),
    mob(DrillBot, "Drill Bot", "A mining machine nobody switched off, still working the canyons. Its drill does not care what it bores.",
      "mob_drillbot", MOB_SMASH, health = 220, pace = 0.36f, lumbers(aggro = 7f, every = 1700)),
    mob(Dustworm, "Dustworm", "The cracked earth of the dust plain heaves, and it comes up. Slow above ground, and all mouth.",
      "mob_dustworm", MOB_CHOMP, health = 180, pace = 0.42f, lumbers(aggro = 6f, every = 1700)),

    // ── The Cinderlands: the lava fields, the burnt forest, the ash dunes, the glass flats ──
    mob(Salamander, "Salamander", "It basks at the edge of the lava and bites whoever disturbs it. The bite burns.",
      "mob_salamander", MOB_SCORCH, health = 60, pace = 0.86f, runs(aggro = 9f, every = 900)),
    mob(AshHound, "Ash Hound", "Packs of them run the burnt forest, embers showing through their hides. Each bite leaves a little fire.",
      "mob_hound", MOB_SCORCH, health = 65, pace = 0.90f, runs(aggro = 11f, every = 900)),
    mob(CinderImp, "Cinder Imp", "They caper over the ash dunes and pelt whoever passes with embers from a few cells off.",
      "mob_imp", MOB_EMBER, health = 40, pace = 0.84f, runs(aggro = 10f, every = 900, standOff = 4f)),
    mob(Glasshorn, "Glasshorn", "Plated in black glass, on the glass flats. It turns slowly, and what its horn meets breaks.",
      "mob_glasshorn", MOB_SMASH, health = 230, pace = 0.38f, lumbers(aggro = 7f, every = 1900)),

    // ── The Dunes: the lost city, the boneyard, the mesas, the oases ──
    mob(Scarab, "Scarab", "The lost city's floors crawl with them. Small, many, and each nip is nothing much.",
      "mob_scarab", MOB_NIP, health = 35, pace = 0.82f, runs(aggro = 9f, every = 800)),
    mob(Vulture, "Vulture", "They wait in the boneyard for whatever the sands leave, and do not always wait.",
      "mob_vulture", MOB_PECK, health = 55, pace = 0.90f, runs(aggro = 11f, every = 900)),
    mob(Saguaro, "Saguaro", "A cactus of the mesas that pulled up its roots. It walks a step at a time and swings its arms like clubs.",
      "mob_saguaro", MOB_SMASH, health = 200, pace = 0.34f, lumbers(aggro = 6f, every = 1800)),
    mob(Hippo, "Hippo", "Every oasis has one, and it thinks the water is its own. Its jaws shut on most of a life.",
      "mob_hippo", MOB_CHOMP, health = 240, pace = 0.40f, lumbers(aggro = 7f, every = 1800)),

    // ── The Acropolis: the meadows, the terraces, the fallen temples, the cypress hills ──
    mob(GiantBee, "Giant Bee", "The meadows hum with them. A swarm is on you before you hear it, and each sting leaves a little poison.",
      "mob_bee", MOB_STING, health = 35, pace = 0.92f, runs(aggro = 10f, every = 900)),
    mob(Satyr, "Satyr", "Goat-legged, wild, and at home among the terraces' vines. It butts whoever comes for the grapes.",
      "mob_satyr", MOB_GORE, health = 70, pace = 0.86f, runs(aggro = 10f, every = 1000)),
    mob(StymphalianBird, "Stymphalian Bird", "Bronze-feathered, and it roosts in the fallen temples. It looses its feathers like arrows from a few cells off.",
      "mob_stymphalian", MOB_QUILL, health = 50, pace = 0.88f, runs(aggro = 11f, every = 950, standOff = 4.5f)),
    mob(BronzeBull, "Bronze Bull", "Forged, not born, and loose on the cypress hills. It is slow to turn, and its breath is a furnace.",
      "mob_bull", MOB_FIRE_SMASH, health = 230, pace = 0.42f, lumbers(aggro = 8f, every = 1800)),

    // ── The Hollow (the first zone added since the nine, all five its own): the moors, the pumpkin
    // fields, the russet wood, the manor grounds, the briars ──
    mob(Werewolf, "Werewolf", "The moors are its own after dusk, and in the Hollow it is always after dusk. Nothing here is quicker.",
      "mob_werewolf", MOB_CLAWS, health = 80, pace = 0.92f, runs(aggro = 11f, every = 900)),
    mob(LanternJack, "Lantern Jack", "A pumpkin grew too big to carry in, and got up. Slow, and there is a fire in its head.",
      "mob_lanternjack", MOB_FIRE_SMASH, health = 200, pace = 0.36f, lumbers(aggro = 7f, every = 1800)),
    mob(CarrionCrow, "Carrion Crow", "The russet wood is black with them. They come down a murder at a time, and each peck is small.",
      "mob_crow", MOB_PECK, health = 40, pace = 0.90f, runs(aggro = 11f, every = 850)),
    mob(HauntedArmour, "Haunted Armour", "The suits in the manor's hall walk its grounds now. Nobody is in them.",
      "mob_armour", MOB_SMASH, health = 230, pace = 0.34f, lumbers(aggro = 7f, every = 1900)),
    mob(Mandrake, "Mandrake", "Pull one up and it screams. Leave it and it pulls itself up, and spits.",
      "mob_mandrake", MOB_SPORES, health = 45, pace = 0.78f, runs(aggro = 9f, every = 1000, standOff = 3.5f)),

    // ── The Tangle: the mangroves, the orchid glades, the canopy, the blackwater, the sunken temple ──
    mob(Caiman, "Caiman", "It lies in the mangroves' roots like a drowned log. It is slow on mud, and its jaws shut once.",
      "mob_caiman", MOB_CHOMP, health = 210, pace = 0.40f, lumbers(aggro = 6f, every = 1800)),
    mob(DartFrog, "Dart Frog", "Blue as nothing else in the Tangle, which is the warning. It keeps its distance and spits.",
      "mob_dartfrog", MOB_SPORES, health = 40, pace = 0.84f, runs(aggro = 10f, every = 950, standOff = 4f)),
    mob(GiantSloth, "Giant Sloth", "It has all the time there is, and arms that reach further than they look. What it hooks goes slowly afterwards.",
      "mob_sloth", MOB_MAUL, health = 240, pace = 0.32f, lumbers(aggro = 6f, every = 1900)),
    mob(Bloodfly, "Bloodfly", "The blackwater breeds them the size of dogs. They come in a whine, and each leaves a little poison.",
      "mob_bloodfly", MOB_STING, health = 35, pace = 0.92f, runs(aggro = 10f, every = 900)),
    mob(ArmyAnt, "Army Ant", "The sunken temple's floor moves. Each bite is nothing; there is never one.",
      "mob_ant", MOB_NIP, health = 40, pace = 0.82f, runs(aggro = 9f, every = 800)),

    // ── The Aerie: the high meadows, the windswept steps, the eyries, the storm fields, the star court ──
    mob(CloudSheep, "Cloud Sheep", "A little cloud on four legs, and there are always more. It butts whoever walks through the flock.",
      "mob_cloudsheep", MOB_GORE, health = 60, pace = 0.84f, runs(aggro = 9f, every = 1000)),
    mob(Squall, "Squall", "A gust that never blew out. It is on you before you turn, and what it does is scratch.",
      "mob_squall", MOB_CLAWS, health = 45, pace = 0.92f, runs(aggro = 11f, every = 900)),
    mob(RocHatchling, "Roc Hatchling", "Not yet fledged, already the size of a house, and always hungry. Its beak shuts once.",
      "mob_hatchling", MOB_CHOMP, health = 220, pace = 0.38f, lumbers(aggro = 7f, every = 1800)),
    mob(Thunderling, "Thunderling", "A scrap of storm with a temper. It keeps a few cells off and lets fly.",
      "mob_thunderling", MOB_ZAP, health = 45, pace = 0.82f, runs(aggro = 10f, every = 900, standOff = 3.5f)),
    mob(Orrery, "Orrery", "The star court's brass heavens, still turning, and walking now. Slow, and its planets are heavy.",
      "mob_orrery", MOB_SMASH, health = 200, pace = 0.36f, lumbers(aggro = 7f, every = 1800)),

    // ── The Shogunate: the paddies, the blossom groves, the bamboo forest, the shrine steps, the hot springs ──
    mob(Kappa, "Kappa", "It stands in the paddies up to its knees and challenges whoever passes to wrestle. It doesn't ask twice, and whoever it throws gets up slowly.",
      "mob_kappa", MOB_MAUL, health = 190, pace = 0.42f, lumbers(aggro = 7f, every = 1600)),
    mob(Karakasa, "Karakasa", "An umbrella left out for a hundred years, on one leg. It hops after anyone, and jabs.",
      "mob_karakasa", MOB_PECK, health = 50, pace = 0.86f, runs(aggro = 10f, every = 900)),
    mob(Tanuki, "Tanuki", "Fat, quick and shameless, in the bamboo. There is never one, and each bite is small.",
      "mob_tanuki", MOB_BITE, health = 65, pace = 0.82f, runs(aggro = 9f, every = 900)),
    mob(Kitsune, "Kitsune", "A white fox with more tails than it should have. It sits a few cells off and throws foxfire.",
      "mob_kitsune", MOB_WISP, health = 50, pace = 0.90f, runs(aggro = 11f, every = 950, standOff = 4.5f)),
    mob(Oni, "Oni", "It has been in the hot spring for a week and means to stay. Its club is iron.",
      "mob_oni", MOB_SMASH, health = 230, pace = 0.36f, lumbers(aggro = 7f, every = 1800)),

    // ── The Metropolis: the stacks, the neon strip, the green belt, the reactor park, the docks: machines that
    // slipped their jobs and are still doing them at people ──
    mob(Bitmite, "Bitmite", "There are bugs in the stacks. They are the size of cats, there is never one, and each bite is nothing much.",
      "mob_bitmite", MOB_NIP, health = 35, pace = 0.88f, runs(aggro = 9f, every = 800)),
    mob(Adbot, "Adbot", "It has something to tell you about, and it will keep a few cells off and tell you until you fall over.",
      "mob_adbot", MOB_SHARD, health = 50, pace = 0.86f, runs(aggro = 10f, every = 1000, standOff = 4f)),
    mob(Mowbot, "Mowbot", "It keeps the green belt's lawns to the millimetre, and you are standing on one.",
      "mob_mowbot", MOB_CLAWS, health = 70, pace = 0.90f, runs(aggro = 10f, every = 900)),
    mob(CoolantOoze, "Coolant Ooze", "What leaked out of the reactor park, gathered. Slow, and what it touches stays poisoned.",
      "mob_ooze", MOB_VENOM_BITE, health = 180, pace = 0.38f, lumbers(aggro = 6f, every = 1600)),
    mob(Crusher, "Crusher", "It was built to flatten scrap on the docks, and it has stopped asking what is scrap.",
      "mob_crusher", MOB_SMASH, health = 240, pace = 0.34f, lumbers(aggro = 7f, every = 1900)),

    // ── The Arcanum: the library's ruins, the rune fields, the crystal gardens, the alembic marsh, the observatory
    // heights: what a college of mages made, grew, summoned or set to watch, and lost hold of ──
    mob(LivingTome, "Living Tome", "A book that got up off its shelf and flew. It snaps its pages at whoever reaches for it, and it is overdue.",
      "mob_tome", MOB_BITE, health = 40, pace = 0.88f, runs(aggro = 9f, every = 850)),
    mob(Runeguard, "Runeguard", "A standing stone carved to keep watch. It found it could keep watch better walking about, and it hits like a stone.",
      "mob_runeguard", MOB_STONE_FIST, health = 260, pace = 0.32f, lumbers(aggro = 6f, every = 2000)),
    mob(Familiar, "Familiar", "A student's familiar, gone feral in the crystal gardens. It keeps a few cells off and spits witchfire.",
      "mob_familiar", MOB_WISP, health = 45, pace = 0.88f, runs(aggro = 10f, every = 1000, standOff = 4.5f)),
    mob(Homunculus, "Homunculus", "Grown in a flask to help in the marsh's stills. It came out of the flask, and it throws what was in it.",
      "mob_homunculus", MOB_SPORES, health = 55, pace = 0.86f, runs(aggro = 10f, every = 950, standOff = 3.5f)),
    mob(ArcaneSentry, "Arcane Sentry", "A floating eye of brass set to watch the sky. It has decided everyone under the sky wants watching too.",
      "mob_sentry", MOB_FIRE_SMASH, health = 200, pace = 0.36f, lumbers(aggro = 7f, every = 1800)),

    // ── The Carnival: the hall of mirrors' gardens, the midway, the pier, the ghost train's yards, the big top grounds:
    // what a fair that never packs up made to amuse, and what got loose ──
    mob(CarouselHorse, "Carousel Horse", "A painted horse off the carousel, its pole snapped. It gallops the gardens and butts whoever it meets.",
      "mob_carousel_horse", MOB_GORE, health = 70, pace = 0.90f, runs(aggro = 10f, every = 1000)),
    mob(ClockworkMonkey, "Clockwork Monkey", "Wound up to drum up trade on the midway, and never wound down. It claps its cymbals on whoever is near.",
      "mob_clockwork_monkey", MOB_CLAWS, health = 45, pace = 0.88f, runs(aggro = 10f, every = 850)),
    mob(Fluff, "Fluff", "Spun sugar spun too long, which got up off its stick. It keeps a few cells off and throws sticky floss.",
      "mob_fluff", MOB_SNOWBALL, health = 45, pace = 0.86f, runs(aggro = 10f, every = 1000, standOff = 4f)),
    mob(JackInTheBox, "Jack-in-the-Box", "A scare out of the ghost train. It hops along in its box, and its glove on a spring leaves you reeling.",
      "mob_jack_in_the_box", MOB_MAUL, health = 190, pace = 0.36f, lumbers(aggro = 7f, every = 1700)),
    mob(Strongman, "Strongman", "An automaton built to do the strongman's act. It does it on anyone, and the barbell is real.",
      "mob_strongman", MOB_SMASH, health = 250, pace = 0.33f, lumbers(aggro = 7f, every = 1900)),

    // ── The Ironpeaks: the quarry, the slag heaps, the forge vale, the pine steeps, the giants' causeway: what lives where
    // the mountains are worked, and what the working woke ──
    mob(KoboldMiner, "Kobold Miner", "Dug up into the quarry from the old workings with its candle and its pick, and it takes the picks too.",
      "mob_kobold_miner", MOB_CLAWS, health = 45, pace = 0.88f, runs(aggro = 10f, every = 850)),
    mob(RustWasp, "Rust Wasp", "A wasp of riveted iron gone to rust, nesting in the scrap. Its sting is a drill, and it stays in you.",
      "mob_rust_wasp", MOB_STING, health = 40, pace = 0.90f, runs(aggro = 10f, every = 900)),
    mob(RunawayCart, "Runaway Cart", "An ore cart that slipped its rails and found it liked it. It rams whoever stands on its way.",
      "mob_runaway_cart", MOB_GORE, health = 70, pace = 0.90f, runs(aggro = 10f, every = 1000)),
    mob(CaveBear, "Cave Bear", "Woken in the caves by the blasting and come down into the steeps. Its swipe leaves you reeling.",
      "mob_cave_bear", MOB_MAUL, health = 230, pace = 0.35f, lumbers(aggro = 7f, every = 1800)),
    mob(RockTroll, "Rock Troll", "It sleeps on the giants' steps and wakes cross. Its fists are stone, and so is the rest of it.",
      "mob_rock_troll", MOB_STONE_FIST, health = 260, pace = 0.32f, lumbers(aggro = 7f, every = 1900)),

    // ── The Reef: the coral forest, the kelp woods, the drowned city, the wreck field, the tide flats: what the sea left
    // behind when it went out, and is none the happier for it ──
    mob(Moray, "Moray", "It lived in a hole in the coral, and the sea went out and left it the hole. It comes out of it to bite.",
      "mob_moray", MOB_BITE, health = 50, pace = 0.86f, runs(aggro = 10f, every = 900)),
    mob(SeaUrchin, "Sea Urchin", "A ball of spines that grazed the kelp, rolling about the woods now the water has gone. Its spines go in, and sting.",
      "mob_sea_urchin", MOB_STING, health = 40, pace = 0.84f, runs(aggro = 9f, every = 900)),
    mob(Pufferfish, "Pufferfish", "It floats down the drowned city's streets as if the sea were still there, puffed up, and spits from a few cells off.",
      "mob_pufferfish", MOB_SPLASH, health = 50, pace = 0.78f, runs(aggro = 9f, every = 1000, standOff = 4f)),
    mob(Anglerfish, "Anglerfish", "Out of the deep among the wrecks, hauling itself on its fins, its lamp before it. Mind the lamp: the jaws are behind it.",
      "mob_anglerfish", MOB_CHOMP, health = 230, pace = 0.34f, lumbers(aggro = 7f, every = 1800)),
    mob(GiantClam, "Giant Clam", "Older than the reef, and it lumbers about the flats on its foot looking for the tide. It shuts on whatever it finds instead.",
      "mob_giant_clam", MOB_CHOMP, health = 260, pace = 0.30f, lumbers(aggro = 6f, every = 1900))
  )
}
