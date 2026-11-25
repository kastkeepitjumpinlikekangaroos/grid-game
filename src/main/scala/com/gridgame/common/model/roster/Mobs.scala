package com.gridgame.common.model.roster

import com.gridgame.common.model._
import com.gridgame.common.model.CombatRole.Melee

/**
 * The MMO's mobs (character ids 112-120; design/mmo.md, *Mobs*): one for each zone of the world, a
 * creature of its ground. A mob is a character nobody plays: CharacterDef serves these by id, as it
 * does the roster's, but never lists them among the characters a player picks (CharacterDef.all).
 *
 * Two kinds, by how they are fought. **The ones that lumber** walk at about a third of a player's
 * pace and strike very hard: nobody is caught by one who keeps moving, and nobody trades blows with
 * one for long. **The ones that run** keep up with a fighter and nearly with a ranged character, and
 * bite for little: they can't be walked away from, and are there to be killed.
 *
 * Each blow is a type the roster throws already (its flight and its look), made here with a damage
 * of its own: no hit over 55, as for the roster (design/characters.md). A mob has no abilities yet:
 * its Q and E are placeholders nothing casts.
 */
private[model] object Mobs {
  /** The blows: each made from the registered base, as the roster's own variants are. */
  def variants(base: Byte => ProjectileDef): Seq[ProjectileDef] = Seq(
    base(ProjectileType.CLAW_SWIPE).copy(id = ProjectileType.RAT_BITE, name = "Rat Bite", damage = 8, onHitEffect = None),
    base(ProjectileType.HORN).copy(id = ProjectileType.BOAR_GORE, name = "Gore", damage = 12),
    // The three hardest blows are the Hammer's swing (three cells, a wide circle hung back from it),
    // each drawn as what its mob strikes with: a block of ice, a fist of fire, a fist of stone
    base(ProjectileType.HAMMER).copy(id = ProjectileType.YETI_SLAM, name = "Yeti Slam", damage = 50),
    base(ProjectileType.CLAW_SWIPE).copy(id = ProjectileType.CRAB_PINCH, name = "Pinch", damage = 45, onHitEffect = None),
    // A blow that leaves whoever it lands on slowed for a moment: the others are never far behind
    base(ProjectileType.CLAW_SWIPE).copy(id = ProjectileType.SHAMBLER_MAUL, name = "Maul", damage = 46, onHitEffect = Some(Slow(1000, 0.7f))),
    // The one that shoots: a laser a few cells long, which stops at the first wall
    base(ProjectileType.LASER).copy(id = ProjectileType.DRONE_ZAP, name = "Zap", damage = 9, maxRange = 5, ricochetCount = 0),
    base(ProjectileType.HAMMER).copy(id = ProjectileType.MAGMA_SMASH, name = "Magma Smash", damage = 44, onHitEffect = Some(Burn(12, 3000, 750))),
    base(ProjectileType.CLAW_SWIPE).copy(id = ProjectileType.JACKAL_BITE, name = "Jackal Bite", damage = 10, onHitEffect = None),
    base(ProjectileType.HAMMER).copy(id = ProjectileType.COLOSSUS_FIST, name = "Stone Fist", damage = 54)
  )

  // A mob has no abilities yet: its Q and E are its own blow under no name, so whatever looks an
  // ability's projectile up finds one, and nothing casts either
  private def none(key: String, blow: Byte): AbilityDef =
    AbilityDef(name = "", description = "", cooldownMs = 0, maxRange = 0, damage = 0, projectileType = blow, keybind = key)

  private def mob(id: CharacterId, name: String, description: String, sheet: String, blow: Byte, health: Int, pace: Float,
                  traits: MobTraits): CharacterDef =
    CharacterDef(id = id, displayName = name, description = description, spriteSheet = s"sprites/$sheet.png",
      qAbility = none("Q", blow), eAbility = none("E", blow), primaryProjectileType = blow, role = Melee,
      maxHealth = health, moveSpeed = pace, mob = traits)

  // The ones that run: a player's pace is 0.94 to 1.0
  private def runs(aggro: Float, every: Int, standOff: Float = 1.5f) = MobTraits(aggro, every, standOff)
  // The ones that lumber
  private def lumbers(aggro: Float, every: Int) = MobTraits(aggro, every)

  /** Every mob, in id order. */
  val characters: Seq[CharacterDef] = Seq(
    mob(CharacterId.GiantRat, "Giant Rat", "The Citadel's fields are full of them. Quick, and its bite is small.",
      "mob_rat", ProjectileType.RAT_BITE, health = 55, pace = 0.80f, runs(aggro = 9f, every = 900)),
    mob(CharacterId.WildBoar, "Wild Boar", "The Wildwood's own. It charges whoever comes near, and gores for little.",
      "mob_boar", ProjectileType.BOAR_GORE, health = 75, pace = 0.85f, runs(aggro = 10f, every = 1000)),
    mob(CharacterId.Yeti, "Yeti", "It lumbers over the Tundra's snow, and one blow of its fist is most of a life.",
      "mob_yeti", ProjectileType.YETI_SLAM, health = 200, pace = 0.40f, lumbers(aggro = 7f, every = 1700)),
    mob(CharacterId.ReefCrab, "Reef Crab", "Slow on the Archipelago's sand, armoured, and its claw closes hard.",
      "mob_crab", ProjectileType.CRAB_PINCH, health = 180, pace = 0.36f, lumbers(aggro = 6f, every = 1500)),
    mob(CharacterId.Shambler, "Shambler", "The Necropolis's dead, up again. It shambles, and what it catches it mauls.",
      "mob_shambler", ProjectileType.SHAMBLER_MAUL, health = 170, pace = 0.38f, lumbers(aggro = 8f, every = 1600)),
    mob(CharacterId.ScrapDrone, "Scrap Drone", "A machine of the Colony's gone astray. It darts in and zaps from a few cells off.",
      "mob_drone", ProjectileType.DRONE_ZAP, health = 50, pace = 0.90f, runs(aggro = 10f, every = 800, standOff = 3.5f)),
    mob(CharacterId.MagmaBrute, "Magma Brute", "Slag that walks, in the Cinderlands. Slow, and its fist leaves a burn.",
      "mob_brute", ProjectileType.MAGMA_SMASH, health = 210, pace = 0.35f, lumbers(aggro = 7f, every = 1800)),
    mob(CharacterId.Jackal, "Jackal", "The Dunes' packs. Lean, quick, and each bite is small.",
      "mob_jackal", ProjectileType.JACKAL_BITE, health = 60, pace = 0.88f, runs(aggro = 11f, every = 850)),
    mob(CharacterId.MarbleColossus, "Marble Colossus", "A statue of the Acropolis that walks. Nothing in the world is slower or hits harder.",
      "mob_colossus", ProjectileType.COLOSSUS_FIST, health = 230, pace = 0.33f, lumbers(aggro = 7f, every = 2000))
  )
}
