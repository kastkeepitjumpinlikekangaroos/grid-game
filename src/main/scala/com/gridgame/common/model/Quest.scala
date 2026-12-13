package com.gridgame.common.model

/**
 * A quest of the MMO's world (design/mmo.md, *Quests*): something one of its people asks of a
 * player, taken from them where they stand, done out in the world. Of two kinds:
 *
 *  - **to kill** `count` of one of the zone's mobs, which lives in one of its lands, and come back to
 *    its giver, who takes it in;
 *  - **an escort** (`to` says where: design/mmo.md, *Escorts*): its giver is a traveller a long way
 *    from home, who walks with whoever takes it ([[Escort]]) until they are brought into the town of
 *    the zone `to`, and it is done there and then; if they fall on the way, it has failed. It has no
 *    mob, and one of it to do (`count` 1: its progress in a log is [[Escort.With]] while it is under
 *    way). One player in the world takes each at a time.
 *
 * What its giver says is here in English, as a character's description is; the client's catalogs
 * have it in each language (`quest.<id>.title` and the rest: client/i18n `I18n`).
 *
 * @param id       its number on the wire (a QUEST's byte, read unsigned: 0 to [[QuestDef.MostIds]] - 1), in a quest
 *                 log and in the catalogs
 * @param giver    who gives it, and whom it is handed in to (an escort's: whom it takes home)
 * @param mob      the mob to kill (a mob's character: `CharacterDef.isMob`); null for an escort
 * @param count    how many of it; 1 for an escort
 * @param offer    what the giver says to someone who hasn't taken it
 * @param underway ...to someone who has, and isn't done; null for an escort, whose giver walks with
 *                 whoever has it and stands nowhere to be talked to
 * @param ready    ...to someone who has killed them all and come back (an escort's: as they are
 *                 brought home)
 * @param thanks   ...to someone who handed it in before; null for an escort, who is home and gone
 * @param to       an escort's: the zone whose ground its giver is of, and whose town they are taken to
 *                 (WorldRegistry.MmoZones); null for a quest to kill
 */
final case class QuestDef(id: Int, title: String, giver: NpcDef, mob: CharacterId, count: Int,
                          offer: String, underway: String, ready: String, thanks: String, to: String = null) {
  /** The zone it is given in: where its mob lives, or where an escort's giver waits to be taken home. */
  def zone: String = giver.zone

  /** Is it an escort, to see its giver home, rather than a quest to kill? */
  def isEscort: Boolean = to != null

  /** What is to be killed; null for an escort. */
  def target: CharacterDef = if (mob == null) null else CharacterDef.get(mob)

  /** The gold it pays as it is done: more the more it asks for and the harder its mob is to kill
    * ([[Gold.paidFor]]), or for an escort the more gates there are between its giver and home
    * ([[Gold.paidForEscort]]; design/mmo.md, *Gold*). Worked out once: the HUD asks every frame. */
  val reward: Int = if (isEscort) Gold.paidForEscort(giver.zone, to) else Gold.paidFor(mob, count)
}

object QuestDef {
  import CharacterId._

  private def giver(key: String): NpcDef = NpcDef.named(key)

  /**
   * Every quest, in id order: one for each mob of the world (each of a zone's five lands has a mob of
   * its own: design/mmo.md, *Mobs*), each its own giver's ([[NpcDef.all]], whose ids these follow),
   * saying which land it lives in. The first nine are for the zones' first mobs; then each zone's
   * other four. How many to kill is by how many of it its land holds: most of them (two thirds and
   * more), so a quest is a walk round that land, and never more than the zone has of that mob at
   * once (WorldMapsTest), so it waits on nothing coming back. So the ones that run, four and five to
   * a camp and dead to a blow or two, are asked for by the dozen, and the ones that lumber, a fight
   * each in twos and threes, by the handful; a big land's quest is long and a small one's short.
   * Then the nine escorts, one for each zone's traveller (ids 45 on, as their givers'), each to the
   * zone whose ground its traveller is of: a zone sends one and takes one in. Then each zone added
   * since, its quests as its people are (the Hollow's five, 54 to 58). The fourteen's quests have their givers' ids (0
   * to 83); a zone added after the shopkeepers and barkeeps (NpcDef ids 84 to 111, who give none) has its people from
   * 112 and its quests from 84, in its givers' order (QuestTest), each the next free.
   */
  val all: Seq[QuestDef] = Seq(
    QuestDef(0, "Rats in the Orchards", giver("aldric"), GiantRat, 50,
      offer = "The orchards beyond the walls are overrun. Giant rats, big as hounds, and they have a taste for our apples. " +
        "Take the road out past the trail and thin them out for me.",
      underway = "The rats nest out in the orchards, past the trail. Come back when you have thinned them out.",
      ready = "The farmers will sleep tonight. You have the thanks of the Watch.",
      thanks = "The orchards are quiet, thanks to you."),
    QuestDef(1, "Tusks in the Downs", giver("rowan"), WildBoar, 40,
      offer = "The boars have gone mad this season. They charge anything that walks the downs, and they have torn up half the old wood. " +
        "Cull them before they drive everything else out.",
      underway = "You will hear the boars before you see them, out on the downs past the trail. Keep at it.",
      ready = "That is a cull to be proud of. The wood can mend now.",
      thanks = "The downs are peaceful again. Walk them while it lasts."),
    QuestDef(2, "The White Hunters", giver("bjorn"), Yeti, 25,
      offer = "Yetis. They came down into the taiga when the cold deepened, and no trapper has come back from the pines since. " +
        "One blow from those fists is most of a life, so keep moving. Bring them down.",
      underway = "The yetis keep to the taiga, among the pines beyond the trail. Do not stand still near one.",
      ready = "You are still standing, and they are not. The north owes you a drink.",
      thanks = "The trappers are back in the pines. Good hunting."),
    QuestDef(3, "Claws on the Strand", giver("marlo"), ReefCrab, 25,
      offer = "Reef crabs, the size of a rowing boat. They have taken the strand and nobody can land a catch. " +
        "They are slow, but do not let one close its claw on you. Clear the strand.",
      underway = "The crabs sit on the strand past the trail. Slow going, I know.",
      ready = "The boats can land again. You have a berth here whenever you want one.",
      thanks = "The strand is ours again. Fair winds."),
    QuestDef(4, "The Restless Dead", giver("mort"), Shambler, 22,
      offer = "I bury them and they get up again. The shamblers wander the cypress walks and maul whoever they catch. " +
        "Put them back in the ground for me, and I will see that they stay there.",
      underway = "The shamblers walk under the cypresses, past the trail. They are slow. Do not let that fool you.",
      ready = "Back in the ground, every one. I will fetch my shovel.",
      thanks = "Quiet graves. That is all I ever wanted."),
    QuestDef(5, "Scrap Run", giver("kessa"), ScrapDrone, 32,
      offer = "Half our survey drones have slipped their orders and gone feral out in the salvage fields. They zap anything that moves. " +
        "Knock them out of the air and I can salvage what is left.",
      underway = "The drones hunt in packs over the salvage fields, out past the trail. They are quick, so pick your ground.",
      ready = "That is a hold full of salvage. The colony runs another month on that.",
      thanks = "The salvage crews are still hauling in what you left. Nice work."),
    QuestDef(6, "Cooling the Slag", giver("varga"), MagmaBrute, 20,
      offer = "The slag has started walking. Magma brutes, coming down out of the basalt stands toward my forge. " +
        "Their fists leave a burn that keeps on burning. Break them before they get here.",
      underway = "The brutes walk among the basalt stands, past the trail. Mind the burn.",
      ready = "Cold slag makes good iron. I will put it to use.",
      thanks = "The forge burns steady. My thanks again."),
    QuestDef(7, "Jackals on the Road", giver("zahir"), Jackal, 60,
      offer = "No caravan has crossed the sands in a week. The jackals hunt in packs now, and they have a taste for my camels. " +
        "Hunt them down and the road is open again.",
      underway = "The packs roam the sand sea beyond the trail. Where there is one there are five.",
      ready = "The road is open. The caravans leave at dawn, thanks to you.",
      thanks = "The caravans are moving. May your road be short."),
    QuestDef(8, "Statues That Walk", giver("thalia"), MarbleColossus, 20,
      offer = "The old statues have woken, and they do not know us. A marble colossus strikes like a falling temple. " +
        "Nothing in the world is slower, so do not be where its fist lands. Lay them to rest.",
      underway = "The colossi stand among the olive groves past the trail. Patience, and quick feet.",
      ready = "They sleep again. The oracle will remember your name.",
      thanks = "The marble is still. Go with our blessing."),

    // ── The Citadel: the fields round its walls, its pastures, its heath, its woodlots ──
    QuestDef(9, "Straw Men", giver("hollis"), Scarecrow, 8,
      offer = "The scarecrows in the fields round the walls have climbed down off their poles, and they flail at anyone who comes to bring the harvest in. " +
        "They are slow, but one swing will lay you flat. Knock them down for me.",
      underway = "The scarecrows walk the fields just outside the walls. Mind that swing.",
      ready = "Straw and sticks again, every one. The harvest can come in.",
      thanks = "The fields are full of reapers again. The proper kind."),
    QuestDef(10, "A Gaggle Too Many", giver("elsie"), Goose, 35,
      offer = "My geese have gone wild out here in the pastures, and big as they are now, they chase off the shepherds and the sheep. " +
        "I cannot bring them home. Drive them off for good.",
      underway = "They flock all over the pastures around us. Watch out, they peck harder than they look.",
      ready = "Quiet at last! The sheep can graze again.",
      thanks = "Not a honk on the whole hillside. Thank you again."),
    QuestDef(11, "Ogres on the Heath", giver("edric"), Ogre, 15,
      offer = "I rode out to rid the heath of its ogres, and found far more of them than one knight can fell. " +
        "Each one hits like a falling tree, so keep your feet moving. Will you share the glory?",
      underway = "The ogres keep to the heath, among the gorse and the stones. Strike, and step away.",
      ready = "A fine day's work. I shall tell the tale in every hall I visit.",
      thanks = "The heath is safe for travellers. You have a knight's thanks."),
    QuestDef(12, "Badger Holes", giver("hew"), Badger, 18,
      offer = "Badgers, grown big and mean, have dug up the woodlots so badly that the trees are falling on their own. " +
        "They go for my ankles every time I swing the axe. Clear them out.",
      underway = "They dig in among the stumps of the woodlots. Keep moving, they are quicker than they look.",
      ready = "I can hear myself chop again. That is a good sound.",
      thanks = "The woodlots are quiet. Come back for firewood any time."),

    // ── The Wildwood: the glades round its village, its old wood, its lakes, its mire ──
    QuestDef(13, "Spores in the Glades", giver("briony"), Sporeling, 25,
      offer = "Something has gone wrong in the glades round the village. The mushrooms have stood up and walked, and they spit spores that sicken whoever breathes them. " +
        "Clear the glades before it spreads.",
      underway = "The sporelings creep through the glades just outside the village. Do not stand in their spores.",
      ready = "The air is clean again. I can go back to gathering my herbs.",
      thanks = "The glades are green and quiet. Mind your step anyway."),
    QuestDef(14, "The Stags Run Wild", giver("corwin"), Stag, 15,
      offer = "The stags of the old wood have gone mad with the rut, and they charge anything that moves under the trees. " +
        "I cannot keep the paths open. Thin the herd before someone is gored.",
      underway = "The stags roam the old wood around us. Mind the antlers.",
      ready = "The herd is thinner and the paths are safe. The wood thanks you.",
      thanks = "The old wood is calm. Walk it with care."),
    QuestDef(15, "Snapping Shallows", giver("pike"), SnappingTurtle, 18,
      offer = "Snapping turtles the size of a cart have taken the shallows of the lakes. They have bitten through every net I own, and very nearly through my leg. " +
        "They are slow on land. Show them the way out.",
      underway = "The turtles bask along the lake shores around us. Do not let one get its jaws on you.",
      ready = "My nets will last a season now. You are welcome in my boat.",
      thanks = "The shallows are mine again. The fish are biting, and nothing else."),
    QuestDef(16, "Toads of the Mire", giver("morwen"), GiantToad, 12,
      offer = "My toads have grown too big for my cauldron, and too big for the mire. One swat from a toad that size knocks the wind out of you and slows you besides. " +
        "Put them out of their misery, and mine.",
      underway = "The toads squat in the mire, among the reeds around us. Keep out of their reach.",
      ready = "Hmph. That will do. The mire is mine again.",
      thanks = "Come back if you need a curse lifted. Or one laid."),

    // ── The Tundra: the snowfields round its town, its ice fields, its crags, its hot springs ──
    QuestDef(17, "Snowmen on the March", giver("ingrid"), Snowman, 18,
      offer = "The children built snowmen on the snowfields round the town, and the cold breathed life into them. Now they hurl blocks of ice at anyone who comes near. " +
        "Bring them down before they come to the door.",
      underway = "The snowmen stand out on the snowfields just beyond the houses. Keep moving and their ice will miss you.",
      ready = "The children may build again, but I will watch them this time.",
      thanks = "The snowfields are still. The cold is only cold again."),
    QuestDef(18, "Penguin Trouble", giver("olaf"), Penguin, 45,
      offer = "The penguins out on the ice fields have taken every fishing hole I cut, and they peck at anyone who comes near one. " +
        "There are hundreds of them. Well, dozens. Clear me some room.",
      underway = "The penguins crowd the ice fields around us. They are small, but they come in flocks.",
      ready = "My holes are my own again. Fish for supper!",
      thanks = "Not a peck all day. Thank you, friend."),
    QuestDef(19, "Rams on the Ridge", giver("sigrun"), CragRam, 15,
      offer = "The crag rams butt anyone who climbs into the crags clean off the ledges. " +
        "I cannot lead a soul through the high paths until they are dealt with. Clear the way.",
      underway = "The rams leap about the crags around us. Do not let them get a run at you.",
      ready = "The ledges are safe. I will have climbers through by morning.",
      thanks = "The high paths are open. Climb them well."),
    QuestDef(20, "Monkey Business", giver("yuki"), SnowMonkey, 24,
      offer = "The snow monkeys have taken over the hot springs, and they pelt anyone who comes to bathe with snowballs packed hard as stone. " +
        "There is no rest in a bath with ice in your ear. Drive them out.",
      underway = "The monkeys keep to the hot springs around us. Their snowballs will slow you, so get in close.",
      ready = "The springs are steaming and quiet. Will you take a bath?",
      thanks = "The springs are peaceful again. Rest your bones here any time."),

    // ── The Archipelago: the grass dunes nearest its town, its jungle, its coves, its tide flats ──
    QuestDef(21, "Lizards in the Dunes", giver("tobias"), MonitorLizard, 18,
      offer = "The monitor lizards on the grass dunes have grown bold, and their bite carries a poison that lingers for hours. " +
        "They have chased off every trapper I sent. Bring them down and the trade can start again.",
      underway = "The lizards bask on the grass dunes, out past the trail. Mind the poison.",
      ready = "Fine hides, every one. The market will be busy tomorrow.",
      thanks = "Trade is good, thanks to you."),
    QuestDef(22, "Shadows in the Jungle", giver("quill"), Panther, 24,
      offer = "Fascinating creatures, the jungle panthers. Quite fascinating. Unfortunately they have chased off my porters and eaten my notes, and now they are eyeing me. " +
        "Do thin them out before they finish the set.",
      underway = "The panthers stalk the jungle all around us. They are fast, so keep your back to something.",
      ready = "Splendid! I can finish my study in peace. A shorter study than I planned.",
      thanks = "My notes are coming along nicely. Thank you again."),
    QuestDef(23, "Seals in the Coves", giver("jan"), BullSeal, 10,
      offer = "Keep your voice down. The bull seals have taken the coves where I land my, er, cargo, and one of them bites like a bear trap. " +
        "Clear the coves and nobody needs to ask what I keep there.",
      underway = "The seals lie up in the coves, along the rocks around us. Slow, but do not stand in front of one.",
      ready = "The coves are clear. You never saw me, and I never saw you.",
      thanks = "Business is good. You were never here."),
    QuestDef(24, "Spitters on the Flats", giver("pip"), Mudskipper, 40,
      offer = "I dig the tide flats for clams, or I did, until the mudskippers came. They spit water hard enough to knock you flat, and there are dozens of them. " +
        "Chase them back into the sea.",
      underway = "The mudskippers hop all over the tide flats around us. Close in fast, they spit from a distance.",
      ready = "Clams for everyone! The flats are mine again.",
      thanks = "The flats are quiet, apart from the gulls."),

    // ── The Necropolis: the burial fields round its gates, its dead wood, its fen, its broken town ──
    QuestDef(25, "Bones in the Barrows", giver("anselm"), Skeleton, 18,
      offer = "The dead of the burial fields will not lie still. Skeletons claw their way out of the barrows every night, and they come at the living with whatever is left of their hands. " +
        "Lay them to rest.",
      underway = "The skeletons walk the burial fields just past the gates. Strike quickly, they are not slow.",
      ready = "May they rest this time. I will say the words over them.",
      thanks = "The barrows are quiet. Blessings on you."),
    QuestDef(26, "Wings in the Dead Wood", giver("hester"), GiantBat, 35,
      offer = "The giant bats roost in the dead wood by the hundred, and at dusk they come down on anyone under the branches. " +
        "I hunt them for a living, but there are too many even for me. Help me thin them.",
      underway = "The bats swarm through the dead wood around us. Keep your guard up.",
      ready = "That is a good night's hunting. The wood will be quieter for a while.",
      thanks = "Quiet branches. Nothing better."),
    QuestDef(27, "Lights in the Fen", giver("elspeth"), Wisp, 35,
      offer = "I followed a light into the fen one night, long ago, and never found my way out. The wisps still lead travellers to their deaths, and their light burns. " +
        "Put them out, so no one else ends like me.",
      underway = "The wisps drift over the fen around us. They strike from a distance, so close in fast.",
      ready = "The fen is dark again. Thank you. I think I can rest now.",
      thanks = "It is quiet here now. Go safely."),
    QuestDef(28, "Stone Wings", giver("roland"), Gargoyle, 6,
      offer = "I swore to guard the old town, and I have kept my oath past death. But the gargoyles have come down off its roofs, and stone does not fall to an old knight's sword. " +
        "Help me break them.",
      underway = "The gargoyles crouch among the broken houses of the old town. Strike hard, and step clear.",
      ready = "Rubble, every one. My watch goes on, but lighter.",
      thanks = "The old town is guarded. Go in peace."),

    // ── The Colony: the dust plain round it, its canyons, its scrub, its crystal flats ──
    QuestDef(29, "Worms Under the Plain", giver("okoro"), Dustworm, 12,
      offer = "Dustworms. They burrow under the plain round the colony and come up under anything that moves, and they have already swallowed two rovers. " +
        "They are slow above ground. Put them down.",
      underway = "The worms surface all over the dust plain, just outside the colony. Keep moving.",
      ready = "No more rovers swallowed. The plain is open again.",
      thanks = "Patrols report the plain is quiet. Good work."),
    QuestDef(30, "Rogue Drills", giver("tamsin"), DrillBot, 20,
      offer = "My drill bots have gone rogue in the canyons. They ignore every shutdown order and they smash anything that gets close. " +
        "I need them stopped before they drill through the canyon walls.",
      underway = "The drill bots grind through the canyons around us. Heavy hitters, so keep your distance.",
      ready = "All offline. I can salvage the parts and start again.",
      thanks = "The canyons are quiet. Mining starts again tomorrow."),
    QuestDef(31, "Stalkers in the Scrub", giver("rook"), ScrubStalker, 24,
      offer = "Scrub stalkers. They hide in the brush and pounce on anyone who walks the scrub. I have lost two patrols to them. " +
        "Hunt them down before they find their way to the colony.",
      underway = "The stalkers hide in the scrub around us. They are fast, so watch every bush.",
      ready = "Good hunting. The patrols can go out again.",
      thanks = "The scrub is safe to walk. For now."),
    QuestDef(32, "Living Crystal", giver("lin"), Shardling, 18,
      offer = "The crystal flats are growing creatures, which I would find thrilling if they did not fling shards at my head. " +
        "I need samples, and I need them to hold still. Break them for me.",
      underway = "The shardlings glitter all over the crystal flats around us. Close in, they throw their shards from afar.",
      ready = "Perfect samples! This will make a fine paper.",
      thanks = "My research is going well. Thank you again."),

    // ── The Cinderlands: the burnt forest round its town, its glass flats, its lava fields, its ash dunes ──
    QuestDef(33, "Hounds of the Forge", giver("drogan"), AshHound, 25,
      offer = "The forge's guard dogs ran into the burnt forest when the fire came, and what came out were ash hounds. " +
        "Their bite burns, and they hunt in packs right outside the town. Put them down.",
      underway = "The hounds run through the burnt forest just past the town. Mind the burn.",
      ready = "A grim job, well done. The Ashguard owes you.",
      thanks = "The burnt forest is quiet. Stay sharp anyway."),
    QuestDef(34, "Glass Horns", giver("sabine"), Glasshorn, 15,
      offer = "I make the finest glass in the Cinderlands from the flats out here, but the glasshorns have taken them. " +
        "One blow from those beasts shatters anything. Break them before they break me.",
      underway = "The glasshorns wander the glass flats around us. Slow, but they hit like a landslide.",
      ready = "Wonderful. And their horns make lovely glass, you know.",
      thanks = "The flats are mine to work again. Thank you."),
    QuestDef(35, "Fire Underfoot", giver("pyrrha"), Salamander, 20,
      offer = "I walk the lava fields to read the fires, but the salamanders have grown bold. They bite with flame, and they are quick across the hot rock. " +
        "Clear them off, and I can read the fires in peace.",
      underway = "The salamanders dart over the lava fields around us. Their bite burns, so keep moving.",
      ready = "The fires speak clearly again. They say you did well.",
      thanks = "The fires are calm. So am I."),
    QuestDef(36, "Imps in the Ash", giver("zoltan"), CinderImp, 50,
      offer = "A small mistake in a summoning circle, nothing more. Fifty or sixty cinder imps, give or take, now loose in the ash dunes and throwing embers at anyone who passes. " +
        "Send them back where they came from. Quietly.",
      underway = "The imps flit about the ash dunes around us. They throw embers from afar, so close in.",
      ready = "Marvellous. Nobody needs to know about any of this, do they?",
      thanks = "My circle is mended. Mostly."),

    // ── The Dunes: the lost city round its town, its mesas, its oases, its boneyard ──
    QuestDef(37, "Tomb Scarabs", giver("nefret"), Scarab, 35,
      offer = "The scarabs have woken in the lost city round us, swarming out of every tomb we open. " +
        "Their bite is small, but there are hundreds of them. Sweep them back into the dark.",
      underway = "The scarabs swarm through the ruins of the lost city, just past the walls. Keep moving.",
      ready = "The tombs are still. The scholars can go back to their work.",
      thanks = "The lost city sleeps again. As it should."),
    QuestDef(38, "Prickly Neighbours", giver("wiley"), Saguaro, 10,
      offer = "Forty years I have prospected these mesas, and I never saw a cactus walk until this spring. Now they walk, and they hit like a mule kicks. " +
        "I have powder for blasting rock, not cactus. Your turn.",
      underway = "The cacti lumber about the mesas around us. Stay out of reach of those arms.",
      ready = "Ha! Firewood for a year. Thank you kindly.",
      thanks = "The mesas are quiet. Back to digging."),
    QuestDef(39, "Hippos at the Water", giver("azhar"), Hippo, 10,
      offer = "I have kept these oases for a thousand years, and never seen beasts so fat or so foul-tempered. " +
        "The hippos wallow in the water and bite anyone who comes to drink. Drive them off.",
      underway = "The hippos wallow at the oases around us. Slow on land, but one bite can end you.",
      ready = "The water runs clear and the caravans may drink. My thanks, mortal.",
      thanks = "The oases are calm. Drink deep."),
    QuestDef(40, "Vultures Circling", giver("sekhem"), Vulture, 18,
      offer = "Every bone in this yard is in my keeping, and the vultures pick at them and peck at anyone who comes near. " +
        "Drive them from the sky, so the dead may rest.",
      underway = "The vultures circle over the boneyard around us. They are quick, so strike when they come down.",
      ready = "The bones lie undisturbed. You have done the dead a service.",
      thanks = "The boneyard is quiet. Walk softly."),

    // ── The Acropolis: the meadows round its city, its cypress hills, its fallen temples, its terraces ──
    QuestDef(41, "The Swarm", giver("melissa"), GiantBee, 25,
      offer = "My bees have grown as big as birds, and they have left the hives for the meadows round the city. " +
        "One sting leaves a poison that lingers. I love them, but they have to go.",
      underway = "The bees swarm over the meadows just past the city walls. Mind the stings.",
      ready = "The meadows are safe. I shall start new hives. Smaller ones.",
      thanks = "Honey for everyone, thanks to you."),
    QuestDef(42, "Bulls of Bronze", giver("theron"), BronzeBull, 8,
      offer = "Bulls of bronze, breathing fire, roam the cypress hills. I came to yoke them, as the heroes of old did, but they would not be yoked. " +
        "Help me break them instead.",
      underway = "The bronze bulls roam the cypress hills around us. Their breath burns, so stay out of it.",
      ready = "A labour worthy of the old heroes! The poets will sing of this.",
      thanks = "The hills are safe. Let the poets sing."),
    QuestDef(43, "The Stymphalian Birds", giver("pholus"), StymphalianBird, 26,
      offer = "The Stymphalian birds nest in the fallen temples, and they shoot feathers of bronze as sharp as arrows. " +
        "My own arrows are not enough. Bring them down with me.",
      underway = "The birds nest among the fallen temples around us. Get in close before they shoot.",
      ready = "The temples are quiet. The gods will be pleased, and so am I.",
      thanks = "The sky over the temples is clear. Fair hunting."),
    QuestDef(44, "Satyrs in the Vines", giver("dione"), Satyr, 15,
      offer = "The satyrs have come down into the terraces, drinking my wine, trampling my vines and butting anyone who tries to stop them. " +
        "Chase them off before there is nothing left of the harvest.",
      underway = "The satyrs caper about the terraces around us. They butt hard, so keep your footing.",
      ready = "My vines can recover. Have a cup of what is left.",
      thanks = "The terraces are peaceful. The wine will be good this year."),

    // ── The escorts (design/mmo.md, *Escorts*): each zone's traveller, taken home to the zone whose
    // ground they are of, round the world in a ring; all but the Tundra's one gate away ──
    escort(45, "The Banshee's Way Home", "nessa", to = "necropolis",
      offer = "I followed a funeral up from the barrows and lost my way among all these living folk. Their bells hurt my ears. " +
        "Take me home to the Necropolis, through the west gate. I will wail at anything that comes for us.",
      ready = "The Necropolis. I can hear my barrow calling. Thank you, living one. Take this: I have no use for gold."),
    escort(46, "Fire in the Damp", "brand", to = "cinderlands",
      offer = "The gravekeepers hired me to burn what will not stay buried, and the damp here has all but put my fire out. " +
        "Take me south to the Cinderlands before I am only smoke. I can still throw a flame or two on the way.",
      ready = "The heat of the forges! I can feel my fire coming back. You have my thanks, and my pay."),
    escort(47, "Back to the Tomb", "akhet", to = "dunes",
      offer = "Robbers carried my sarcophagus here to melt down its gold, and I woke in the heat of the forges. " +
        "Take me east to the Dunes, to my tomb in the lost city, before they melt me too.",
      ready = "Sand, at last. My tomb is near, and I can rest. Take the gold the robbers left me."),
    escort(48, "A Maze of Sand", "asterion", to = "acropolis",
      offer = "No walls, no corners, only sand. I have never been so lost, and I was born in a labyrinth. " +
        "Take me east to the Acropolis, where a minotaur knows where he stands. I will smash whatever gets in our way.",
      ready = "Columns! Walls! Corners! I could weep. Take this, and may you never be lost yourself."),
    escort(49, "Signal Lost", "unitseven", to = "colony",
      offer = "This unit was damaged in a crash and walked the wrong way. This unit has counted four thousand statues and no charging stations. " +
        "Escort this unit north to the Colony. This unit will defend you.",
      ready = "Colony signal at full strength. Mission complete. This unit transfers its savings to you. Thank you."),
    escort(50, "Back to the Sea", "marina", to = "archipelago",
      offer = "The Colony sent for a water-finder. There is no water in all this dust, and my tides have gone quiet. " +
        "Take me north to the Archipelago, home to the sea.",
      ready = "Salt on the wind! I can feel the tide again. Thank you, friend. Fair winds, wherever you go."),
    escort(51, "Roots Home", "oakheart", to = "wildwood",
      offer = "A storm tore me up by the roots and the sea carried me here. My roots are full of salt, and I am drying out. " +
        "Take me west to the Wildwood. I am old, but I still hit hard.",
      ready = "Good earth and green shade. I can put my roots down at last. Take this, little one, and come and visit."),
    escort(52, "Before the Thaw", "rime", to = "tundra",
      offer = "This sun is far too warm for me. I am dripping, and every day there is a little less of me. " +
        "Take me west to the Tundra, quickly, before I melt away.",
      ready = "Snow! Cold, clean snow! I feel whole again. Take this, and may your fires burn warm."),
    escort(53, "No Laughing Matter", "merriweather", to = "citadel",
      offer = "I came north to make the jarls laugh. They did not laugh. They are still not laughing. " +
        "Take me home to the Citadel, east and then south, where people at least pretend.",
      ready = "The Citadel! Laughter, bells, people who appreciate a joke. Here is my purse, friend. Well earned."),

    // ── Each zone added since the nine: its quests, its givers' ids. The Hollow: the moors, the pumpkin
    // fields round its town, the russet wood, the manor grounds, the briars (its traveller's escort, Hue
    // home to the Tangle, is written with the Aerie, which closed the west column's ring) ──
    QuestDef(54, "Keep Off the Moors", giver("grimm"), Werewolf, 40,
      offer = "Nobody has come up the south road in a week, and the moors are why. The werewolves have them, and in the Hollow it is always dusk. " +
        "I have been burgomaster for three hundred years, and I should like the post to stay dull. Thin them out for me.",
      underway = "The werewolves run the moors, down the south road past the gorge. They are quick, so keep your back to something.",
      ready = "The south road is open, and the post stays dull. The Hollow is grateful, in its quiet way.",
      thanks = "Nothing has happened all week. Splendid."),
    QuestDef(55, "The Great Pumpkins", giver("barnaby"), LanternJack, 25,
      offer = "I grew them for the fair, the biggest pumpkins the Hollow ever saw. Then the biggest got up and walked off into the fields, with a fire in its head. " +
        "Bring them down for me. The scythe? It is for the harvest. Only the harvest.",
      underway = "They lumber about the pumpkin fields round the town. Mind the fire in their heads.",
      ready = "That is the harvest in, one way or another. The fair will have its pies.",
      thanks = "Not a pumpkin has walked off since. Have a pie."),
    QuestDef(56, "A Murder of Crows", giver("wren"), CarrionCrow, 23,
      offer = "Every scarecrow I string up in the russet wood, the crows have unpicked by morning, stitch by stitch. " +
        "I have run out of string, and of patience. Drive them off for me.",
      underway = "The crows come down in murders all over the russet wood around us. Each peck is small, but there are many.",
      ready = "Quiet branches at last. My scarecrows will hang a whole night now.",
      thanks = "The wood is quiet. My scarecrows send their regards."),
    QuestDef(57, "Knights Out", giver("graves"), HauntedArmour, 10,
      offer = "The suits of armour have left the hall, and they are trampling the hedges. The master would be mortified, were the master in. " +
        "Kindly return them to their places. In pieces, if need be.",
      underway = "The suits clank about the manor grounds around us. Slow, but they hit like a falling portcullis.",
      ready = "The hedges are safe and the hall is tidy. Most satisfactory. The master need never know.",
      thanks = "The grounds are in order. Do wipe your feet."),
    QuestDef(58, "Pulling Up Roots", giver("hazel"), Mandrake, 27,
      offer = "I need mandrakes for the pot, and they have stopped waiting to be picked. They pull themselves up and spit at me. " +
        "Bring them down, and mind your ears. They scream.",
      underway = "The mandrakes skulk about the briars around us. They spit from a few cells off, so close in fast.",
      ready = "A good haul. The pot will bubble for a month.",
      thanks = "The briars are quiet, and my cauldron is full."),

    // The Tangle: the mangroves, the orchid glades round its town, the canopy, the blackwater, the sunken
    // temple (its traveller's escort, Skye home to the Aerie, is written with the Aerie)
    QuestDef(59, "Snappers in the Roots", giver("elders"), Caiman, 28,
      offer = "We are three heads and one vote, and for once all three of us agree. The caimans have taken to waiting " +
        "under the boardwalks, and the boardwalks are where we walk. Thin them out in the mangroves for us.",
      underway = "The caimans lie in the mangroves, over the west bridge and up the north bank. Slow on the mud, but mind the jaws.",
      ready = "All three of us saw it, so it must be true. The boardwalks are ours again.",
      thanks = "We have voted, and you are welcome here. All three of us."),
    QuestDef(60, "Pretty Poison", giver("orchid"), DartFrog, 15,
      offer = "My pickers come back from the glades sick, when they come back at all. The frogs sit in every bloom, " +
        "blue as a jewel and twice as deadly, and nobody buys a flower with a frog in it. Clear them out, darling.",
      underway = "The frogs are all over the orchid glades round the town. They keep their distance and spit, so close in fast.",
      ready = "Not a frog in a single bloom. My flowers can go to market again.",
      thanks = "Take a flower, darling. No frog in it, I promise."),
    QuestDef(61, "In No Hurry", giver("bodo"), GiantSloth, 19,
      offer = "The sloths have every fruit tree in the canopy, and they will not be hurried off one. I have asked. " +
        "I have asked nicely, for a week, and they are still thinking about it. Move them on for me.",
      underway = "The sloths hang about the canopy around us. Slow, but their arms reach further than they look.",
      ready = "Fruit! Whole trees of it, and nobody on them. You have my thanks, friend.",
      thanks = "Have a mango. Have two. There are plenty now."),
    QuestDef(62, "Bad Blood", giver("fenwick"), Bloodfly, 30,
      offer = "I came to the Tangle to study its fever, and I have found where it comes from: the blackwater breeds " +
        "bloodflies the size of dogs. I would rather it bred fewer. Thin the swarms for me, in the name of science.",
      underway = "The bloodflies swarm over the blackwater around us. Each bite is small, and leaves a little poison.",
      ready = "Fewer fevers already, I am sure of it. My notes will say so.",
      thanks = "The swamp is quieter. My patients thank you, and so does my notebook."),
    QuestDef(63, "The Marching Floor", giver("sura"), ArmyAnt, 15,
      offer = "I have kept this temple a thousand years against floods, thieves and the jungle itself. " +
        "Not against the ants. Their columns march through its halls day and night. Break them for me.",
      underway = "The ants march through the sunken temple around us. Each bite is nothing; there is never one.",
      ready = "The halls are still. A thousand years, and I can hear myself think again.",
      thanks = "The temple is quiet. Walk its halls whenever you wish."),

    // The Aerie: the high meadows, the star court round its town, the eyries, the windswept steps, the storm
    // fields; then its traveller's escort, Lady Vesper home to the Hollow
    QuestDef(64, "Counting Sheep", giver("altair"), CloudSheep, 46,
      offer = "The flocks have grazed the high meadows down to the rock, and now they butt travellers off the edge. " +
        "Nobody up here has ever had to herd anything: we fly. Thin the flocks before someone else goes over.",
      underway = "The sheep graze the high meadows, over the bridges south and east of the town. They come at you in flocks, so keep your feet.",
      ready = "I counted every one, and for once I stayed awake. The meadows can grow back now.",
      thanks = "The meadows are greening again. Mind the edge on your way."),
    QuestDef(65, "Clockwork Heavens", giver("celeste"), Orrery, 6,
      offer = "The star court's instruments have walked out of the observatory, brass heavens and all, and they are not coming back. " +
        "I cannot chart a sky whose planets wander off. Stop them, and mind the planets: they are heavier than they look.",
      underway = "The orreries walk the star court, round the town and up the causeway. Slow, but their planets hit like falling stars.",
      ready = "The heavens are still at last. Now I can chart them properly.",
      thanks = "My charts are in order again. Come up to the observatory any clear night, which is every night."),
    QuestDef(66, "Fledglings", giver("aella"), RocHatchling, 18,
      offer = "The rocs' young have outgrown the nests and the larder both. When they fledge there will be nothing left up here but them. " +
        "I hate to ask it of anyone, but thin the hatchlings.",
      underway = "The hatchlings sit in the eyries all round us. Slow on their feet, but that beak shuts once, and hard.",
      ready = "The nests are quiet. The rocs will raise fewer, and the rest of us may yet eat.",
      thanks = "The eyries are calm again. Mind your head when the grown ones fly over."),
    QuestDef(67, "Ill Winds", giver("gale"), Squall, 24,
      offer = "The squalls shred every kite I fly and every banner on the steps, and a town that reads the wind by its banners is blind. " +
        "Blow them out for me.",
      underway = "The squalls whirl over the windswept steps around us. They are quick and they scratch, so keep your back to a stone.",
      ready = "The banners are flying straight again. I can read the wind.",
      thanks = "A fair wind on the steps today. Fancy flying a kite?"),
    QuestDef(68, "Lightning in a Bottle", giver("fulmar"), Thunderling, 24,
      offer = "I chase storms for a living, and these ones chase back. The rods out here are meant to draw the lightning, and they are " +
        "drawing thunderlings by the dozen. Put the little storms out for me.",
      underway = "The thunderlings crackle over the storm fields around us. They keep their distance and zap, so close in fast.",
      ready = "The fields are only stormy now, not furious. That I can work with.",
      thanks = "Clear skies over the storm fields, nearly. You have my thanks, and my lightning rods'."),
    escort(69, "Too Near the Sun", "vesper", to = "hollow",
      offer = "I flew up as a bat to see what lay above the clouds, and it was the sun. I will not fly again by day, and up here it is always day. " +
        "Walk me down to the Hollow, through the south gate, where the dusk never ends. Keep to the shade where you can.",
      ready = "Dusk, blessed dusk. My skin thanks you, and so do I. Take this for your trouble, and do call on me after dark."),

    // ── The west column's other two travellers, written with the Aerie, which closed their ring: the Hollow's
    // Hue home to the Tangle, and the Tangle's Skye home to the Aerie ──
    escort(70, "A Change of Colour", "hue", to = "tangle",
      offer = "I came north for the colours, and the colours got me: I turned orange among the leaves, and I cannot turn back. " +
        "Take me home to the Tangle, through the south gate, to something green, before I am orange for good.",
      ready = "Green! Green everywhere! I can feel it coming back already. Here, take this, and thank you."),
    escort(71, "Grounded", "skye", to = "aerie",
      offer = "I came down through the canopy with a sprained wing, and I cannot get back up through it. " +
        "Home is the Aerie: north through the Hollow, then north again. I will walk it, if someone walks with me.",
      ready = "Cloud under my feet and sky over my head. Home, and my wing will mend here. Take this, with my thanks."),

    // The Shogunate: the paddies, the blossom groves round its town, the bamboo forest, the shrine steps, the hot
    // springs (its traveller, Meridian, is written with the Metropolis, the zone she goes home to: below)
    QuestDef(72, "Wrestlers in the Rice", giver("daichi"), Kappa, 28,
      offer = "The kappa have flooded the wrong paddies, and they wrestle every farmer who goes out to drain them. I sent my students " +
        "to throw them out. My students keep losing, which is bad for a dojo. Go and teach the kappa some humility.",
      underway = "The kappa stand in the paddies, past the groves to the north-east of the town. They grapple hard and leave you slow: " +
        "never let one get hold of you.",
      ready = "Not a kappa left to wrestle. My students may come out of hiding now.",
      thanks = "Come and train at the dojo whenever you like. You have passed the first lesson already."),
    QuestDef(73, "Umbrella Weather", giver("hana"), Karakasa, 15,
      offer = "Every umbrella anyone ever left under my trees has woken up and hopped off on one leg, and they are scaring away the " +
        "people who come to see the blossom. Close them for good, would you?",
      underway = "The umbrellas hop about the blossom groves all round the town. Quick on their one leg, and they jab, so keep moving.",
      ready = "The groves are quiet again. People can sit under the blossom and not be poked.",
      thanks = "Stay and watch the petals fall a while. They are lovely this time of year, which is every time of year here."),
    QuestDef(74, "Teapots with Tails", giver("kuma"), Tanuki, 28,
      offer = "The tanuki steal my lunch, and when I chase them there is only a teapot sitting in the path. I have smashed a lot of " +
        "teapots. Thin them out for me before I run out of lunch, or of teapots.",
      underway = "The tanuki are all over the bamboo around us. Each bite is small, but there is never only one.",
      ready = "Lunch, uneaten! And not a teapot in sight.",
      thanks = "Take a bamboo shoot. I have plenty, now that nobody steals them."),
    QuestDef(75, "Foxfire", giver("suzaku"), Kitsune, 16,
      offer = "A few foxes on the shrine steps is proper. This many, lighting fires for fun, is not, and a guardian who is a bird of " +
        "fire is in no position to complain about it himself. Put a few of them out for me, quietly.",
      underway = "The foxes sit about the shrine steps around us and throw their foxfire from a few cells off, so close in fast.",
      ready = "The steps are proper again. The shrine thanks you, and so do I, quietly.",
      thanks = "May the shrine's luck walk with you. Mind the lanterns on your way down."),
    QuestDef(76, "Bath Time Is Over", giver("shiro"), Oni, 13,
      offer = "The springs are for everyone, and the oni have been sitting in them for a week. I asked them to leave, politely, " +
        "and I have the lump to show for it. Get them out of the water.",
      underway = "The oni lounge in the hot springs around us. Slow, but their clubs are iron: never stand still within reach of one.",
      ready = "The springs are steaming and empty. Time for a proper soak.",
      thanks = "The water is lovely. Come and soak whenever you like."),

    // The Metropolis: the stacks, the neon strip round its town, the green belt, the reactor park, the docks; then its
    // traveller's escort, Kodama home to the Shogunate
    QuestDef(77, "Bugs in the System", giver("volta"), Bitmite, 30,
      offer = "The city's lights keep flickering. I spent a week looking for the fault in the code before I went down to look, and " +
        "something is eating the stacks: bugs, the size of cats. Debug them for me.",
      underway = "The bitmites swarm in the stacks, over the bridges west of the town. Each bite is nothing much; there is never one.",
      ready = "The lights have stopped flickering. Bugs in the system, all along. Who knew.",
      thanks = "Steady power all over the grid. You have the thanks of the Chief Engineer, and of everyone with a lamp."),
    QuestDef(78, "Ad Blocker", giver("dax"), Adbot, 16,
      offer = "Unlicensed advertising, all over the strip. We explained the forms to them, and they explained a mattress sale back. " +
        "They follow people about and shout at them until they fall over. Shut them up for me.",
      underway = "The adbots hover about the neon strip round the Core. They keep a few cells off and shout from there, so close in fast.",
      ready = "Silence on the strip. I will file the paperwork. All of it.",
      thanks = "The strip is quiet, by the city's standards. Move along, citizen, and thank you."),
    QuestDef(79, "Keep Off the Grass", giver("juniper"), Mowbot, 29,
      offer = "I set the mowbots to keep people off the lawns, and they have decided I am people. I have been hiding in the hedges " +
        "since Tuesday. Switch them off, would you? Permanently.",
      underway = "The mowbots trim the green belt's lawns all round us. Quick on their wheels and sharp underneath: keep moving.",
      ready = "Not a whirr. I can walk on my own lawns again.",
      thanks = "Mind the flower beds on your way. Everything else here is yours to walk on."),
    QuestDef(80, "Spill Response", giver("flux"), CoolantOoze, 22,
      offer = "A small leak in the reactor park, already contained. Well, contained further off than it was. It has gathered itself " +
        "up, it moves now, and whatever it touches stays poisoned. Clean it up for me, from as far off as you can.",
      underway = "The ooze creeps about the reactor park around us. Slow, but its touch poisons: never let one reach you.",
      ready = "Contained, properly this time. I will write a report saying it always was.",
      thanks = "The coolant is where it should be, glowing quietly. Mostly."),
    QuestDef(81, "Heavy Lifting", giver("sal"), Crusher, 14,
      offer = "Three containers, a forklift and a customs shed, flat. The crushers were built to flatten scrap, and they have stopped " +
        "asking what is scrap. I want my docks back before a ship comes in.",
      underway = "The crushers work the docks around us, slow as cranes. One blow and you are scrap: never stand still within reach of one.",
      ready = "The docks are clear. Now I only need a new customs shed. And a forklift.",
      thanks = "Ships are coming in again. Come and watch them unload: nothing is getting crushed."),
    escort(82, "Lights Too Bright", "kodama", to = "shogunate",
      offer = "I am the spirit of a paper lantern. I followed one light south and found ten thousand, and every one of them hums. I " +
        "cannot tell which way is home. Walk me home to the Shogunate, through the north gate, where the lanterns are paper and quiet.",
      ready = "Paper lanterns, blossom and quiet! I can hear myself flicker again. Take this, with a lantern's thanks."),

    // ── The east column's other traveller, written with the Metropolis, which closed their ring: the Shogunate's
    // Meridian home to the Metropolis ──
    escort(83, "Four Centuries Early", "meridian", to = "metropolis",
      offer = "I came out of a jump in the right place and the wrong century: four hundred years early. My city is south, through " +
        "the mountain, and it will be there by the time we arrive. I am nearly sure. Walk me there, through the south gate.",
      ready = "There it is: glass, lights and noise. The right century, near enough. Take this for your trouble, and never ask me " +
        "what year it is."),

    // ── Each zone added since the keepers (plans/mmo-bigger-world-8-zones.md), its quests from 84 in its givers' order (a
    // quest's id is no longer its giver's). The Arcanum: the library's ruins, the rune fields round its town, the crystal
    // gardens, the alembic marsh, the observatory heights; its traveller's escort comes with the Reef's ──
    QuestDef(84, "Long Overdue", giver("vellum"), LivingTome, 40,
      offer = "Every book in the Collegium's library got up one night and flew off into the ruins west of here, and every one of " +
        "them is overdue. They bite. Bring them to heel, would you? Bring the fines too, if you find any.",
      underway = "The living tomes flap about the library's ruins, west over the arch. Quick, and they snap their pages: keep moving.",
      ready = "Quiet in the stacks again. I can hear myself shush.",
      thanks = "The library is open to you, any hour. Mind the returns slot: it bites back now."),
    QuestDef(85, "Stones That Walk", giver("ogham"), Runeguard, 12,
      offer = "I carved the rune stones to keep watch over the fields. They found they could keep a better watch walking about, " +
        "and they have taken to keeping it on anyone they meet. Put them down for me. They are stone: hit them hard.",
      underway = "The runeguards walk the rune fields all round the Collegium. Slow, but their fists are stone: never stand within reach of one.",
      ready = "The fields are still again. I shall carve the next ones sitting down.",
      thanks = "Walk the fields as you please. The stones that are left will only watch."),
    QuestDef(86, "Feral Familiars", giver("hex"), Familiar, 24,
      offer = "Our familiars ran off into the crystal gardens and came back wrong. Mine among them. They spit witchfire at anyone " +
        "now, from a few cells off. I cannot do it myself. Will you?",
      underway = "The familiars prowl the crystal gardens around us. They keep a few cells off and spit witchfire: close in fast.",
      ready = "They are gone. I shall get a goldfish. Goldfish do not spit.",
      thanks = "Thank you. The gardens are safe to walk, and I am safe to fail my exams in peace."),
    QuestDef(87, "A Spoiled Batch", giver("phial"), Homunculus, 24,
      offer = "I grew a dozen helpers in flasks to tend the stills. They came out of the flasks, and they do not help: they throw " +
        "whatever was in them at whoever comes near. It burns. Clear them out of my marsh.",
      underway = "The homunculi waddle about the alembic marsh around us. They throw their brew from a few cells off, and it poisons.",
      ready = "The stills are quiet. I will grow the next batch in something without a lid.",
      thanks = "Have a vial on me. Do not drink it. Probably."),
    QuestDef(88, "Eyes Everywhere", giver("azimuth"), ArcaneSentry, 14,
      offer = "We set the sentries to watch the sky for us. They decided everything under the sky wants watching as well, and they " +
        "watch it with fire. I cannot get near my telescope. Close their eyes for good.",
      underway = "The sentries float over the observatory heights around us. Slow, but their fire is hot: never stand within reach.",
      ready = "Not an eye open on the heights. Tonight I can see the stars again.",
      thanks = "Come up any night. The sky is clearer from here than anywhere."),

    // ── The Carnival (plans/mmo-bigger-world-zone-carnival.md): the hall of mirrors' gardens, the midway round its town,
    // the big top grounds, the ghost train's yards, the pier; its traveller's escort comes with the Ironpeaks' ──
    QuestDef(89, "Off Their Poles", giver("calliope"), CarouselHorse, 24,
      offer = "My carousel's horses slipped their poles one night and galloped off into the hall of mirrors' gardens, north " +
        "along the arm. They butt anyone who comes near, and they will not come back for sugar. Bring them down for me.",
      underway = "The carousel horses gallop about the mirrors' gardens up the north arm. Quick, and they butt: keep moving.",
      ready = "The carousel turns empty, but it turns quiet. I can play my organ in peace.",
      thanks = "Ride for free whenever you like. Mind the gap where the horses were."),
    QuestDef(90, "Wind Them Down", giver("bellamy"), ClockworkMonkey, 40,
      offer = "I wound up the clockwork monkeys to drum up trade along the midway. They drum up trade by biting it. Nobody " +
        "made a key to wind them down, so it falls to you. Roll up, roll up: forty of them.",
      underway = "The clockwork monkeys scuttle about the midway all round the Ringside. Quick, and they clap their cymbals on you.",
      ready = "Not a cymbal clashing. Business will pick up any moment.",
      thanks = "Three throws for nothing at any stall, on me. Do not tell the stallholders."),
    QuestDef(91, "Tin Muscles", giver("ottokar"), Strongman, 12,
      offer = "In my day I lifted the big top on my back. They built automata to do my act when I retired, and the " +
        "automata do it on anyone who wanders by, with real iron. Put them down. Lift with your legs.",
      underway = "The strongmen plod about the big top grounds around us. Slow, but their barbells are iron: never stand within reach.",
      ready = "The grounds are quiet. Nobody does the act like I did, and now nobody does it at all.",
      thanks = "Squeeze my hand. Harder. Good: you will do."),
    QuestDef(92, "Something in the Boxes", giver("mortimer"), JackInTheBox, 14,
      offer = "The ghost train's scares got out of the tunnel, and they do not stop at a scare. The jacks-in-the-box spring " +
        "at anyone in the yards now, and their gloves leave you reeling. Shut their lids for good.",
      underway = "The jacks-in-the-box hop about the ghost train's yards around us. Slow, but one blow and you reel: step out of reach.",
      ready = "All quiet in the yards. The ghost train will have to frighten people the old way: by being late.",
      thanks = "Ride the ghost train any time. Keep your hands inside the car."),
    QuestDef(93, "Spun Too Long", giver("floss"), Fluff, 30,
      offer = "I spun the floss too long, and it got up off its sticks and wandered off down the pier. It throws itself at " +
        "people from a few cells off, and it sticks. Clear it off my boards before the gulls get ideas.",
      underway = "The fluffs bob along the pier. They keep a few cells off and throw sticky floss that slows you: close in fast.",
      ready = "Not a wisp left on the boards. I shall spin the next lot for a shorter time.",
      thanks = "Have a stick on the house. It will not get up. Probably."),

    // ── The Ironpeaks (plans/mmo-bigger-world-zone-ironpeaks.md): the quarry, the forge vale round its town, the slag heaps,
    // the pine steeps, the giants' causeway; and the two escorts of the ring it closes with the Carnival ──
    QuestDef(94, "Picks in the Dark", giver("hulda"), KoboldMiner, 40,
      offer = "Kobolds have dug up into the quarry from the old workings, up on the terrace over the town. They take our picks, " +
        "they take our candles, and they bite whoever comes for them back. Clear the quarry, and the picks are yours to keep.",
      underway = "The kobold miners scuttle about the quarry up the road from the town. Quick, and they swing their picks: keep moving.",
      ready = "Not a candle in the cuts but ours. The crews can go back up in the morning.",
      thanks = "You'd make a fair miner. Wear a helmet: they're cheap, and heads aren't."),
    QuestDef(95, "Off the Rails", giver("gunnar"), RunawayCart, 30,
      offer = "The ore carts slipped their rails in the night and took to running the vale on their own. A cart that runs " +
        "wild runs into people, and they're iron. Stop them, and the forges can be fed again.",
      underway = "The runaway carts roll about the forge vale round the town. Quick, and they ram: never stand in their way.",
      ready = "Quiet in the vale but for the hammers. The carts can go back on the rails in pieces.",
      thanks = "Any blade off my anvil is sharper for knowing who brought it the ore. Come and see me."),
    QuestDef(96, "A Nest in the Scrap", giver("mags"), RustWasp, 36,
      offer = "Wasps of rusted iron have nested in the scrap heaps, west along the low terrace. My powder won't shift them: it " +
        "just makes them angry, and their stings are drills. Knock them out of the air for me.",
      underway = "The rust wasps hang over the slag heaps west of the town. Quick, and their drills poison a little: don't let them close.",
      ready = "Not a hum in the heaps. I can set my charges in peace.",
      thanks = "Stand well back next time you hear me shout. Better: stand well back now."),
    QuestDef(97, "Bears in the Huts", giver("sigge"), CaveBear, 14,
      offer = "The blasting woke the cave bears, and they came down into the steeps and took the woodcutters' huts. They are " +
        "slow, and they are enormous. Drive them off, and mind the claws.",
      underway = "The cave bears lumber among the pines of the steeps. Slow, but one swipe leaves you reeling: step out of reach.",
      ready = "The huts are ours again, and the steeps are only pines. My axe and I thank you.",
      thanks = "Come up for a fire any night. The bears won't."),
    QuestDef(98, "Steps of the Giants", giver("cairn"), RockTroll, 16,
      offer = "The giants laid this causeway when the mountains were young, and I have kept it since. Rock trolls sleep on its " +
        "steps now, and wake cross, and pull the columns down. Put them to sleep for good.",
      underway = "The rock trolls plod about the giants' causeway on the high terrace. Slow, but their fists are stone: never stand within reach.",
      ready = "The steps stand. I shall set back the columns they pulled down, one at a time. I have time.",
      thanks = "The giants would have thanked you. They are not here, so I do."),
    escort(99, "The Fiddler Down", "rosin", to = "carnival",
      offer = "I followed the miners' singing up the switchbacks, playing along, and now I can't find the way down. There's a " +
        "fair at the foot of the mountain, south through the gate, where they'll know my tunes. Walk me home to the Carnival.",
      ready = "Sawdust and lanterns! I can hear the calliope from here. Take this, and a tune whenever you pass."),
    escort(100, "A Miner's Way Home", "ingot", to = "ironpeaks",
      offer = "I came down to the fair for a day off, rang the strongman's bell so hard it flew off its post, and lost the road " +
        "home. The mountains are north, through the gate and up the switchbacks. Walk me back to the Ironpeaks.",
      ready = "Slag and smoke, and the forges going! Home. Take this, and tell nobody about the bell."),

    // ── The Reef (plans/mmo-bigger-world-zone-reef.md): the coral forest, the drowned city round its town, the kelp woods,
    // the wreck field, the tide flats; and the two escorts of the ring it closes with the Arcanum, the last ──
    QuestDef(101, "Holes in the Coral", giver("brine"), Moray, 40,
      offer = "When the sea went out the morays stayed in their holes in the coral, west along the arm to the Arcanum's gate. " +
        "Now they come out to bite whoever passes, and my people pass. Clear the coral forest of them.",
      underway = "The morays dart about the coral forest down the west arm. Quick, and they bite: keep moving and keep shooting.",
      ready = "Not a moray left in a hole. The coral's quiet, and so is my harbour.",
      thanks = "A harbourmaster with no harbour still keeps it. You've kept it for me today."),
    QuestDef(102, "Puffed Up in the Forum", giver("gorgo"), Pufferfish, 30,
      offer = "The pufferfish float down the drowned city's streets as if the sea had never gone, puffed up and spitting at " +
        "my statues. They were here first, they say. So were the statues. Deflate them for me.",
      underway = "The pufferfish drift about the drowned city round the town and down its south-west arm. They keep a few cells off and spit: close in fast.",
      ready = "The forum's quiet, and my statues dry. Not one of them has moved. I'd know.",
      thanks = "Stand still a moment, dear. No? Pity. You'd make a lovely statue."),
    QuestDef(103, "Spines in the Kelp", giver("marram"), SeaUrchin, 36,
      offer = "Urchins grazed the kelp when there was water over it, and now they roll through the woods on their spines, " +
        "east along the arm, and the cutters come home bleeding. Break them up for me.",
      underway = "The sea urchins roll about the kelp woods down the east arm. Quick, and their spines sting a little: don't let them close.",
      ready = "The kelp stands and nothing rolls in it. The cutters can go back in.",
      thanks = "Take a frond for the road. It keeps a week, and it tastes like the sea did."),
    QuestDef(104, "Lights in the Wrecks", giver("fathom"), Anglerfish, 14,
      offer = "There are lights out in the wreck field at night that are no lanterns of mine: anglerfish, up from the deep " +
        "trench, hauling themselves about the hulls on their fins. Follow a light in there and you find the teeth. Put them out.",
      underway = "The anglerfish haul themselves about the wreck field up the north arm. Slow, but their jaws shut hard: never stand within reach.",
      ready = "The field's dark at night again, the way a wreck field should be. I can get back to salvaging.",
      thanks = "Anything I bring up that glows, I'll knock on before I touch. Thanks to you."),
    QuestDef(105, "Clams Gone Walking", giver("mudge"), GiantClam, 16,
      offer = "The giant clams are older than the reef, and when the sea went out they got up on their foot and went looking " +
        "for it. Across my flats, down the south arm. They shut on whatever they find. Stop them before they find me.",
      underway = "The giant clams lumber about the tide flats down the south arm. Slow, but they shut on you: never stand within reach.",
      ready = "Flats are flat again. I'll be digging the small ones out by teatime.",
      thanks = "Mind the pools on your way back. Some of them are deeper than they look, and some of them bite."),
    escort(106, "A Fish Out of Water", "proteus", to = "arcanum",
      offer = "I turned myself into a fish to study the reef, and the sea went out with me in it. I'm myself again, mostly, " +
        "and quite lost. The Collegium is west, through the gate, over the arches. Walk me home to the Arcanum.",
      ready = "Violet grass and rune stones! The Collegium. Take this, and never turn into anything you can't turn back from."),
    escort(107, "Washed Up Inland", "wobble", to = "reef",
      offer = "The last high tide there ever was carried me over the shards and left me in a library. It is very dry here. " +
        "The sea's floor is east, through the gate. Walk me home to the Reef.",
      ready = "Sand and coral and the smell of salt! Home, nearly wet. Take this, and wobble kindly.")
  )

  /** An escort (design/mmo.md, *Escorts*): its giver, by a map's name for them, taken home to the zone `to`. */
  private def escort(id: Int, title: String, who: String, to: String, offer: String, ready: String): QuestDef =
    QuestDef(id, title, giver(who), null, 1, offer, null, ready, null, to)

  private val byId: Array[QuestDef] = all.toArray

  /** How many quests there are: their ids are 0 until this. */
  val Count: Int = byId.length

  /** How many ids there may be: a QUEST carries one in a byte, read unsigned (common/protocol `QuestPacket`). 108 are
    * taken (2026-12-13, the Arcanum's five, the Carnival's five, the Ironpeaks' five and two escorts and the Reef's five and
    * two escorts among them) and a zone brings six (five to kill, an escort): room for twenty-four zones more. Until
    * 2026-12-12 it was read as a signed byte, room for seven. */
  val MostIds: Int = 256

  /** The quest with this id, or null. */
  def get(id: Int): QuestDef = if (id >= 0 && id < byId.length) byId(id) else null

  /** The escorts, in id order: every quest with a zone to take its giver home to (design/mmo.md, *Escorts*). */
  val escorts: Seq[QuestDef] = all.filter(_.isEscort)

  // Each giver's quests, by the giver's id: the renderer asks every frame which mark hangs over them
  private val byGiver: Array[IndexedSeq[QuestDef]] = NpcDef.all.map(n => all.filter(_.giver eq n).toIndexedSeq).toArray

  /** The quests `npc` gives, in id order. Allocates nothing. */
  def givenBy(npc: NpcDef): IndexedSeq[QuestDef] =
    if (npc == null || npc.id < 0 || npc.id >= byGiver.length) Vector.empty else byGiver(npc.id)

  // By the mob's character id as an unsigned byte: what a kill of it counts toward. Asked at every
  // mob's death, so found by an index, with nothing made to answer
  private val byMob: Array[Array[QuestDef]] = {
    val a = Array.fill(256)(new Array[QuestDef](0))
    all.foreach(q => if (q.mob != null) a(q.mob.id & 0xFF) = a(q.mob.id & 0xFF) :+ q)
    a
  }

  /** The quests a kill of the mob with this character id counts toward. Allocates nothing. */
  def countingKillsOf(mobCharacter: Byte): Array[QuestDef] = byMob(mobCharacter & 0xFF)
}

/** Where a player is with a quest ([[QuestLog]]): on the wire as written here. */
object QuestState {
  /** Not taken (or given up): its giver offers it. */
  val None: Byte = 0
  /** Taken, and not handed in yet: kills count, up to its `count`. */
  val Active: Byte = 1
  /** Handed in. */
  val Done: Byte = 2

  def isOne(state: Byte): Boolean = state >= None && state <= Done
}

/** The rules of a quest that both ends keep (design/mmo.md, *Quests*): the server holds a player to
  * them (server/game `Quests`), the client offers only what they allow (client/game `Quests`). */
object Quest {
  /** How near its giver a player stands to take a quest or hand one in, in cells. */
  val TalkCells: Double = 4.0

  /** How much further off the server still takes it: where it has a player is a step or two behind
    * where their client has walked them (design/networking.md, *Bad networks*). */
  val TalkSlackCells: Double = 2.5

  /** Is (px, py) near enough to `npc` to talk to them, with `slack` cells to spare? */
  def inReach(npc: Npc, px: Double, py: Double, slack: Double = 0.0): Boolean =
    npc != null && npc.cellsFrom(px, py) <= TalkCells + slack
}

/**
 * A player's quests: where they are with each ([[QuestState]]) and how many kills each has. The
 * server keeps one a player of a world (and carries it through a gate: server/game `Carried`); the
 * client keeps its copy of ours, set by what the server says. Its changes are the rules: a quest is
 * taken once, counts kills of its mob while it is active and no further than its count, is handed in
 * only with them all, and given up only while it is active (its kills lost).
 *
 * An escort ([[QuestDef.isEscort]]) has no kills: its progress is [[Escort.With]] while its giver walks
 * with its player. It is picked up from its giver (`pickUp`), failed as they fall (`fail`: no longer
 * held, to be picked up afresh by whoever reaches them first), done as they are brought home
 * (`deliver`), never handed in, and given up like any; and one escort at a time walks with a player
 * (`escorting`). (That one player in the world has each giver at a time is the server's to keep, which
 * alone knows who else has whom.)
 *
 * Every method is under its own lock: the server changes one from the tick's thread (a kill) and a
 * connection's (a request), the client from its packet thread while the renderer reads. None of the
 * readers allocates.
 */
final class QuestLog {
  private val states = new Array[Byte](QuestDef.Count)
  private val counts = new Array[Int](QuestDef.Count)

  private def has(id: Int): Boolean = id >= 0 && id < states.length

  /** Where its player is with quest `id` ([[QuestState]]): None for a quest there isn't. */
  def state(id: Int): Byte = synchronized(if (has(id)) states(id) else QuestState.None)

  /** How many kills quest `id` has. */
  def progress(id: Int): Int = synchronized(if (has(id)) counts(id) else 0)

  def isActive(id: Int): Boolean = state(id) == QuestState.Active
  def isDone(id: Int): Boolean = state(id) == QuestState.Done

  /** Taken, and every kill made: its giver takes it back. Never an escort, which is done as its giver
    * is brought home. */
  def isReady(q: QuestDef): Boolean =
    synchronized(q != null && !q.isEscort && has(q.id) && states(q.id) == QuestState.Active && counts(q.id) >= q.count)

  /** An escort taken whose giver walks with its player now. */
  def isWith(q: QuestDef): Boolean =
    synchronized(q != null && q.isEscort && has(q.id) && states(q.id) == QuestState.Active && counts(q.id) == Escort.With)

  /** The escort whose giver walks with its player now (its quest's id), or -1: one at a time.
    * Allocates nothing. */
  def escorting: Int = synchronized {
    var i = 0
    while (i < states.length) {
      if (states(i) == QuestState.Active && counts(i) == Escort.With && QuestDef.get(i).isEscort) return i
      i += 1
    }
    -1
  }

  /** How many are taken and not handed in. */
  def active: Int = synchronized { var n = 0; var i = 0; while (i < states.length) { if (states(i) == QuestState.Active) n += 1; i += 1 }; n }

  /** Nothing taken, nothing handed in. */
  def isEmpty: Boolean = synchronized { var i = 0; while (i < states.length) { if (states(i) != QuestState.None) return false; i += 1 }; true }

  /** Take `q`: whether it was there to take (never taken, or given up). An escort is picked up
    * (`pickUp`), not taken so. */
  def accept(q: QuestDef): Boolean = synchronized {
    if (q == null || q.isEscort || !has(q.id) || states(q.id) != QuestState.None) false
    else { states(q.id) = QuestState.Active; counts(q.id) = 0; true }
  }

  /** Pick up the escort `q` from its giver: taken, its giver walking with its player. Whether it was there
    * to pick up (never taken, given up, or failed): not for a quest that is no escort, one handed in, or
    * one whose giver walks with its player already, nor while another escort's does (one at a time). */
  def pickUp(q: QuestDef): Boolean = synchronized {
    if (q == null || !q.isEscort || !has(q.id) || states(q.id) != QuestState.None || escorting >= 0) false
    else {
      states(q.id) = QuestState.Active
      counts(q.id) = Escort.With
      true
    }
  }

  /** The giver of the escort `q` fell: it has failed, and is no longer held (picked up again, it is
    * afresh). Whether they had been walking with its player. */
  def fail(q: QuestDef): Boolean = synchronized {
    if (q == null || !q.isEscort || !has(q.id) || states(q.id) != QuestState.Active) false
    else { states(q.id) = QuestState.None; counts(q.id) = 0; true }
  }

  /** The giver of the escort `q` is home: it is done. Whether they had been walking with its player. */
  def deliver(q: QuestDef): Boolean = synchronized {
    if (q == null || !q.isEscort || !has(q.id) || states(q.id) != QuestState.Active || counts(q.id) != Escort.With) false
    else { states(q.id) = QuestState.Done; true }
  }

  /** A mob with this character id was killed by the log's player: one more for each active quest
    * that counts it and isn't full, each handed to `counted`. Allocates nothing. */
  def killed(mobCharacter: Byte, counted: QuestDef => Unit): Unit = synchronized {
    val quests = QuestDef.countingKillsOf(mobCharacter)
    var i = 0
    while (i < quests.length) {
      val q = quests(i)
      if (states(q.id) == QuestState.Active && counts(q.id) < q.count) {
        counts(q.id) += 1
        counted(q)
      }
      i += 1
    }
  }

  /** Hand `q` in: whether it was active with every kill made. Never an escort, which is done as its
    * giver is brought home (`deliver`). */
  def turnIn(q: QuestDef): Boolean = synchronized {
    if (q == null || q.isEscort || !has(q.id) || states(q.id) != QuestState.Active || counts(q.id) < q.count) false
    else { states(q.id) = QuestState.Done; true }
  }

  /** Give `q` up, its kills with it (an escort's giver, wherever they are, gone back where they were
    * picked up): whether it was active. */
  def abandon(q: QuestDef): Boolean = synchronized {
    if (q == null || !has(q.id) || states(q.id) != QuestState.Active) false
    else { states(q.id) = QuestState.None; counts(q.id) = 0; true }
  }

  /** Quest `id` as someone else says it is (the server to a client, a zone to the next): nothing for
    * a quest there isn't or a state there isn't, and no more kills than it asks for. */
  def set(id: Int, state: Byte, progress: Int): Unit = synchronized {
    if (has(id) && QuestState.isOne(state)) {
      states(id) = state
      counts(id) = if (state == QuestState.None) 0 else Math.max(0, Math.min(progress, QuestDef.get(id).count))
    }
  }

  /** Nothing taken, nothing handed in. */
  def clear(): Unit = synchronized {
    java.util.Arrays.fill(states, QuestState.None)
    java.util.Arrays.fill(counts, 0)
  }

  /** Every quest taken or handed in, in id order: what is carried through a gate, and what an
    * arrival's client is sent. */
  def entries: Seq[QuestLog.Entry] = synchronized {
    states.indices.filter(i => states(i) != QuestState.None).map(i => QuestLog.Entry(i, states(i), counts(i)))
  }

  /** As `entries` say, and nothing else. */
  def restore(entries: Seq[QuestLog.Entry]): Unit = synchronized {
    clear()
    entries.foreach(e => set(e.quest, e.state, e.progress))
  }

  override def toString: String = entries.map(e => s"#${e.quest} ${if (e.state == QuestState.Done) "done" else e.progress.toString}").mkString("QuestLog{", ", ", "}")
}

object QuestLog {
  /** A quest in a log: which (its id, 0 to 255), where its player is with it, how many kills it has. */
  final case class Entry(quest: Int, state: Byte, progress: Int)
}
