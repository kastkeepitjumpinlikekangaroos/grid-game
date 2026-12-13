package com.gridgame.common.model

import com.gridgame.common.WorldRegistry

/**
 * A pet (design/mmo.md, *Pets*): a small creature bought at a town's shop that follows whoever bought it about
 * the MMO's world. Nothing to the game: it strikes nothing, nothing strikes it, it stands on no cell. It is
 * there to be seen, and each client works out where it walks from where its owner walks (client/render
 * `PetFollow`).
 *
 * @param id    its number on the wire (a GOLD ADOPT's and a PETS' [39], each place of a PETS' [61-63]) and in the
 *              catalogs (`pet.<id>.name`); from 1, nothing being 0
 * @param key   what the code and the art call it (its row of `sprites/pets.png`, by `sprites/pets.json`)
 * @param name  what it is called, in English (the catalogs have the rest)
 * @param town  the zone whose town's shop sells it (WorldRegistry.MmoZones)
 * @param gait  how it goes along ([[Pet.Trot]], [[Pet.Hop]], [[Pet.Waddle]], [[Pet.Float]], [[Pet.Flutter]])
 * @param desc  what its row on a shop's card says of it
 */
final case class PetDef(id: Byte, key: String, name: String, town: String, gait: Int, desc: String)

/**
 * The pets of the MMO's world (design/mmo.md, *Pets*; the owner's ask, 2026-12-09: "In MMO mode in the shop we
 * want players to be able to buy pets which follow them around ... The pets should be cute to make players want
 * to have a collection of them following. They can have up to 3 pets at a time"). The rules both ends keep:
 * which pets there are, which town's shop sells each, what one costs and how many follow anyone at once. The
 * server holds a player to them (server/game `Pets`), the client offers only what they allow (client/game `Pets`,
 * render `QuestPanel`'s pet card).
 *
 * **Each town's shop sells its own** (my call: a collection is gathered by travelling, and someone followed by a
 * pet of a far town has been there), one of the fourteen, the creature of its land. **Up to three follow anyone at
 * once** ([[MostAtOnce]], the owner's number), each in a place of their own (0 to 2) that both ends name it by;
 * the same pet twice is allowed (three corgis is a collection too). **Kept through a death, a gate and a door**;
 * gone with the world when its owner leaves it, as their gold is (the owner's: "if the player leaves MMO mode the
 * pet can disappear for now").
 */
object Pet {
  /** How many follow anyone at once: the owner's number. */
  final val MostAtOnce = 3

  /** What a pet costs, in gold, at every town's shop (my call): a quest's pay or two (80 to 870, most of them 150
    * to 500), dearer than any item and a quarter of a hireling's hour, so the first is had after an errand or two
    * and three are something to show. */
  final val Price = 500

  // How a pet goes along: what the client's follow and its picture's bob are made of
  /** Trots, a quick small bounce a stride: a pup, a kit, a kitten. */
  final val Trot = 0
  /** Hops, a high arc a hop and a moment on the ground between: a frog. */
  final val Hop = 1
  /** Waddles, leaning from side to side a step: a penguin, a turtle. */
  final val Waddle = 2
  /** Floats a little off the ground, bobbing, never touching it: a ghost, a cloud, a drone. */
  final val Float = 3
  /** Flutters at a head's height, wings beating: an owlet, a dragonling. */
  final val Flutter = 4

  /** Every pet, in id order: the hub's first, then the nine in the world's order, then each zone added since. */
  val all: IndexedSeq[PetDef] = IndexedSeq(
    PetDef(1, "corgi", "Corgi Pup", "citadel", Trot,
      "Short legs, a big heart and a tail that never stops."),
    PetDef(2, "penguin", "Penguin Chick", "tundra", Waddle,
      "A ball of grey fluff that waddles after you through the snow."),
    PetDef(3, "hedgehog", "Hedgehog", "wildwood", Trot,
      "Prickly outside, soft inside. Snuffles at everything."),
    PetDef(4, "turtle", "Sea Turtle", "archipelago", Waddle,
      "A hatchling still looking for the sea. Slow, but never far behind."),
    PetDef(5, "ghost", "Ghostling", "necropolis", Float,
      "A very small ghost who would rather haunt you than anyone."),
    PetDef(6, "bot", "Beep", "colony", Float,
      "A little drone that beeps when it is happy, which is always."),
    PetDef(7, "dragon", "Dragonling", "cinderlands", Flutter,
      "A dragon no bigger than a cat. Its sneezes are sparks."),
    PetDef(8, "fennec", "Fennec Fox", "dunes", Trot,
      "Ears bigger than its head, and it hears everything."),
    PetDef(9, "owlet", "Owlet", "acropolis", Flutter,
      "A wise little owl, or so it would have you think."),
    PetDef(10, "kitten", "Black Kitten", "hollow", Trot,
      "Lucky for whoever it follows. Probably."),
    PetDef(11, "frog", "Tree Frog", "tangle", Hop,
      "Bright as a jewel, it hops after you from leaf to leaf."),
    PetDef(12, "lamb", "Cloud Lamb", "aerie", Float,
      "A lamb of the high meadows, as soft as the clouds it grazes on."),
    PetDef(13, "red_panda", "Red Panda", "shogunate", Trot,
      "A ringed tail, a white mask, and curious about everything."),
    PetDef(14, "axolotl", "Axolotl", "metropolis", Waddle,
      "Pink, smiling, and glowing a little under the neon."),
    PetDef(15, "inkling", "Inkling", "arcanum", Hop,
      "A drop of ink that got out of the Spilt Inkwell and won't go back in."),
    PetDef(16, "balloon_pup", "Balloon Pup", "carnival", Float,
      "Twisted from a balloon by a Ringside clown, it came alive with a squeak."),
    PetDef(17, "pebble", "Pebble", "ironpeaks", Waddle,
      "A chip off the Sleeping Giant's thumb that woke up and wanted a walk."),
    PetDef(18, "seahorse", "Seahorse", "reef", Float,
      "A seahorse foal that never noticed the sea went out. It swims through the air."))

  /** The pet with this id; null for none (0) or an id a client made up. */
  def get(id: Byte): PetDef = {
    val i = id - 1
    if (i >= 0 && i < all.size) all(i) else null
  }

  /** Is `id` a pet's? */
  def isPet(id: Byte): Boolean = get(id) != null

  /** The pet the shop of `zone`'s town sells, whether `zone` is the town's or its shop's ("citadel", "citadel_shop");
    * null for a zone with no town of its own. */
  def soldIn(zone: String): PetDef = {
    if (zone == null) return null
    val town = WorldRegistry.mmoTownOf(zone)
    var i = 0
    while (i < all.size) {
      if (all(i).town == town) return all(i)
      i += 1
    }
    null
  }

  /** The pet the shop `keeper` keeps sells; null for anyone who keeps no shop. */
  def soldBy(keeper: NpcDef): PetDef = if (keeper == null || !keeper.keepsShop) null else soldIn(keeper.zone)

  /** Is `place` one of a player's places for a pet (0 to MostAtOnce - 1)? */
  def isPlace(place: Int): Boolean = place >= 0 && place < MostAtOnce

  /** No pets: every place empty. */
  def none: Array[Byte] = new Array[Byte](MostAtOnce)

  /** How many of `places` (a pet's id a place, 0 for an empty one) have a pet in them. */
  def count(places: Array[Byte]): Int = {
    if (places == null) return 0
    var n = 0
    var i = 0
    while (i < places.length) { if (places(i) != 0) n += 1; i += 1 }
    n
  }

  /** The first empty place of `places`, or -1 with every one taken. */
  def freePlace(places: Array[Byte]): Int = {
    if (places == null) return 0
    var i = 0
    while (i < Math.min(places.length, MostAtOnce)) { if (places(i) == 0) return i; i += 1 }
    -1
  }

  /** `places` made good: MostAtOnce of them, each a pet's id or 0 (an id that is no pet's, from a client or a link
    * that made it up, empty). A new array. */
  def cleaned(places: Seq[Byte]): Array[Byte] = {
    val out = none
    var i = 0
    while (i < MostAtOnce && places != null && i < places.size) {
      val p = places(i)
      if (isPet(p)) out(i) = p
      i += 1
    }
    out
  }

  /** Three places as the wire carries them, one byte each from the high: [61], [62], [63] of a GOLD PETS. */
  def pack(places: Array[Byte]): Int = {
    if (places == null) return 0
    def at(i: Int): Int = if (i < places.length) places(i) & 0xFF else 0
    (at(0) << 16) | (at(1) << 8) | at(2)
  }

  /** The place `place` of three packed by [[pack]]. */
  def placeIn(packed: Int, place: Int): Byte =
    if (!isPlace(place)) 0 else ((packed >>> ((MostAtOnce - 1 - place) * 8)) & 0xFF).toByte

  /** Three places packed by [[pack]], back in a new array, made good as [[cleaned]] makes them. */
  def unpack(packed: Int): Array[Byte] = {
    val out = none
    var i = 0
    while (i < MostAtOnce) { val p = placeIn(packed, i); if (isPet(p)) out(i) = p; i += 1 }
    out
  }
}
