package com.gridgame.server.bots

import com.gridgame.common.protocol.AuthRules

/**
 * Names for the world's own bots (WorldBots): the names players give themselves, so that nothing
 * over a bot's head says it is one. Each is a name an account could have (AuthRules.isValidUsername:
 * letters, digits, `_` and `-`, twenty at the most), made the ways players make theirs: a name alone,
 * a name and a number, two words run together or joined, a handle in lower case, a title, now and
 * then a flourish. The words are plain and fit a fantasy game: nobody's real name, nothing rude
 * whichever two of them meet.
 */
private[server] object WorldBotNames {
  private val Given = Array(
    "Mira", "Kestrel", "Thorne", "Pip", "Bramble", "Nyx", "Juno", "Ash", "Rook", "Wren", "Finn", "Sage",
    "Ivy", "Rowan", "Kai", "Zed", "Lux", "Ezra", "Milo", "Luna", "Iris", "Hugo", "Otto", "Ada", "Theo",
    "Remy", "Jasper", "Hazel", "Clove", "Basil", "Tansy", "Corvin", "Dax", "Vex", "Zara", "Orin", "Talia",
    "Bryn", "Cass", "Elio", "Gus", "Hollis", "Ines", "Jory", "Kip", "Lyra", "Mags", "Nell", "Ozzy", "Pax",
    "Quill", "Rhea", "Sol", "Tobin", "Vale", "Wade", "Yuri", "Zeke", "Bo", "Cy", "Dee", "Fen", "Gil",
    "Hob", "Jax", "Kit", "Lark", "Moss", "Ned", "Oona", "Perrin", "Skye", "Tam", "Ulric", "Vesna",
    "Willow", "Xander", "Yara", "Bjorn", "Calla", "Dorian", "Elowen", "Faye", "Garrick", "Hester", "Isolde",
    "Kael", "Lorcan", "Merrin", "Niamh", "Osric", "Petra", "Ronan", "Signe", "Torin", "Una", "Brannoc")

  private val Adjective = Array(
    "Silver", "Iron", "Shadow", "Night", "Frost", "Storm", "Lucky", "Lazy", "Grumpy", "Swift", "Silent",
    "Crimson", "Golden", "Wild", "Little", "Big", "Old", "Mad", "Sleepy", "Brave", "Dark", "Bright", "Rusty",
    "Mossy", "Salty", "Quiet", "Happy", "Tiny", "Mighty", "Hidden", "Lost", "Feral", "Cosmic", "Lunar",
    "Solar", "Ashen", "Pale", "Bold", "Sly", "Grim", "Jolly", "Rogue", "Stone", "Ember", "Misty", "Wandering",
    "Crooked", "Copper", "Velvet", "Hollow", "Thunder", "Burnt", "Clumsy", "Noble", "Restless")

  private val Noun = Array(
    "Fox", "Wolf", "Owl", "Raven", "Badger", "Toad", "Bear", "Hawk", "Moth", "Otter", "Viper", "Blade",
    "Arrow", "Knight", "Rogue", "Mage", "Druid", "Bard", "Ghost", "Spark", "Ember", "Thorn", "Pebble",
    "Biscuit", "Noodle", "Pickle", "Muffin", "Goblin", "Wizard", "Hunter", "Ranger", "Pirate", "Dragon",
    "Phoenix", "Golem", "Kraken", "Comet", "Moon", "Shade", "Reaper", "Wanderer", "Sparrow", "Lynx", "Stag",
    "Crow", "Beetle", "Lantern", "Kettle", "Acorn", "Gremlin", "Paladin", "Warden", "Squire", "Nomad",
    "Hermit", "Tinker", "Brigand", "Sprout", "Turnip", "Dumpling")

  private val Handle = Array(
    "frostbyte", "mossytoad", "nightowl", "lilpumpkin", "sneakyfox", "toastwizard", "voidwalker", "bonkers",
    "pixelknight", "duskrunner", "grumbleweed", "noodlearm", "sirsnacks", "teacup", "zigzag", "sunflower",
    "crowbar", "moonpie", "quackers", "spudlord", "wafflez", "glimmer", "skipper", "mudpuddle", "ziggy",
    "pebbles", "fizzbang", "hotsauce", "bigsleepy", "cobblestone", "beanbag", "kitsune", "dragonfly")

  private val Title = Array("Sir", "Lady", "Lord", "Dr", "Captain", "The", "Old", "Big", "Lil", "King", "Queen")

  /**
   * A name drawn with `random`, none of `taken` (the names of everyone in the zone, its players among
   * them): a few tries, then a name with a number after it, which the numbers make sure of.
   */
  def next(random: java.util.Random, taken: String => Boolean): String = {
    var tries = 0
    while (tries < 12) {
      val name = draw(random)
      if (AuthRules.isValidUsername(name) && !taken(name)) return name
      tries += 1
    }
    var n = 0
    while (n < 1000) {
      val name = trim(Given(random.nextInt(Given.length)) + (100 + random.nextInt(9900)))
      if (!taken(name)) return name
      n += 1
    }
    "Wanderer" + random.nextInt(100000)
  }

  private def pick(random: java.util.Random, words: Array[String]): String = words(random.nextInt(words.length))

  private def number(random: java.util.Random): String = random.nextInt(10) match {
    case 0 | 1 => (random.nextInt(9) + 1).toString
    case 2 | 3 | 4 => (random.nextInt(90) + 10).toString
    case 5 | 6 => (random.nextInt(900) + 100).toString
    case 7 => (1985 + random.nextInt(25)).toString
    case 8 => (random.nextInt(9) + 1).toString * 2
    case _ => "x" + (random.nextInt(9) + 1)
  }

  private def draw(random: java.util.Random): String = trim(random.nextInt(20) match {
    case 0 | 1 | 2 => pick(random, Given)
    case 3 | 4 | 5 => pick(random, Given) + number(random)
    case 6 | 7 | 8 => pick(random, Adjective) + pick(random, Noun)
    case 9 => pick(random, Adjective) + pick(random, Noun) + number(random)
    case 10 | 11 => (pick(random, Adjective) + "_" + pick(random, Noun)).toLowerCase
    case 12 | 13 => pick(random, Handle)
    case 14 => pick(random, Handle) + number(random)
    case 15 => pick(random, Title) + "_" + pick(random, Given)
    case 16 => pick(random, Given) + "_the_" + pick(random, Adjective)
    case 17 => pick(random, Given).toLowerCase + "_" + pick(random, Noun).toLowerCase
    case 18 => "xX" + pick(random, Noun) + "Xx"
    case _ => pick(random, Noun) + pick(random, Given)
  })

  private def trim(name: String): String = if (name.length <= AuthRules.MaxUsernameLength) name else name.take(AuthRules.MaxUsernameLength)
}
