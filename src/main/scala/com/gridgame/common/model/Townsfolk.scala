package com.gridgame.common.model

import com.gridgame.common.WorldRegistry

import java.util.UUID

/**
 * The people of the MMO's towns, and the peace they keep (design/mmo.md, *Townsfolk*). A town is a
 * zone's region ([[Region]]: the disc of ground in the middle of it), and its people are characters
 * nobody plays, as a mob is: each a [[Player]] of the zone's match wearing a roster character's
 * look, walking about the town. They are nobody's enemy until someone breaks the town's peace:
 * whoever strikes another player while either of them stands in the town is **wanted**, and every
 * one of the town's people goes after them and strikes them with the primary of the character whose
 * look they wear, until they are dead, out of the town's reach, or forgotten.
 *
 * These are the rules both ends keep (the server runs them: server/game `Towns`), and how one of
 * them is told from a player.
 */
object Townsfolk {
  /** How many people a town has. */
  val ToATown: Int = 24

  /** How long whoever broke a town's peace is wanted for, from the last blow that made them so. */
  val WantedMs: Long = 20000L

  /** How far past a town's bounds its people go after anyone, and stand themselves. */
  val LeashCells: Int = 30

  /** A townsperson is this many times as tough as the character whose look they wear. */
  val HealthTimes: Int = 2

  /** How long one waits between two blows: a little slower than a player's primary (Constants.SHOOT_COOLDOWN_MS). */
  val AttackEveryMs: Int = 600

  /** One going after someone steps this many times as often as its character walks: nobody wanted
    * simply walks away from them. */
  val RushPace: Double = 1.15

  /** A stroll's step: a walk at under four cells a second, which a client still draws as a walk
    * (the renderer's RemoteMotion draws nobody slower than three). */
  val StrollStepMs: Long = 280L

  /** How far one strolls at a time, at the most, and the longest it stands between two strolls. */
  val StrollCells: Int = 14
  val StrollPauseMs: Int = 6000

  /** How long one stays dead before it is back at its home. */
  val RespawnMs: Long = 30000L

  /** How near a town's edge a player must be for its people to be awake: as far as anyone could be
    * and still be told of one of them at the end of its leash ([[Sight.Farthest]]), and a little
    * more. Further off than this from everyone, a town sleeps as a mob's camp does. */
  val WakePastEdgeCells: Int = LeashCells + Sight.Farthest + 8

  /** The bit of a PLAYER_UPDATE's second flags byte (byte [49]) that says its player is wanted. */
  val WantedFlag: Int = 0x10

  /** What a client calls one of them where it has no word of its own (the catalogs' `townsfolk.name`). */
  val Name: String = "Townsfolk"

  // Mobs are bots from 2^40 up (Mob.id); townsfolk are mobs from 2^30 past that, so one is told
  // from a mob, as a mob is from a player, by its id alone: no zone has a billion mobs
  private val IdBase: Long = (1L << 40) + (1L << 30)

  /** The id of the `n`th townsperson of a world. */
  def id(n: Int): UUID = new UUID(0L, IdBase + n)

  /** Is this the id of one of a town's people? ([[Mob.is]] holds for it too: whatever leaves a mob
    * off a tally or out of a count leaves them out with it.) Allocates nothing. */
  def is(id: UUID): Boolean = id != null && id.getMostSignificantBits == 0L && id.getLeastSignificantBits >= IdBase

  /** How much health someone wearing `look` has: a player's, or a townsperson's ([[HealthTimes]]).
    * Both ends ask it as they give a player their character (Player.setCharacterId), so a health bar
    * is drawn against the right whole. */
  def healthOf(id: UUID, look: CharacterDef): Int = if (is(id)) look.maxHealth * HealthTimes else look.maxHealth

  /** How far off a blow of this kind lands: as far as it flies, and for a swing, whose hit is a
    * wide circle hung back from it, a little of that circle past it. */
  def reachOf(blow: ProjectileDef): Float = blow.maxRange + Math.max(0f, blow.hitRadius - blow.hitCentreBehind - 1.2f)

  /** How near whoever they are after one wearing `look` comes before it stands and strikes: beside
    * them for a blow that reaches no further, and well inside its reach for one that flies, so
    * someone running is still in it when it lands. */
  def standOffCells(look: CharacterDef): Float =
    Math.max(1.5f, Math.min(9f, reachOf(ProjectileDef.get(look.primaryProjectileType)) * 0.6f))

  import CharacterId._

  // Who lives in each zone's town: roster characters of that ground. Some strike from beside whoever
  // they are after and some from across the street
  private val byZone: Map[String, Seq[CharacterId]] = Map(
    "tundra" -> Seq(Barbarian, Valkyrie, Berserker, Cryomancer, Frostbite, Glacier, Avalanche, Monk),
    "wildwood" -> Seq(Ranger, Druid, Bard, Thornweaver, Windwalker, Enchantress, Treant, Chef),
    "archipelago" -> Seq(Pirate, Tidecaller, Musician, Gambler, Chef, Cloudrunner, Rogue, Alchemist),
    "necropolis" -> Seq(Gravedigger, Ghoul, Banshee, Necromancer, PlagueDoctor, Mummy, Revenant, Phantom),
    "citadel" -> Seq(Crusader, Paladin, Cleric, Bard, Jester, Monk, Blacksmith, Inquisitor),
    "colony" -> Seq(Pilot, Spaceman, Android, Cyborg, Hacker, Soldier, Chef, Blacksmith),
    "cinderlands" -> Seq(Blacksmith, Pyromancer, Ember, MagmaKnight, Earthshaker, Runesmith, Alchemist, Inferno),
    "dunes" -> Seq(Sandstorm, Anubis, Mummy, Djinn, Gladiator, Gambler, Sphinx, Mudslinger),
    "acropolis" -> Seq(Cleric, Gladiator, Centaur, Musician, Medusa, Minotaur, Harpy, Astronomer),
    // ...and each zone added since: the Hollow's, the night's gentry and the dead the Necropolis never housed;
    // the Tangle's, the swamp's and the jungle's beasts (nobody in its stilt-town is a person); the Aerie's, the
    // sky's, who had no ground until it (the Valkyrie and the Harpy stay the Tundra's and the Acropolis's too); the
    // Shogunate's, the far east's, the Samurai's above all, with the castle town's rogue, musician, cook and smith; the
    // Metropolis's, the future's scientists and its strange ones, whom the Colony's pilots and mechanics left out (every
    // one of them throws from across the street, so the Shapeshifter is its one who strikes from beside, where the
    // Mech Pilot would have been); and since the world was four times as wide, the Arcanum's, the casters who had no
    // ground of their own (the Enchantress, the Runesmith and the Alchemist are the Wildwood's, the Cinderlands' and the
    // Archipelago's too, the Astronomer the Acropolis's, the Chronomancer the Metropolis's), every one of them throwing
    // from across the street, so the Shapeshifter, a transmuter, is its one who strikes from beside, where the
    // Inquisitor would have been, as the Metropolis's is; and the Carnival's, the showfolk: the jester, the cardsharp,
    // the puppeteer, the bard, the musician, the cook, and the rogue and the shapeshifter who strike from beside (the
    // Puppeteer and the Shapeshifter are the Arcanum's too, the Musician, the Chef and the Rogue the Shogunate's); and the
    // Ironpeaks', the smiths, the stone folk and the beasts of the high places: the earthshaker, the golem, the cyclops,
    // the smith, the runesmith, the warden, and the wolf and the bear who strike from beside (the Earthshaker, the
    // Blacksmith and the Runesmith are the Cinderlands' too, the Blacksmith the Citadel's, the Colony's and the Shogunate's);
    // and the Reef's, the sea's people left on its floor: the kraken, the jellyfish, the pirate, the tidecaller, the
    // serpent, the alchemist, the musician, and the shark who strikes from beside (the Pirate and the Tidecaller are the
    // Archipelago's too, the Serpent the Tangle's, the Alchemist the Archipelago's, the Cinderlands' and the Arcanum's, the
    // Musician the Archipelago's, the Acropolis's, the Shogunate's and the Carnival's; the Kraken, the Shark and the
    // Jellyfish no town's until now)
    "hollow" -> Seq(Vampire, Dullahan, Deathknight, SkeletonKing, Lich, Reaper, Shade, Poltergeist),
    "tangle" -> Seq(Mudslinger, Hydra, Serpent, Chameleon, Gorilla, Mantis, Spider, Beetle),
    "aerie" -> Seq(Stormcaller, Cloudrunner, Windwalker, Valkyrie, Griffin, Harpy, Hawk, Raptor),
    "shogunate" -> Seq(Samurai, Yokai, Assassin, Monk, Rogue, Musician, Chef, Blacksmith),
    "metropolis" -> Seq(Tesla, Glitcher, Photon, Graviton, Nanoswarm, Chronomancer, Voidwalker, Shapeshifter),
    "arcanum" -> Seq(Warlock, Enchantress, Runesmith, Alchemist, Puppeteer, Astronomer, Chronomancer, Shapeshifter),
    "carnival" -> Seq(Jester, Gambler, Puppeteer, Bard, Musician, Shapeshifter, Chef, Rogue),
    "ironpeaks" -> Seq(Earthshaker, Golem, Cyclops, Blacksmith, Runesmith, Fenrir, Warden, Bear),
    "reef" -> Seq(Kraken, Shark, Jellyfish, Pirate, Tidecaller, Serpent, Alchemist, Musician)
  )

  // Who is about each kind of building (design/mmo.md, *Buildings*), whichever town it stands in: a
  // tavern's drinkers and players, a shop's makers and buyers, a bank's guards. Some strike from beside
  // whoever they are after and some from across the room, as a town's do
  private val byBuilding: Map[String, Seq[CharacterId]] = Map(
    "tavern" -> Seq(Bard, Barbarian, Musician, Pirate, Chef, Berserker, Gambler, Jester),
    "shop" -> Seq(Blacksmith, Alchemist, Rogue, Chef, Gambler),
    "bank" -> Seq(Paladin, Soldier, Crusader, Inquisitor, Gladiator, Valkyrie)
  )

  /** How many people each kind of building has inside: its peace is kept as a town's is, by fewer in
    * less room (a town's 24 are one to every 400 cells of its open ground; a room has a thousand or so,
    * the tavern's 1,185, the shop's 566, the bank's 801). One to every 65 cells of its open floor in a
    * tavern, 47 in a shop and 57 in a bank, as thick on the floor as they were in rooms half as big each
    * way (8, 5 and 6 then), so the nearest of them is as near whoever breaks the peace. */
  val InABuilding: Map[String, Int] = Map("tavern" -> 18, "shop" -> 12, "bank" -> 14)

  // A town of no zone's (a test's map): people of no ground in particular
  private val anywhere: Seq[CharacterId] = Seq(Bard, Monk, Ranger, Cleric, Blacksmith, Chef)

  private val byTown: Map[String, Seq[CharacterId]] =
    byZone.map { case (zone, looks) => WorldRegistry.mmoZoneTitle(zone) -> looks } ++
      WorldRegistry.MmoInteriors.map(z => WorldRegistry.mmoZoneTitle(z) -> byBuilding(WorldRegistry.mmoBuildingOf(z)))

  // Each building's inside by its name (its region's: "The Crown and Tankard"), to its kind ("tavern")
  private val buildingByTitle: Map[String, String] =
    WorldRegistry.MmoInteriors.map(z => WorldRegistry.mmoZoneTitle(z) -> WorldRegistry.mmoBuildingOf(z)).toMap

  /** Every zone with a town, and whose looks its people wear. */
  def zones: Map[String, Seq[CharacterId]] = byZone

  /** Every kind of building, and whose looks the people inside wear. */
  def buildings: Map[String, Seq[CharacterId]] = byBuilding

  /** The characters whose looks the people of the town called `town` wear (a region's name: "The
    * Citadel", or a building's inside, "The Crown and Tankard"), in the order they are handed out. */
  def looksIn(town: String): Seq[CharacterId] = byTown.getOrElse(town, anywhere)

  /** Is the town called `town` the inside of a building (a region's name), a room rather than a town? */
  def isInside(town: String): Boolean = buildingByTitle.contains(town)

  /** How many people the town called `town` has at the most: a town's [[ToATown]], a building's inside
    * its kind's ([[InABuilding]]). */
  def peopleIn(town: String): Int = buildingByTitle.get(town).map(InABuilding).getOrElse(ToATown)
}
