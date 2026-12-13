# The MMO

One world everybody online shares, instead of matches of a few: the top bar's **MMO** tab brings up
its page, where the player picks who to go in as, and they go in and stay until they leave. It
was built on 2026-11-16 as a first version to try out (the capacity research before it is in
`plans/mmo-findings.md`), in which everyone heard everything said in the world, as in a match. Since
2026-11-21 **each player is told only what is near them** (*Told only what is near*), which is what
lets it hold a thousand and more rather than a match's worth (*How many it holds*). Since 2026-11-22
it is **zones joined by gates** (nine, ten since the Hollow came west of the Necropolis on
2026-11-27, eleven since the Tangle came south of it and twelve since the Aerie came north of it, the same
day, thirteen since the Shogunate came east of the Archipelago, the next, fourteen since the Metropolis came
south of it, the same day, fifteen since the Arcanum came into the grid's empty cell south of that, 2026-12-12, and
sixteen since the Carnival came east of the Metropolis, a sixth column's first, the same day, seventeen since the
Ironpeaks came north of it, east of the Shogunate, 2026-12-13, and eighteen since the Reef came south of it, east of the
Arcanum, the same day: every cell of the grid a zone),
each played on a zone server of its own (*Cut into zones*,
*Crossing*): a player walks from one into the next through a gatehouse, carrying everything they have;
and a zone that fills has **copies** opened beside it, each a world of its own on a server of its own
(*Copies of a zone*), so the world holds as many as its zone servers have room for. Since 2026-11-24
its wilds have **mobs** in them, a kind of creature for each zone, living in camps (*Mobs*), and since
2026-11-25 each zone has **someone with a quest**: to kill so many of its mobs and come back
(*Quests*), and there is **gold** to be had: every mob drops some where it falls, for whoever picks
it up, every quest pays some, whoever dies drops all they carry, and somewhere in each zone's wilds
stands **a chest of it**, guarded, for whoever finds it (and in a zone four times as wide one in each of its lands: *Gold*, *The chest*). And since then each
zone's town has **people of its own walking its streets**, who keep its peace: whoever strikes another
player there is wanted, and every one of them comes for them (*Townsfolk*); and each town has **a shop, a
tavern and a bank** to walk into, each building's inside a zone of its own, its peace kept by people
of its own (*Buildings*); and since 2026-11-29 **the shop's keeper sells**, behind its counter, the items
that lie on the ground, for gold: a heart for what a fight drops, the rest for what an errand pays
(*Shops*), and **the tavern's barkeep pours a cheap beer**, drunk at the bar: the drinker's room sways and
doubles, and everyone sees them sway and hiccup (*Taverns*); and since 2026-12-05 **any of a town's people may be
hired**, for 2,000 gold, to walk with whoever paid them for an hour and fight beside them as a player of their look
would, up to six at once: the mobs in a fight with any of them or their hirer, and whoever does their hirer or any of
them harm or whom their hirer strikes, until they are killed, the hour is up or their hirer leaves the world, our party
a pane of the HUD of its own (*Hirelings*); and since 2026-12-07 **each tavern has a pit**: whoever is in it challenges the
room to a duel, three a side or a free-for-all, the room offers odds and bets on who wins, the bout is fought on a match server
while anyone else in the tavern may watch it, and the book pays out (*The tavern's pit*). And in each town **a traveller waits to be taken home** to the zone whose ground
is theirs: one player in the world at a time takes them, and they walk with whoever took them, fight
the mobs that fight either, come back with them if they die, and if they are killed (by a mob, or by
anyone else for the mischief of it) the escort has failed and they are back where they waited for
whoever reaches them first (*Escorts*). And since 2026-11-28 **every zone has bots of its own walking it as
its players do** (*Bots*): taking its quests, clearing its camps, picking up its gold and dropping it all
when they die, coming and going through its gates, sixty-six of them while nobody else is in it and fewer as
players come, and going where its players are; most leave everyone be until struck, and one in five sets upon whoever it sees out in the
wilds. Nothing on a player's screen tells one from a player. And since that day **every zone has two
wonders** out in its wilds (*Wonders*): places made to be found and looked at, each with something very big
standing in it (a dragon's skeleton to walk under the ribs of, a pit of ghost-fire in a ring of monoliths),
its name lettered as it is walked into. And since 2026-12-08 **beneath each wonder is an adventure** (*Adventures*):
a door of rune slabs at the wonder down into a hall of its own, a copy for each party, down which the zone's mobs come
in waves. A match is told as it always was: none of this is a match's.

## The world: The Realm

17,340 cells by 8,700 (14,460 until the Carnival began a sixth column), made by `scripts/generate_realm.py` (scripts/CLAUDE.md,
*The MMO's world*) and written as its zones, a map each (*Cut into zones*): no map is all of it.
Eighteen zones on a grid of blocks 2,880 cells across (**four times as wide as they were until
2026-12-11**, when a block was 720 and the world 3,660 by 2,220: *Four times as wide*, below), six columns by three rows (the nine
on three by three, west of them the Aerie, the Hollow and the Tangle, east of them the Shogunate, the
Metropolis and the Arcanum, and east of the Metropolis the Carnival, a sixth column's middle, the Ironpeaks north of it
and the Reef south of it: a grid that grows, a cell of it left empty until its zone comes, every cell a zone since the
Reef, *The grid*, below), **each a
shape of its own** (a hook of land round a frozen bay, a ring of country round a lake, islands, a pinwheel of
valleys, a delta, a spiral of peaks in a sea of cloud, a fan of peninsulas under a mountain, a grid of straight-edged
city blocks on canals, a disc broken into shards over chasms of aether, a horseshoe of downs round a bay with a pier
across it, a staircase of terraces, a starfish of dry sea floor round a drowned city), its region (the ground of a theme of characters, its town) somewhere in it and not always
in the middle, its wilds several lands that look nothing like one another, and whatever of its block
is not its ground the sea (the Aerie's of cloud) or the range that closes it in. A border runs between every two blocks, with
a gatehouse at the end of a long pass where the road between them crosses it, and the sea lies all
round. It is played as its zones (*Cut into zones*), not whole, and **since 2026-12-11 no file is the
whole of it** (plans/mmo-bigger-world-1-maps.md): `worlds/the_realm.json` was, 22 MB, read only by tests
and tools, and at four times the zones' width would have been 340 MB and wider than a map may be. Each
zone's file says where its map lies in the world (`origin`), and a map of the world, when one is wanted,
is drawn from the zones laid out by that.

| | far west | west | middle | east | far east | furthest east |
|---|---|---|---|---|---|---|
| **north** | The Aerie (`clouds`) | The Tundra (`snow`) | The Wildwood (`sky`) | The Archipelago (`sea`) | The Shogunate (`blossom`) | The Ironpeaks (`ironpeaks`) |
| **middle** | The Hollow (`dusk`) | The Necropolis (`night`) | **The Citadel** (the hub, `sky`) | The Colony (`space`) | The Metropolis (`cityscape`) | The Carnival (`carnival`) |
| **south** | The Tangle (`jungle`) | The Cinderlands (`volcano`) | The Dunes (`desert`) | The Acropolis (`sky`) | The Arcanum (`arcane`) | The Reef (`reef`) |

- **Six are the large maps' own arenas**, made by the same generators, each with a rim of its own
  border round it (the forest, the sea, the pines, the moat of lava, the cemetery's wall, the
  mesas); **the Colony** is the hand-drawn space map's deck in a pit of open space. Each is as big as
  its map is, and plays as it does.
- **Six are towns, made for the world** (`scripts/realm_places.py`), of the town's own tiles (houses
  with timbered walls under red roofs, halls of dressed stone under slate, thatched cottages, a
  castle's stone, marble, market stalls, statues, banners, street lamps: scripts/CLAUDE.md, *Tile
  Sprites*). None is symmetric: no match is played there, and a town of four quarters alike read
  as a pattern, not a place.
  - **The Citadel** is the hub, where everyone arrives, and the castle's ground, which the medieval
    characters had none of: a walled town round a fountain, a moat round its wall with a drawbridge
    at each of four gates, avenues in from the gates to the plaza, a ring road under the wall, and a
    grid of streets five wide between. Its four quarters are each their own: **the castle** (a keep
    in its bailey, parade grounds before its gates, barracks along the avenues), **the market** (a
    square of stalls in rows round a fountain, a guildhall of three wings, warehouses under
    thatch), **the houses** (blocks of small houses round gardens, greens with a well), and **the
    cathedral** on its court with a park beyond it (lawns in flower, a pond, walks).
  - **The Acropolis** is Greek myth's: a temple city on a plateau ringed by cliffs. The great temple
    stands in the middle in its colonnade, sacred ways run in from the four gates between columns,
    statues and cypresses, and round it are a theatre (arcs of marble seats about its floor), the
    agora (two stoas, stalls, a fountain), a sanctuary of pools in broken colonnades with a round
    shrine, and villas among their vines.
  - **The Hollow** (2026-11-27) is the gothic characters' (the Vampire's, the Dullahan's, the Lich's): a
    crooked town under a castle, at dusk. A wall of castle stone round it with towers at uneven angles and
    a gate on each side, a ring road under the wall, maples along it, and in the middle a statue in a bed
    of fallen leaves on a round of flagstones. **The castle**, the Count's, in the north-west: wings round a keep in a bailey of dead
    lawn behind black iron, statues at its gates, its gatehouse the bank; **the square** off the middle to
    the south-east, cobbled, its clock tower and the inn; **the old town** east, rows of houses under slate
    along lanes that never quite meet; **the churchyard** south-west, a chapel among graves in threes, a
    lantern at the head of each row, cypresses along its fence; **the harvest market** south of the square,
    stalls, haystacks and rows of pumpkins.
  - **The Tangle** (2026-11-27) is the swamp's and the jungle's beasts' (the Mudslinger's, the Hydra's, the
    Gorilla's): a stilt-town round a great tree, most of it deck over a lagoon of the delta's black water,
    the jungle standing round the lagoon in a ring of great trees and mangroves. Boardwalks seven wide in
    from the four ways to the tree and round it in two rings, water and islands of mangroves between,
    glowing toadstools along their edges for its lamps. In the middle **the Great Tree**, a mass of
    great trees on a mound of moss with glowcaps at its foot and a deck all round it, and behind it, under
    its roots, **the vault** of stone that is the bank; **the longhouses** up the screen to the north-west,
    thatched halls each on a deck of its own (one of them the tavern); **the floating market** to the
    north-east, stalls in rows on a wide deck, its hall (the shop) and boats moored at its edge; **the
    landing** east of the tree, crates and boats tied up, open water past it; **the frog pools** to the
    south-west, lily pools in mangroves with decks between and thatched huts. Its people are all beasts
    (*Townsfolk*).
  - **The Aerie** (2026-11-27) is the sky's (the Stormcaller's, the Cloudrunner's, the Valkyrie's, the
    Griffin's): an eyrie-town on the summit of its spiral, white stone under blue slate, brass on everything,
    a balustrade of marble round it with the summit's pines and boulders beyond. Ways in from the four gates
    to **the Roost** in the middle, a round perch-tower of marble with columns at its foot on a plaza with a
    wind-rose let into it in midnight paving set with gold stars; **the Observatory** up the screen to the
    north-east, wings of marble under slate round a court of star paving where crystals stand, a rotunda in
    its far wing (its bank); **the Storm Spire** east of it, a keep with a ring of lightning rods round it;
    **the Landing** down the screen to the south-east, an open field of flagstones hung with banners in two
    lines, stalls along its far side, between the ways the two roads come in by over their bridges; **the
    Mews** to the north-west, rows of small houses with the rocs' nests in the yards between them (one of
    them the shop); **the Valkyries' hall** to the south-west, the biggest house in town, three wings round
    two courts (the tavern).
  - **The Shogunate** (2026-11-28) is the Samurai's, the Yokai's, the Assassin's and the Monk's: a castle town
    at the pivot of its fan, under its mountain, a wall of white plaster under a cap of tiles round it with
    bastions of stone standing out into the moat outside it, red bridges where its four ways cross the moat,
    cherries and maples along the green inside, and in the middle a cherry on a round of fallen petals in a
    square of flagstones, a ring of stone lanterns round it. **The castle** up the screen to the north-west, on
    an island in a moat, its edge a base of stone, red bridges to it from the north way and the west, cherries
    along its bank, and in a court of gravel the keep, white walls between dark timbers under blue-grey tile,
    its upper tier standing in its lower's roof; across the street from its south bridge **the Rice
    Exchange**, a storehouse of white plaster under slate (the bank). **The temple garden** to the north-east,
    a pond with a red bridge straight over it, the temple's hall beyond it and a small pagoda, walks in from
    two ways between torii and stone lanterns. **The market street** down the screen to the south-east, one
    long street of small shops facing each other, stalls before them and lanterns at the alleys (one of them
    the shop, the Lantern Market). **The dojo** to the south-west, a hall round a yard of gravel; and down
    the screen from it **the tea houses**, thatched among cherries, the biggest of them the Jade Teahouse (the
    tavern).
  - **The Metropolis** (2026-11-28) is the city's (the Tesla's, the Glitcher's, the Photon's, the Graviton's, the
    Nanoswarm's): **the Core**, a disc of the city inside a ring of towers, their walls lit in windows of amber and
    cyan, their roofs of two heights edged in neon, broken only where its four avenues of steel go out to the strip,
    a ring road of asphalt inside them that nothing stands on. In the middle **the plaza**, a square of steel set with
    sixteen panels of lit glass, a plasma core on a plinth of the deck's teal plate in a ring of eight masts where a
    fountain would be. Up the screen to the north-east **the Exchange**: the Data Vault (the bank), a glass tower in
    three wings round a forecourt of lit glass, masts at its corners. Down the screen to the south-east **the
    arcade**: two rows of small fronts facing across a street, a neon sign against every one, the brightest street in
    the game, Byte and Bolt (the shop) on its corner nearest the plaza and the Neon Noodle (the tavern) along it. Up
    the screen to the north-west **the labs**: two courts of teal plate with a small tower at each corner, force
    fields for fences and a plasma core in each. To the south-west **the transit hall**: one long hall, a deck of
    teal plate before it, containers and crates at its end. Elsewhere small towers on the asphalt, a sign against
    each, and masts. Steel is laid there only square to the grid (scripts/CLAUDE.md, *What the Metropolis's
    taught*).
  - **The Arcanum** (2026-12-12, plans/mmo-bigger-world-zone-arcanum.md) is the casters' who had no ground of their
    own (the Warlock's, the Enchantress's, the Runesmith's, the Alchemist's, the Puppeteer's, the Astronomer's, the
    Chronomancer's, and the Shapeshifter's, a transmuter, its one who strikes from beside; never the Wizard's): **the Collegium**, a college of mages on the hub its country
    broke from, pale stone under slate inside a balustrade of marble, crystal growing in the green beyond it. Its
    four ways meet in **the quadrangle**, a square court of the Aerie's star paving with lawns of violet grass in its
    corners, a ring of rune stones at its heart and a cloister of columns along two sides. Up the screen to the
    north-east **the tower with no top**, a round tower of marble broken off short with its rubble round its foot, and
    the hall at its foot the bank (the Vault Below), and beside it the stargazers' college, a hall and two wings round a
    court with a telescope in it. Down the screen to the south-west **the refectory**, a long hall with a wing at
    either end round a court, the tavern (the Spilt Inkwell), and the masters' houses in rows below it. To the
    south-east **the apothecaries' rows**, small houses along lanes with alchemists' glassware in their yards, one of
    them the shop (the Apothecary). To the north-west **the scriptorium**, four small halls each round a court strewn
    with pages, a shelf of books in each. Rune stones light its ways (half a zone's first: its shopkeeper, its barkeep
    and its shop's pet come with its second, *Shops*).
  - **The Carnival** (2026-12-12, plans/mmo-bigger-world-zone-carnival.md) is the showfolk's (the Jester's, the
    Gambler's, the Puppeteer's, the Bard's, the Musician's, the Chef's, and the Rogue's and the Shapeshifter's, its two
    who strike from beside): **the Ringside**, the winter quarters of a fair that never wintered, on the bay's west shore
    at the head of its pier, a hedge round it lit by festoons of lanterns and the downs' copses beyond. Its four ways meet
    at **the ring**, a round of sawdust kerbed with cobbles, a festoon at its heart and painted wagons parked nose to tail
    round its rim. Up the screen to the north-east **the ticket hall**, a long hall of stone under red tiles with a wing at
    either end, the bank (the Box Office), and the showmen's offices behind it. Down the screen to the south-west **the
    cook tent**, a timber hall in two wings round a yard of crates and barrels, the tavern (the Greasepaint), and the
    cooks' booths in rows below it. To the south-east **the prize booths**, small booths along lanes with game stalls in
    their yards, one of them the shop (the Prize Booth). To the north-west **the caravans**, the showfolk's wagons parked
    in rows on the green among four thatched cottages. Its east way runs straight out onto the pier's boards (half a
    zone's first: its shopkeeper, its barkeep and its shop's pet come with its second, *Shops*).
  - **The Ironpeaks** (2026-12-13, plans/mmo-bigger-world-zone-ironpeaks.md) is the smiths', the stone folk's and the
    high places' beasts' (the Earthshaker's, the Golem's, the Cyclops's, the Blacksmith's, the Runesmith's, the Warden's,
    and Fenrir's and the Bear's, its two who strike from beside): **Anvilgate**, a walled forge town at the foot of the
    second terrace, a round wall of dressed stone with a gate on each of its four ways, braziers along it, firs on the
    slopes past it. Its ways meet at **the square**, cobbles round a forge with braziers about it and anvils set round its
    rim. Up the screen to the north-east **the foundry**, a long hall of stone under slate with a wing at either end round
    a yard of forges and anvils, the bank (the Strongroom), and the assayers' halls behind it. Down the screen to the
    south-west **the mead hall**, a timber hall in two wings round a yard of barrels and crates, the tavern (the Hammer and
    Horn), and the brewers' and coopers' sheds below it. To the south-east **the ironmongers**, rows of smiths' shops
    along lanes with anvils and forges in their yards, one of them the shop (the Ironmonger's). To the north-west **the
    miners' rows**, cottages under thatch with crates of ore between them. (Laid on the Ringside's plan of quarters, in
    its own wall, buildings and things: half a zone's first; its shopkeeper, its barkeep and its shop's pet come with its
    second, *Shops*.)
  - **The Reef** (2026-12-13, plans/mmo-bigger-world-zone-reef.md) is the sea's people's, left on its floor (the Kraken's,
    the Jellyfish's, the Pirate's, the Tidecaller's, the Serpent's, the Alchemist's, the Musician's, and the Shark's, its
    one who strikes from beside): **Low Water**, the forum of the drowned city in the middle of the starfish lived in
    again now the sea has gone out, the old marble wall round it with its towers, coral standing past it, shell lamps
    along its ways. Its ways meet in **the forum**, a square of mosaics, beds of coral grit in its corners with a coral
    tree in each, a ring of the old statues at its heart round a lamp of a great shell, and a colonnade of the old columns
    with stalls under awnings between them along its north and west sides. Up the screen to the north-east **the
    counting house**, a long hall of marble under red tiles at the foot of the old treasury (a round of marble with no
    roof, its fallen stones round it), the bank (the Counting House), and the harbour hall beside it. Down the screen to
    the south-west **the diving bell**, a round hall of stone under slate set on the sand like the bell it is named for,
    the tavern (the Diving Bell), the divers' sheds beside it and their houses in rows below. To the south-east **the
    beachcombers' rows**, small houses along lanes with crates of what the tide left in their yards, one of them the shop
    (the Beachcomber's). To the north-west **the drowned houses**, four marble halls roofed again in red tiles round courts
    of mosaics, an old column standing in each. (Laid on the Collegium's plan of quarters, in its own stone, buildings and
    things: half a zone's first; its shopkeeper, its barkeep and its shop's pet come with its second, *Shops*.)
- **A region is entered by its ways in**: a way nine cells wide through its rim on each side its
  zone's layout says (`ways`: three or four of them; seven planks over the Archipelago's sea and the
  Tangle's lagoon, a deck seven wide over the Colony's open space, a drawbridge over the Citadel's moat,
  seven of steel through the Metropolis's ring of towers),
  for a road or a trail to leave by.
- **A zone is a shape, not a box** (the owner's, 2026-11-26: each zone was "just a box", a square with
  its region in the middle and a ring of wilds round it, and all nine were the same box; each was to be
  a unique shape with several distinct looking sub-areas, larger than it was, its town where it suits
  the shape). A zone's ground is laid out by hand (`generate_realm.ZONES`): **lobes**, rounds and
  lengths of ground each one of its lands, which together are its shape, their outline wandering as a
  coast does; what its block has besides is the sea (the world's edge, and wherever the layout says),
  a lake cut out of the ground, or **the range that closes it in** (what closes its biome in:
  mountains behind pines, forest behind a hedge, mesas, basalt), as deep as the block has room for.

  | Zone | Its shape | Its town |
  |---|---|---|
  | The Tundra | a hook of land round a frozen bay, the ice out in the bay walked on, the sea north and west of the bay; south of it the crags run west to the pass to the Aerie's gate | south-east, on the snowfields |
  | The Wildwood | a ring of country round a great lake, the sea to the north | south-west of the lake |
  | The Archipelago | thirty islands in the sea, joined by boardwalks, and a strip of mainland along each of its three borders: a ring of four islands round the town's lagoon, a wider ring beyond it, and a third out to the mainland, each island the size one always was (three to five hundred cells across) and each boardwalk as long (fifty to a hundred and ten cells); six islands and boardwalks of that length until the zone was made four times as wide (2026-12-11), when the six would have been a thousand cells across each and the town a dot in a sea as wide | on islands of its own in the lagoon |
  | The Necropolis | a long country winding from its north gate to its south, the sea to the west | on its east side |
  | The Citadel | the hub: four valleys curling out from the town like a pinwheel's arms, forest and hills between | in the middle |
  | The Colony | a dust plain with five canyons running east from it, like the fingers of a hand, to the lands along its border with the Metropolis (three canyons until the zone was made four times as wide: they are as wide as they were, two hundred cells and a little more, and there are two more of them): two to the crystal flats, the road's to the salvage fields and its gate, two to the scrub; crags standing out of the plain, which runs out along its north and south roads | in the west, on the plain |
  | The Cinderlands | a ring of burnt country round a caldera full of lava, the sea west and south | north-east, off the ring |
  | The Dunes | the lost city in the north-east, mesas west of it, the sand sea running down to the coast | in the lost city |
  | The Acropolis | a headland in the sea, capes and terraces below the temple city on its height | toward the north |
  | The Tangle | a river's delta: the river in through the north-east range, and at its apex channels of black water fifty to sixty cells wide (flown over, not walked) fanning west and south to the sea, as wide as they ever were and more of them since the zone was made four times as wide: the west arm and the south arm, a middle one between them down the east of the town's island, one between the town's island and the west island and one across the west island to the sea, a backwater off the river round the north of the canopy's island, and one across the east bank; its land what lies between them: the north bank (the canopy, the mangroves in its north-west, the north gate), the canopy's island under it, the town's island (the orchid glades, reached by bridges and no other way) and the long island east of it, the west island in two (more mangroves), the east bank (the sunken temple and the east gate, and across a channel the blackwater in the south-east); the sea west and south | on the middle island |
  | The Hollow | two hollows and the gorge between them: a ridge of maples and crags across its middle, the road and the river through it together; north of it the town's pumpkin fields (running on down the border with the Necropolis) and the russet wood, south of it the moors round a tarn and the manor grounds, the briars down the west side by the hill path round the ridge; the sea west | north-east, in its fields |
  | The Shogunate | a folding fan: the town at its pivot, south-west of the middle, under the mountain that fills the block's south-west corner (the range one mass there behind a fringe of bamboo, rising in levels to snow, gullies of bamboo and pine in it), and four long peninsulas spreading from it into the sea, an inlet between each two: the bamboo forest north, the paddies north-east and on round the north coast, the shrine steps east, the hot springs south-east under the southern crags; at their tips a trail goes from one to the next over three long red bridges, the zone's own sight and its own fight (each tip has a horn of land toward the next one's, so a bridge is fifty to ninety cells, a bridge's length, where the inlet behind it is three hundred wide); the blossom groves round the town; the sea north and east, and south the Metropolis, across a border | at the pivot, under the mountain |
  | The Metropolis | a grid of straight-edged blocks on canals, the one zone laid out square (`straight`): seven columns of blocks by seven rows (three by three until the zone was made four times as wide: a block and a canal are the size they were, three to four hundred cells and forty, and there are forty-nine blocks where there were nine), the strip the nine in the middle, the town in the middle one of those, the stacks the two west columns from the strip's row down, the green belt the two north rows west of the reactor park, the reactor park the two east columns down to the strip's last row, the docks the two south rows east of the stacks; each block's edge a quay of steel exactly three cells wide, the canals between them forty wide and the sea round them, every way across a canal a bridge square to it; a street down every column and across three of the rows, straight, turning square at their corners; the sea east and south | in the middle block |
  | The Arcanum | a shattered disc: a round country broken into five great shards drifted a little apart from the hub they broke from, the town on the hub, chasms of glowing aether between them (the zone's sea, flown over as water is) and every way over a chasm an arch of old flagstones; each shard a curved slab of two arcs about the hub with a crack of aether in from its rim, a ring of trail round all five a little past their middles bridging each chasm between two, the hub and the north shard the rune fields, the library's ruins on the west-north-west shard by the Acropolis's gate, the alembic marsh east-north-east, its east road to the Reef's gate swung up through it to its north end and down its outer rim (2026-12-13), the observatory heights and the crystal gardens south on the world's edge | in the middle, on the hub |
  | The Carnival | a horseshoe round a bay: one long curve of seaside downs open to the sea on the east, its back down the west by the Metropolis's border and its two arms along the north and the south, the bay between them; a pier of boards a hundred and sixty cells wide running out into the bay from the town and turning toward the south arm's tip, a strait between, which the road on to the Reef's gate crosses (2026-12-13); the midway down the back round the town, the big top grounds in the north-west corner and along the north arm's west half, the hall of mirrors' gardens along its east half with a maze of hedges standing in them, the ghost train's yards along the south arm with a hill over its tunnel and ponds in its hollows (turf trodden among their sidings since the Reef came south of them), the pier; a boating lake in the midway, a wood and a pond in the big top grounds | on the back's inner shore, at the pier's head |
  | The Ironpeaks | a staircase: three broad terraces stepping up from the Carnival's border on the south to a snowy peak in the north-east corner, a wall of mountain between each two that the road and the trails cross by cuts; the lowest terrace along the Carnival's border (the slag heaps west, the forge vale east round the town, which stands at the foot of the second, a sluice of lava down the vale's east end), the middle one from the Shogunate's border (the pine steeps west by its gate, the quarry east, its flooded pit), the highest back from both borders (the giants' causeway, stands of basalt in it); the road comes up from the Carnival's gate across the lowest terrace to the town, swung east into the vale and back, and on up through the wall by a cut and west along the middle terrace to the Shogunate's gate; a crag standing in each terrace, a quench pool and a tarn | on the lowest terrace's north edge, at the foot of the second |
  | The Reef | a starfish: five arms of dry sea floor spreading from a drowned city in the middle, trenches of deep water between them (the sea, flown over), the tips of four of them joined two by two by causeways of coral grit; the drowned city round the town and down the south-west arm, the coral forest along the west arm, its tip along the Arcanum's border by its gate, the wreck field up the north arm to the Carnival's gate, the Carnival's pier the way to it, the kelp woods along the east arm and the tide flats down the south-south-east one, their tips hooked toward each other and joined, the south-west's and the west's the same; a wide bay of the sea between the north and the west arms; a reef of rock standing in each arm | in the middle, on the drowned city |
  | The Aerie | a spiral: the town on the summit in the middle, and one arm of ridge leaving it north as a causeway and going round it nearly twice (once, until the zone was made four times as wide: the arm is three hundred cells wide, about what it was, and goes on): the first winding west, south and east and stopping short of the causeway (the star court, then the eyries), a causeway out from its end to the second, which goes north, west, south and east again (the windswept steps, then the high meadows), and outside that, south and east, a third arc of the meadows with both its gates off it; a moat of cloud fifty cells wide, more or less, between each winding and the next all the way (flown over, as water is: each shoots at the next across it); four islands of dark slate in a chain across the north-east, a bridge from each to the next and one back to the second winding (the storm fields); both roads leave the town straight over the three moats by a short bridge each, the trail goes the long way round; the cloud west and north, all round the world's edge | on the summit, in the middle |

  Each is **larger than it was**: its block was 720 cells across from 2026-11-26, where it had been 480
  (the ground of its wilds that can be walked 230,000 to 295,000 cells where it was 136,000 to 171,000),
  and is 2,880 since 2026-12-11, with 3.3 to 5.8 million cells of ground to walk (*Four times as wide*,
  below). A way is never stopped by the
  shape: where a road or a trail crosses a range it goes by a cut through it, and where it crosses
  water by a bridge seven wide (the Archipelago's islands are joined by boardwalks, and a trail
  crosses the Citadel's millpond). A shot flies over water and lava as it always did, so a strait or
  the caldera is somewhere to be shot across, and no range is.
- **A zone's wilds are five lands, its sub-areas** (the owner's, 2026-11-24: the wilds were "blocky
  and boring", one ground with noise on it from rim to border; and 2026-11-26: several distinct
  looking sub-areas to a zone, each with mobs of its own, which they have had since that evening:
  *Mobs*). Each biome has five
  (`generate_realm.LANDS`), and each lobe of a zone's shape is one of them, so **a land is a part of
  the zone with an outline of its own**: the frozen bay, the hot springs on the north coast, the
  marsh east of the lake, a canyon, an island. A cell is the land of the lobe it is deepest in; the
  line between two wanders, and within nine cells of it the two lie in patches across one another.
  A zone's camps each say which land they stand in (`Camp.area`: *Mobs*), every land has camps, and
  **every land has a mob of its own** (`generate_realm.MOBS`): what lives in a camp is its land's.

  | Zone | Its lands |
  |---|---|
  | The Wildwood | the downs (flowers and long grass, standing stones), the old wood (thick, leaf litter and moss, toadstool rings, stumps), the mire (wet mud, pools in reeds, thorns), the glades (moss, toadstools for trees), the lakes |
  | The Citadel | the fields (wheat, ploughland with its scarecrow, paddocks behind fences), the orchards (trees in rows, vines), the pastures, the woodlots, the heath |
  | The Tundra | the taiga, the ice fields (ice underfoot, cracked, holes in it, blocks of it), the crags, the snowfields, the hot springs (grass and pools in the snow) |
  | The Archipelago | the strand (shells, tide pools in coral), the jungle, the tide flats (pools everywhere, the road a boardwalk), the dunes, the coves (bluffs) |
  | The Necropolis | the dead wood, the burial fields (plots of graves in rows), the fen, the cypress walks, the broken town (lengths of wall, paving) |
  | The Colony | the dust plain (cracked earth), the canyons, the scrub, the salvage fields (landing pads, stacked crates, wrecks), the crystal flats |
  | The Cinderlands | the burnt forest, the lava fields (pools of it everywhere), the ash dunes, the basalt stands, the glass flats |
  | The Dunes | the sand sea (ripples, nothing else), the mesas, the oases, the boneyard, the lost city (rows of columns, walls) |
  | The Acropolis | the olive groves and vineyards, the cypress hills, the meadows, the fallen temples, the terraces |
  | The Tangle | the mangroves (wet ground, black pools with mangroves standing in their edges on their stilt roots, clumps of mangroves, reeds, the road a boardwalk), the orchid glades (moss and flowers over the grass, giant flowers alone and in rings, clear pools in reeds, a copse of great trees here and there), the canopy (great trees nearly half of it, leaf litter and long grass under them, glowing toadstools on stumps, black pools, outcrops of rock), the blackwater (wet mud, black pools everywhere, dead trees and thorns, glowing toadstools, bones), the sunken temple (paving through moss, lengths of wall, halls of statues and urns, mounds of rock in levels that were pyramids, rings of statues round an urn) |
  | The Aerie | the high meadows (alpine grass, long grass and flowers in drifts, tarns, copses of pine, rings of standing stones, sheepfolds behind fences), the windswept steps (pale gravel and paving-stone, a little grass in the lee of things, crags in clumps, rings of standing stones hung with banners), the eyries (brown earth and gravel, crags, the rocs' nests in twos and threes with bones about them), the storm fields (dark slate, the space arenas' violet glass standing on it in clumps, rings of lightning rods, pools of rain), the star court (flagstones through grass, colonnades round floors of midnight paving set with stars, columns standing and fallen, crystals, statues, lengths of marble wall) |
  | The Shogunate | the paddies (plots of standing water with rice in rows over nine tenths of it, lanes of grass between, haystacks, a scarecrow), the blossom groves (grass strewn with fallen petals under cherries in clumps and in orchards, koi ponds edged in sand, rings of stone lanterns), the bamboo forest (bamboo nearly half of it, fallen leaves and moss under it, a lantern and a rock in its clearings), the shrine steps (paving and moss in drifts over the grass, red maples, walks of torii with stone lanterns between them and statues), the hot springs (gravel with old snow lying on it, grass in patches, pools among rocks everywhere, pines and the odd maple) |
  | The Metropolis | the neon strip (wet asphalt worn through to flagstones and cobbles here and there, shop blocks with signs on their faces and a vending machine at their corners on pavements of steel, plazas of steel and lit glass, signs and vending machines standing loose), the stacks (the space maps' teal deck patched with asphalt, server racks in long rows, cooling pools, landing pads), the green belt (lawn in flower and long grass, worn bare in places, trees in rows, flower beds behind hedges, ponds in stone rims), the reactor park (asphalt and teal plate and bare earth, pools of glowing coolant, plasma cores, lengths of force field, rings of masts round a core), the docks (flagstones with asphalt and cobbles over them, containers stacked in ragged clumps, crates, a crash site, puddles) |
  | The Arcanum | the rune fields (violet grass with motes of light in it, standing stones in long alignments over it and rune stones lit among them, rings of stones), the library's ruins (flagstones blown with pages through the grass, colonnades, lengths of wall, shelves of books standing and fallen), the crystal gardens (crystal grown in clumps and in beds, pools of aether), the alembic marsh (wet ground and pools in reeds, alchemists' glassware and cauldrons lit among them, dead trees), the observatory heights (gravel and paving, crags, the stargazers' brass, courts of star paving) |
  | The Carnival | the midway (the path strewn with golden sawdust and straw, turf trodden through it, game booths under striped awnings in long rows along lanes, festoons of lanterns), the big top grounds (turf and trodden earth, tents and painted wagons in camps, wagons in rings round fires, haystacks, a wood), the hall of mirrors' gardens (lawns and paving, clipped hedges in rows and round lawns, tall mirrors in gilt frames, statues, the maze of hedges), the ghost train's yards (gravel and bare earth with dead grass, the ghost train's cars in sidings and loose, sheds, dead trees, lanterns, ponds), the pier (boards over the water, booths in rows along it, festoons, crates) |
  | The Ironpeaks | the quarry (bare earth and pale bedrock in drifts, stacks of cut stone and derricks in rows, crags it is cutting into, its flooded pit), the forge vale (cobbles and slag lit by forges, anvils and forges in the smiths' yards, lengths of wall, a pool of lava here and there and the sluice), the slag heaps (near-black clinker and bare earth, rusted scrap in heaps, quench pools ringed with it, heaps of the mountain's spoil, dead trees), the pine steeps (thin grass under drifts of fallen needles, woods of dark firs, grey crags, stumps, a tarn), the giants' causeway (the basalt columns' tops for its floor, grass and earth in drifts, stands of basalt, rings of standing stones) |
  | The Reef | the coral forest (the seabed under drifts of pink coral grit, woods of branching coral standing as trees, coral, rock pools ringed with coral, rings of coral about a shell lamp), the drowned city (the seabed with the old streets' mosaics showing through it in drifts and flagstones, lengths of marble wall, columns and statues standing and fallen, colonnades in plots), the kelp woods (the seabed under drifts of stranded weed, woods of tall kelp swaying, rock, pools with kelp round them), the tide flats (wet sand, the seabed, mud and shells in drifts, pools everywhere ringed with rock and coral, boardwalks for its roads), the wreck field (the seabed and dark silt and weed, wrecks loose and in clusters: hulls' ribs, bows, anchors and cannon, chests burst open; crates, a wreck in a pool) |
  | The Hollow | the pumpkin fields (plots of pumpkins in rows on dark soil, a scarecrow to a plot, ploughland, haystacks), the russet wood (maples, the floor under them fallen leaves, stumps, toadstools, a lantern on a post), the moors (heather and gravel over the grass, tarns in reeds, rings of standing stones, tors), the manor grounds (gravel walks, clipped hedges, graves behind black iron, colonnades, statues and urns, lengths of garden wall), the briars (wet ground, thorns and bare trees, pools in reeds, a cauldron bubbling green here and there) |

  **A land is told from the next by what a screen of it shows**: its ground where the biome has
  another to give it (the mire and the fen are wet mud with grass in patches, the heath gravel and bare
  earth under heather, the fallen temples half paved, the ice fields ice), how wooded it is (a wood is
  two fifths trees and a field one in fifty), what its woods are (trees, giant toadstools, thorns,
  crags, cliffs in steps), and what is set out in it. Judged in the game, a screen at a time
  (2026-11-26): told by drifts of long grass and fallen leaves alone, the Citadel's five lands were
  one green country.
  A land is its own ground (the biome's, with drifts over it of that ground with a little something
  on it: long grass, fallen leaves, moss, drifted snow, cracked ice, shells, ripples, rubble, cracked
  earth, which are tiles like any other and cost a frame nothing: scripts/CLAUDE.md, *Tile Sprites*),
  how wooded it is and with what (a wood's edge its bushes, its heart its trees, in ragged clumps),
  its loose props, and **what is set out in it**: its *small things*, a few cells across and one or
  two to a screen (ponds in reeds, outcrops, copses, rings of stones or toadstools, a few graves and
  their lantern, a rick of hay), and for a land that is worked its *plots*, rectangles on a grid with
  lanes between (fields, paddocks, orchards, vineyards, plots of graves, landing pads, halls of fallen
  columns). No land's name is shown yet (*Not built yet*).
- **A river runs through most zones** (a zone's `rivers`, drawn by hand): the Tundra's from its
  eastern range down to the bay, the Wildwood's out of the lake to the sea, the Necropolis's across
  its south to the sea, the Citadel's in to its moat and out again to its millpond, the Cinderlands'
  of lava from the caldera to the sea, the Acropolis's down its west side, the Hollow's from its
  north-east corner past the town and through the gorge to the sea, the Tangle's of black water from its
  north-east range to the apex of its delta, where its channels (lakes cut out of the ground, fifty cells
  wide) take it on to the sea, the Shogunate's from its western range round the north of the town and up into
  its first inlet. Water in most, bridged in
  planks or stone wherever a road or a trail crosses it and every sixty cells besides, seven wide,
  reeds in its edge; **ice in the Tundra, a dry wash in the Colony and a wadi in the Dunes, walked
  across anywhere** (the wadi from the lost city's north-east edge round its east side and down to the oases:
  it ran on through the range to the block's edges until 2026-12-11, a gorge of open ground a thousand cells
  from any way once the zone was four times as wide); **lava in the Cinderlands**, bridged in stone; **black water in the Tangle**, bridged in
  planks (its channels only where a road or a trail crosses: bridges to the town's island and no other way). Where one crosses a range it runs in
  a gorge of its own. A shot flies over one as over any water. The Archipelago has none: it has the sea; nor
  has the Aerie, whose sea is cloud, nor the Metropolis, whose water is its canals.
- **Roads and trails are drawn by hand, zone by zone** (a zone's `roads` and `trails`), by the walk
  (*Four times as wide*, below: a road swung wide so its gate is minutes away, a trail wherever ground lay
  far from any way): a road seven
  wide from a way in to its region to the mouth of each of its gates' passes (the Archipelago's are
  boardwalks over the lagoon), and trails five wide out into every land, a signpost where each leaves
  a road and a place at its far end; the Cinderlands' is a ring round the caldera, the Wildwood's
  round the lake. There are **places to find and to fight over**, 310 to 534 a zone (sixteen to twenty-nine while a zone was 720 cells across: as thick over its ground as they were, and three of a kind in no round of it 700 cells across), each
  of the land it stands in (`realm_places.WILDS`):
  farmsteads with their fenced fields, hamlets round a green, orchards, lakes (frozen in the Tundra's,
  lava in the Cinderlands'), stone circles, groves with one mouth, hunters' camps round a fire, fishing
  hamlets and wrecks, chapels with their graves, crypt courts, outposts and crash sites, ruined forts,
  oases, caravans, obelisk courts, shrines and vineyards, in the Hollow pumpkin farms and witches'
  rings of standing stones round a cauldron, and in the Tangle lakes of black water ringed by mangroves,
  courts of its temple, hamlets of thatch on their decks, rings of statues round a giant flower and river
  boats aground, and in the Aerie tarns among boulders, shepherds' hamlets, shrines of columns on star
  paving and beacon towers, and in the Shogunate shrines behind a torii, orchards of cherry, ponds edged in
  sand, farm hamlets under thatch, groves of bamboo with one mouth, rings of stone lanterns and pagodas, and in
  the Metropolis outposts on pads of steel, crash sites, courts of tower walls round a plasma core, stacks of
  containers, rings of neon signs round a vending machine, landing pads and camps round a mast.
  Lights stand along the roads, each country's
  own (lamps, the graveyard's lanterns, braziers in the south, the Colony's masts, the Tangle's glowing
  toadstools, the Aerie's lightning rods, the Shogunate's stone lanterns, the Metropolis's masts). Until 2026-11-26 a
  trail ringed each region with a spur toward each corner of its block, the same in all nine.
- **Four times as wide** (2026-12-11, plans/mmo-bigger-world-5-world.md; the owner's, 2026-12-10: "make the
  zone maps in the MMO mode bigger again - we want to keep players engaged and want them to explore for a long
  time between finding new zones. The style and feel of all the zones is pretty decent right now"). A zone's
  block is 2,880 cells across where it was 720, sixteen times the cells, and the world 14,460 by 8,700. Its
  layout is still written in the cells of a block 720 across and laid out four times as wide
  (`generate_realm.SCALE`), with every size of a thing and reach of the game as it was (a road, a pass, a
  town, a place, a camp, a wonder: scripts/CLAUDE.md, *The scale*), and every layout was drawn again for the
  size, to three rules of the walk and one of its look:
  - **Opposite gates are three to four minutes apart by road** (a sprint is twenty cells a second, and a step
    straight across the screen two: `scripts/zone_walks.py`, which measures every zone by the game's own
    steps), where they were under a minute; **the town is a minute and more from every gate**; and **no open
    ground of its wilds is further than 400 cells' walk from a road or a trail**, so every land has a way into
    all of it. A road is made longer by where it goes, never by wiggling: each swings wide of the straight line
    through a second land, round a wood or a lake, by a wonder (the Citadel's four curl as its valleys do, the
    way a pinwheel turns; the Wildwood's west road goes down through the glades' south-west and up the border
    to its gate). Measured on the world as made (by road; the furthest ground by the walk):

    | Zone | Opposite gates | The town from its nearest gate | Its furthest ground from a way |
    |---|---|---|---|
    | The Tundra | east to west 3:21 | 1:12 | 385 cells |
    | The Wildwood | east to west 3:26 | 1:17 | 363 |
    | The Archipelago | east to west 3:25 | 1:06 | 328 |
    | The Necropolis | north to south 3:24, east to west 3:26 | 1:21 | 382 |
    | The Citadel | north to south 3:23, east to west 3:21 | 1:30 | 371 |
    | The Colony | north to south 3:27, east to west 3:13 | 1:28 | 364 |
    | The Cinderlands | east to west 3:18 | 1:22 | 396 |
    | The Dunes | east to west 3:14 | 1:23 | 383 |
    | The Acropolis | (two gates, north and west) | 1:22 | 396 |
    | The Hollow | north to south 3:47 | 1:27 | 368 |
    | The Tangle | (north and east) | 1:54 | 385 |
    | The Aerie | (east and south) | 1:13 | 294 |
    | The Shogunate | east to west 3:09 | 1:11 | 359 |
    | The Metropolis | north to south 3:07, east to west 3:18 | 1:10 | 372 |
    | The Arcanum | east to west 3:23 (since the Reef, 2026-12-13: its east road swung up through the marsh and down the rim, 2:42 as first written) | 1:07 | 378 |
    | The Carnival | north to south 3:29 (since the Reef: the pier to its south gate) | 1:17 | 381 |
    | The Ironpeaks | (two gates, south and west) | 1:26 | 382 |
    | The Reef | (two gates, north and west: 3:18 from one to the other by road) | 1:11 | 386 |

  - **Where a zone's feel is the grain of its shape, the grain is the size it was and there is more of it**
    (the orchestrator's reading of "the style and feel ... is pretty decent right now", held to): the
    Archipelago's islands and boardwalks (thirty islands where there were six), the Tangle's channels (fifty
    to sixty cells wide still, and eight islands and banks where there were four), the Aerie's arm and its
    moat of cloud (the arm goes round nearly twice), the Metropolis's blocks and canals (forty-nine blocks
    where there were nine), the Colony's canyons (five where there were three) and the Shogunate's three
    bridges (a horn of land at each tip, so a bridge is a bridge's length). Multiplied by four and nothing
    more, a channel was two hundred cells of water nothing was shot across, a boardwalk seven hundred cells
    long and the Archipelago's town a dot in a sea a thousand across. **Water a way crosses is a crossing's
    width**; a lake, a bay, a caldera that a zone's shape is made of is as much bigger as the zone.
  - **A lobe that would be a plain round a thousand cells across has something in it**: a wood standing in
    the Citadel's fields, mesas out in the Dunes' sand sea, crags on the Tundra's snowfields and the Colony's
    plain, spurs of the crater's wall the Cinderlands' roads go round (a layout's `ridges`: the zone's own
    range standing in its ground, walked round and shot round), leads of open water in the Tundra's bay.
  - **What a zone has, as thick as it was**: 563 to 963 camps (12,896 in the eighteen since the Reef's sights, 46,954 mobs), 310 to 534
    places, 104 to 187 curios (2,363 in the eighteen), sixty spots for its chest, twelve a land, and a chest standing in
    each of its five lands at once (*The chest*); its two wonders where they were in its shape, the six that
    stand in water put by their shores again (*Wonders*).
  - **What it costs a client** (measured 2026-12-11 on the M4 at 1080 lines, the world before and this one by
    turns on one build): **a frame is built as quickly and allocates what it did** (the render bench in the
    Citadel's town, a wood of the Wildwood's and the pass to the Citadel's north gate, two pairs: 0.97 to 1.03
    ms before and 0.96 to 1.01 now in the town, 0.85 to 0.89 and 0.96 in the wood, 0.97 to 0.99 and 0.92 in the
    pass; 4.3 to 4.6 KB a frame either way), and a minute of the live bench hunting from the town has as few
    late frames (0 and 3 before, 1 and 2 now). **The heap holds 88 MB more** (109 MB live in a zone where it
    was 21: the zone ready to draw is 96 to 99 MB, made ready in a third of a second by the loader), 450 to 530
    MB of the process's with the zone across a gate in hand beside it. **A world's first frame was longer, and
    is now shorter than it ever was** (2026-12-12, plans/mmo-bigger-world-6-play.md): as the world was first made
    four times as wide, through a gate 12.6 to 17.3 ms to build where it was 7.4 to 11.4, and out of a building's
    door back into its town 8.7 to 11.6 where it was 6.6 to 9.3, missing a refresh seven times of eight; the
    landmarks' textures and the Tab map's picture (1,480 texels a side where it was 800) handed to the GPU in it,
    and what the painters worked out of the zone (700 camps and 300 landmarks where there were 45 and 40). Now
    what is worked out of a map is made with the map by whoever loads it, and what goes to the GPU goes a little a
    frame in the frames after the first, behind the crossing's dark (client/render/CLAUDE.md, *A world's first
    frame*): through a gate 2.2 to 2.4 ms where the build before had 13.5 to 19.3, out of a door 1.0 to 3.1 where it had
    10.4 to 11.8 (the live bench at 1080 lines, the two builds by turns).
- **The blocks are walled off from each other** (plans/mmo-scale-3-regions.md, phase 2; the owner's
  hard borders): a border along every line between two blocks, from the sea to the sea, each block's
  half of it **a range five to twenty cells deep at the least** (it is as deep as the zone's shape
  leaves it: the range that closes a zone in runs on from its border to its ground), its face wandering, of what closes its biome in
  (pines and crags, forest behind a hedge with knolls in it, a palm wood, the cemetery's wall and a
  dark wood, crags, basalt, mesas, cliffs behind cypresses, maples and thorns before mountains, great trees
  behind bushes with palms among them and cliffs deep in it, mountain with gullies of pine and boulders, bamboo
  before a mountain that rises to snow with gullies of bamboo and pine in it; a
  range of rock has gullies of boulders,
  scrub or cactus in it, or its tops, all one height, are one flat field as wide as the range). Every
  one stops a shot as well as a walk: nothing is shot across a border. Until 2026-11-24 it was a hedge
  five cells deep in a straight line, with the sky showing behind it.
- **A road comes to its gate down a long pass** (the owner's, 2026-11-24: long hallways to walk down
  before a zone's barrier). Round each of the eighteen gates the border is a range 64 to 72 cells deep
  on each side of the line, and the road goes through it by a way eleven cells wide that **winds from
  side to side** (two bends, fifteen to nineteen cells each way: half as long again as the range is
  deep, about a hundred cells of walking a side, five seconds at a walk), so the gate is seen only
  from the last of it. Down it, against its walls, a light and a marker of the country's own by turns
  (banners, standing stones, statues, obelisks, columns, the Colony's crates); one wider room on the
  way; and before the gate **a court**, paved (cobbles, flagstones, the Colony's plating), wider, hung
  with banners, where an arrival stands. A pair of markers stands at its mouth, out by the trail.
  The same again on the far side, through the other zone's half of the range.
- **Where a road crosses the line is a gatehouse** (eighteen): the way through, the road's width,
  paved with runes in lines of light that glow at night, a tower of pale stone with a red banner down
  each face either side of each mouth, made of tiles of the gate's own so it reads as a door through
  the border from a screen away on any ground. Its way through is where one zone ends and the next
  begins: walking into it is crossing (*Crossing*). **And the next zone is there to be seen through
  it**: a zone's map shows forty cells of whatever lies past each of its borders (*Cut into zones*,
  its apron), so beyond the gate are the far towers, the far court and the pass going on, and beyond
  a border's range the next zone's own range and country, never the sky at the edge of a map.
- **A zone's wilds turn into the next zone's as they near its border** (the owner's, 2026-11-23: the
  way from one zone to the next should change as it goes, so the world is one place). From 110 cells
  off the line between two blocks while a block was 720 across, and 220 now it is 2,880 (`BLEND`, `Gate.BlendCells`: the scale's square root as deep again), patches of the neighbour's lands
  come in among a block's own (its ground, its trees and rocks, its road, the small things and places
  set out there, the range's own wall, what stands down the pass), and grow until the two are half
  and half on the line; the same patches carry on across it, and thin out over the same distance on
  the far side. So the road from the Citadel's farmland to the Tundra crosses frost, then snow among
  pines, before its pass, the pass's walls turn from forest to pines and crags as it winds, and the
  far side of the gate is that same ground with more snow in it. **The light turns with the
  ground**: each gate names the sky of the zone across (`Gate.sky`), and the grade a player is drawn
  under is their zone's mixed with that one's by the same share (`WorldData.skyShare`: a half on the
  border), so dusk falls on the way to the Necropolis before its gate and lifts at the same pace
  beyond it (*How it looks*). Until then a zone was one biome to its wall, and a gate was a door
  between two worlds: meadow and noon on one side, a graveyard at night on the other.
- **The grid is any rectangle of blocks, with cells left empty** (2026-11-27,
  plans/mmo-zones-1-groundwork.md: the world is to grow by five zones, a column west of the nine and
  one east). It is what `generate_realm.REGIONS` says: from the least column a zone has to the most,
  and the same of rows, and a cell of it no zone has is the sea. The nine are columns and rows 0 to 2;
  a zone added west of them is in column -1, one east of them in column 3. **The generator's own
  coordinates never move** (the Tundra's block begins where it always did, and a block of column -1
  below nought), and nothing the nine are made of is hashed by where the grid begins: each is made
  exactly as it was wherever no new zone touches it. **Each side of a zone's block is a border or the
  world's edge**: a border where a zone is past it, and where none is, whether the grid ends there or
  the cell is empty, the sea's margin of thirty cells beyond the block, no border and no apron (so the
  Tundra with nobody west of it is the Tundra as it was). A border runs along its line as far as there
  are zones on both sides of it; past that each side's half runs on into its own margin of sea. Where
  two zones' margins meet at an empty cell's corner (one beside it along a side, one along the next),
  each zone's map has its own and the world's file the older zone's: nobody walks in either. **A zone's
  place is said by the registry** (`WorldRegistry.mmoZoneCell`, its column and row, and
  `mmoNeighbour`, the zone past a side of it, or none), which the way home goes by (*Escorts*) and
  `WorldMapsTest` holds the maps to: every two zones side by side have a gate each to the other, and
  every gate leads to the zone past its side. **A zone's layout is written once, for the world as it will
  be**: a road or a trail to a gate across which there is no zone yet is left out until there is one
  (`GATES` has a row a gate, written once both its zones are), and the generator says so. The world's
  file is the rectangle with its least cell at nought: four columns since the Hollow, 2,940 cells by
  2,220, and five since the Shogunate, 3,660. **The Hollow is the first of the five** (2026-11-27,
  plans/mmo-zones-2-hollow.md): column -1, row 1, west of the Necropolis, whose west coast became a
  border with a gate in it (a road to it from the town, a trail off that road); the cells
  north and south of it are the sea until the zones there come, and its roads to them are written and
  left out. Every zone but the Necropolis kept its own ground cell for cell (`scripts/realm_compare.py`),
  the Tundra's and the Cinderlands' aprons taking the Hollow's corner in; the Necropolis was made again,
  its camps and its places where its own hash now puts them. **The Tangle is the second** (2026-11-27,
  plans/mmo-zones-3-tangle.md): column -1, row 2, west of the Cinderlands and south of the Hollow, the sea
  west and south of it. The Cinderlands' west coast north of its caldera became a border with a gate in it
  (a road west to it from the town through the basalt stands, the ring trail beginning off that road),
  and the Hollow's south margin a border (its road through the gorge on past the moors to the gate, written
  with the Hollow and left out till now). Every zone but those two kept its own ground cell for cell, the
  Necropolis's and the Dunes' aprons taking the change in; the Cinderlands and the Hollow were made again,
  their camps and places where their own hash now puts them (so four of their quests ask for anew:
  *Quests*). **The Aerie is the third** (2026-11-27, plans/mmo-zones-4-aerie.md): column -1, row 0, west of
  the Tundra and north of the Hollow, the world's north-west corner, so its sea (cloud) runs along the
  world's edge west and north of it. The Tundra's west coast south of its bay became a border with a gate in
  it (a road west through the crags from its south road, where a trail ended), and the Hollow's north margin
  a border (its road north from the town to the gate, written with it and left out till now). Every zone but
  those two kept its own ground cell for cell, the Necropolis's, the Wildwood's and the Tangle's aprons taking
  the change in (and the Tangle's people Skye, below); the Tundra and the Hollow were made again (so three of
  their quests ask for anew: *Quests*). With it the grid has no empty cell: four columns by three rows, all of
  them zones. **The Shogunate is the fourth** (2026-11-28, plans/mmo-zones-5-shogunate.md): column 3, row 0,
  east of the Archipelago, the world's north-east corner, the sea north and east of it, and south of it until
  the Metropolis came (its road south through the mountain to that gate written and left out till then). The
  Archipelago's east margin became a border with a gate in it (a road east through its coves from the town,
  where a trail ended, and a strip of mainland laid along that line as along its other two, so the border's
  range doesn't stand in the sea), so the Archipelago was made again; every other zone kept its own ground
  cell for cell, the Wildwood's and the Colony's aprons taking the change in (one of the Archipelago's quests
  asks for anew: *Quests*). With it the grid was five columns by three rows, the two cells south of the
  Shogunate the sea. **The Metropolis is the fifth and last** (2026-11-28, plans/mmo-zones-6-metropolis.md):
  column 3, row 1, south of the Shogunate and east of the Colony, the sea east and south of it (the one cell of
  the grid left empty, column 3, row 2, south of it). The Colony's east coast became a border with a gate in it (a
  road east to it from the town down the middle canyon, where a trail ran, its canyons ending in the border's
  range where they ran to the sea), and the Shogunate's south margin a border (its road south through the
  mountain, written with it and left out till now), so both were made again, their camps and places where their
  own hash now puts them (two of their quests ask for anew: *Quests*); every other zone kept its own ground cell
  for cell, the Acropolis's, the Archipelago's and the Citadel's aprons taking the change in. The grid is
  still five columns by three rows, the one cell south of the Metropolis the sea. **The Arcanum** (2026-12-12,
  plans/mmo-bigger-world-8-zones.md, the first of four zones added to the world made four times as wide) is that cell,
  column 3, row 2, south of the Metropolis and east of the Acropolis, the world's edge south and east of it (east
  until the Reef, a sixth column's, is built). The Metropolis's south and the Acropolis's east became borders with
  gates in them (the Metropolis's south street on along the sixth row and down the third column through its docks,
  whose last row runs to twelve of the layout's cells off the line now; the Acropolis's sea on its east given up for
  a road east from its town through its hills), so both were made again throughout; every other zone kept its own
  ground cell for cell, those whose aprons show either taking the change in. It was built in two halves (its ground
  and its people, then its sights and its services: its two wonders, the Unfinished Spell on the north shard and the
  Stacks in the library's ruins, the adventures beneath them, its six curios, Doctor Mortar in its apothecary, Brother
  Wort in its refectory and the Inkling in its shop), and between them it was in `WorldRegistry.MmoZonesAwaitingSights`:
  a zone of the world with its town, insides, mobs, quests and townsfolk and no wonders, curios, adventures,
  shopkeeper, barkeep or pet yet, which the tests that hold every zone to those pass over and hold to having none. The
  set is empty while every zone is whole, as it has been since its second half (2026-12-12).
  With it every cell of the five columns by three rows is a zone. **The Carnival** (2026-12-12, the second of the four)
  begins a sixth column, at (4, 1), east of the Metropolis; north and south of it the sea until the Ironpeaks and the
  Reef are built, and east of it the world's edge for good. The Metropolis's east harbour became a border with a gate
  in it at 483 (not at the east street's end, 385, where its pass would have run through the Sun Engine): its road down
  the town's south street, east along the sixth row's and up the last column a block to the gate, the reactor park's
  east column and the docks' two east blocks brought to twelve of the layout's cells off the line so the Carnival's
  ground comes over them; the Metropolis was made again throughout. It was built in two halves as the Arcanum was (its
  sights and services the second: the Grand Wheel out on the pier and the Laughing Gate in the ghost train's yards, the
  adventures beneath them, its six curios, Motley in its prize booth, Fiametta in its cook tent and the Balloon Pup in its
  shop), and was in `WorldRegistry.MmoZonesAwaitingSights` (and `map_audit.AWAITING_SIGHTS`) between them. **The Ironpeaks** (2026-12-13, the third of the four) is the sixth column's top, at (4, 0),
  north of the Carnival and east of the Shogunate, the world's edge north and east of it. It is the first zone added
  with two neighbours built already. The Shogunate's east coast became a border with a gate on the shrine steps' tip at
  350 (its sea kept north of its first inlet and south of its second, so the fan still opens onto the sea there): its
  trail east down the shrine steps a road on to the gate, its west to east 3:09 by road; the Shogunate was made again
  throughout. The Carnival's north road, written with it and left out till then, went in, to a gate at 260 up its back
  into the big top grounds: the Carnival was made again throughout too. Its ring of travellers closed with it (*Escorts*).
  It was built in two halves as the Arcanum and the Carnival were (its sights and services the second: the Sleeping Giant
  in the causeway's back wall and the Great Lift in the quarry, the adventures beneath them, its six curios, Torvald Horn
  in its ironmonger's, Haldor in its mead hall and the Pebble in its shop), and was in `WorldRegistry.MmoZonesAwaitingSights`
  (and `map_audit.AWAITING_SIGHTS`) between them; both were empty again until the Reef. **The Reef** (2026-12-13, the
  last of the four) is the sixth column's foot, at (4, 2), south of the Carnival and east of the Arcanum, the world's edge
  south and east of it: with it every cell of the grid of six by three is a zone. Two neighbours were built already. The
  Carnival's south road, written with it and left out till then, went in: on past the pier's end across the strait onto the
  south arm's tip and down to a gate at 590, so the pier is the way to the Reef, as its concept had it, the Carnival's north
  to south 3:29 by road; its ghost train's yards, the land all along that border, have turf trodden among their sidings
  since (gravel, earth and dead grass, none of the Carnival's own grounds, would have brought none of the Carnival into the
  Reef's strip by the border: *The world*, the blend); the Carnival was made again throughout. The Arcanum's east road,
  written with it and left out till then, went in swung (straight, its east to west would have been 2:42 by road): up from
  the hub through the alembic marsh's inner arc to its north end and down its outer rim to a gate at 285, north of the
  shard's crack, its east to west 3:23; the Arcanum was made again throughout. It closed the Arcanum's ring of travellers,
  the last (*Escorts*). It is built in two halves as the three before it were, and is in
  `WorldRegistry.MmoZonesAwaitingSights` (and `map_audit.AWAITING_SIGHTS`) between them (its sights and services the
  second: the Maelstrom out in the trench off the kelp woods and the Pearl in the drowned city's south-west arm, the
  adventures beneath them, its six curios, Flotsam in its beachcomber's, Bettany in its diving bell and the Seahorse in
  its shop); both have been empty since, every zone whole.
- **It is held to the lobby maps' rules** (`WorldMapsTest`), each zone of it: spawn points on open ground, all open
  ground one region, and room to walk and to fight everywhere (`MapRoom`: no gap under three cells,
  nothing of any size behind a way under five).
- **A zone's region is written into its map** as a disc (`regions`: a name, a background, the middle,
  the radius, and the hub), read into `WorldData.regions` (`common/model/Region`). Its wilds are
  in none: they are under the zone's own background, its region's. No zone is a map a lobby can pick, so none is in
  `WorldRegistry`'s list of those. What bounds a position
  is `Constants.MAX_WORLD_SIZE`: 4,096 since 2026-12-11, room for a zone four times as wide (2,960 with
  its aprons), and nothing is sized by it (it was 3,700 while the world's whole map, 3,660 across, was
  still a file tests and tools loaded; a zone's map was 800 at the most then, and is 2,960 now). Where a place goes on the
  wire in two bytes (a step, a pile of gold: to 65,535; a respawn's a signed short, 32,767) it has room
  to spare.

### Cut into zones

The world is cut on the lines between its blocks into **zones**, fourteen since 2026-11-28, each a map of its
own (`worlds/realm/<zone>.json`, `WorldRegistry.MmoZones`: `tundra`, `wildwood`, `archipelago`,
`necropolis`, `citadel`, `colony`, `cinderlands`, `dunes`, `acropolis`, `hollow`, `tangle`, `aerie`,
`shogunate`, `metropolis`, in the order they were added;
the hub's is the Citadel's, `MmoHubZone`), all made by one run of the generator: its block and
the sea's margin on each side with no zone past it, 2,880 cells a side and 30 more for each such side, in
its own coordinates. **Its file says where its map lies in the world** (`origin`: its corner in the world's
own cells, the generator's, which never move as zones are added, so a zone west of the Tundra's column
lies below nought; `WorldData.originX`, `originY`, nothing to the game), and `WorldMapsTest` holds the
zones together by it: each one's own ground where the registry's grid says, and every cell of its apron
(below) the own ground of the zone that lies there, cell for cell (the first of them in the registry's
order where two zones' margins meet at an empty cell's corner, above; the deep sea where none does).
**Its cells are written packed** (a byte a cell, deflated: 75 to 135 KB a zone where the same cells as a
grid of numbers were 1.5 to 2.2 MB; scripts/CLAUDE.md, *Maps*), which `WorldLoader` reads in a hundredth
of a second (a tenth of a second for the grid, as it was). Each has its region and no other, that region's spawn points, its region's sky,
its mobs' **camps** (`WorldData.camps`: *Mobs*), where its quest givers stand (`WorldData.npcs`: *Quests*), and its **gates** (`WorldData.gates`, `common/model/Gate`), one where each road leaves it: named for
its side (`north`, `east`, `south`, `west`), its pad (the zone's half of the gatehouse's way through,
against the edge of its own ground, which ends in the middle of the border), the zone and gate it
leads to (the one across the line, whose pad meets it), where someone
arriving through it stands, on the road five cells in from the border, clear of the pad, and the sky
of the zone across (`sky`: what its wilds' light turns toward, above). A pair for every two zones side
by side: twenty among the fourteen.

**A zone's map goes on past its borders: its apron** (2026-11-24). Past each line a zone shares with
another, its map carries forty cells more (`APRON` in the generator), cut from the world like the
rest: the far half of the border's range, the far half of each gate with its towers and court, the
pass going on, and whatever of the next zone's country lies beyond. So a zone's map is 2,950 or 2,960
cells a side, the zone's own ground 2,880 to 2,910 of that, and the map says which (`bounds` in its file;
`WorldData.play`, `inPlay`). **The apron is there to be seen and is nothing to the game**: no cell
of it can be stood on or stepped to whatever its tile (`isTileWalkable`, and so every step, dash,
blink, push, trap, spawn and item, which all ask that), and a shot ends where the zone's own ground
does, as at the edge of any map (`stopsProjectile`, `Projectile.isOutOfBounds`, the client's
`TerrainImpact`). Nobody is ever drawn on it: whoever is over there is in another zone, on another
server, and is not told here. Until then a zone's map ended on the line, and from a gate, or anywhere
along a border, a player looked past a hedge at the sky their own zone is drawn under: the edge of
the world, twelve times over in the middle of it. Forty cells is what a window of about 2,600 by
1,450 shows past a player standing at a gate; a bigger one, at the least zoom the world allows
(`Sight.zoomToFit`: 52 cells of `x - y` or `x + y`), sees the sky again in its far corners. The pads
are the edge of the zone's own ground now, not of its map; the light turns by how far a player is
from that edge.

**The zones are what is played** (since 2026-11-22: plans/mmo-scale-3-regions.md, phase 3), each a
world of its own on a zone server: everyone going in arrives in the Citadel's, and stepping onto a pad
is the crossing, into the gate's pair in the next zone (*Crossing*). Each zone is held to every map's
rules, and to its own (`WorldMapsTest`'s `ZoneBorders`,
and `scripts/map_audit.py`'s `gate_problems` before the generator writes it), all of them about its
own ground and none about its apron: every pad open ground against the edge of that ground, an arrival
standing on open ground clear of the pads, a walk from the zone's ground reaching its edge only on a
pad, no line of cells a shot flies over joining its ground to an edge it shares with a neighbour, every
gate's pair leading back to it, and nothing on its apron walked on or flown over. What each zone seats is what a
zone server was measured to hold of it (*How many it holds*, *A zone's seats*).

## Wonders

The owner's, 2026-11-28: "For each zone in the MMO there should be areas which look more spectacular that
players would gawk at as they explore. This is generally to encourage exploration". Until then a zone's
wilds were its five lands and the places set out in them (*The world*), all of them made of the terrain's
own tiles, none of which stands taller than a tree: a farmstead, a stone circle and a ruined fort are
somewhere to fight, and nothing to stop and look at.

- **Every zone has two wonders**, each a piece of ground a screen or two across laid out by hand
  (`scripts/realm_wonders.py`), unlike anything else in its zone, with **landmarks** standing in it: things
  many times a character's height, each one picture (`scripts/generate_landmarks.py`), which the client
  draws over the map (`WorldData.wonders`, `landmarks`; *How it is drawn*, below).

  | Zone | Its wonders |
  |---|---|
  | The Tundra | **The Frozen Leviathan**, out on the bay's ice in the ice fields, a spur off the trail from the town: a berg of blue ice lying long on the ice, six people tall, and frozen in it whole a sea-beast, its dark bulk seen through the ice, its head at the berg's near end with its jaws open and one eye open with a cold light in it, its fin and its tail's fluke standing out of the berg's top crusted in snow; round it the ice cracked where it heaved, a hole of dark water at its head, and slabs of the bay's ice heaved up on their edges in a broken ring. **The Frostfall**, in the crags under the range, up a spur from the west road: a waterfall frozen as it fell, a curtain of fluted blue ice five people tall hanging in the corner of a cirque of dark rock, icicles fringing its lip and light inside it, the plunge pool frozen across the cirque's floor and out before it, and on the pool columns of ice standing free, to walk between. |
  | The Wildwood | **The Elder Oak**, in a clearing of the old wood, a spur off its trail: the one colossal tree of the world, its trunk four cells across on a flare of roots, forking low into a crown that spreads wide rather than tall (nearly a screen across), so it is in sight from where people come at it: an arm of it reaches out over the way to its door and another over its pool, sweeping down either side of the trunk with lanterns hung along both, limbs out to either side, the crown's back high behind, motes and falling leaves under it; a doorway in its roots lit by somebody's hearth, a way to it passing under two of its roots that arch up out of the ground, a pool at its foot. **The Fairy Ring**, on the downs, a spur off their trail (the glades it was planned for are the town's own land, all of them within sixty cells of its rim): seven toadstools as tall as houses in a ring round a floor of moss, red capped and spotted white, their gills lit from beneath, clumps of little ones between them, motes rising off them. |
  | The Archipelago | **The Drowned Galleon**, on the tide flats by the trail across them: a great ship broken in two, its stern half settled and leaning with its castle's windows and the lantern on its taffrail still lit and its red sails torn on its masts, its bow half reared up on its broken end with its gilded figurehead high over the open ground under its keel, five cells of sand between them to walk through and its cargo spilled there, gold gleaming in burst chests; pools the tide left round it. **The Kraken's Reach**, out in the lagoon off the coves, a spur through the coves to it: a deck of planks with boulders on its corner and a ring of the kraken's arms risen out of the water round it, curling over it, one coiled about a ship's anchor, its eye under the water off the deck lighting now and then; a pier five wide from the coves' shore to the deck, passing under a loop of one of its arms. |
  | The Necropolis | **The Wyrm's Rest**, in the dead wood, far in its north-west: a dragon's skeleton lying along a way one walks under its ribs, eight pairs of them arching over a way seven wide from one length of spine, its skull at the way's end with a light still in its eye, the bones of its wings raised either side of its shoulders, lanterns burning low along its flanks. **The Soul Well**, in the fen: a pit in a round wall of old stone with a column of ghost-fire standing six characters high out of it, and round it a ring of seven monoliths three characters tall, their runes lit by turns, two leaning and one snapped off, the graves of those who came in rings beyond them. |
  | The Citadel | **The Kingsblade**, on the heath a dozen cells north of its trail: a sword six people tall driven into a heap of old grey stone, broad-bladed, runes down its fuller catching the light, a guard of gold set with a ruby and a pommel with a sapphire, two old banners tied to its quillons (crimson with a crown, blue with a star) blown out to the right, and a shaft of sunlight falling on it, dust drifting in it; round its heap the ground worn bare by those who came to try it, their shields left planted in a ring (a kite shield by a sword, a round one on a helm, a heater against a spear), and an avenue of banners cobbled in to it from the trail's side, so whoever comes up it walks straight at the sword. **The King's Game**, in the pastures a dozen cells west of their trail: a chess board laid in the meadow, eight squares by eight of three cells each, pale flagstone and dark slate, the turf of the meadow round its edge, and on it nineteen pieces of white and black marble in the middle of a game, the kings four people tall with a glint of sun on their crosses, a knight's horse head turned to its rival, rooks with their battlements, bishops with their slit mitres, pawns; Black's queen taken and lying on her side in the grass beside the board, the felt of her base showing; banners at its corners. No two pieces stand on squares side by side, so the ground between them is roomy, and the game is somewhere to fight among. |
  | The Colony | **The Fallen Ark**, in the salvage fields of the plain's north-west, a spur off the trail up its west side coming round to its east: a starship come down long ago, a broken length of its hull as long as a street lying sunk a third of its depth in the dust across the wonder's middle, turned a little from across the screen so its stern is the nearer end. White plates in their seams, a row of portholes with a few still lit, its faded orange livery, a hatch, scorched along its belly, dust drifted against its side and settled on its back; its fin standing swept from its back near the stern, a ringed star faded on it and its lamp blinking. At the stern the bell of its engine hangs swung round on its mount, banded where the heat tempered it, the core in its throat still burning cyan, looking back down the furrow the ship ploughed coming in from the east: gravel between banks of cracked earth, pieces of its plating stuck in them, salvagers' masts at its mouth toward the spur. Its broken end is torn open, the plating ripped back so its frames show and its dark inside with the dust blown into it, stringers standing out of the break, cables hanging, one sparking, a red lamp still lit in the tear; past it two of its frames stand on their own, arches to walk under, plating and a red lamp still on the first. Deck plates lie in the dust round it, its cargo spilled. **The Singing Shards**, on the crystal flats a dozen cells off their trail: the crater that grew them, a pit with a rim of glassed rubble and its floor the violet and cyan light they came from, small crystals breaking out of it; round it six crystals many characters tall in a ring, bursts of prisms of violet and of cyan as tall as towers and great single ones leaning out from the pit, each lit from inside and pulsing in its own time, clumps of small ones between, motes rising out of the crater. |
  | The Cinderlands | **The Titan's Forge**, on an island in the caldera's lava off its south-east shore, a spur off the ring trail coming up to its causeway: the island cinder with a floor of pale ash, and on it the Titan's anvil, the size of a house, broadside to whoever comes up, on a plinth of basalt in two steps: black iron, its face worn bright, its horn reaching out over the lava, its heel squared, runes of fire along its side and round its plinth, chained down to rings at the plinth's corners, the Titan's hammer laid along its face, and metal still molten on the face, running down its side to a groove in the plinth and dripping off it; beside it the Titan's hearth, a dome of basalt blocks with the fire in its mouth and embers going up its iron chimney. The causeway runs up the screen from the shore to the island, eight cells of cinder between two kerbs of basalt, braziers burning along it. **The Phoenix Roost**, in the basalt stands by the caldera's west shore, beside the ring trail: a spire of black basalt columns, magma in the cracks between them, a nest of scorched branches on its top as wide as a house with embers in it, and in the nest a phoenix of fire, its wings raised and half spread, its crest streaming back and its tail spilling over the rim, embers coming off it; round the spire's foot the ground burnt to ash and strewn with its feathers of flame, still burning, and a broken ring of the stands' basalt round that. |
  | The Dunes | **The Sun Pyramid**, in the sand sea, up a spur from its trail: a smooth pyramid of white limestone twelve cells a side and six people high, its face to the sun white and the other tan, a capstone of gold that shines, and at the foot of its lit face a gateway with a dark door, a winged sun of gold inlaid over it; its casing fallen away low on its lit face to the stepped core and lying in the sand, and a robbers' hole broken into its shaded face high up, their rope still hanging from it; a court of flagstones across its foot and an avenue of them running from the court to the edge of the sand, four pairs of obelisks of red granite along it with tips of gold that catch the sun (the last on the left snapped off), braziers at its mouth; on the court's left a sphinx as long as a house couched on a bed of limestone, its forepaws out toward the avenue, a king's face under a headdress striped lapis and gold, its eyes inlaid, a stela between its paws. **The Sky Arch**, in the mesas, up a spur from the west road: a natural arch of red sandstone five people high standing across the way, its two legs pinched where the wind has worn them and banded with the rock's beds, grooves cut along the softer ones, streaked dark where the rain runs down, and its span a long beam of pale caprock along the sky, flat on top like a road, dust blowing off it; a way five wide under it on cracked red earth; off its right foot a boulder of the pale rock the size of a house balanced on a neck of the red, and hoodoos round it, spires of the banded rock each with a cap of the pale; outcrops of the mesas' rock and cactus beyond. |
  | The Acropolis | **The Colossus**, at the water's edge on the terraces' cape, at the end of a trail on down the cape from where the terraces' trail ended: Helios in bronze, nine people high, standing astride the way front on, looking out over the sea, a foot on a plinth of white marble either side of a way five wide, armed as a hoplite: a cuirass cast with a hero's chest, a skirt of straps under it, greaves on his shins, a great round shield on his arm with the sun on it in gilt, a crown of gilt rays on his curls, his cloak gone green with the sea air streaming out behind him, and in his other hand, flung up and out over the trail that comes to him, a torch burning, embers going up from it; green streaked down him from every crease, gulls on his crown's rays, wreaths of laurel and sailors' offerings at his plinths. Round his feet a court of marble flagstones, square to the world (a diamond on the screen), its far corner on the land and its near corner standing out over the sea as a quay; tripods of bronze two people high with fire in their bowls flank the way in front of him, columns stand at the court's side corners and cypresses on the land behind. He is seen whole coming down the trail to him from behind and to his torch's side (his shield and cloak are on the far side, so nothing of him is over whoever comes until the last steps, between his legs), and from beside his raised arm, where his name comes up. **The Wooden Horse**, in a meadow of flowers and long grass among the olive groves, up a spur from the west road (the meadows it was planned for are the town's round, all of them within sixty cells of its rim): a horse of planks seven people high standing broadside across the screen, its head to the right, each pair of its legs on a trolley of timber with great spoked wheels and a way under its belly between them; planked and nailed, a Greek key painted red along its flank, a mane of slats, a tail of rope, a bridle and a breastplate of bronze, a painted eye; in its belly a hatch hanging open and a rope ladder down from it to the ground, and a soldier's crested helmet peering out of it; a garland round its neck. Off its tail the timber crane it was raised with still stands, its hook hanging, its makers' sacks and a cart by it; off its head the camp they left, tents round a fire. |
  | The Hollow | **Old Jack**, in a clearing of the russet wood, down a spur from its trail that comes round to his face (the pumpkin fields it was planned for are the town's round but for a strip along the Necropolis's border, in its blend and by the east road): a pumpkin the size of a house carved with a sly face, slanted eyes and a jagged grin, the candle inside him coming and going through them and his light pooling round him; his lid cut round his stem, his leaves and vines spread at his foot, a crow on his shoulder and one on his stem; the carvers' ladder still leant on his flank, a knife in his lid's cut, a bucket of his seeds. Round him his smaller kin, carved and lit, startled or grinning, and a pair not carved yet; the patch he grew in run wild in two fields either side of the clearing, a scarecrow, haystacks, candles on the ground where the spur comes in, and over him a dead tree full of the russet wood's crows. **The Rose Window**, in the manor grounds, up a spur from their trail to the mouth of its nave: a ruined abbey, its nave running straight up the screen, cobbled and strewn with fallen leaves, under three pointed arches of grey stone on clustered piers (the middle one broken, its stump reaching out over the way, its other pier snapped off, ivy on them), lanterns along it; and at its head its west wall standing alone, front on, its right shoulder broken away, buttresses stepped at its corners, ivy up its left side, a pointed doorway through its foot to the graves behind, and over the door the great rose, still glazed, red and blue and gold and green and violet in its tracery, lit from behind by the dusk, its colours thrown on the nave's floor in front of the door; graves in rows either side of the nave; candles burning at its door, a worn saint in the niche over the rose, crows on its broken shoulder, a lantern hung from each arch's keystone. |
  | The Tangle | **The Jaguar Gate**, in the sunken temple on the east bank, a spur off the trail down the bank coming over to its forecourt: a jaguar's head built of the temple's ochre blocks as wide as a house is long, front on, its jaws open down to the ground and the way into a court of the temple through them, under fangs as long as a man; a scowling brow under a carved frieze, eyes of jade lit green, a broad nose over heavy whisker pads, rosettes carved over its brow and down its cheeks, spools of jade in its ears; a strangler fig rooted on its crown between its ears, its roots poured down over the brow and both sides of the face to the ground, vines hanging from its brow, moss on its crown. The court's two front walls run back from the head's ends (a V on the screen with the head at its foot) and its far walls stand broken; inside it flagstones through moss, stelae carved with a jaguar's mask and columns of glyphs at its sides, where they are seen beside the head, jade statues, urns and glowing toadstools; before the jaws a forecourt of flagstones, a leaning stela and a broken one at its corners. **The Moon Lotus**, out on the black water of the channel off the blackwater's west shore, at the end of a spur through the bog to where its boardwalk comes ashore: a lotus as wide as a house open on the water, three rings of petals moon-white inside and pink outside, the near ones of its inner rings showing their pink backs, and in its heart its seed pod, a harvest moon of pale gold with its seeds for craters, all of it lit from within and its light lying on the water; round it its buds standing out of the water on stalks taller than a man, shut and glowing at their tips, two opening on the light inside them, and its pads, three people across, their rims turned up and red beneath; a deck of planks before it and a boardwalk five wide from the deck to the shore, glowing toadstools where it lands. |
  | The Aerie | **The Great Orrery**, on the tip of the star court's causeway north of the arm's trail, up a spur that comes to it from its left (from in front only its plinth is in sight until one is at its foot): the court's armillary of brass, on a round plinth of marble stepped twice, banded with the midnight star paving and set with stars, a drum of brass and its gears on it and the great crank that turns it all; on its column rings within rings, the meridian standing face on, the horizon marked in degrees, the zodiac's band in midnight enamel set with gold stars, a colure, a smaller sphere of three rings inside them, a polar axis through them all, and in the heart of it a sun of gold that shines, its face as stern as its Orreries'; round it on long arms of brass from collars on its column its worlds, a red one low on the left and a blue one on the right each with its moon on a wire, a violet one and a ringed gold one high and swung back. Round its plinth a court of the midnight star paving square to the world in a border of flagstones, columns at its corners and banners, the court's great telescope on its left raised to the sky on a pier of marble, a step stool left under its eyepiece, and its celestial globe on its right, the constellations on it in gold. **The Drifting Isles**, off the outer bend of the windswept steps, at the end of a spur out from the arm's trail: a terrace of flagstones on the very tip of the land, columns either side of its far corner and banners at its side corners, and round it in the sea of cloud islets of rock hanging over the cloud, grass and pines on them and creepers hanging from under their rims, their undersides tapering to points, their shadows on the cloud below: the greatest out to the left, two columns of something built there once still standing on it under their lintel, a stream crossing it and falling off its edge into the cloud, the broken end of a rope bridge hanging down its rock; two smaller ones higher out to the right, their water falling too, a kite from the meadows snagged in a pine on one; lumps of bare rock afloat between. |
  | The Shogunate | **The Nine-Roof Pagoda**, on the shrine steps north of their trail, up a spur off it that comes round to an avenue of flagstones in from the west (walked down it, the pagoda is in sight whole, down the screen ahead; come at from in front, its top is off the screen until one is at its platform): a pagoda of vermilion and white six people high on a platform of stone, nine roofs of dark blue-grey tile one over the other, each a little smaller than the one under it, their eaves swept up at the corners with a fascia of vermilion under each and a red lantern hung at every corner of every roof, a red storey with its railing between each two, a spire of bronze on the top roof, its nine rings on their mast and its water-flame gone green; a cherry in bloom grown at its platform's corner; petals blowing off it. Its court of flagstones in raked gravel, cherries round it with their petals under them, maples and moss; stone lanterns in pairs along the avenue and two great lanterns of bronze at its mouth into the court, lit; and beside the avenue the temple's bell in its tower, four vermilion posts under a roof of tile, the great bell of bronze gone green in its folds, the log that strikes it slung on ropes, its red and white rope hanging off it. **The Sea Gate**, off the shrine steps' tip, where its north-east shore runs straight down the screen with the open sea to its right, a short spur off the trail from tip to tip to a court of flagstones on the shore: a torii of vermilion five people high standing in the sea, its two great pillars black at the foot where the water laps them, each braced by two smaller legs along the pier and tied to them by short beams (the gate of Itsukushima, which stands in the sea on its own feet), a white heron resting on its lower lintel's end, the plaque between its lintels, and over all its upper lintel capped black and swept up at both ends against the sea; a pier of red planks five wide out along the world from the court, under the torii and on to a landing past it in the open sea, so whoever walks out has the gate in sight the whole way, down the screen ahead (seen three-quarters on, the planks being square to the world); stone lanterns two people high standing in the water in pairs along the pier, their windows lit, some mossy, a crab at the foot of the others; and off the pier's south side the wedded rocks, a great rock and a small one roped together with a sacred rope of straw, its paper streamers hanging, a small torii and a pine on the great one; mist off the water at the gate's feet. |
  | The Metropolis | **The Idol**, in the neon strip's south-west corner (the strip's corners are all of it sixty cells past the town's rim), at the end of a spur straight down from the west road (walked down it, she is ahead, down the screen, in sight whole): on a round dais of dark steel, its emitters and its light strips lit, what her fans have left her at its foot (a bear, a bouquet, light sticks), a chibi singer made of light standing on the beam it throws, five people high and all of her light (the glow, added: she hides nobody, and the plaza under her is open ground to fight across): one arm flung up with two fingers raised, the microphone at her lips, her twin tails of magenta streaming, a flared dress and boots, a face singing, scanlines across her and one band of her slipped sideways as a hologram glitches, scan rings round her, notes floating off her song; on masts at the plaza's left and right corners the projectors that throw her, their lenses lit and their cones of light pointed at her. The plaza is the strip's wet asphalt (nothing pale stands or lies up the screen from her: over pale steel, or a mast's light, she burnt out to white), an apron of steel along its near edges and panels of lit glass in its left, right and near corners, a walk of flagstones in to it from the north, neon signs and vending machines round it. **The Sun Engine**, in the reactor park, where the east trail from the town ends at the park's own trail, so whoever walks out of the town to the east walks straight at it: a torus of steel as wide as a house is long lying on four pylons banded black and yellow, a technician's ladder up the near one with their hard hat hung on it, its field coils dark round its tube; a cage of four steel ribs rising from it over the pylons and meeting high over it in a crown, a red lamp on its mast; and in the cage, held in the torus's hole, a sun burning, white at its heart, gold, a corona round it, arcs of plasma leaping off it to the ribs, its light warm on the wet asphalt of the yard; round the yard a ring of the reactor's glowing coolant, broken on the west for a walkway of steel in between two capacitor coils as tall as a house is high, arcs crackling off their crowns; masts and plasma cores round the ring. Under the torus between its pylons one walks in under the sun. |
  | The Arcanum | **The Unfinished Spell**, on the north shard's rune fields, down a spur off the ring trail (walked down it, the tower is ahead and below, in sight whole): a mage's round tower of the Collegium's pale stone caught in the instant it blew apart, its stump standing two people high and broken off jaggedly, the light leaking out of the cracks in its walls and its lancet windows lit violet, and where its top storey was a sphere of raw light with two rings of runes turning round it and everything the blast threw out frozen round that: its dressed stones in a burst, each held by a thread of light, two pieces of its slate roof, its gilt finial highest of all, the mage's hat tumbling and their book with its pages flying; its stones tumbled round its foot; on the court's east a chunk of its wall afloat over its own crater, a lancet window still in it, and on its west the mage's writing desk hanging tipped over a heap of their books, its candle still burning and its ink pot spilling in an arc that never lands; a court of flagstones with the mage's pages blown over them, and round it the ring of rune stones the spell was cast in, broken where the spur comes in and one of them gone. **The Stacks**, in the library's ruins, at the end of a spur east off the ring trail into its mouth (walked down it, the cases are on the left and the way ahead, down the screen): a canyon walled on its north side with bookcases five people tall standing end to end, eight boards of books in every colour on each, carved cornices with a gilt crest, the library's ladders hung from their rails, two of them burst with their books pouring down their faces into heaps; books flying off them over the way on their covers as wings, loose pages drifting down; on its south side cases fallen on their backs with their books spilt, gaps between them; its floor the library's flagstones strewn with pages; and at its east end a reading court with a floor of star paving and on a dais in it the great lectern, a book as wide as a door open on it, its pages lit with runes that lift off them, a candelabrum at either front corner and books circling over it as if called, two more cases behind it. |
  | The Carnival | **The Grand Wheel**, out on the pier near its end, beside the pier's road on its west (walked down the road, the wheel is beside it and a little ahead, in sight whole): a great wheel of white steel turning slowly on two A-frames over its boarding deck, two dozen red cabins with striped canopies hanging from its rim and its rim strung with bulbs of gold, coral, white and teal, the operator's box and its great red lever at the deck's end and a child's red balloon tied to its rail; its ticket booth before the deck with a gull on its roof, a row of booths across the plaza looking back at it, festoons round it. The first landmark of a wonder's that moves: four pictures of it turning a cabin's step. **The Laughing Gate**, in the ghost train's yards along the south arm, at the end of a spur north off the arm's trail: a funhouse's face as wide as a house is long, front on, laughing, its mouth open down to the ground and the way into the funhouse's court through it under a row of great teeth; eyes screwed shut with laughing in harlequin diamonds of teal, a red ball of a nose lit from inside, orange curls, a jester's cap with gilt bells, a marquee of bulbs round its face and a barber-striped tower either side, its paint peeled off one jowl to the boards; behind it the funhouse's court, old brick walls round cobbles, its mirrors standing in it (tall ones that pull whoever looks in tall and thin, wide ones that squash them), the ghost train's cars and lanterns in its forecourt |
  | The Ironpeaks | **The Sleeping Giant**, in a bay of the wall on the giants' causeway's north side, at the end of its trail up into the bay, whose last stretch comes straight up the screen to his face: a cliff of grey granite as wide as a street is long that is a giant's face asleep, front on, his eyes shut under brows like ledges with grass and firs growing in them, a nose like a crag, a moustache of rock drooping over a mouth a little open, snoring (breaths of mist from his nostrils now and then), his beard the causeway's own basalt columns standing in steps down to the ground, his ears, firs for his hair, a bird's nest in his ear and lichen on him; his shoulders go into a wall of the zone's rock either side, and the rock runs on behind him; his hand lies open on the ground three cells before his chin, palm up, the fingers curled at its left and the thumb along its front, the wrist going into a mound of earth, and in its palm the miners' shrine, a little house of dressed stone under slate with a smith's anvil lit in its door, a lantern under its eave, candles burning before it among what the miners left there (a horseshoe, a hammer, a lamp, coins); a way of bare earth worn to the shrine down the screen from it between standing stones, a brazier either side of the hand. **The Great Lift**, in the quarry between its two trails, north of its flooded pit, at the end of a spur that comes up the screen to it off the quarry's trail: a mine's headframe four characters tall over its shaft, four legs of riveted lattice girder painted the red of old iron leaning in to a head, girts and cross-braces between them and a ladder up its front, a deck on its head with a rail and its wheel turning on it (four pictures of an eighth of a turn, a white mark on its rim so the turn shows), its rope running down from the wheel into the dark of the shaft, its marks running with it, and away from the wheel's top to its winding house: an engine house of dressed stone under slate with an arched window lit by its fire and its winding drum seen through its door, a stack of brick behind it smoking; the shaft's collar a deck of timber, fenced on two sides, a lamp hung over it, the signal bell on its post, helmets and a lunch pail left on its boards, a raven on the head's rail; a yard of cobbles round both, cut stone stacked under derricks along its edges, a spoil heap of the shaft's rock behind, braziers at its corners, an anvil by the house |
  | The Reef | **The Maelstrom**, out in the trench off the kelp woods' south shore, seen from a lookout on the shore across the screen from it, at the end of a spur off the kelp woods' trail that comes in along the shore (walked down it, the tower is level with it, in sight whole): the sea that went out standing up again out of the trench as a wall of water turning round on itself, a tower of it four characters tall, turquoise lit on its left and deep on its right, bands of paler and deeper water and streaks of foam winding up it as it turns, its mouth a whirlpool going down into a dark throat with arms of foam wheeling in it, its crest breaking white all round its rim, spray flung off it and a skirt of churning white water round its foot; three wrecked ships caught in its wall going round and round, heeled over, dipping as they come across its face (six pictures of a third of a turn); on the shore beyond the lookout the wreck of a fourth it threw out, a merchantman lying broadside with her bow up on a head of coral, her mainmast standing with a torn sail, a hole stove in her side, weed over her rail and a gull on her stern; shell lamps either side of where one stands to watch, coral, old timbers and kelp along the strand. **The Pearl**, in the drowned city's south-west arm, up a spur off the arm's trail to its gate: the city's old temple court, mosaics square to the world, and at its far corner a giant clam the size of a hall lying open, front on, its lower valve a great bowl of creamy shell banded coral pink with a deep zigzag lip, its upper valve raised behind it like a fan as tall as three people with its inside the colours of nacre in rings round its hinge, its mantle a frill of turquoise spotted violet, and on the mantle the pearl, round, as big as a cart, pale pink-white and glowing, its light on the nacre over it and on the mosaics before it (painted over, the Reef being in full daylight); garlands of flowers hung on its lip and coins and shells left before it by the city's divers; the temple's gate at the court's near corner, two fluted columns of marble with a lintel and a pediment with a scallop shell carved in it, one column cracked and the lintel's corner broken off at its foot, coral grown on its top and kelp hanging from it; the temple's columns still standing along the court's far sides, a statue either side before the clam, shell lamps lit on the court |

- **They are where a walk through the zone's wilds ends**: each 60 cells and more out past the town's rim
  and 150 from the other (`map_audit.wonder_problems`), in two different lands but for the Shogunate's (both
  on its shrine steps' peninsula, one up its slope and one off its tip; the land round a town ends inside
  those 60 cells, so no wonder stands in one); a trail to each, a spur off one that was there ending short of
  the wonder's edge or one passing a dozen cells off it. So going to see both is a walk through
  most of a zone. Six stand in water or cloud, reached by a pier, a causeway or a boardwalk (the Kraken's
  Reach, the Titan's Forge, the Colossus's quay, the Moon Lotus, the Drifting Isles, the Sea Gate), and the
  Maelstrom's tower stands out in its trench, looked at from the shore.
- **A wonder is somewhere to look, and is left alone**: no camp stands within 30 cells of its edge (a
  mob's leash: whoever stands looking is out of every mob's reach), no spot for the zone's chest within
  12, and nobody with a quest stands in one. Players are another matter: it is the zone's ground like any
  other, with cover of its own to fight round.
- **Its name is lettered as it is walked into**, big across the screen in its zone's colours under a
  line that says DISCOVERED, and the HUD's pill names it while we stand in it, where it said THE WILDS
  (*How it looks*): by a region's rules (not again within twenty seconds of leaving it). A wonder is a
  `Region` to the client for that and for nothing else: it has no people, nobody arrives in it, and a
  zone's one region is still its town.
- **A landmark is nothing to the game.** The cells it stands on are `footing` in the map (a tile that
  nobody walks or shoots through and that draws nothing: `Tile.Footing`), so a server never asks where a
  landmark is, a shot stops at its foot as at a wall, and the ground under an arch is open ground like any
  other. What stands above its footing stops nothing: a shot flies under a rib and past a monolith's top.
- **How it is drawn** (client/render/CLAUDE.md, *A landmark is drawn in upright strips*): in the depth pass
  with the walls and the players, cut into upright strips each as deep as the cell of its footing under it,
  so whoever walks round one is in front of the part they are in front of, and whoever walks under an arch
  passes from behind it to in front of it; **it fades to a third while it hides us**, since what stands
  that tall covers the ground behind it for a screen's height: only where its picture is solid over us, never
  in an arch's opening or under a belly, where we are seen through it (and only for us: everyone's name and
  health are drawn over the frame as always); what is lit in it (a rune, an eye, a column of fire) is a second
  picture laid over it as light, rising and falling; and it sheds lights of its own and throws a few
  sparks, wisps or motes into the air. A zone's landmarks are in graphics memory only while it is the zone
  drawn (8 to 26 MB with its curios, the Carnival's the most, 25.5, its turning wheel 13.4 of it; the Ironpeaks' 14.8,
  the Great Lift's turning wheel 3.4; the Reef's 19.0, the Maelstrom's six pictures 8.7: 128 kinds of landmark in its
  wonders in all, 4 to 16 a zone).
- **Made as the rest of the world is** (scripts/CLAUDE.md, *The MMO's world*, *Landmarks*): a zone's layout
  names its wonders and where each stands (`generate_realm.ZONES`' `wonders`), they are laid before
  anything else is put in the wilds, and the zone's map carries their names and discs and where each
  landmark is anchored. Adding them made every zone again where it has one (its places, camps, spots for
  its chest and wild givers are found on the ground as the wonders leave it), so fifteen quests ask for anew
  (*Quests*: Old Mort's Shamblers 20 to 22, Hollis's Scarecrows 6 to 8, Quill's Panthers 20 to 24, Anselm's
  Skeletons 16 to 18, Hester's Bats 40 to 35, Pholus's Birds 24 to 26, Wren's Crows 20 to 23, Graves's Armours 12
  to 10, the Elders' Caimans 24 to 28, Sura's Ants 19 to 15, Altair's Sheep 45 to 46, Celeste's Orreries 8 to 6,
  Suzaku's Kitsune 20 to 16, Shiro's Oni 12 to 13, Juniper's Mowbots 28 to 29: each still between two thirds and
  all of what its zone holds), and every quest's table row says what its zone holds now.
- **Not built** (*Not built yet*): a discovery kept or rewarded (a wonder found is found again every
  visit, and pays nothing); anything that points the way to one but its trail; a sound.
- **My calls, which the owner hasn't seen** (2026-11-28 and 29): that spectacle here means size, so a new way
  to draw things far bigger than a tile, rather than more places made of tiles; two a zone; every name and
  every wonder (the twenty-eight drawn so that no two are alike: one skeleton, one giant figure, one giant
  tree, one ring of standing stones); that they are announced as found; that mobs keep off them; the fade.
  The landmarks were drawn by a run of agents a few zones each (plans/mmo-wonders.md, its progress log), every
  one looked at in the game; nobody has seen their glows rise and fall or their particles, which stills don't
  show.

## Curios

The owner's, 2026-12-04: "The world zones are looking good but they're quite static which makes exploring
them not as fun as it could be. Let's add more interesting things to look at similar to the spectacles but
just random interesting things around the map (no markers are necessary, these should just be decorations).
The world should feel alive." A wonder is two places a zone; between them a zone's wilds were its ground, its
props and the places made of them, none of which moves.

- **A curio is a small thing standing out in a zone's wilds to come upon**: a windmill with its sails turning,
  a tethered balloon leaning with the wind, a woodcutters' camp with its fire going, a whale's back out in a
  bay with its spout rising and falling, a pumpjack nodding, a deer-scarer of bamboo filling and tipping. A
  hut, a cart, a statue, a mast: a few characters tall at the most, where a wonder's landmarks are monuments.
  **Six kinds a zone, a hundred and eight in the world**, one for each of the zone's five lands (so each land has
  something that is its own) and one that may stand anywhere in it, a rarer sight; each kind stands in a few
  places, 104 to 187 curios a zone, 2,363 in the world (eighteen to twenty-four a zone and 299 while a zone was 720 cells across: a kind's `many` is to every 300,000 cells of its lands' ground now).

  | Zone | Its curios (its lands', then the one for anywhere) |
  |---|---|
  | The Citadel | a windmill (pasture, fields), a woodcutters' camp (woodlot), a wayside shrine (heath), a hay wain (fields), an apiary (orchards); the surveyor's balloon |
  | The Tundra | a geyser (springs), an ice-fisher's shanty (icefield), a trapper's sled (taiga), an igloo (snowfield), a cairn strung with flags (crags); a ship's mast standing out of the snow |
  | The Wildwood | a shepherd's caravan (downs), a rowing boat at anchor (lakes, in the water), the stag stone (oldwood), a snail-shell cottage (glades), an old jetty (mire); a tinker's cart of whirligigs |
  | The Archipelago | a boat turned over for a shelter (grassdunes), the sounding shell (tideflats), a castaway's camp (strand), a tiki (jungle), a bell buoy (coves, in the water); a whale at the surface (in the water) |
  | The Necropolis | a gallows tree (deadwood), a weeping angel (fen), a gravedigger's cart (cypresses), a gargoyle fountain (ruins), a barrow door (barrows); a ruined pipe organ |
  | The Colony | a weather station (scrub), a rover half buried (dustplain), a pumpjack (canyons), a survey scanner (crystals), an escape pod (salvage); a prospector's hab |
  | The Cinderlands | an obsidian shard (glass), a fumarole (basalt), an ashen sentinel (ashdunes), a spatter cone (lavafield, in the lava), a burnt-out hut (burnt); an ember clutch |
  | The Dunes | a fallen colossus's hand (ruinfield), a nomad's tent (sandsea), a great beast's skull (boneyard), a water wheel (oases), a wind pump (mesas); a sand yacht |
  | The Acropolis | a fallen column (ruins), the unfinished god (groves), a bull altar (hills), a shrine to Pan (meadows), a wine press (terraces); a votive tree |
  | The Hollow | a scarecrow king (fields), a crooked hut on bird's legs (briars), the wolf stone (moors), a cider camp (russet), a haunted coach (manor); a derelict carousel |
  | The Tangle | a dugout canoe (mangroves, in the black water), a great flytrap (glades), a spore pod (bog), an explorer's camp (canopy), a fallen stone head (temple); the weeping rock |
  | The Aerie | a wind mast (steps), a kite (meadows), a roc's nest (eyries), a lightning coil (stormfields), a star compass (court); a sky skiff (afloat in the cloud) |
  | The Shogunate | a water wheel (paddies), a fox shrine (shrines), a deer scarer (bamboo), a bath (springs), an umbrella maker's rack (groves); carp streamers |
  | The Metropolis | an ad pylon (strip), a server kiosk (stacks), a vent stack (reactor), a sprinkler fountain (greenbelt), a dock crane (docks); a noodle cart |
  | The Arcanum | a waystone afloat over its socket (runes), a scribe's desk with a quill writing by itself (library), a geode split open and lit (crystals), an alchemists' still bubbling (marsh), a stargazer's dome with its telescope nodding (heights); a flying carpet |
  | The Carnival | a high striker, its puck shot up to ring the bell (midway), the human cannonball's cannon (bigtop), an empty carousel still turning, its horses gone off into the gardens (mirrors), a handcar pumping by itself at a buffer stop (yards), a candy-floss cart, its floss spinning (pier); a bunch of balloons tied to a sandbag |
  | The Ironpeaks | a blasting charge, its fuse sputtering, the wire run to a plunger box on a crate (quarry), a trip hammer beating a glowing bar, its cam wheel turning (forge), an old boiler gone to rust, its safety valve still puffing steam (slag), a bow saw sawing a fir log on its sawbuck by itself (steeps), the giant's clay pipe dropped on the causeway, still smoking (causeway); a waymarker cairn with a brass bell swinging from its iron crook |
  | The Reef | a smoker of the deep sea floor still smoking, tube worms waving their red plumes at its foot (coral), the kelp-cutters' drying rack, the woods' blades hung over it swaying (kelp), the biggest sandcastle anybody ever built, its moat still wet and its pennant flapping, a red bucket and a spade by it (flats), a ship's helm on its pedestal in the silt, its wheel turning a little in the wind (wrecks), a fountain of the drowned city still running out of a stone fish's mouth (city); a channel marker whose lamp still blinks for ships |

- **Most of them move**, which is the point of them: by `frames` (a part that turns, pumps, tips or bobs: a
  few pictures shown in turn), by `sway` (cloth, rigging, a kite, a tree: the picture sheared by the wind
  where it stands), by what they throw into the air (a chimney's smoke, a fire's embers, bees, falling water)
  and by what is lit in them rising and falling (a window, a lantern, a beacon). Four of every zone's six, at
  the least.
- **A curio is a landmark, and nothing else to the game**: a picture standing on cells of footing, drawn in
  the depth pass in upright strips, fading while it hides us, exactly as a wonder's are (*Wonders*, *How it is
  drawn*). So a server never asks where one is, a shot stops at its foot as at a rock, and what moves in it
  moves on each client by itself. **It has no name and no mark**: nothing is lettered as one is walked up to,
  the zone's map (*The zone's map*) shows nothing of it, and nothing about it is kept or rewarded.
- **Where they stand is the generator's** (`scripts/generate_realm.py`, `place_curios`; scripts/CLAUDE.md,
  *The MMO's world*), stood last on the zone as everything else left it, so **nothing else moved for them**:
  each on open ground of one of its lands with five cells of open ground all round what it stands on (nothing
  by one is a squeeze, and no way is shut: the map's rules are run again with them standing), out of the town
  and its roads, clear of the wilds' places, the wonders, every camp, every spot for the chest, everyone with
  a quest and where anyone arrives, and out of the strip along each border that the zone across shows past
  it (its apron shows the ground and never a landmark); thirty-four cells from the next curio and a hundred
  and ten from the next of its kind. Three in five of a kind stand where a road or a trail goes by, six to twenty cells off it, in
  sight of whoever walks it; the rest anywhere, for whoever leaves the ways. One that stands in the water
  stands three to seven cells off a shore.
- **What they cost** (client/render/CLAUDE.md, *A world that lives*, which has the measurements): a zone's six
  are 3 to 7 MB of graphics memory while it is the zone drawn; a frame with one in it is a few more quads.
  With the wildlife, the wind and the clouds, a frame of a zone shades seven parts in a thousand more
  fragments at High and Medium than it did and three at Low, is built in the same time to within the bench's
  spread, and allocates nothing more.
- **Drawn as the wonders were** (scripts/CLAUDE.md, *Curios*): the Citadel's first three by hand as the
  pattern, the rest by a run of three agents, a group of zones each, to a brief of the eighty-four; the Arcanum's six with
  its second half (2026-12-12).
- **My calls, which the owner hasn't seen** (2026-12-04): that they are landmarks with footing (solid, as the
  spectacles are) and so part of each zone's map, not something each client scatters for itself; six a zone
  and every one of the eighty-four ideas; how thick they stand; that they keep clear of the camps.

## Wildlife

The other half of the same ask: "The world should feel alive."

- **A zone's wilds have small creatures in them** (client/render `Wildlife`): rabbits that sit up, hop about
  and bolt from whoever comes near; birds pecking in a flock, which all go up together when someone walks up
  and come back when they have gone; butterflies over the flowers, dragonflies over the marsh, moths and bats
  where it is dark; crabs on the sand and frogs in the bog, both gone into the water if that is where they are
  chased; rats in the Metropolis's streets and among the Necropolis's graves; ducks and swans on the ponds,
  which paddle off from whoever comes to the bank; koi under the Shogunate's water; a fish leaping, a fin out
  at sea; a vulture going round high over the Dunes, an eagle over the Aerie, a drone over the Colony, each
  with its shadow going round on the ground under it; tumbleweeds that lie still until a gust comes over them
  and then go with it; wisps over the fens; and every half minute or so a few of the zone's birds crossing
  the sky over the screen. Fifty-three kinds, each zone its own mix by the kind of ground (a rabbit on grass, a
  crab on sand, a duck on a pond with a bank near it), about three plots in ten of a zone's own ground with
  something on them; and where a zone's wilds turn into the next zone's toward a border, the ground that came
  in has the zone's own creatures for that kind of ground.
- **They are nothing to the game, and no server knows of them.** Nothing can be hit, caught or spoken to;
  none has a name or a plate; a shot goes through one. Each client has its own, **worked out from the map
  alone**: the map is cut into plots seven cells square, a hash of each plot says which of its cells is a
  home, and the ground there and the zone say what lives on it, if anything. So the same pond has its ducks
  and the same meadow its rabbits every visit and on every client, and what is out of sight is not kept:
  only the plots on the screen and a few cells round it are alive, a hundred and ninety-two creatures at
  the most.
- **They mind whoever walks about**: us, other players, mobs, a town's people, anyone the frame draws. That is
  most of what makes the ground feel lived on: a field walked across has things leaving it.
- **None in a town but what flies or pecks** (its streets are its people's), none in a building, and none in
  a match's arena: a match is drawn as it always was.
- **None at Low, half at Medium** (client/gl `RenderQuality.wildlife`): at Low a frame is built and filled
  exactly as it was before there was any.
- **With them, the wind and the clouds** (client/render/CLAUDE.md, *A world that lives*): what grows leans
  with gusts that travel across the zone, and under an open daylight sky the shadows of clouds cross the
  ground. Not at Low either.
- **Not built** (*Not built yet*): a sound for any of it; anything bigger than a bird (deer, herds); a
  creature of a zone's own drawing beyond its colours.
- **My calls, which the owner hasn't seen** (2026-12-04): that it is each client's own and not the server's
  (two players side by side don't see the same rabbit); every kind and where it lives; how much of it there
  is (about three plots in ten of a zone's ground have something on them: a dozen groups on a screen); that mobs frighten it as players do; that
  a match's arena has none.

## Going in, and leaving

- **Its page.** `Chrome`'s top bar has the MMO's tab on every page after login, gold, with a globe,
  after the others; like any tab it runs the page's own leave (out of a lobby, out of the ranked queue)
  and brings up its page (`ui/screens/MmoScreen`): what the world is, the character panel every match's
  page has (the character last picked, picked again there), and **Enter the World**, which asks to go
  in as that character (`Screens.enterMmo`, `GameClient.joinMmo`: LOBBY_ACTION `MMO_JOIN`, carrying the
  selected character) and holds still. The match window opens as the world's server says it is
  starting. If the server refuses, the page says why under the button and lets it be pressed again
  (`Theme.worldFailureMessage`: the hub full, the world full, the server with no room to open it, too
  soon after the last time, already in a lobby). Until 2026-11-23 there was no page: the button went
  straight in as whoever had last been picked, in a lobby, practice or the queue, and there was no
  picking anyone else without going through one of those first (the owner's ask).
- **The world is played on zone servers, not on the server players log in to** (built 2026-11-22:
  plans/mmo-scale-3-regions.md, phases 1 and 3). A zone server is a match server that hosts zones of
  the world (`--zones`, how many at once: one by default, or its GameServer's `zones` counter's
  capacity) as well as, or instead of, matches (`server/cluster`: `ZoneHosting`; design/networking.md,
  *Match servers*). With a control port the central server's zone servers are the servers that
  register on it with room for zones (on Kubernetes, a fleet of their own, a zone a pod, which play no
  match; the match servers host none: ops/kubernetes/CLAUDE.md, *The zone servers*); without one, the
  server starts a zone server inside its own
  process as it starts (`GameServer.startOwnZoneServer`), with room for every zone twice over, on a port the
  system chooses (`--zone-port` or `GRIDGAME_ZONE_PORT` names one, for a server reached through a
  firewall or a router, which opens it as it opens its own), and plays the world there. So there is one
  way into the world and one way across it, everywhere, the tests' included.
- **The central server** (`LobbyHandler.handleWorldJoin`) keeps the world as one lobby, `Lobby.Mmo` its
  match type: the record of who is in the world at all, from the moment its first player asks until
  its last has left and its last zone has closed. Its seats are the central server's own cap, what it
  is set to take into the world at once (10,000: `ZoneDirector.WorldSeats`, `GRIDGAME_WORLD_SEATS` or
  `--world-seats` to say otherwise; *How many it holds*, *The central server*), not the zones': each copy
  of a zone seats its own, and a zone has as many copies as the zone servers have room for. Everyone
  is seated in it (`Lobby.addToWorld`, LOBBY_FULL past its seats) and sent JOINED, and its zones'
  director (`cluster/ZoneDirector`) takes them in, into a copy of the hub's zone, the Citadel's
  (`WorldRegistry.MmoHubZone`): the fullest with a seat (*Copies of a zone*). **A full hub refuses going
  in** (LobbyFailure `HUB_FULL`: everyone comes into the world there) only when every copy of it is at
  its seats and no zone server has room for another, and someone already in the world going in again is
  let in whatever it holds. It has the hub's zone opened (`open`) on the
  registered server with the most room for zones as its first player is on the way (there,
  `MatchLauncher.openWorld`: the world's match made, `persistent`, and started with nobody in it, on
  that server's own sockets and clocks), and has the zone's server expect each arrival (`expect`: who,
  as which character, a ticket of 16 random bytes, and where they come in: the hub). Only once that
  server says it expects them is the player told where to go (`MATCH_ASSIGN`: the server's address
  and their ticket, then the key it will show), so nobody arrives before the zone knows them. Waiting
  for a server with room, or for its answers, is 30s at most; past that the player is refused (the
  server with no room) and out of the world's lobby.
- **The client connects to the zone's server and logs in with its ticket** (as it does to a match
  server, `MatchConnection`: held to the key it was told, a heartbeat at once). A ticket is good once:
  the zone server takes it (`ZoneHosting.arriveInZone`), gives a session of its own and sends
  GAME_STARTING (which takes the client into its match's window and starts it afresh), then the world
  as an arrival is sent it (below), and tells the central server they have arrived. The same ticket
  again finds nothing, and one nobody gave counts as a failed login of its address. What the client
  sends about the world (steps, shots, items, traps, R, chat) goes to the zone server, the rest (a
  leave, the lobbies, the profile) to the central server. A zone server inside the central server is
  named to its players by the address 0.0.0.0 (`MatchServer.SameHostAsCentral`), which the client
  reads as the host it logged in to: whatever address or name it reached that one by.
- **Arriving** (`GameInstance.arrive`, in `server/game/Arrivals.scala`, on the zone server): put at
  the hub, on a spawn point of the Citadel with nobody alive within twelve cells of it if there is
  one, as the character asked for, a life afresh (nothing kept from a visit before, the tally at
  nothing); sent which match and the map, their own join, their inventory and their state
  (`JoinRequests.admit`); and, as the world's next tick ends, the sight cell the server has them in
  and everyone and everything in sight of it, while whoever is in sight of them is told who has arrived
  (*Told only what is near*). The hub is wider than anyone sees: two who arrive at once may not be told
  of each other at all. **Every arrival is safe for two seconds** (*Crossing*): nothing hurts them
  until then or until they act.
- **Leaving** is leaving any match (the Esc menu's **Leave the world**, pressed twice, which brings
  the world's page back up to go in again, as anyone; or losing the connection to the central
  server): the central server takes them out of the world's lobby and tells
  the zone server (`remove`), and whoever knew them is told (PLAYER_LEAVE). A player whose connection to
  the zone server drops, who goes quiet there, or who never comes within 30s, is taken out by it
  (`left`), and out of the world's lobby. **A zone nobody is in closes five minutes after its last
  player went** (`ZoneDirector.LingerMs`, the owner's default: plans/mmo-scale-0-overview.md,
  *Decisions*, 4), its server told `close`: anyone coming into it before then finds it as it was, its
  items, traps and fences with it, and after it, afresh. The world's lobby stays while any zone is
  open, lingering ones among them (`WorldZones.zonesOpen`; the director says when its last has closed),
  so the world is gone, its scores with it, only once every zone has closed.
- **A zone server going away** (its process stopped or crashed, the way to it broken) drops its
  players' connections; one **drained** (its pod deleted: a rollout, a node drained) has its zones moved
  to other servers with everyone in them instead (*A zone server drained*, below). A client whose
  connection to the world's server drops while it plays there
  asks to go in again (`MatchConnection.lostTheMatchServer`): the match's window stays up, nothing of
  where it was is kept (what it carried was lost with the server), and it arrives at the hub on
  whichever server has the world now (another zone server, the hub's zone opened there for the first
  to come back) with a line in the chat saying why, "Lost the connection to the world: back at the
  hub". Not more than once every five seconds (`MatchConnection.ReentryEveryMs`); dropped again as
  soon, or refused, it is out of the world, in the lobby browser. The central server's director, as
  the server's control link goes, takes whoever had been sent there out of the world's lobby and sends
  anyone still on their way to another; a client asking again before or after that arrives either way
  (each arrival has a number of its own, and an answer about one since replaced changes nothing).
- **Opening the world's lobby, being seated in it and sent in, and the last leaving are one at a
  time** (`LobbyHandler.worldLock`): two arriving at once each opened a world of their own, one
  arriving as the last left could be seated in a world being closed, and the director's word that an
  arrival before is over can't take out of the lobby a player it has just sent in again. Two arriving
  as the zone opens share it: the director opens one, and expects both once it is open. An arrival is
  a second from the same player's last.
- It is listed nowhere (the lobby browser leaves it out) and a lobby JOIN can't reach it.

## Crossing

Walking into a gatehouse takes a player through it into the next zone, on whichever zone server plays
that one (built 2026-11-22: plans/mmo-scale-3-regions.md, phase 3). The rules are
`common/model/Crossing`, which both ends keep; the zone's side is `Crossings` (server/game), the
central server's `ZoneDirector`, the client's `ZoneChange` and `MatchConnection`.

- **A step from ground off every pad onto a gate's pad is the crossing**, when the server takes it
  (`StepRequests`: a step, or a dash's or a blink's, judged as any is). The step is never walked or
  told: either the player goes, or the pad is a wall to them. A move the server makes itself (a push, a
  pull, a star's landing) never crosses: whoever it puts on a pad is still in the zone, and crosses by
  stepping off and on. Nobody held where they stand crosses.
- **Two rules keep a gate from being a way out of a lost fight, or a place to wait for whoever comes
  through** (the owner's defaults: plans/mmo-scale-0-overview.md, *Decisions*, 2):
  - **Nobody crosses within three seconds of taking or dealing damage** (`Crossing.FightMs`;
    `Player.lastFoughtAt`: any damage taken, a burn's or a poison's bite among it, and any dealt
    straight, by a hit, a blast, a splash or a trap, but not the later bites of a burn or poison one
    left on someone). Refused, the step is put back (a server move, every 250ms at most: a client
    walking on into the pad has each step refused until it hears) and the client told why (CROSSING
    `IN_A_FIGHT`, once a second at most).
  - **An arrival is safe for two seconds** (`Crossing.SafeMs`; `Player.safeUntil`), every arrival,
    the hub's too: nothing touches them, as the shield item keeps everything off (no shot, blast,
    splash, trap or pull: it is drawn as the shield), until it runs out or they act (fire, cast, throw a
    trap, use an item, raise a barrier, phase, press R: anything that could hurt someone ends it). A
    respawn isn't an arrival.
- **A gate into a full zone refuses** (CROSSING `FULL`: every copy of it at its seats, `ZoneDirector.Seats`,
  and no zone server with room for another: *Copies of a zone*), as does one into a zone not open that no
  server has room to open (`NO_ROOM`). The central server tells every zone server which ways are shut
  whenever that changes ("ways"), so the pad is judged where the step is, with no round trip. Someone who
  stepped through just as the zone across filled is taken in all the same: a seat or two over, for a
  moment, rather than a player turned back from neither zone.
- **Going through** (`Crossings.crossOut`, once: `Player.startCrossing`):
  1. The zone takes the player out at once, as a leaver: whoever saw them is told they left, their
     traps go with them, a barrier comes down, their shots in the air fly on. It tells their client by
     TCP that they are crossing, and into which zone (GAME_EVENT CROSSING `GOING`: the cut, after which
     the client takes nothing that zone says), and the central server what they carry ("crossing": the
     gate, the zone and gate across, `Carried`).
  2. The central server's director makes them a new arrival in a copy of the zone across (the fullest
     with a seat, or one opened on the server with the most room for zones, as the hub's is: *Copies of a
     zone*) at the gate across, and has that copy's server expect them with what they carry ("expect",
     `at` the gate's name).
  3. On "expecting" the player is sent `MATCH_ASSIGN`, as anyone going in is.
  4. The client connects to the next zone's server **before** closing its connection to the last, logs
     in with its ticket and is sent the zone as an arrival through that gate (below), with no
     GAME_STARTING: it is the same life. Then it closes the connection it left (a zone server closes one
     still open 30s on itself).

  Should no server have room for the zone across after all (between the step and the director's turn,
  it closed or its server went), the player goes to the hub instead, carrying what they had, and is
  told so (CROSSING `TO_THE_HUB`: "The Wildwood could not be opened: on to the Citadel"). And nobody is
  left in neither zone: a crossing that comes to nothing at the client's end (the new connection refused
  or lost, or nothing at all within 15s: `MatchConnection.CrossingTimeoutMs`) goes back into the world
  at the hub, as a lost zone server does.
- **What is carried** (`server/game/Carried`, JSON on the control link): the character, health, every
  timed effect with how long it has left (a freeze, a stun, a knock-up, a root, a slow, a speed boost,
  the shield, the gem's speed, a burn or a poison, which bites on and whose kill is nobody's), the
  inventory, each attack's clock and R's (the validator's own: `PacketValidator.carryOut`, `carryIn`),
  when a phase and a barrier were last cast, when they last fought, their kills and deaths
  (`KillTracker.set`: the tally others are shown, from their join, is right), their quests, each
  taken or handed in with its kills (*Quests*), the gold in their purse (*Gold*), and whoever walks
  with them on an escort, by their health (*Escorts*: they come out beside their player). A time goes as how long
  before or after the crossing, so it means the same on a server whose clock says another. The zone
  across puts it all back before anyone there sees them (`GameInstance.arrive`, given where an arrival
  through the gate stands, five cells in from the border's face, clear of the pads), and sends them the
  zone: WORLD_INFO (its map), their own join (where they stand, their health), their inventory, their
  state, their quest log, their gold, then, as its next tick ends, their sight cell and what is in sight of it.
- **What is left behind**: shots in flight, which can still hit and still kill. **That kill is the
  crosser's**: the zone it happens in says so ("credit"), the central server passes it to the zone they
  are in now (or adds it to what they carry, if they are on their way), and there it is counted and they
  are told (a KILL naming the victim's character, since nobody there knows the victim). Others there see
  it on the board the next time who the crosser is is said again (every other saying, within five
  seconds: *Told only what is near*); the victim's zone tells of the death as of any.
- **On the client** (`GameClient.zoneChanging`: client/game/CLAUDE.md, *What is forgotten when*): the
  players, projectiles, items, traps, fences, chest and sight of the zone left are forgotten; our character,
  health, inventory, effects, cooldowns, R's minute, our tally, the kill feed, our run of kills, our
  quests, our gold and the chat are kept, each then set by what the next zone says. The match's window stays up. **The frame
  fades through the zone's name** (render/CLAUDE.md, *Through a gate*), and **input is held** until the
  next zone's join echo places us (`inNeitherZone`): nothing walks, fires or casts, and nothing about
  the zone is sent anywhere.
- **The next zone's map is in the client's hand before its gate is reached** (`ZoneChange.lookAhead`, asked
  at every step of ours), so a crossing waits for nothing of the map's:
  - **The zone across is loaded ahead**, on a thread of its own, once we are within reach of a gate into
    it: **a twentieth of how far across the zone we are in is** (`Crossing.loadAheadCells`: 40 cells at the
    least, 200 at the most). The loader's time goes by the zone's size and so does the reach: 40 cells in a
    zone 800 across, two seconds off at a sprint, as it always was, for a map read and made ready to draw in
    a tenth of a second; 148 in a zone four times as wide, seven seconds off at a sprint and four and a
    half with a boost, for one ready in 0.4 s on the machine it was measured on (*How many it holds*, *What
    the client holds of a zone*), which a machine a third as fast has four times over.
  - **One zone's map at a time**, the one across the nearest gate: a zone that size is a hundred megabytes
    ready to draw, and a map for every gate ever walked near, as it was, would have been one each. The one
    in hand is kept until we are 40 cells out of its gate's reach (`Crossing.KeepAheadCells`), or that much
    nearer another zone's gate in reach, so that walking along either line loads nothing twice; one let go
    before its loading began is never begun. The rooms behind the doors in reach (a building's inside, an
    adventure's hall: a few thousand cells) are kept beside it.
  - **The zone we leave stays in hand** (`keepTheZoneLeft`, at the cut): it is the zone across the gate we
    arrive at, the very one to have ahead, and it is there already with everything made of it (the fences
    we had been told of put back as its sight is forgotten). So **a town's zone is kept while we are inside
    one of its buildings**, however far in, and taken back as we step out, where it used to be let go at the
    door and loaded again behind it: a zone four times as wide read and made ready again on every way out of
    a shop. A zone left through a gate is kept the same way until we have walked out of its gate's reach,
    and then nothing holds it: its tables and its picture are the map's own and go with it
    (`WorldData.kept`: render/CLAUDE.md, *A map's tables are made by whoever loads it*). Going back through
    a gate we came through, or out of a door, reads nothing. Moved with a zone off a server that drains (*A
    zone server drained*), the zone across is the one we are in, and it is the map in hand.
  - **What a kept map needs making ready again** (the pictures of what stands in it, which the renderer
    gives back to the GPU's memory as it first draws another world) is made on the loaders' thread once
    that first frame is drawn (`GameClient.nowDrawing`, from the renderer; `zoneMapReadier`, the app's:
    `TerrainTables.prepare`): before it, the loader would be making ready what the renderer was about to
    give back, and the first frame back in the zone would read them itself.
  - **The next zone's first frame hands the GPU nothing and works nothing out of its map**: what is marked on
    its Tab map, which kind each landmark is and the doors' plates were made with the map by the loader, and its
    landmarks' textures and its Tab map's picture go to the GPU a little a frame in the frames after, behind the
    fade (client/render/CLAUDE.md, *A world's first frame*): its first frame through a gate is 2.2 to 2.4 ms to
    build where it was 13.5 to 19.3 in a zone four times as wide, and out of a door 1.0 to 3.1 where it was 10.4
    to 11.8, and neither misses a refresh.
  - Leaving the world lets every map go (`forgetZoneChange`).
- **A refusal is said** over the HUD for a moment, in the berry of a notice: "No way through a gate in a
  fight", "The Wildwood is full", "No server has room to open the Wildwood". The client also keeps
  from walking into one it can see coming: a pad is a wall to it while it knows it is in a fight (by
  its own count of damage taken and dealt) and for three seconds after the server said a way is shut.
  The server decides; this only spares a client the refused step and the putting back.
- **The time in neither zone** is what a crossing costs a player (a TLS handshake, a login, the zone
  sent), and every crossing goes through the central server: both are measured (*How many it holds*,
  *What a crossing costs*).

### A zone server drained

A zone server told to stop (SIGTERM: Kubernetes deleting its pod, in a rollout or as a node is drained)
**moves its zones to other servers with everyone in them**, rather than dropping its players back at the
hub (built 2026-11-22: plans/mmo-scale-3-regions.md, phase 4). It is the crossing's own path, by no gate:

1. It says it is draining (`MatchServer.drainThenStop`, "draining"), and the director opens nothing more
   there (`ZoneDirector.draining`). A zone nobody is in (lingering, or a copy kept ahead) closes at once,
   one not yet open is opened elsewhere instead, and each of the rest is given **where its players go, its
   destination**: another copy of the zone (*Copies of a zone*), the fullest with room for everyone in it
   and on their way to it, or, with none, one opened for them on the server with the most room (the same
   zone, its map, its name; its items, traps and fences afresh). Their seats there are theirs from then
   on: anyone going into the zone meanwhile, through a gate or at the hub, goes where anyone would, to a
   copy with a seat, never the zone being moved.
2. Once the destination is open, the draining server is told "move", and sends everyone in the zone out of
   it (`ZoneHosting.moveEveryone`, `Crossings.moveOut`): as through a gate, what they carry taken, out as a
   leaver, their client told by TCP that they are crossing, into this same zone (CROSSING GOING: the cut,
   and the frame fades through the zone's name), and the director told where they stood ("moving": the
   cell, what they carry). No fight holds anyone back. The dead go once they are back (the sweep runs
   every second), as does anyone who arrives in the zone meanwhile.
3. Each is a new arrival in the destination, **on the cell they stood on** (or the hub's spawn points,
   should a new build's map have no ground there), carrying everything, sent there by MATCH_ASSIGN as a
   crossing is; the client connects to the destination's server before letting the last go (*Crossing*).
   Every arrival is safe two seconds, and these all arrive together.
4. The zone left closes as its last player has gone, at once (no linger: its players are in the other
   copy now), and the server stops once it hosts nothing, `--drain-seconds` at most (120 on Kubernetes: a
   destination opened, a pod added by the autoscaler if none had room, and everyone sent).

With no copy with room and no server with room for one, the zone stays and is played on while the
director waits for one (the autoscaler's next pod); still there when the server stops, it goes with it,
and its players go back in at the hub, what they carried lost, as from any server that goes away. Should
the destination go before they are all there (its own server gone, or draining), the rest go to another,
chosen again. Shots in flight in the zone left fly on there until it closes: a kill they make is their
thrower's where they are now, as across a gate. On kind (ops/kubernetes/CLAUDE.md, *The local cluster*),
the Wildwood's zone server deleted with three players in it: the Wildwood open again on the other pod 43ms
after the drain began, all three moved there within 0.65s, the zone left closed and the pod gone 0.8s after
it began, nobody out of their zone.

## Copies of a zone

A zone at its seats has a second copy opened beside it, and a third beside that: the owner's overflow from
the start (built 2026-11-22: plans/mmo-scale-3-regions.md, phase 5). A **copy** is the zone opened once
more on a zone server, its map, its name and its gates, a world of its own with its own players, seats,
items, traps and fences: nothing of one is seen, heard or shot in another, as across a border. The
central server's director (`ZoneDirector`) keeps them, and a zone server hosts a copy as it hosts any zone
(each by its own id; its log and status lines number a second copy "citadel#2", the lowest number none of
the zone's other copies has: `ZoneSpec.copy`).

- **Whoever goes into a zone goes to the fullest copy of it with a seat** (`zoneFor`): going in, at the
  hub; through a gate; back in at the hub after the zone's server was lost. So copies fill one at a time,
  and the emptiest, given nobody new while another has a seat, is left to empty. Of two as full, the
  older. With no copy with a seat, one is opened for them on the server with the most room. There are no
  parties in the game; were there, a party's copy would come before the fullest. Nobody is ever sent from
  one copy to another but by a drain (*A zone server drained*): players stay in theirs.
- **A copy is kept open ahead of need**: while every copy of a zone that anyone is in (or on their way
  to) has passed nine tenths of its seats, one more is kept with nobody in it yet, opened on the server
  with the most room if there is none (and one has room). Copy two opens as copy one passes 540 of its
  600, so the next to come finds it open rather than waiting for a world to load, or for the pod an
  autoscaler adds as the room is taken (on Kubernetes the zone fleet keeps a server's room spare:
  ops/kubernetes/CLAUDE.md, *The zone servers*).
- **A copy nobody is in closes its linger after it emptied, as the first does** (five minutes,
  `LingerMs`), but never while it is the one kept ahead. A second copy lingers because the crowd that
  filled it ebbs and swells: closed at once, it would be opened again (a world loaded, a server's room
  taken) as often as the crowd crossed nine tenths, where lingering it is opened at most once a linger;
  and anyone back within the five minutes finds it as it was. What it costs is a server's room for five
  minutes after a crowd shrinks (a pod held Allocated on Kubernetes). Which copy is "the first" changes:
  the oldest may be the one that empties.
- **A death changes nothing**: the dead come back in the copy they died in (the world's own respawn,
  `worldSpawn`, in that copy's world). Only a gate, going in again, or a drain takes anyone to another.
- **The door and the gates refuse only when no copy has a seat and no server has room for another**
  (HUB_FULL at the door, CROSSING FULL at a pad, `ways`). With the copy kept ahead, a server with room
  means a copy with a seat is already open, so the hub is full only when the zone servers are.
- **Each copy seats what a zone does** (600, `ZoneDirector.Seats`), its server told in "open".
  `GRIDGAME_ZONE_SEATS` (`--zone-seats`) on the central server says otherwise: a number for every zone,
  `<zone>=<n>` for one, or both ("700,citadel=900"); a setting it can't read stops the server, saying why.
  The 600 reckons with everyone gathered at the zone's spawn points (*A zone's seats*): players who spread
  out could be seated more, which the owner may want to.
- **A server started alone has room for every zone and a second copy of each** (`GameServer.OwnZoneRoom`,
  eighteen), all in its one process: a copy of a zone opens there when its seats are set low
  (`--zone-seats=citadel=2` and three players show one), not for a world at its seats (one process holds
  about one zone's crowd: *How many it holds*).
- **What copies cost** is what as many zones on servers of their own cost (*How many it holds*, *The world
  with copies*): two copies of the hub at their seats on two servers each tick as one does alone.

## A world that doesn't end

`GameInstance.persistent`:

- **No opening** (no ceasefire, no wall) and **no end**: no deadline is booked, the time left is 0,
  it is never time up, and no TIME_SYNC is sent. The HUD has no clock.
- **R is ready from the first moment**, as in practice (`firstResetFrom`, and the client's
  `startResetCooldown`): the world began long before most of its players arrive.
- **A death brings a player back near where it happened** (`worldSpawn`): at a spawn point of the
  region they fell in, or, in the wilderness, of the region whose edge is nearest (in a zone, its own
  region, the one it has); one with nobody alive within twelve cells of it if there is one, else the
  one furthest from anyone. Every region has spawn points (the large maps' own, 56 each, the Colony's
  49, the Citadel's 40 about its plaza, its avenues and its ring road, the Hollow's 40 about its
  statue, its avenues and under its wall, the Acropolis's 36, the Tangle's 35 about its tree, along its
  ways in and round its outer ring, the Aerie's 40 about its Roost, along its ways in and round its ring
  road, the Shogunate's 40 about its cherry and along its ways in, the Metropolis's 40 about its plaza, along its
  avenues and round its ring road).
- Everything else is a free-for-all match's: combat, items (twenty a minute and forty on the ground at
  most, as in any match, **in a zone as wide as today's: a zone has them as thick on its ground however
  wide it is**, one a batch to every 16,384 cells of it that can be walked on where that is more than
  twenty, `ItemManager.ZoneGroundAnItem`, and two batches on the ground at the most; the widest ground
  of today's fourteen, the Dunes's 324,000 cells, is 19 by it, so every one of them has its twenty and
  forty still, and a zone four times as wide about three hundred and six hundred, where forty would have
  been a sixteenth of the items to a screen: since 2026-12-11), traps, the kill feed and runs of kills (the feed is the kills seen, and our own wherever:
  *Told only what is near*), our kills, deaths and score in the corner. **But Tab holds up the zone's
  map, not a scoreboard** (*The zone's map*): a board of whoever happened to be in sight was no use
  to anyone (the owner, 2026-11-29).

## Mobs

Creatures that live in each zone's wilds and set upon whoever comes too near (built 2026-11-24, the
owner's ask: mobs as "a sub-set of character", a kind for each zone that fits it, in fixed places,
asleep while nobody is about, walking round when someone is and attacking who gets too close; some
slow and hitting very hard, some quick and hitting lightly, "to give players a chance to kill them";
nothing for killing one, yet. And 2026-11-26, once each zone was a shape of five lands: "different
mobs in each sub region of each zone", so a zone's one mob became five, one to a land).

- **A mob is a character nobody plays** (`common/model/roster/Mobs.scala`, ids 112 to 201, the
  Hollow's 157 to 161, the Tangle's 162 to 166, the Aerie's 167 to 171, the Shogunate's 172 to 176, the
  Metropolis's 177 to 181, the Arcanum's 182 to 186, the Carnival's 187 to 191, the Ironpeaks' 192 to 196, the Reef's
  197 to 201;
  `CharacterDef.mobs`): it has a sheet, health, a pace and a primary attack as every character has,
  and in its zone's match it is a `Player` in the registry, as a lobby's bot is. So everything a match
  does to a player it does to a mob with nothing written for it: it is told to whoever is in sight
  (*Told only what is near*: who it is, how it is, its steps as steps), struck by every attack, slowed,
  rooted, burnt, poisoned, pushed, pulled, trapped, and drawn by the client as any player is, with its
  name and health over its head. `CharacterDef.all` and `isValid`, which say what a player may pick and
  what the server takes as a pick, leave mobs out (`isMob`, `isKnown`); a mob's id is a bot's
  (`Mob.id`, `Mob.is`: `TeamAssignment.isBot` holds for it too, so it picks nothing up and is saved in
  no results). What is a mob's own is its `MobTraits` (how near it lets anyone come, how long between
  its blows, how near it stands to strike) and the rules below (`Mob`; the server's `game/Mobs`).
- **One for each land of each zone, eighty in all, of two kinds** (which land a mob lives in is
  the map's to say: `scripts/generate_realm.py`, `MOBS`, a mob and how many to a camp for each of a
  biome's five lands; what a mob is, is `Mobs.scala`'s). A zone's five lands are fought five ways:
  every zone has some that lumber and some that run, and most have one that shoots. Each has a quest
  for it, given by someone in the zone (*Quests*); the first in each zone was the zone's only mob until
  2026-11-26, and its quest the zone's only one until 2026-11-27.

  | Zone | Its land | Mob | Kind | Health | Pace (a player's is 0.94-1.0) | Its blow | To a camp | Drops (*Gold*) |
  |---|---|---|---|---|---|---|---|---|
  | The Citadel | the orchards | Giant Rat | runs | 55 | 0.80 | a nip, 8 | 5 | 7 |
  | | the fields | Scarecrow | lumbers | 160 | 0.42 | a smash, 48 | 3 | 26 |
  | | the pastures | Goose | runs | 45 | 0.86 | a peck, 9 | 5 | 6 |
  | | the woodlots | Badger | runs | 70 | 0.80 | a bite, 10 | 4 | 9 |
  | | the heath | Ogre | lumbers | 220 | 0.36 | a smash, 48 | 2 | 32 |
  | The Wildwood | the downs | Wild Boar | runs | 75 | 0.85 | a gore, 12 | 5 | 10 |
  | | the old wood | Stag | runs | 80 | 0.90 | a gore, 12 | 4 | 10 |
  | | the mire | Giant Toad | lumbers | 170 | 0.40 | a maul, 46, and a second slowed | 3 | 26 |
  | | the glades | Sporeling | shoots | 45 | 0.78 | spores from up to five cells, 6, and a poison of 6 | 5 | 6 |
  | | the lakes | Snapping Turtle | lumbers | 240 | 0.32 | a chomp, 50 | 2 | 34 |
  | The Tundra | the taiga | Yeti | lumbers | 200 | 0.40 | a block of ice, 50 | 3 | 30 |
  | | the ice fields | Penguin | runs | 45 | 0.88 | a peck, 9 | 5 | 6 |
  | | the crags | Crag Ram | runs | 75 | 0.86 | a butt, 12 | 4 | 10 |
  | | the snowfields | Snowman | lumbers | 180 | 0.38 | a block of ice, 50 | 3 | 28 |
  | | the hot springs | Snow Monkey | shoots | 55 | 0.84 | a snowball from up to six cells, 9, and 0.7s slowed | 4 | 7 |
  | The Archipelago | the strand | Reef Crab | lumbers | 180 | 0.36 | a pinch, 45 | 3 | 27 |
  | | the jungle | Panther | runs | 70 | 0.92 | claws, 11 | 4 | 9 |
  | | the tide flats | Mudskipper | shoots | 50 | 0.80 | a spit of water from up to six cells, 9 | 5 | 7 |
  | | the dunes | Monitor Lizard | lumbers | 190 | 0.44 | a bite, 42, and a poison of 12 | 3 | 27 |
  | | the coves | Bull Seal | lumbers | 220 | 0.36 | a chomp, 50 | 2 | 32 |
  | The Necropolis | the cypress walks | Shambler | lumbers | 170 | 0.38 | a maul, 46, and a second slowed | 3 | 26 |
  | | the dead wood | Giant Bat | runs | 40 | 0.92 | a bite, 10 | 5 | 6 |
  | | the burial fields | Skeleton | runs | 60 | 0.82 | claws, 11 | 4 | 8 |
  | | the fen | Wisp | shoots | 40 | 0.80 | a ghost light from up to six cells, 9 | 4 | 6 |
  | | the broken town | Gargoyle | lumbers | 210 | 0.40 | a smash, 48 | 2 | 31 |
  | The Colony | the salvage fields | Scrap Drone | shoots | 50 | 0.90 | a zap from up to five cells, 9 | 4 | 7 |
  | | the dust plain | Dustworm | lumbers | 180 | 0.42 | a chomp, 50 | 2 | 28 |
  | | the canyons | Drill Bot | lumbers | 220 | 0.36 | a smash, 48 | 3 | 32 |
  | | the scrub | Scrub Stalker | runs | 70 | 0.92 | claws, 11 | 4 | 9 |
  | | the crystal flats | Shardling | shoots | 50 | 0.78 | a shard from up to six cells, 10 | 4 | 7 |
  | The Cinderlands | the basalt stands | Magma Brute | lumbers | 210 | 0.35 | a fist of fire, 44, and a burn of 12 | 3 | 30 |
  | | the burnt forest | Ash Hound | runs | 65 | 0.90 | a bite of fire, 8, and a burn of 6 | 4 | 8 |
  | | the lava fields | Salamander | runs | 60 | 0.86 | a bite of fire, 8, and a burn of 6 | 4 | 8 |
  | | the ash dunes | Cinder Imp | shoots | 40 | 0.84 | an ember from up to six cells, 7, and a burn of 5 | 5 | 5 |
  | | the glass flats | Glasshorn | lumbers | 230 | 0.38 | a smash, 48 | 2 | 33 |
  | The Dunes | the sand sea | Jackal | runs | 60 | 0.88 | a bite, 10 | 5 | 8 |
  | | the mesas | Saguaro | lumbers | 200 | 0.34 | a smash, 48 | 3 | 30 |
  | | the oases | Hippo | lumbers | 240 | 0.40 | a chomp, 50 | 2 | 34 |
  | | the boneyard | Vulture | runs | 55 | 0.90 | a peck, 9 | 4 | 7 |
  | | the lost city | Scarab | runs | 35 | 0.82 | a nip, 8 | 5 | 5 |
  | The Acropolis | the olive groves | Marble Colossus | lumbers | 230 | 0.33 | a fist of stone, 54 | 2 | 34 |
  | | the cypress hills | Bronze Bull | lumbers | 230 | 0.42 | a breath of fire, 44, and a burn of 12 | 2 | 32 |
  | | the meadows | Giant Bee | runs | 35 | 0.92 | a sting, 7, and a poison of 6 | 5 | 5 |
  | | the fallen temples | Stymphalian Bird | shoots | 50 | 0.88 | a bronze feather from up to seven cells, 10 | 4 | 7 |
  | | the terraces | Satyr | runs | 70 | 0.86 | a butt, 12 | 4 | 9 |
  | The Hollow | the moors | Werewolf | runs | 80 | 0.92 | claws, 11 | 4 | 10 |
  | | the pumpkin fields | Lantern Jack | lumbers | 200 | 0.36 | a fist of fire, 44, and a burn of 12 | 3 | 29 |
  | | the russet wood | Carrion Crow | runs | 40 | 0.90 | a peck, 9 | 5 | 6 |
  | | the manor grounds | Haunted Armour | lumbers | 230 | 0.34 | a smash, 48 | 2 | 33 |
  | | the briars | Mandrake | shoots | 45 | 0.78 | spores from up to five cells, 6, and a poison of 6 | 4 | 6 |
  | The Tangle | the mangroves | Caiman | lumbers | 210 | 0.40 | a chomp, 50 | 3 | 31 |
  | | the orchid glades | Dart Frog | shoots | 40 | 0.84 | spores from up to five cells, 6, and a poison of 6 | 4 | 5 |
  | | the canopy | Giant Sloth | lumbers | 240 | 0.32 | a maul, 46, and a second slowed | 2 | 33 |
  | | the blackwater | Bloodfly | runs | 35 | 0.92 | a sting, 7, and a poison of 6 | 5 | 5 |
  | | the sunken temple | Army Ant | runs | 40 | 0.82 | a nip, 8 | 5 | 6 |
  | The Aerie | the high meadows | Cloud Sheep | runs | 60 | 0.84 | a butt, 12 | 5 | 8 |
  | | the windswept steps | Squall | runs | 45 | 0.92 | claws, 11 | 4 | 7 |
  | | the eyries | Roc Hatchling | lumbers | 220 | 0.38 | a chomp, 50 | 3 | 32 |
  | | the storm fields | Thunderling | shoots | 45 | 0.82 | a zap from up to five cells, 9 | 4 | 6 |
  | | the star court | Orrery | lumbers | 200 | 0.36 | a smash, 48 | 3 | 30 |
  | The Shogunate | the paddies | Kappa | lumbers | 190 | 0.42 | a maul, 46, and a second slowed | 3 | 28 |
  | | the blossom groves | Karakasa | runs | 50 | 0.86 | a peck, 9 | 5 | 7 |
  | | the bamboo forest | Tanuki | runs | 65 | 0.82 | a bite, 10 | 5 | 9 |
  | | the shrine steps | Kitsune | shoots | 50 | 0.90 | a ghost light (foxfire, in its tails' blue) from up to six cells, 9 | 4 | 7 |
  | | the hot springs | Oni | lumbers | 230 | 0.36 | a smash, 48 | 2 | 33 |
  | The Metropolis | the stacks | Bitmite | runs | 35 | 0.88 | a nip, 8 | 5 | 5 |
  | | the neon strip | Adbot | shoots | 50 | 0.86 | a shard (an advertisement's amber flash) from up to six cells, 10 | 4 | 7 |
  | | the green belt | Mowbot | runs | 70 | 0.90 | claws, 11 | 4 | 9 |
  | | the reactor park | Coolant Ooze | lumbers | 180 | 0.38 | a bite, 42, and a poison of 12 | 3 | 26 |
  | | the docks | Crusher | lumbers | 240 | 0.34 | a smash, 48 | 2 | 34 |
  | The Arcanum | the library's ruins | Living Tome | runs | 40 | 0.88 | a bite, 10 | 5 | 6 |
  | | the rune fields | Runeguard | lumbers | 260 | 0.32 | a stone fist, 54 | 2 | 37 |
  | | the crystal gardens | Familiar | shoots | 45 | 0.88 | a ghost light (witchfire, in its own violet) from up to six cells, 9 | 4 | 6 |
  | | the alembic marsh | Homunculus | shoots | 55 | 0.86 | spores (a puff of reagent) from up to five cells, 6, and a poison of 6 | 4 | 7 |
  | | the observatory heights | Arcane Sentry | lumbers | 200 | 0.36 | a fire smash (arcane fire, in its own violet), 44, and a burn of 12 | 3 | 29 |
  | The Carnival | the hall of mirrors' gardens | Carousel Horse | runs | 70 | 0.90 | a gore (a butt of its brass pole), 12 | 4 | 9 |
  | | the midway | Clockwork Monkey | runs | 45 | 0.88 | claws (its cymbals), 11 | 5 | 7 |
  | | the pier | Fluff | shoots | 45 | 0.86 | a snowball (a ball of spun sugar, in its own pink) from up to six cells, 9, and a slow | 4 | 6 |
  | | the ghost train's yards | Jack-in-the-Box | lumbers | 190 | 0.36 | a maul (a boxing glove on a spring), 46, and a slow | 3 | 28 |
  | | the big top grounds | Strongman | lumbers | 250 | 0.33 | a smash (a barbell brought down), 48 | 2 | 35 |
  | The Ironpeaks | the quarry | Kobold Miner | runs | 45 | 0.88 | claws (its pick), 11 | 5 | 7 |
  | | the slag heaps | Rust Wasp | runs | 40 | 0.90 | a sting (its drill), 7, and a poison of 6 | 5 | 5 |
  | | the forge vale | Runaway Cart | runs | 70 | 0.90 | a gore (it rams), 12 | 4 | 9 |
  | | the pine steeps | Cave Bear | lumbers | 230 | 0.35 | a maul (a swipe of its claws), 46, and a slow | 2 | 32 |
  | | the giants' causeway | Rock Troll | lumbers | 260 | 0.32 | a fist of stone, 54 | 2 | 37 |
  | The Reef | the coral forest | Moray | runs | 50 | 0.86 | a bite, 10 | 5 | 7 |
  | | the kelp woods | Sea Urchin | runs | 40 | 0.84 | a sting (its spines), 7, and a poison of 6 | 5 | 5 |
  | | the drowned city | Pufferfish | shoots | 50 | 0.78 | a spit of water from up to six cells, 9 | 4 | 7 |
  | | the wreck field | Anglerfish | lumbers | 230 | 0.34 | a chomp, 50 | 2 | 33 |
  | | the tide flats | Giant Clam | lumbers | 260 | 0.30 | a chomp (it shuts on you), 50 | 2 | 36 |

  **The ones that lumber** (thirty-seven) walk at a little over a third of a player's pace and one blow of
  theirs is most of a ranged character's life (60 to 80): nobody who keeps moving is caught by one, and
  nobody stands and trades with one for long. **The ones that run** (fifty-three) keep up with a
  fighter and nearly with a ranged character, and bite for little every second or so, in fours and
  fives: they can't simply be walked away from, and each dies to a blow or two. **Sixteen of those
  shoot**: they stop a few cells off (`MobTraits.standOffCells`, 3.5 to 4.5) and throw something that
  flies five to seven cells and no further, most of it slow enough to be stepped out of, so they are
  fought by closing with them or from past their reach. No hit is over 55, as for the roster
  (design/characters.md), a burn or a poison left by one counted. A mob has no abilities yet.
  `MobRosterTest` holds the two kinds to their bands, and the ones that shoot to their reach.
- **A blow is a type the roster throws already**, its flight and its look, made with a damage of its
  own (`Mobs.variants`), so it is drawn, heard and judged as any attack is. **Mobs that strike alike
  share one** (twenty-three blows among the eighty: a nip, a bite, claws, a gore, a peck, a
  smash, a chomp...; `ProjectileType.MOB_*`), named for what it is and not whose: a projectile
  type's id is a byte, 232 of the 256 are taken, and a blow each would have left two (my call,
  2026-11-26; until then each of the nine had its own). Never across the two kinds: a blow is light
  or it is heavy. To give one mob a damage of its own again, give it a type of its own.
  **Which land has which is my call** throughout (the owner asked for different mobs in each
  sub-area and named none): each a creature of its land's ground (penguins on the ice, a scarecrow
  in the wheat, a hippo at each oasis), none a character of the roster, and the zone's first mob put
  in one of its larger lands, so its quest still has a land's worth of them to kill.
- **They live in camps, which the map fixes** (`camps` in a zone's file; `common/model/Camp`,
  `WorldData.camps`): a disc of open ground six cells round its middle, the mob of the land it stands
  in and how many of it. `scripts/generate_realm.py` places them (`Block.place_camps`: scripts/CLAUDE.md, *The MMO's
  world*), 563 to 963 a zone since the world was made four times as wide (12,897 in the eighteen, 46,965 mobs: the
  Archipelago's 563 camps of 1,930, most of it sea, to the Metropolis's 963 of 3,484; thirty-six to forty-six
  a zone, 571 in the world and 2,073 mobs, while a zone was 720 cells across), out in its wilds: **as thick
  on the ground as they were when a zone was a square 480 across** (the owner's, 2026-11-26: bigger
  zones, the mobs spread as they were), which was 1.37 to 1.87 camps to every ten thousand cells of
  wilds that can be walked, by zone (`CAMPS_PER_10K`, measured on those maps, and the Hollow, the
  Tangle, the Aerie, the Shogunate and the Metropolis, which had none, 1.6, the middle of theirs: 20 to 31 a zone, 218 in
  the world, 761 mobs, after the owner asked for more than the first eleven to fourteen, 2026-11-24);
  a zone has as many as its wilds come to at its own rate, in an order of their own over the whole of
  it, so every land has some (two at the least: a fault in the generator otherwise: three to
  sixteen, as the lands' sizes fall), and each says which land it stands in (`area`: `Camp.area`),
  which is what says what lives there. They stand 55 cells or more from one
  another, 45 from the region's rim and from where anyone arrives through a gate, 24 from every road
  and trail as the crow flies, on no place, border or pass. A mob that has strolled as far as it goes
  sets upon nobody further than 23 cells from its camp's middle (a home up to six cells out, a stroll
  up to four either way from it, a reach of eleven at the most), so **whoever keeps to a road or a
  trail is left alone**, **a fight at one camp is out of every other's reach** while it stays inside
  that camp's leash (30 cells, and 23: `ZoneCamps` holds every zone to it, from the mobs' own
  numbers; a mob chasing someone further out, to `Mob.ChaseCells`, can be led into another camp's
  reach: whoever runs that way brings the second camp on themselves), nobody comes into a zone or back
  from a death within reach of one, and a camp is seen
  from the trail before it is walked into. Its mobs stand on the same cells every time the zone is
  opened (their homes: picked by the camp's own place on the map, spread over its disc four cells or
  more from one another, `Mobs.HomesApart`, fewer only where there isn't room), on every server and in every copy
  of the zone, each copy with its own.
- **A camp sleeps while nobody is near.** Further than `Mob.WakeCells` (132) from every player, nobody
  could be told of a mob of it: that is as far as anyone is told of anything (`Sight.Farthest`, 64),
  as far as a mob chases anyone (`Mob.ChaseCells`, 60), and a little more. Asleep, its mobs stand at home, whole, and nothing is worked out
  or said about them: a zone nobody has walked out into costs its server one look round a tenth of a
  second. A camp going to sleep has its living mobs put home and
  mended at once, with nobody to see it.
  - **Asleep, its mobs are out of what the zone's ticks walk** (since 2026-12-11: `ClientRegistry.sleeps`;
    server/CLAUDE.md, *Threads and ticks*). They are in the match all the while, found by their ids, but
    the projectile tick's grid, the telling by range, the burns and the mending, the traps and the items
    pass over them until their camp wakes, which it does at 132 cells, long before anyone is in sight of
    them (64) or anything could reach them. A zone four times as wide has 2,500 mobs, nearly all asleep:
    walked five times a tick they were 2 ms of every 30 with nobody there. **Someone who arrives beside a
    camp asleep** (into the world, through a gate or a door, back to life: no walk of theirs woke it from
    afar) has its mobs among what the ticks walk from the moment they arrive (`Mobs.stirNear`, and a
    town's people the same, `Towns.stirTownsNear`), so the world's next pass tells them of each with
    everything else in their sight, as it always did; the camp itself wakes at its clock's next look, or
    its mobs are rested again if the arrival is gone by then. Left to the look, up to a tenth of a second
    on, whoever walked into a tavern was shown the room and then, a frame or more later, its people: the
    live bench in and out of doors had a late frame more a crossing for it. **A room's people are never
    out of it** (a building's inside: a dozen people in a few hundred cells, and everyone in it arrives
    among them).
  - **The look asks each player only the camps near them**: the camps are kept by place, in squares 265
    cells across (`Mobs.BucketCells`, twice a camp's waking and one), and someone looking asks the four
    squares at the most that their waking reaches into. The same camps wake at the same looks as when
    every player was measured against every camp, which in a zone four times as wide, 600 players and 640
    camps, was 384,000 measurings a look. And between looks only the camps the look left awake are
    stepped.
- **Awake, a mob strolls**: a few cells about its home (`Mob.StrollCells`, 4), a pause of up to a few
  seconds between one walk and the next, at 2.6 times its own step (`Mob.StrollPace`: a Jackal a cell
  every 148ms) and never slower than a cell every 300ms (`Mob.StrollSlowestMs`, which is every one
  that lumbers: a client draws nobody walking slower than three cells a second, `RemoteMotion`'s
  floor, and a Colossus stepping every 395ms was drawn taking a step and standing).
- **It sets upon a player who comes within its reach** (`aggroCells`: 6 to 8 for the ones that lumber,
  9 to 11 for the ones that run: never more than eleven, which the camps' spacing is worked out
  from), the nearest; **or, hurt, upon the nearest within 24 cells**
  (`Mob.ProvokedCells`), since most of the roster strikes from further off than a mob looks: shot from
  across the screen, it comes. It walks at them at its character's own pace (`Movement`: a slow
  lengthens its step, a root or a hold stops it, as they do a player's; and a step straight across the
  screen takes two of its intervals, as anyone's does, `Movement.intervalsFor`: every step at one, a
  mob ran across the screen at twice its pace, a Jackal's at nearly twice a player's), straight while the straight
  way is open and otherwise round what is in it (a search of the ground within fourteen cells of it,
  breadth first, kept as its route until its prey moves or something new stands in the way), and
  strikes with its primary once they are within its blow's reach and nothing solid is between, every
  `attackEveryMs` (0.8 to 1s for the ones that run, 1.5 to 2s for the ones that lumber), the first no
  sooner than 0.4s after it turned on them. Someone much nearer than whoever it is after takes their
  place. An arrival still safe (*Crossing*) is left alone, as nothing can strike them.
- **Its leash, and its chase** (`Mob.LeashCells`, 30, and `Mob.ChaseCells`, 60, from its camp's
  middle): a mob sets upon nobody who stands further out than its leash, but follows whoever it is
  already after out to twice that, gives them up as they leave it, and stands no further out itself;
  with nobody to go after it walks home, mending a twentieth of its health every half second, and
  strolls again. So a mob is fought at its camp or a good way out from it (the owner: they ran back
  far too early at 30), and led far enough away it turns back whole. It never steps onto a
  gate's pad, so it never leaves its zone.
- **Mobs are on one side**: no mob's blow, splash or burn lands on another
  (`GameInstance.isTeammate`), and no two of a camp stand on one cell.
- **Killed, it is back at its home 45 seconds later** (`Mob.RespawnMs`), counted from its death
  whether its camp is awake or asleep; a camp found asleep when the time comes has it back as it next
  wakes. **Nothing is scored for killing one**: no kill on anyone's tally, no
  death anyone counts, nothing in the kill feed, no title, no part in a run of kills; what it is worth
  is the gold it drops where it falls, for whoever picks it up (*Gold*: more the harder it is to
  kill), and a kill toward the quest of whoever struck the last blow, if they have one for it
  (*Quests*). Its death is told
  to whoever saw it as a player's is (a KILL naming what it was, carrying its killer's tally as it
  stood), so every client shows it die where it fell and makes nothing else of it
  (`MatchProgress`). **A mob's kill of a player is a death like any other**: on the victim's tally,
  in the feed and on their death screen under the mob's name, and they come back where the world puts
  them (my call: the owner said nothing of it).
- **A fight with a mob is a fight**: nobody crosses a gate within three seconds of striking one or
  being struck by one (*Crossing*), since the rule is about damage and a mob's is damage.
- **On the client** a mob needs nothing of its own but to be left off the scoreboard
  (`LiveStandings`) and out of the kills (`MatchProgress.handleGameEvent`); its sheet is loaded as a
  character's is as it comes into sight, and its blow's look and sound are the type's it was made from,
  in the colours of what strikes with it (`GLProjectileRenderers`, `AbilitySounds`). Its name is in
  each language's catalog (`char.<id>.name`, the id as a number from 0 to 255: past 127 a mob's id is
  a negative byte, and whatever counts by it counts it unsigned).
- **It runs on a clock of the zone's match** (`GameInstance.clocked`: "mobs", every 10ms, a thread of
  its own, `match-<id>-mobs`): each step taken as it falls due, counted from when the last fell due as
  a bot's are, and a look round every 100ms (who is near each camp, who each mob is after, a blow, the
  dead back). Only a world that doesn't end has mobs (`spawnMobs`, as it begins): a lobby's match
  played on a map with camps would have none.
- **What it costs a zone's server is nothing that shows.** The mobs' clock alone, timed over a minute
  of a zone's time on a map of fourteen camps among loose trees (a scratch benchmark on the M4,
  2026-11-24; players standing through every camp's leash and shuffling about, so every mob is after
  someone and searching its way): 8µs a 10ms tick with six hundred players and all seventy Jackals
  after them, 0.08% of a core (9µs with two thousand; 3µs for forty-two Yetis); 4µs with the six
  hundred all elsewhere and one camp awake, which is the look round, every player against every camp
  ten times a second; 0.1µs for a zone nobody is in. On the zones' own maps, among their own
  terrain, with the camps they have now (again a scratch benchmark, a minute each, run twice by turns
  with the camps they had first; players put down at random over the zone's open ground and stepping
  about, so every camp is awake and most of its mobs after someone): the Cinderlands' 31 camps of
  Magma Brutes 27 to 30µs a tick with six hundred players, 0.3% of a core, where its first fourteen
  were 12; the Dunes' 23 camps of Jackals 40µs with two thousand, where its first thirteen were 29;
  and with the six hundred in the region instead, a few camps awake and nobody in reach, 3 to 4µs
  either way: the cost goes with the mobs that are after someone (each finding its way round what is
  between it and its prey), not with the camps. What a mob says is a player's worth or less (a step a
  stride, its state when it changes), to whoever is in sight of it. The yardstick's rows (*How many
  it holds*) were measured before there were mobs and have not been run again: its players gather in
  a zone's region, out of every camp's sight.

## Quests

Someone in each zone asks whoever comes by to kill so many of one of the zone's mobs, and to come
back when it is done (built 2026-11-25, the owner's ask: "NPCs who can give you quests", which "for now ...
should simply involve killing mobs"; a quest log, accepting quests, managing them, and completing
one "by going back to the NPC which initially gave the quest to us"; one NPC a zone, with a quest
to kill X of that zone's mobs, "X ... reasonably large so this takes the player a while"; kept
simple, to be built on). And since 2026-11-27, once each of a zone's lands had a mob of its own, someone
for every one of them (the owner: "more NPCs which give you quests to kill them. Some of these NPCs can
be spread around the world rather than in the city for the zone").

- **Eighty people, five a zone, one for each of its lands' mobs, each with one quest**
  (`common/model`: `NpcDef.all`, `QuestDef.all`; `QuestTest` holds them to it): two in the zone's town
  and three out in its wilds, each in the land whose mob they ask for (my picks throughout: who they
  are, where each of a zone's five stands, what they say, and how many each asks for). Beside the town's
  two stands a traveller with another kind of quest, to be taken home (*Escorts*, which has the fourteen):

  | Zone | Who | Where they stand | Their quest | To kill | Pays (*Gold*) |
  |---|---|---|---|---|---|
  | The Citadel | Captain Aldric, Captain of the Watch | the town, before its fountain | Rats in the Orchards | 50 Giant Rats (of the orchards' 55) | 350 |
  | | Reeve Hollis, Reeve of the Fields | the town, beside them | Straw Men | 8 Scarecrows (of the fields' 12) | 210 |
  | | Elsie, Goosegirl | the pastures | A Gaggle Too Many | 35 Geese (of 40) | 210 |
  | | Sir Edric, Knight Errant | the heath | Ogres on the Heath | 15 Ogres (of 20) | 480 |
  | | Hew, Woodcutter | the woodlots | Badger Holes | 18 Badgers (of 28) | 160 |
  | The Wildwood | Rowan, Forester of the Wildwood | the town, before its pond | Tusks in the Downs | 40 Wild Boars (of the downs' 40) | 400 |
  | | Mother Briony, Herbwife | the town, beside them | Spores in the Glades | 25 Sporelings (of the glades' 30) | 150 |
  | | Corwin, Warden of the Old Wood | the old wood | The Stags Run Wild | 15 Stags (of 20) | 150 |
  | | Old Pike, Fisherman | the lakes | Snapping Shallows | 18 Snapping Turtles (of 26) | 610 |
  | | Morwen, Witch of the Mire | the mire | Toads of the Mire | 12 Giant Toads (of 12) | 310 |
  | The Tundra | Bjorn, Hunter of the North | the town, by the fir on its frozen pond | The White Hunters | 25 Yetis (of the taiga's 33) | 750 |
  | | Ingrid, Frost-Seer | the town, beside them | Snowmen on the March | 18 Snowmen (of the snowfields' 21) | 500 |
  | | Olaf, Ice Fisher | the ice fields | Penguin Trouble | 45 Penguins (of 65) | 270 |
  | | Sigrun, Guide of the Crags | the crags | Rams on the Ridge | 15 Crag Rams (of 16) | 150 |
  | | Yuki, Keeper of the Springs | the hot springs | Monkey Business | 24 Snow Monkeys (of 32) | 170 |
  | The Archipelago | Captain Marlo, Harbourmaster | the town, by the pool on its middle island | Claws on the Strand | 25 Reef Crabs (of the strand's 33) | 680 |
  | | Tobias, Hide Trader | the town, beside them | Lizards in the Dunes | 18 Monitor Lizards (of the grass dunes' 24) | 490 |
  | | Professor Quill, Naturalist | the jungle | Shadows in the Jungle | 24 Panthers (of 36) | 220 |
  | | Salty Jan, Smuggler | the coves | Seals in the Coves | 10 Bull Seals (of 12) | 320 |
  | | Pip, Mudlark | the tide flats | Spitters on the Flats | 40 Mudskippers (of 40) | 280 |
  | The Necropolis | Old Mort, Gravekeeper | the town, before its great tomb | The Restless Dead | 22 Shamblers (of the cypress walks' 33) | 570 |
  | | Brother Anselm, Chaplain of the Barrows | the town, beside them | Bones in the Barrows | 18 Skeletons (of the burial fields' 28) | 140 |
  | | Hester, Bat Hunter | the dead wood | Wings in the Dead Wood | 35 Giant Bats (of 35) | 210 |
  | | Lady Elspeth, Ghost of the Fen | the fen | Lights in the Fen | 35 Wisps (of 40) | 210 |
  | | Sir Roland, Last Knight of the Old Town | the broken town | Stone Wings | 6 Gargoyles (of 8) | 190 |
  | The Colony | Kessa, Colony Foreman | the town, before its core | Scrap Run | 32 Scrap Drones (of the salvage fields' 32) | 220 |
  | | Marshal Okoro, Colony Marshal | the town, beside them | Worms Under the Plain | 12 Dustworms (of the dust plain's 18) | 340 |
  | | Tamsin, Mining Engineer | the canyons | Rogue Drills | 20 Drill Bots (of 30) | 640 |
  | | Rook, Colony Scout | the scrub | Stalkers in the Scrub | 24 Scrub Stalkers (of 32) | 220 |
  | | Doctor Lin, Crystallographer | the crystal flats | Living Crystal | 18 Shardlings (of 20) | 130 |
  | The Cinderlands | Varga, Forgemaster | the town, before its crater | Cooling the Slag | 20 Magma Brutes (of the basalt stands' 24) | 600 |
  | | Captain Drogan, Captain of the Ashguard | the town, beside them | Hounds of the Forge | 25 Ash Hounds (of the burnt forest's 32) | 200 |
  | | Sabine, Glasswright | the glass flats | Glass Horns | 15 Glasshorns (of 18) | 500 |
  | | Pyrrha, Firewalker | the lava fields | Fire Underfoot | 20 Salamanders (of 28) | 160 |
  | | Zoltan, Demonologist | the ash dunes | Imps in the Ash | 50 Cinder Imps (of 70) | 250 |
  | The Dunes | Zahir, Caravan Master | the town, before its tomb | Jackals on the Road | 60 Jackals (of the sand sea's 80) | 480 |
  | | Nefret, Keeper of the Lost City | the town, beside them | Tomb Scarabs | 35 Scarabs (of the lost city's 50) | 180 |
  | | Old Wiley, Prospector | the mesas | Prickly Neighbours | 10 Saguaros (of 12) | 300 |
  | | Azhar, Spirit of the Oases | the oases | Hippos at the Water | 10 Hippos (of 16) | 340 |
  | | Sekhem, Warden of the Boneyard | the boneyard | Vultures Circling | 18 Vultures (of 20) | 130 |
  | The Acropolis | Thalia, Oracle of the Acropolis | the town, before its temple | Statues That Walk | 20 Marble Colossi (of the olive groves' 26) | 680 |
  | | Melissa, Beekeeper | the town, beside them | The Swarm | 25 Giant Bees (of the meadows' 35) | 130 |
  | | Theron, Hero of the Hills | the cypress hills | Bulls of Bronze | 8 Bronze Bulls (of 12) | 260 |
  | | Pholus, Archer of the Temples | the fallen temples | The Stymphalian Birds | 26 Stymphalian Birds (of 40) | 180 |
  | | Dione, Vintner of the Terraces | the terraces | Satyrs in the Vines | 15 Satyrs (of 16) | 140 |
  | The Hollow | Burgomaster Grimm, Burgomaster of the Hollow | the town, before its statue | Keep Off the Moors | 40 Werewolves (of the moors' 44) | 400 |
  | | Farmer Barnaby, Reaper of the Pumpkin Fields | the town, beside them | The Great Pumpkins | 25 Lantern Jacks (of the pumpkin fields' 33) | 730 |
  | | Wren, Scarecrow Maker | the russet wood | A Murder of Crows | 23 Carrion Crows (of 35) | 140 |
  | | Mr. Graves, Butler of the Manor | the manor grounds | Knights Out | 10 Haunted Armours (of 10) | 330 |
  | | Hazel, Hedge Witch | the briars | Pulling Up Roots | 27 Mandrakes (of 32) | 160 |
  | The Tangle | The Elders, Three Heads of the Stilt-Town | the town, before its great tree | Snappers in the Roots | 28 Caimans (of the mangroves' 42) | 870 |
  | | Madame Orchid, Flower Seller | the town, beside them | Pretty Poison | 15 Dart Frogs (of the orchid glades' 20) | 80 |
  | | Bodo, Fruit Gatherer | the canopy | In No Hurry | 19 Giant Sloths (of 26) | 630 |
  | | Doctor Fenwick, Fever Doctor | the blackwater | Bad Blood | 30 Bloodflies (of 35) | 150 |
  | | Sura, Keeper of the Sunken Temple | the sunken temple | The Marching Floor | 15 Army Ants (of 15) | 90 |
  | The Aerie | Wingmaster Altair, Wingmaster of the Aerie | the town, before its Roost | Counting Sheep | 46 Cloud Sheep (of the high meadows' 70) | 370 |
  | | Magister Celeste, Keeper of the Star Court | the town, beside them | Clockwork Heavens | 6 Orreries (of the star court's 6) | 180 |
  | | Aella, Warden of the Nests | the eyries | Fledglings | 18 Roc Hatchlings (of 24) | 580 |
  | | Gale, Kite Flyer | the windswept steps | Ill Winds | 24 Squalls (of 28) | 170 |
  | | Captain Fulmar, Storm Chaser | the storm fields | Lightning in a Bottle | 24 Thunderlings (of 32) | 140 |
  | The Shogunate | Master Daichi, Master of the Dojo | the town, before its cherry | Wrestlers in the Rice | 28 Kappa (of the paddies' 39) | 780 |
  | | Hana, Keeper of the Groves | the town, beside them | Umbrella Weather | 15 Karakasa (of the blossom groves' 20) | 110 |
  | | Kuma, Bamboo Cutter | the bamboo forest | Teapots with Tails | 28 Tanuki (of 35) | 250 |
  | | Suzaku, Guardian of the Shrine Steps | the shrine steps | Foxfire | 16 Kitsune (of 16) | 110 |
  | | Shiro, White Wolf of the Springs | the hot springs | Bath Time Is Over | 13 Oni (of 20) | 430 |
  | The Metropolis | Chief Volta, Chief Engineer of the Grid | the town, before its plasma core | Bugs in the System | 30 Bitmites (of the stacks' 35) | 150 |
  | | Officer Dax, Street Patrol | the town, beside them | Ad Blocker | 16 Adbots (of the neon strip's 20) | 110 |
  | | Juniper, Groundskeeper | the green belt | Keep Off the Grass | 29 Mowbots (of 44) | 260 |
  | | Doctor Flux, Reactor Physicist | the reactor park | Spill Response | 22 Coolant Oozes (of 30) | 570 |
  | | Big Sal, Dockmaster | the docks | Heavy Lifting | 14 Crushers (of 20) | 480 |
  | The Arcanum | Archivist Vellum, Keeper of the Collegium's Library | the town, in its quadrangle's ring of rune stones | Long Overdue | 40 Living Tomes (of the library's ruins' 650) | 240 |
  | | Master Ogham, Warden of the Rune Fields | the town, beside them | Stones That Walk | 12 Runeguards (of the rune fields' 440) | 440 |
  | | Hex, Warlock, Third Year | the crystal gardens | Feral Familiars | 24 Familiars (of 452) | 140 |
  | | Mistress Phial, Alchemist of the Marsh | the alembic marsh | A Spoiled Batch | 24 Homunculi (of 512) | 170 |
  | | Azimuth, Stargazer of the Heights | the observatory heights | Eyes Everywhere | 14 Arcane Sentries (of 342) | 410 |
  | The Carnival | Calliope, Keeper of the Carousel | the town, in the ring | Off Their Poles | 24 Carousel Horses (of the mirrors' gardens' 540) | 220 |
  | | Bellamy Brass, Barker of the Midway | the town, beside her | Wind Them Down | 40 Clockwork Monkeys (of the midway's 950) | 280 |
  | | The Great Ottokar, Retired Strongman | the big top grounds | Tin Muscles | 12 Strongmen (of 302) | 420 |
  | | Mortimer, Ghost Train Operator | the ghost train's yards | Something in the Boxes | 14 Jacks-in-the-Box (of 741) | 390 |
  | | Floss, Spinner of Sugar | the pier | Spun Too Long | 30 Fluffs (of 160) | 180 |
  | The Ironpeaks | Captain Hulda, Warden of the Mines | the town, before its forge | Picks in the Dark | 40 Kobold Miners (of the quarry's 770) | 280 |
  | | Gunnar, Forgemaster of Anvilgate | the town, beside her | Off the Rails | 30 Runaway Carts (of the forge vale's 504) | 270 |
  | | Blaster Mags, Powder Hand of the Slag Heaps | the slag heaps | A Nest in the Scrap | 36 Rust Wasps (of 600) | 180 |
  | | Old Sigge, Woodcutter of the Steeps | the pine steeps | Bears in the Huts | 14 Cave Bears (of 232) | 450 |
  | | Cairn, Mason of the Giants' Causeway | the giants' causeway | Steps of the Giants | 16 Rock Trolls (of 418) | 590 |
  | The Reef | Captain Brine, Harbourmaster of Low Water | the town, in its forum | Holes in the Coral | 40 Morays (of the coral forest's 595) | 280 |
  | | Aunt Gorgo, Keeper of the Forum's Statues | the town, beside him | Puffed Up in the Forum | 30 Pufferfish (of the drowned city's 692) | 210 |
  | | Old Marram, Kelp-Cutter of the Woods | the kelp woods | Spines in the Kelp | 36 Sea Urchins (of 505) | 180 |
  | | Fathom, Salvager of the Wreck Field | the wreck field | Lights in the Wrecks | 14 Anglerfish (of 246) | 460 |
  | | Mother Mudge, Clam-Digger of the Flats | the tide flats | Clams Gone Walking | 16 Giant Clams (of 212) | 580 |

  The Necropolis's counts of its lands are as its making again put them (2026-11-27, *The grid*): the
  burial fields' Skeletons twenty where they are now twenty-four, and Brother Anselm asking for sixteen
  where he asked for fifteen, two thirds of them. So are the Cinderlands' and the Hollow's, made again as
  the Tangle came beside them (the same day): the basalt stands' Magma Brutes twenty-one where they were
  thirty-three, so Varga asks for twenty where he asked for twenty-five (paying 600, not 750); the glass
  flats' Glasshorns twenty-two (Sabine fifteen, from twelve), the lava fields' Salamanders twenty-eight
  (Pyrrha twenty, from fifteen), and the Hollow's russet wood's crows thirty (Wren twenty, from fifteen):
  two thirds of them and more. And the Tundra's and the Hollow's again as the Aerie came beside them (the
  same day): the Tundra's snowfields' Snowmen twenty-four (Ingrid eighteen, from twelve) and its crags'
  Crag Rams sixteen, since the road to the Aerie's gate runs through them (Sigrun fifteen, from eighteen),
  and the Hollow's briars' Mandrakes thirty-six (Hazel twenty-seven, from eighteen). The star court holds
  three camps of Orreries (the town's rim keeps camps off all but the causeway's far end), so its Orreries
  are three to a camp, where the plan had two, and Celeste asks for eight of its nine. And the Archipelago's
  as the Shogunate came beside it (2026-11-28): its coves' Bull Seals fourteen (Salty Jan ten, from eight,
  two thirds of them) and its tide flats' Mudskippers forty-five (Pip's forty still more than two thirds).
  The Shogunate's own five were fitted to its camps on its first whole run (the plan had 18 Kappa, 24
  Karakasa, 35 Tanuki and 8 Oni: the groves round the town hold five camps of four, the springs seven of two).
  And the Colony's and the Shogunate's again as the Metropolis came beside them (the same day): the Colony's
  salvage fields' Scrap Drones thirty-two, the road to its new gate running down their canyon (Kessa thirty-two,
  from forty, paying 220, not 280), and the Shogunate's groves three camps (the road south through them),
  Karakasa five to a camp where they were four, so Hana's fifteen are still there to kill, and its springs' Oni
  eighteen (Shiro twelve, from ten, paying 400, not 330). The Metropolis's own five were fitted to its camps on
  its first whole run (the plan had 45 Bitmites, 15 Adbots, 24 Mowbots, 12 Coolant Oozes and 8 Crushers: the
  stacks hold six camps of five, the strip round the town six of four, the green belt ten of four, the reactor
  park eleven of three, the docks ten of two). The Arcanum's, the first zone made four times as wide (2026-12-12), ask what a zone's quests ask (the runners by
  the dozen, the ones that lumber by the handful) of lands that hold hundreds: its counts are its first whole run's The Carnival's (the same day) the
  same: its pier is its smallest land, a hundred and sixty Fluffs, and asks for thirty of them. The Ironpeaks' (2026-12-13)
  the same: its pine steeps hold the fewest, 232 Cave Bears, and Old Sigge asks for fourteen. The Reef's (the same day)
  the same: its tide flats hold the fewest, 212 Giant Clams, and Mother Mudge asks for sixteen. The Arcanum's and the
  Carnival's counts above are as their making again put them, as the Reef came beside them (the Arcanum's road to its new
  east gate, the Carnival's pier run on to its new south gate): every one within a few of what it was, no quest moved.

  **Each quest is for one land's mob, and its giver's words say which land** (`QuestDef`: a mob and a
  count; the land is the map's, *Mobs*), since "out past the trail" is no longer enough to find them
  by. **How many was by how many of it its land held** (my numbers, to be played and moved: each is
  one field of its `QuestDef`): two thirds of them and more while a land held a dozen camps, so a quest was a
  walk round that land. **A land of a zone four times as wide holds sixteen times as many, and the quests ask
  what they asked** (2026-12-11, plans/mmo-bigger-world-0-overview.md, call 3: a land is somewhere to hunt now,
  not an errand sixteen times as long; twelve Skeletons of the barrows' 956, not 640): the rule the maps are
  held to is that a quest asks for
  never more than the zone has of that mob at once (`WorldMapsTest`), so it waits on nothing coming
  back. So the ones that run, four and five to a camp and dead to a blow or two, are asked for by the
  dozen (15 to 60), and the ones that lumber, each a fight of its own in twos and threes, by the
  handful (6 to 30): a big land's quest is long (45 of the ice fields' Penguins, 50 Cinder Imps) and a
  small land's short (6 of the fields' 9 Scarecrows, 6 of the broken town's 8 Gargoyles), and what each
  pays follows (*Gold*). The first nine came down as the mobs were shared out among the lands
  (2026-11-26: the rats' from 60, the boars' and the drones' from 50, the shamblers' from 25), and the
  boars went to five a camp from four, so the downs' eight camps still hold forty.
- **An NPC is someone the map stands in the zone, not a player of its match** (`common/model/Npc`:
  who, by the name the code knows them by, the cell, and for someone out in the wilds the land they
  stand in; `npcs` in a zone's file, `WorldData.npcs`). Nothing strikes them, nothing is told of them,
  and they stop no step and no shot: the zone's server spends nothing on one, and knows where they
  stand only to judge who is near enough to talk to them. Both ends read the same map. **They wear a
  roster character's look** for now (`NpcDef.look`: no two the same, and none the Wizard's, the face of
  the game and the look a player is likeliest to wear: my call, where a mob has a sheet of its own),
  and are told from a player by everything else about them (*On the client*, below).
- **Two stand in the town, before whatever is at the middle of its region** (`scripts/generate_realm.py`,
  `GIVERS`, `Block.place_npcs`; scripts/CLAUDE.md, *The MMO's world*): the Citadel's fountain, the
  Wildwood's pond, the fir on the Tundra's frozen pond, the pool on the Archipelago's middle island, the
  Necropolis's great tomb, the Colony's core, the Cinderlands' crater, the Dunes' tomb, the Acropolis's
  temple, the Hollow's statue in its bed of leaves. **The zone's first giver** straight in front of the middle as the game draws it (as many
  cells along x as along y, so nothing built there hides them), as near as there is open ground two
  cells all round them, three cells or more from every spawn point. So everyone who arrives in the
  Citadel, or comes back from a death anywhere, is in the region they stand in, and a region's middle
  is where its roads meet. **The second beside them**, as near the eye as they are (across the screen
  from them) and nine cells off or more (two talks' reach: whom a player stands by is never in doubt),
  the right before the left, or as near that as there is room (on the Archipelago's island, two cells
  further back); they ask for what lives in the land round the town, whose camps are the nearest any
  are (the fields round the Citadel's walls, the glades round the Wildwood's village, the snowfields
  round the Tundra's houses, the grass dunes off the Archipelago's islands, the burial fields past the
  Necropolis's gates, the dust plain round the Colony, the burnt forest round the Cinderlands' town, the
  lost city round the Dunes', the meadows round the Acropolis, the pumpkin fields round the Hollow, the
  orchid glades round the Tangle, the star court round the Aerie, the blossom groves round the Shogunate, the
  neon strip round the Metropolis).
- **Three stand out in the wilds, each in the land whose mob they ask for** (2026-11-27, the owner's
  "spread around the world"; `Block.wild_spot`): **beside a road or a trail where it runs through that
  land**, two to five cells off its edge, so whoever walks it sees them, and the mark over their head,
  from along the way, as a camp is seen from the trail before it is walked into; as deep in their land
  as such a place is (the one with the most of the land's own ground round it, not where the next zone's
  lands come in toward a border); forty cells or more past the region's rim; and **35 cells or more from
  every camp's middle and every spot for the chest**, so whoever stands talking to them (four cells off,
  at the most) is outside every camp's leash, where no mob sets upon anyone (*Mobs*: a mob goes after
  nobody further than its leash, 30, from its camp's middle). Their quest's mobs are a short walk off
  the way they stand by. Where they stand is found as a camp is, on the block as everything else left
  it, taking nothing and changing no cell: regenerating the world with them changed nothing else in any
  map (each zone's file diffed against the one before, 2026-11-27).
- **A quest is still an errand of minutes in a zone four times as wide** (2026-12-12,
  plans/mmo-bigger-world-6-play.md; `plans/mmo-bigger-world-tools/play/quests_reach.py` says it of all
  seventy). A land is a thousand cells across now, and "as deep in their land as such a place is" could
  be a long walk from anything to hunt, so **someone out in the wilds stands with four camps or more of
  their land within 400 cells of them** (twenty seconds' walk: `map_audit.NPC_CAMPS_NEAR`,
  `NPC_CAMPS_WITHIN`; all the land's camps, in a land with fewer than four), which `wild_spot` looks for
  only among such cells and the audit and `WorldMapsTest` hold every zone to. It moved nobody: every one
  of the forty-two already had thirteen camps of their mob and more within 400 cells (thirteen for
  Tamsin's Drill Bots in the Colony's canyons, sixteen for Quill's Panthers, twenty-three to
  seventy-one for the rest), the nearest 36 to 94 cells from where they stand, and two to twenty-four
  times the mobs they ask for standing in that reach. **The town's two are as they were**: the second
  asks for the land round the town (its nearest camp 146 to 191 cells from them, eight to sixty-eight
  camps within 400), and the first for the zone's first mob, whose land is where its layout has it,
  **556 to 1,275 cells from the town in thirteen zones** (the Shogunate's paddies the nearest, the
  Cinderlands' basalt stands the furthest; the Archipelago's strand is 260, across a boardwalk): half
  a minute to a minute and a half of road before the first kill, and as far back, where it was a
  quarter of that. Nothing was moved for it (a land is where its zone's shape puts it, and a town's
  people stand in the town); it is the one quest of each zone that is a journey, and it is said here
  rather than mended. By the count each asks and that walk, a quest is a minute and a half to sixteen
  minutes and most are four to eight (a kill every fifteen seconds, the camps a walk apart: reckoned,
  not played).
- **All five are held to it** (`WorldMapsTest`: `ZoneNpcs`, map_audit.py's `npc_problems`): open ground
  two cells all round, three from every spawn point, in the town within thirty cells of its region's
  middle or out in the wilds in none and in a land its camps name, 35 from every camp's middle and
  chest's spot, nine from each other, someone out in the wilds with four camps of their land within 400
  cells; and each to their quest being for the mob in their own land's camps, and for no more of them
  than there are.
- **A quest is taken from its giver and handed in to them, standing by them** (`Quest.TalkCells`,
  four cells; the server allows two and a half more, `TalkSlackCells`, for where it has a player a
  step or two behind their client), alive, in the zone they stand in. **Given up from anywhere**, its
  kills lost; it is then there to take again. Taken once: handed in, it is done, and its giver has
  only thanks. There is no limit on how many are held (there are sixty).
- **A kill counts for whoever struck the last blow** (`Lives.mobKilled` -> `Quests.questKill`): one
  more toward each quest of theirs that counts that mob, while it is active and short of its count.
  Not for anyone else who fought it, nor for a shot of someone who has since left the zone (through
  a gate, or the world): the simplest rule there is, and the first to change once players fight
  mobs together (*Not built yet*).
- **With every kill made it is ready**, and nothing more counts: back to its giver, who takes it,
  **and pays its gold** (`QuestDef.reward`, into the player's purse as it is handed in: *Gold*,
  which says how much and why), told after the quest is said done. It is marked done in the log.
- **The zone's server keeps each player's log** (`server/game/Quests`, a `common/model/QuestLog`,
  which keeps the rules: taken once, counting only while active and no further than asked, handed in
  only with every kill, given up only while active) from their arrival until they go, and **judges
  every request** (`QuestRequests`): the quest there is, the player alive and by its giver, their log
  allowing it. A request refused is answered with why (`QuestRefusal`) and written in the zone's
  journal; a match that is no world takes none and says nothing.
- **Told to its player alone, by TCP** (`QUEST`, 0x19: common/protocol/CLAUDE.md): a client asks
  (ACCEPT, TURN_IN, ABANDON) and the server says each change (STATE: where they are with the quest,
  its kills, and what changed: taken, a kill counted, handed in, given up), nothing being taken on
  the client ahead of the server's word. An arrival is sent the whole of it (LOG: forget yours; then
  a STATE each, changed by nothing), so a client's log is its zone's. A kill is a frame to one
  player: nobody else hears anything of anyone's quests.
- **Carried through a gate, and with a zone that is moved** (`Carried.quests`, each quest taken or
  handed in with its kills, as JSON on the control link: *Crossing*). So a quest taken in the Citadel
  is still held in the Wildwood, where a boar counts nothing toward it, and is handed in back in the
  Citadel. **Not kept past the visit**: going in at the hub starts with no quests, as it starts with
  no items and no tally (*Not built yet*), and what a zone server that is lost held goes with it.
- **On the client** (`client/game/Quests`: our copy of the log; `render/world/NpcPainter`,
  `render/hud/QuestPainter` and `QuestPanelPainter`, `render/QuestPanel`; client/render/CLAUDE.md,
  *The MMO's quests*):
  - **The NPC**, drawn in the depth pass as the character whose look they wear, standing, facing us,
    in a gold rim where another player's is red, a gold ring on the ground under them; their plate
    is their own name in gold over what they are, with no health; and over it **the mark of their
    quest**: a gold `!` while they have one for us, a grey `?` while we are about it, a gold `?` once
    it is theirs to take back, nothing once it is done.
  - **F talks to whoever we stand by** (a prompt over the tray says so, and their name): a card
    against the window's right side, clear of the two of us, with their portrait, the quest's name
    and, at the end of its line, the gold it pays (a coin and the sum, dimmed once it has been
    paid), what they say of it (an offer, a word while it is under way, their thanks), what is to be
    killed and how many of how many, and one thing to do, on F again or a click: **Accept**, or
    **Complete quest**. Walking off closes it.
  - **The tracker**, down the left under our score: each quest we are about, what is to be killed
    and the count, a bar that lights as a kill counts, and "Return to" its giver in gold once it is
    ready.
  - **L is the quest log**: every quest held or handed in, with its giver, their zone and what it
    pays, and for one under way **Abandon**, which takes a second press within three seconds, as
    leaving does. **More than the window holds scroll** (2026-11-27: with forty-five quests in the
    world, holding more than the six rows a 720-line window has room for is ordinary, and a quest under
    way past the last row could not be given up): the mouse's wheel over the card, a row a notch, or
    the arrow keys or the pad down its rows, which bring each row they stop on into view, a thin bar
    beside the rows saying where in the log they are.
  - **A notice** under the region's name as a quest is taken, made ready, handed in (with what it
    paid) or given up, or
    a request refused that the player can mend (too far from its giver, not done yet).
  - **A card doesn't take the game away**, unlike the menu Esc brings up: the world goes on, the
    aim follows the pointer, and any key of the game closes the card and does what it does, so
    nobody is held in one while a fight comes to them. Only a click is the card's while it is up (on
    it, it works it; off it, it closes it; neither is a shot). Esc closes a card before it brings up
    the menu. On a controller the left stick pressed talks and the right stick pressed is the log,
    the pad and A work a card and B closes it.
  - Every word of it is in each language's catalog (`npc.<id>.name`, `.role`; `quest.<id>.title`,
    `.offer`, `.underway`, `.ready`, `.thanks`), the English generated from the model
    (`tools:gencontent`).
- **What it costs a zone's server is a map lookup a request and a log a player with a quest**: no
  clock, nothing per tick, nothing told to anyone but its player. A mob's death looks its killer's
  log up once.

## Escorts

A traveller in each zone's town, a long way from home, who asks whoever comes by to take them there
(built 2026-11-27, the owner's ask: "quests to the MMO mode where you have to escort a character from one
zone to another. The character being escorted should be escorted to the zone which is themeatic for their
characer. When the player dies while escorting the character both respawn together like usual. The
character being escorted should help attack mobs and can die - when they do they go back to the point
where the player picked them up and the player needs to go back to pick them up again"). Then, the same
day: other players may kill someone's traveller ("that would be fun and full of mischief"), and two
tweaks: "when the traveler dies it should effectively reset the quest for the player since they failed at
escorting the character. Only one player should be able to escort the character at once. This encourages
fighting over trying to escort the character which is fun".

- **Fourteen travellers, one waiting in each zone's town, each of another zone's ground** (`NpcDef` 45 to 53
  for the nine, 69 to 71 for the west column's three and 82 and 83 for the east column's two, each giving one
  quest, an escort: `QuestDef` of the
  same ids, whose `to` is the zone they are taken to;
  common/model `Escort` has the rules both ends keep). **What makes a zone a character's own is its
  town's people**: a traveller wears one of the looks the people of their home town wear
  (`Townsfolk.zones`, the characters of that ground), and none of the town they wait in (`QuestTest` holds
  every one to it). The nine go round the world in a ring, so every zone sends one and takes one in; all
  but the Tundra's are one gate from home (my picks throughout: who, which look, which way the ring runs,
  what they say). The zones added west of the nine have a ring of their own, and the two added east of them
  another, the table's last five rows:

  | Waits in | Who | Wears | Their escort | Home to | Gates | Pays |
  |---|---|---|---|---|---|---|
  | The Citadel | Nessa, Lost Banshee | the Banshee | The Banshee's Way Home | The Necropolis | 1 | 300 |
  | The Necropolis | Brand, Pyromancer of the Forges | the Pyromancer | Fire in the Damp | The Cinderlands | 1 | 300 |
  | The Cinderlands | Akhet, Mummy Far From His Tomb | the Mummy | Back to the Tomb | The Dunes | 1 | 300 |
  | The Dunes | Asterion, Minotaur Without a Maze | the Minotaur | A Maze of Sand | The Acropolis | 1 | 300 |
  | The Acropolis | Unit Seven, Stray Android | the Android | Signal Lost | The Colony | 1 | 300 |
  | The Colony | Marina, Tidecaller Far From the Sea | the Tidecaller | Back to the Sea | The Archipelago | 1 | 300 |
  | The Archipelago | Old Oakheart, Treant Adrift | the Treant | Roots Home | The Wildwood | 1 | 300 |
  | The Wildwood | Rime, Ice Elemental, Thawing | the Glacier | Before the Thaw | The Tundra | 1 | 300 |
  | The Tundra | Merriweather, Jester to the Court | the Jester | No Laughing Matter | The Citadel | 2 | 600 |
  | The Aerie | Lady Vesper, Vampire, Sunburnt | the Vampire | Too Near the Sun | The Hollow | 1 | 300 |
  | The Hollow | Hue, Chameleon, Stuck on Orange | the Chameleon | A Change of Colour | The Tangle | 1 | 300 |
  | The Tangle | Skye, Griffin with a Sprained Wing | the Griffin | Grounded | The Aerie | 2 | 600 |
  | The Shogunate | Meridian, Chronomancer, Four Centuries Early | the Chronomancer | Four Centuries Early | The Metropolis | 1 | 300 |
  | The Metropolis | Kodama, Spirit Lost in the Lights | the Yokai | Lights Too Bright | The Shogunate | 1 | 300 |
  | The Ironpeaks | Rosin, Fiddler Off the Road | the Musician | The Fiddler Down | The Carnival | 1 | 300 |
  | The Carnival | Old Ingot, Miner on Holiday | the Earthshaker | A Miner's Way Home | The Ironpeaks | 1 | 300 |
  | The Reef | Magister Proteus, Transmuter Ashore | the Shapeshifter | A Fish Out of Water | The Arcanum | 1 | 300 |
  | The Arcanum | Wobble, Jelly Washed Inland | the Jellyfish | Washed Up Inland | The Reef | 1 | 300 |

  A zone added to the world has a traveller too, in a ring of its own with the zones added beside it
  (a gate or two from home, as these are); until the ring's last zone is built, a zone whose traveller
  would be taken home to one not there yet has none, nor anyone coming home to it (`Escort.ringless`,
  which `QuestTest` reads "one in every zone" over the zones not in: empty while every ring is whole). It
  held the Hollow and the Tangle while the west column's ring waited on its last zone, the Aerie
  (plans/mmo-zones-0-overview.md), which wrote all three as it was built (2026-11-27): the Hollow's Hue, a
  Chameleon who came north for the colours and turned orange among its leaves, to be taken home to the
  Tangle, one gate south; the Tangle's Skye, a Griffin come down through its canopy with a sprained wing,
  home to the Aerie, two gates north (through the Hollow, then north again); and the Aerie's Lady Vesper, a
  Vampire who flew up as a bat to see what was above the clouds and found the sun, home to the Hollow, one
  gate south. It was empty again, every ring whole, until the Shogunate (2026-11-28), the first of the east
  column's two zones: its traveller, Meridian, a Chronomancer come out of a jump four centuries early, was to
  be taken home to the Metropolis, one gate south, which wasn't built yet, so it was in `Escort.ringless`,
  had no traveller and took nobody home. The Metropolis came the same day and wrote both: Meridian, whose city
  will be there by the time they arrive (he is nearly sure), and Kodama, the spirit of a paper lantern (the
  Yokai's look) who followed one light south out of the Shogunate and found ten thousand, every one humming,
  home to the Shogunate, one gate north. It was empty again, every ring whole, until the Arcanum (2026-12-12), whose
  ring is with the Reef's east of it (plans/mmo-bigger-world-8-zones.md): the Arcanum's traveller waits in the Reef's
  town and the Reef's in the Arcanum's, so neither could be written until the Reef was built, which wrote both; until
  then the Arcanum was in `Escort.ringless`, had no traveller and took nobody home. The Carnival (the same day) was in
  it too until the Ironpeaks were built north of it (2026-12-13), which closed their ring and wrote both travellers:
  Rosin, the Carnival's fiddler (the Musician, one of the Ringside's looks and none of Anvilgate's), waits in Anvilgate,
  and Old Ingot, the Ironpeaks' miner (the Earthshaker, one of Anvilgate's looks and none of the Ringside's), in the
  Ringside, each a gate from home. The Reef (the same day), the grid's last cell, closed the last: Magister Proteus,
  the Collegium's transmuter who turned himself into a fish to study the reef and was left on its floor when the sea
  went out (the Shapeshifter, one of the Collegium's looks and none of Low Water's), waits in Low Water to go home to
  the Arcanum, and Wobble, a jellyfish the last high tide there ever was carried over the shards into a library (the
  Jellyfish, one of Low Water's looks and none of the Collegium's), in the Collegium to go home to the Reef, each a gate
  from home. **`Escort.ringless` is empty: every zone of the eighteen sends a traveller and takes one in.**

  The Glacier rather than the Avalanche for the Tundra's own, which beside the Tundra's Yetis read as one
  more of them. **An escort pays 300 a gate between where its traveller waits and home**
  (`Gold.paidForEscort`, `Gold.EscortGate`: a walk through each zone between, and back for them from
  wherever they fall; my number), as it is done. **It was 200 until the zones were made four times as
  wide** (2026-12-12, plans/mmo-bigger-world-6-play.md). A gate was under a minute from town to town
  then; it is about three minutes now (a town is 1:06 to 1:54 from its nearest gate by road, and the
  next town as far from the other side: *Four times as wide*), and a home two gates off, six and a half
  with a zone to cross between. **What it is set against is what the same minutes bring in questing**:
  the eighty quests pay 80 to 870 (250 at the middle) and their kills drop as much again, over a minute
  and a half to sixteen minutes each, which comes to about a hundred gold a minute for all of them
  together (60 to 270 by quest). So three minutes with someone to keep alive pay 300, and six and a half
  600: what hunting pays, not more, since an escort can be walked round its ring of towns without a
  fight, and not less, since any player who strikes the traveller down ends it with nothing. At 200 it
  paid two thirds of what the walk's minutes were worth elsewhere, and nobody would have walked it.
- **They wait in their town, beside its quest givers** (`scripts/generate_realm.py`, `GIVERS`: each zone's
  third in its town, placed by the rule the town's second is, which took the right of the first giver, so
  the traveller has the left; ten to sixteen cells from the first giver). Found where they stand, as a
  camp is, changing no cell: regenerating the world with them changed only each zone's `npcs` (diffed).
- **Taken, they walk with whoever took them** (`server/game/Escorts`, `escortBegins`): a player of the
  zone's match nobody plays, as a mob is, with a traveller's id (`Escort.id`, `Escort.is`: a mob's id, and
  a lobby's bot's, so nothing scores, counts, journals or seats them, and nothing is picked up by them;
  never a town's people's), which says which traveller they are (`Escort.whoIs`), so any client names
  them; wearing their look, **three times as tough as it** (`Escort.HealthTimes`: the mobs set upon them as
  on a player, and one blow of something that lumbers is most of a ranged look's life), standing up on the
  cell they waited on. **One walks with a player at a time** (another is refused, `ESCORTING`, with whose
  company they are in already).
- **One player in the whole world has each at a time** (the owner's: "Only one player should be able to
  escort the character at once"): whichever zone the two are in, and whichever copy of a zone. While anyone
  has them, nobody else can take them (refused, `TAKEN`: "Someone else is taking Nessa home"), and **their
  spot stands empty for everyone**, so the way to have them is to take them from whoever has them: strike
  them down (above), and be first to where they wait. Who has whom is kept by the central server's zones'
  director (`ZoneDirector.travellers`), since a traveller leaves their zone with their player and their
  own zone can't see where the escort ends: a zone tells it as one of its players takes a traveller and as
  an escort ends there ("escort": failed, brought home, given up), it tells every zone server as that
  changes ("travellers"), and each zone holds a take to that and to its own (`Escorts.escortHolderOf`). A
  player out of the world, or going in afresh, lets theirs go there, so no word of an escort's end that
  never came keeps a traveller away. **Two copies of the traveller's zone taking them in the same moment**,
  before either was told of the other's take: the first the director hears of keeps them, and the second's
  take is called off where its player is ("untaken": the traveller gone, the escort as if never taken,
  the player told `TAKEN`). Inside one zone the taking is under one lock (`Escorts.escortTakeLock`), so two
  asking at once there can't both have them. Everyone in the zone the traveller waits in is told whether
  they are out, and with whom (QUEST AWAY: at the look after it changes, and to every arrival), which is
  what empties their spot on every screen.
- **They follow their player** (`tickEscorts`, on the mobs' clock): to within `Escort.FollowCells` (2.5)
  of them, at `Escort.Pace` (1.15) times the quicker of their character's walk and a player's (a step
  straight across the screen two of their intervals, as their player's is: `Movement.intervalsFor`), so whoever
  they follow never waits for them, round whatever is between (A\* over a box of the ground 81 cells
  across round them: `TownWays`, moved to them for each search, `Companions.SearchCells` a search and
  `LookBudget` a look for the world's travellers and hirelings together: how they walk and strike is
  `Companions`', which the hirelings share, *Hirelings*). Further than `Escort.CatchUpCells` (20) from
  their player, or further than they follow from and no nearer in `Escort.StuckMs` (3s), **they are put
  down beside them**: whoever blinked over water, or ran while they were held, hasn't lost them.
- **They set upon whatever mob is in a fight with them or their player** (the owner's "help attack mobs"):
  a mob after either of them, or one that struck either or was struck by either within `Escort.EngagedMs`
  (4s: `escortSawBlow`, told of every blow that lands, as a town's peace is), within `Escort.GuardCells`
  (14) of their player, the nearest; walking to where they strike from, striking with their look's primary
  every `Escort.AttackEveryMs` (0.8s, slower than a player's two a second: they help a fight and don't win
  it), aimed where it is going. **Their last blow is their player's kill**, toward their quests (gold falls
  where the mob does, as from anyone's kill). A fight further off is no business of theirs: past their
  reach of their player they let it go and follow.
- **Anyone but their own player may strike them down** (`GameInstance.isTeammate`, which every place a
  blow lands asks as whose blow on whom, and which isn't the same both ways round for a traveller): a mob's
  blow lands on them, and so does any other player's; their own player's doesn't, nor a town's people's,
  nor another traveller's; and nothing of theirs lands on anyone but a mob, so a shot of theirs at a mob
  flies through a player in its way. The owner's ruling (2026-11-27), asked whether other players could
  kill someone's traveller: "that would be fun and full of mischief". Struck down by a player, the escort
  fails as from a mob's blow (below): the striker scores nothing, nothing falls, and their player's journal
  names who did it. **Struck in a town, they are a player whose peace was broken**
  (`Towns.blowLanded`): whoever strikes someone else's traveller while either stands in a town is wanted,
  as for striking their player. **The mobs set upon them as upon a player** (`Mobs.think`): whoever of the
  two is nearer a mob is the one it is after. **The world's bots** (*Bots*) never set upon one, but one
  fighting their player out in the wilds shoots at them whether the traveller is in the way or not, and
  may strike the traveller down: a player would. They don't strike back at a player, and look the same to
  everyone, whoever may strike them (my calls: a traveller who fought players would be one more player
  for a town to want, and the gold rim says who they are, not whose side they are on).
- **Killed, the escort has failed** (the owner's: "when the traveler dies it should effectively reset the
  quest for the player since they failed at escorting the character"; `escortFell`, from
  `Lives.recordKill`): everyone in sight sees them die (the KILL a mob's death is told by), the escort is
  no longer their player's at all (`QuestLog.fail`: QUEST STATE not held, `LOST`), they lie where they fell
  `Escort.FallenMs` (1.5s) and are gone, and **they are back where they waited at once**, free, under the
  gold `!` of a quest to take, for whoever reaches them first: their player, if they are quicker than
  whoever struck them down. Taken again, it is a new escort, offered and taken as the first was. Nothing
  of a fallen traveller is carried anywhere. (Until the owner's tweak a fallen traveller waited at their
  spot for their own player alone, still theirs, and was taken up again.)
- **Their player dying, they fall with them** (`escortFallsWith`: dead, and nothing of the escort lost),
  **and come back with them**, beside them, whole, as their player comes back (`escortBackWith`, from
  `Lives.respawn`), where the world brings their player back (the owner's "both respawn together like
  usual").
- **Home, brought into the town of the zone they are of** (the region named as that zone,
  `WorldRegistry.mmoZoneTitle`): alive, they are home (`escortHome`), the escort is done (`QuestLog.deliver`:
  `DELIVERED`) and pays into their player's purse where they stand, and they stand there `Escort.HomeMs`
  (4s) and are gone. For their player they stand at their old spot no more. A death in the zone they are of
  brings the two back in its town, which is home too. My call: "to the zone" read as into its town, so the
  zone is walked too and there is a moment to come home in; a gate's arrival is out in the wilds.
- **They go wherever their player goes**: through a gate or a door, or moved with a zone whose server
  drains (`Carried.escort`, their health; the escort walking with them is among the quests carried), out
  of the zone left with their player as a leaver is, and in the zone across beside where their player
  arrives, as hurt as they went and safe as long as their player is (`escortArrives`); still theirs, for
  the director, all the way. **A fight of theirs is their player's**: nobody crosses within three seconds
  of their traveller taking or dealing damage (`Crossings.crossingRefused`, `IN_A_FIGHT`), as a gate is no
  way out of a lost fight, and whoever keeps striking someone's traveller keeps them off a gate. Leaving the
  world, or giving the escort up (from anywhere, its traveller gone back where they wait, free), takes them
  out of it.
- **Told to the escort's player by its QUEST STATE** (common/protocol/CLAUDE.md): an escort's progress is
  `Escort.With` (1) while it is under way, and a STATE of one walking with them says the id they go by in
  that zone ([27-42]); `LOST` (failed) and `DELIVERED` are what changed. Everyone in sight is told of a
  traveller as of anyone, and everyone in the zone they wait in whether they are out (QUEST AWAY).
- **On the client** (`client/game/Quests`: `escortId`, `standsHere`, `escortNextGate`, `escortHome`;
  client/render/CLAUDE.md, *The MMO's quests*):
  - **A traveller is drawn as the world's people are**: the gold rim of the quest givers, their own name in
    gold on a gold-rimmed plate (`WorldOverlayPainter.Traveller`), and, unlike a giver, their health under
    it.
  - **Their spot stands empty while anyone has them** (`travellerOut`, from the zone's AWAY, which a
    crossing's cut forgets and the next zone says again), and so once we have brought them home; nobody
    is talked to there.
  - **The tracker** says their way home: the gate out of the zone we are in toward it ("Home to The
    Necropolis: the west gate", `Escort.nextGate`: the first gate of the fewest between the two zones,
    found by a search over the zones side by side, `WorldRegistry.mmoNeighbour`, so a way goes round an
    empty cell of the grid and never into it; where two are as short, east or west first), or into its
    town once in it, over a bar of their health.
  - **The talk**: their plea, and the well saying whom to take and where, and how many gates away. **As
    they come home their thanks come up by themselves** (`QuestPanel.openArrival`: their words as they
    arrive, what it paid), until put away, walked away from to someone else, or twelve seconds on.
  - **The log**: "Home to The Necropolis"; given up there as any quest is.
  - **A notice** for each change: walking with us, fallen and failed (berry: "Nessa fell: escort failed.
    They went back to The Citadel"), home (with what it paid), someone walking with us already, and them
    out with someone else.
- **What it costs a zone's server is next to nothing: fourteen travellers at most walk in the whole world at
  once**, one player having each. Each is a look a tenth of a second (the mobs of the awake camps near their
  player, for whoever is after either; `Mobs.forEachMobAfter` passes over a camp whose mobs couldn't be
  there) and their steps, on the mobs' clock, their searches for a way capped a look
  (`Companions.LookBudget`, which the hirelings share) and a step (`StepBudget`); a zone's look also asks whether its own traveller is
  out (one question). **Measured** before there was the one-at-a-time rule, with far more of them than
  there can now be (a scratch benchmark on the M4, 2026-11-27: the Citadel's real map, told by range as a
  zone is, players walking the wilds at random, the mobs' clock alone timed, warm, two rounds by turns):
  six hundred players each with a traveller of their own cost the clock 48 to 52µs a 10ms step against
  56 to 57 without (the bench's players never strike back, so without travellers every mob that sets
  upon one chases them for good, which is what the clock costs; the travellers kill theirs). The worst
  step was 0.6 to 1.9ms: under 0.6% of a core either way. The director's part is a word on the control
  link as an escort begins and ends, and a small message to every zone server as who has whom changes.

## Gold

Money, gathered, fought over and, since 2026-11-29, spent at a town's shop (*Shops*) (built 2026-11-25, the owner's ask: "the concept
of gold ... unusable, only collectable for now. Every mob should drop gold and should drop more if
they're harder to kill. Quests similarly should give the player gold and should give them more if the
quest was harder"; and chests, *The chest*, below; gold "does not need to persist between connections
for now"; a prototype, to be refined. The first of it paid a mob's gold straight into its killer's
purse and left a purse alone at a death; the owner, the same day: "we want gold to fall on the
ground to be picked up when mobs are killed. this incentivizes players to fight over gold on the
ground which is fun. A player should similarly drop all their gold when they die").

- **A purse is a number its zone's server keeps for each player** (`server/game/Gold`), from their
  arrival until they go: nothing at the hub, or what they carried through a gate. It is spent at a
  town's shop (*Shops*), the gold taken and the item given as one step under the purse's own lock
  (`Gold.pay`).
- **Every mob drops gold as it dies, more the harder it is to kill** (`common/model` `Gold.droppedBy`):
  a coin for every ten of its health, and one for every five its blow does, which is what it is to
  stand in front of. Worked out from the mob's own numbers, so one made tougher drops more without
  anyone remembering to say so:

  5 to 10 for the ones that run (a Scarab's 35 health and nip of 8 are 5, a Wild Boar's 75 and gore
  of 12 are 10) and 26 to 34 for the ones that lumber (a Scarecrow's 160 and 48 are 26, a Hippo's
  240 and 50 are 34): each mob's is in its row of the table in *Mobs*.

  The ones that lumber, each a fight of its own, drop three to six times what the ones that run
  do, which come four and five to a camp and die to a blow or two: a camp of either is worth about
  the same (25 to 100), a little more where it is harder.
- **It falls on the ground where the mob fell, and is whoever's walks over it first** (the owner's:
  gold is there to be fought over; `Lives.mobKilled` -> `Gold.dropGold`, `layGold`). Whoever killed
  the mob has no more claim on it than anyone: a ranged character's kill lies a screen away among
  whatever of the camp still lives, and someone nearer may have it first. A mob that dies of
  nobody's blow (a burn carried through a gate) drops it all the same. Fallen on a cell nobody can
  stand on, it lies on the nearest one within three cells.
- **Whoever dies drops all they carry, where they fell** (the owner's; `Lives.recordKill` ->
  `Gold.spillGold`), whatever killed them: a player, a mob, a trap, a burn. Their purse is empty and
  they are told what they dropped; it lies there as a mob's does, for whoever is there first, their
  killer or them, back from the region a few seconds' run away. Nothing makes gold safe yet (*Not
  built yet*): a purse is what its player has stayed alive with. Someone who leaves the world takes
  theirs with them, and it is gone.
- **Taken by walking over it** (`Gold.tickGold`, as the zone's tick ends, every 30ms): each pile goes
  to the nearest living player within two cells of it (`Gold.PickupCells`, an item's reach; never one on their way out
  through a gate or a door, whose purse went with them as they stepped onto its pad, and who, killed in that moment,
  drops none of it here), all of
  it, into their purse. **Not for its first 0.4 seconds** (`Gold.SettleMs`): it is seen to fall
  first, and whoever stood on the mob as it died has it no sooner than someone a step away. No mob
  takes any, nor a lobby's bot (the zones' own bots do, as the players they stand in for: *Bots*), nor the dead (whoever dropped it lies beside it until their next
  life), nor anyone nothing can strike just then (a shield, a phase, an arrival's two safe seconds:
  the tick's own list of who can be struck is what it reads). **Gone after a minute** on the ground
  (`Gold.LiesMs`: long enough to come back from a death for it), and no more than 300 piles lie in a
  zone at once (`Gold.MostPiles`: one more falls, and the one that has lain longest goes).
- **A quest pays as it is handed in, more the harder it was** (`QuestDef.reward`, `Gold.paidFor`):
  as much again as all its kills dropped, to the nearest ten, so a quest for more of a mob or for a
  harder mob pays more by itself (*Quests* has the nine: 350 for fifty Scrap Drones to 750 for
  twenty-five Yetis). Straight into the purse of whoever hands it in. Both ends work it out from the
  model, which is how the talk's card can say what a quest pays before it is taken.
- **An escort pays 300 a gate between where its traveller waits and home** (`Gold.paidForEscort`:
  *Escorts*, which says why 300), into its player's purse as the traveller comes home: 300 for twelve of
  the fourteen, 600 for the Tundra's Jester, two gates from the Citadel, and the Tangle's Skye, two from
  the Aerie.
- **The zone's chest holds 500 to 1,000** (*The chest*): a quest's worth and more, for finding it,
  straight into the purse of whoever opens it.
- **A purse is told to its player alone, by TCP** (`GOLD` PURSE, 0x1A: common/protocol/CLAUDE.md):
  all they have, how much of it is news, what the news is (picked up off the ground, a quest's pay,
  the chest's hoard, dropped by dying, or spent at a shop, with what was bought) and where in the world. An arrival is told what they have,
  with no news (so a client's count is its zone's), and nobody else is ever told what anyone
  carries. A purse changes and is said under its own lock, so what a player is sent is in the order
  things happened.
- **Gold on the ground is told to whoever is in sight of it**, as an item is (*Told only what is
  near*): where it lies and how much as it falls (GOLD PILE, with how long ago it fell for whoever
  walks into sight of it later, from `Nearby`'s ground), and that it has gone (TAKEN, naming who took
  it, or nobody), which whoever took it hears wherever they are. By TCP, a frame each to each
  watcher: in a crowd that is what a KILL was moved off TCP for, and a death there is now two frames
  more to everyone in sight (*Not built yet*).
- **Carried through a gate, and with a zone that is moved** (`Carried.gold`, a number in what crosses
  the control link: *Crossing*). **Not kept past the visit**: going in at the hub starts with none,
  as it starts with no items, no tally and no quests (the owner's, for now), and what a zone server
  that is lost held goes with it. What lies on a zone's ground stays the zone's.
- **On the client** (`client/game/Gold`; `render/world/GoldPilePainter`, `render/hud/GoldPainter`;
  client/render/CLAUDE.md, *The MMO's gold*):
  - **Gold on the ground is coins lying on its cell**, the items' own coin, more of them the more
    it is worth: one for what a rat drops, three for a yeti's, five from fifty up, seven for a
    fortune; **from fifty up its sum is written over it**, which is what is worth crossing a fight
    for. It is tossed up as it falls, a glint comes and goes on it, and it goes in a few sparks when
    someone takes it.
  - **The purse**, a pill under our score: a coin and the sum (its thousands apart), lit gold for
    half a second as more comes in. The quests' tracker hangs under it.
  - **Each gain rises from where it was earned**: a coin and `+7` from where the gold lay, bigger
    from a hundred up (a quest's pay over its giver, a chest's hoard over the chest, what someone
    dropped by dying), for a second and a half, drawn with the name plates over the finished frame,
    one size on the screen at any zoom.
  - **It is heard**: a few coins for gold picked up (`coins`, two soft high notes, a third of a
    second: it plays at every pile), a rising figure for a quest's pay and a chest's hoard
    (`treasure`).
  - **Dying says what we dropped**, in a notice's berry (`You dropped 1,254 gold`), and the purse
    reads nothing.
  - A quest handed in says what it paid in its notice (`Quest complete: … (+420 gold)`), and the
    talk's card and the quest log say what each pays.
- **What it costs a zone's server goes with the gold on its ground, not with who is in it**: the
  tick looks at each pile (300 at the most) and at whoever its own grid of players has within reach
  of that pile, so a zone with nothing lying in it pays nothing and a full one pays for its piles;
  a purse is a number a player and a frame a change; and a pile is two frames to each of whoever is
  in sight of it, falling and going.

## The chest

One chest of gold in each zone at a time, hidden out in its wilds and guarded, for whoever finds it; **and
in a zone with the ground for it, one in each of its lands** (since 2026-12-11,
plans/mmo-bigger-world-3-server.md: my call, not yet the owner's, made for zones four times as wide, where
one chest in sixteen times the ground is a chest nobody finds. A zone has a chest a land once it has
600,000 cells of ground that can be walked on for each land that has a spot, `Chest.GroundAChest`: the
zones as they were, 720 cells across, had 260,000 to 324,000 cells in all and kept their one chest, as the owner asked
below; four times as wide they have 3.3 to 5.8 million, and **every zone has five chests standing, one in each land**
(the Archipelago's 3.28 million is the least: three million is the mark for five lands, `WorldMapsTest` holds every zone to it). Tried at five in today's zones, the
zones' own bots were among chests' guards wherever they went: they were three times as long going out by a
gate and `WorldBotsZonesTest` failed one run in three). (Built 2026-11-25, the owner's ask: "some chests around the various zones which have gold ... rare
and fairly hidden. There should be only one chest per zone at a time and it should spawn in a
different semi-random point so players need to keep finding the chest of gold; it should feel
rewarding to finally stumble upon it. A chest could be surrounded by mobs for instance which
requires killing them to open it".)

- **The map says where a chest may stand** (`chests` in a zone's file: `common/model` `ChestSpot`,
  `WorldData.chestSpots`), sixty spots a zone, twelve in each land (840 in the world; seven to twelve a zone, 86
  in the world, while a zone was 720 cells across), and the zone's server which
  of them has a chest now. `scripts/generate_realm.py` finds them (`Block.place_chests`:
  scripts/CLAUDE.md, *The MMO's world*), after the camps, **where a chest is hidden**: 32 cells or
  more from every cell of a road or a trail as the crow flies (a camp is 24: out of sight of anyone
  walking one, a screen showing some twenty cells each way) and 40 from every camp's middle, so in
  the wilds between the camps, where nobody goes for a camp's sake; 45 out from the region's rim and
  from where anyone arrives through a gate, as a camp is; 80 from every other spot, so the next chest
  is a walk from the last; on no place, border or pass; open ground two cells all round the chest and
  room round that for three times its guards. A spot takes nothing and changes no cell, as a camp
  does: a zone's map with them is the map without and a list at its end. `WorldMapsTest`
  (`ZoneChests`, map_audit.py's `chest_problems`) holds every zone to it.
- **In a zone with a chest a land, a spot's land is the land of the map's camp nearest it** (`Chest.landOf`:
  that camp's `area`, as the chest's guards are that camp's kind), and a land's chest stands only at the
  land's own spots. The generator finds them **a land at a time in a zone with the ground for a chest a
  land** (`map_audit.chest_a_land`, the server's rule
  by the same number: up to twelve in each land, each nearer a camp of the land it stands in than any other
  land's, two in every land at the least, so a land's next chest is somewhere else, which
  `map_audit.chest_problems` and `WorldMapsTest` hold a zone's file to: every zone has sixty,
  twelve a land: scripts/CLAUDE.md, *Where a zone's chest of gold may stand*), and for the zone as a whole in
  one without (a zone 720 cells across had twelve, one to six to a land, and in the Citadel and the Tangle one
  land had none).
  A zone without the ground for a chest a land, or whose camps say no land, or with no camps, is one land
  as its chests go, with one chest at any of its spots, as every zone was.
- **A world begins with its chest (a chest in each land, in a zone with the ground for it) at one of its
  spots picked at random, holding 500 to 1,000 gold** (`server/game/Chests`, a `ChestLand` each;
  `Chest.GoldLeast`, `GoldMost`), numbered from one in its world, so each is told from the rest. Each copy
  of a zone has its own.
- **It is guarded by what lives where it stands** (`Mobs.standGuard`): a camp of the kind of the
  map's nearest camp round it (`Chest.guardedLike`: its land's mob, for all but the odd spot by the
  line between two lands), one more than that camp has (six Giant Rats, four Yetis, three Marble
  Colossi: `Chest.guards`), so a zone's chest is a different fight from one place to the next; their homes
  within five cells of the chest and none on it or beside it. They are a camp like any other: asleep
  while nobody is near, strolling, setting upon whoever comes within their reach, leashed to the
  chest, back 45 seconds after they are killed, dropping their gold where they fall and counting
  toward a quest as any mob of the zone does. **The chest opens only while every one of them is dead**, so they are
  all killed, and it is opened, before the first is back. A land's guards are the same mobs every
  time: made as the first chest they guard is put down, left dead when it is opened, and brought
  back at their new homes when a chest next stands in their land (so a zone has up to five packs of
  them, each round its land's chest or lying dead where they fell until the land's next). One land's
  chest put down takes nothing from another's: its guards stand as they stood.
- **Opened by whoever asks, standing by it** (`GOLD` OPEN, from `ChestRequests`; F on the client):
  within three cells of it (`Chest.OpenCells`; the server allows two and a half more, as for a talk),
  alive, its guards dead. **All of it is theirs**, straight into their purse (my call: whoever else
  fought its guards has what they picked up of the guards' own gold, which lies round the chest for
  whoever takes it; and whoever opens it carries the hoard through whoever is still standing there),
  it is gone, and everyone in sight is told who opened it and what it held. Refused, the player is told why: too far, guarded, dead, or gone
  (someone else opened it as they asked). Where it stands and whether it is there change under one
  lock, a request's (a connection's thread) and the mobs' clock's alike, so it is opened once, and no
  guard comes back in the moment it is opened.
- **Its land's next stands somewhere else five minutes later** (`Chest.AwayMs`; the mobs' clock looks once a
  second, `Chests.chestLook`, each land on its own time): at another of the land's spots than the last (the
  same, in a land with one), picked at random among those nobody is
  within 132 cells of (`Mob.WakeCells`: as far as anyone could be told of it or its guards), so
  neither is ever seen to appear; a land with someone near every other spot waits for one. Nothing
  says where: it is found by walking the wilds. An unopened chest stays where it is for as long as
  its world lasts.
- **Told to whoever is in sight of it**, as anything lying on the ground is (*Told only what is
  near*: `Nearby`'s ground, GOLD CHEST by TCP as it comes into sight), with how many of its guards
  are alive, and again to whoever is in sight each time that changes; its opening to whoever is in
  sight and to whoever opened it. Nobody further off is told there is one, or where.
- **On the client** (`client/game/Gold`: every chest in our sight, each forgotten out of it as
  an item is, `chests`; **the one drawn, prompted for and opened is the nearest to us**, `chest`: two
  lands' chests can both be in sight, a sight being some sixty cells, and never both on a screen, the
  map keeping their spots eighty cells apart and a screen showing twenty each way, so the renderer has
  one chest to draw as it always had; an opening is remembered by the chest's number, the newest
  sixteen, so older word of an opened one is not taken as it standing, where once any number below
  the last opened was; `render/world/ChestPainter`, `render/hud/GoldPainter`):
  - **The chest sits on its cell**, a sprite in the items' own hand, sorted among the walls and
    whoever stands by it. **Guarded**, it sits still in a dull red light; **free**, it breathes, gold
    light pulses on the ground round it and glints come and go on it; **opened** in front of us its
    lid is up for a second, gold light and a burst of coins rising out of it.
  - **The prompt**, over the tray, while we stand by it with nobody to talk to: the key that opens
    it (F, or a controller's left stick pressed), or, while a guard lives, that it is guarded and by
    how many. Pressed while it is guarded, nothing is sent (the server would say the same) and a
    notice says why.
  - **A notice** as it is opened: by us with what it held, or by whom.
- **What it costs a zone's server is a look a second while a land has none standing** (everyone awake
  against that land's spots, once) and its guards, a camp a land among the zone's forty (640 in a zone four
  times as wide), asleep as any camp is while nobody is near.
- **In play in every zone** (2026-12-12, plans/mmo-bigger-world-6-play.md; `ZoneChestsTest`, each zone's
  real map on a clock of the test's own): a land of chests for each of the zone's five lands, every spot
  of the map some land's and two and more in each; a chest standing in each as the world begins, at a
  spot of its own land, holding 500 to 1,000, guarded by one more of that land's mob than a camp of it
  has; then the walk, land by land: its guards killed, the chest opened and all of it the opener's, gone
  from that land with every other land's where it stood, none there until its time away is up, and then
  the next at another of that land's spots, guarded and whole, five standing again.
- **Five chests of 500 to 1,000 standing at once is not too much gold** (my call, the question
  plans/mmo-bigger-world-3-server.md left: against what a quest pays, 80 to 870, and a hireling's 2,000).
  They are five in sixteen times the ground, a third as thick as the one was. A land's twelve spots are a
  round of 1,600 to 5,200 cells as the crow flies (3,250 at the middle), so whoever knows every spot by
  heart walks half of that to find where it stands this time, two minutes, kills four to six guards and
  has 750 at the middle: about 230 gold a minute while it lasts, and the land's next is five minutes
  off; going round the five lands and doing nothing else, with the walks between, about 150 a minute,
  against the hundred a minute questing brings in (*Escorts*). In a zone 720 cells across the one chest
  was half a minute's round and 750 for it, then five minutes away: 115 a minute from the chest alone
  with the quests still to be done between, so nearly 200. Nobody new to a zone knows the spots, two
  players halve it, and the zone's bots open none. So the hoard stays what it was; what would want
  another look is a chest in each land of a zone much smaller than these (`Chest.GroundAChest` keeps
  that from happening).

## Townsfolk

People walking about each zone's town, who keep its peace (built 2026-11-25, the owner's ask: "extend
the NPCs to include some random characters just walking around the town. Within the bounds of a town in
a zone, if the NPCs detect that someone is attacking another player, they should all rush over and kill
the offending player. This makes the towns in the middle of zones \"safe areas\" where mischief can
still happen").

- **A town is a zone's region**, the disc of ground in the middle of it (*The world*: the Citadel, the
  Acropolis, the Hollow, the Tangle, the Aerie, the Shogunate and the Metropolis, which are towns, and the large maps' arenas in the other seven), and its bounds are
  the region's. A zone has one; a lobby's map has none, and nor does a match played on a zone's map.
- **Its people are characters nobody plays, as a mob is** (`common/model/Townsfolk`; the server's
  `game/Towns`): each a `Player` of the zone's match with a townsperson's id (`Townsfolk.is`, which is
  a mob's too, `Mob.is`, so nothing scores, counts, journals or seats them), wearing a roster
  character's look, so it is told to whoever is in sight, drawn, struck and killed as a player is.
  **Twice as tough as the character whose look it wears** (`Townsfolk.HealthTimes`: both ends give a
  player their health by their id and character, `Player.setCharacterId`), so whoever is wanted can't
  cut their way out through the first two.
- **Who lives where** (`Townsfolk.zones`, my picks: eight looks a town, some who strike from beside
  whoever they are after and some from across the street, `TownsfolkTest` holds every town to both):

  | Town | Its people wear the looks of |
  |---|---|
  | The Citadel | the Crusader, the Paladin, the Cleric, the Bard, the Jester, the Monk, the Blacksmith, the Inquisitor |
  | The Wildwood | the Ranger, the Druid, the Bard, the Thornweaver, the Windwalker, the Enchantress, the Treant, the Chef |
  | The Tundra | the Barbarian, the Valkyrie, the Berserker, the Cryomancer, the Frostbite, the Glacier, the Avalanche, the Monk |
  | The Archipelago | the Pirate, the Tidecaller, the Musician, the Gambler, the Chef, the Cloudrunner, the Rogue, the Alchemist |
  | The Necropolis | the Gravedigger, the Ghoul, the Banshee, the Necromancer, the Plague Doctor, the Mummy, the Revenant, the Phantom |
  | The Colony | the Pilot, the Spaceman, the Android, the Cyborg, the Hacker, the Soldier, the Chef, the Blacksmith |
  | The Cinderlands | the Blacksmith, the Pyromancer, the Ember, the Magma Knight, the Earthshaker, the Runesmith, the Alchemist, the Inferno |
  | The Dunes | the Sandstorm, the Anubis, the Mummy, the Djinn, the Gladiator, the Gambler, the Sphinx, the Mudslinger |
  | The Acropolis | the Cleric, the Gladiator, the Centaur, the Musician, the Medusa, the Minotaur, the Harpy, the Astronomer |
  | The Hollow | the Vampire, the Dullahan, the Death Knight, the Skeleton King, the Lich, the Reaper, the Shade, the Poltergeist |
  | The Tangle | the Mudslinger, the Hydra, the Serpent, the Chameleon, the Gorilla, the Mantis, the Spider, the Beetle |
  | The Aerie | the Stormcaller, the Cloudrunner, the Windwalker, the Valkyrie, the Griffin, the Harpy, the Hawk, the Raptor |
  | The Shogunate | the Samurai, the Yokai, the Assassin, the Monk, the Rogue, the Musician, the Chef, the Blacksmith |
  | The Metropolis | the Tesla, the Glitcher, the Photon, the Graviton, the Nanoswarm, the Chronomancer, the Voidwalker, the Shapeshifter |
  | The Arcanum | the Warlock, the Enchantress, the Runesmith, the Alchemist, the Puppeteer, the Astronomer, the Chronomancer, the Shapeshifter |
  | The Carnival | the Jester, the Gambler, the Puppeteer, the Bard, the Musician, the Shapeshifter, the Chef, the Rogue |
  | The Ironpeaks | the Earthshaker, the Golem, the Cyclops, the Blacksmith, the Runesmith, Fenrir, the Warden, the Bear |
  | The Reef | the Kraken, the Shark, the Jellyfish, the Pirate, the Tidecaller, the Serpent, the Alchemist, the Musician |

- **Twenty-four a town, spread over it** (`Townsfolk.ToATown`; one to every 400 cells of its open
  ground at the most, `Towns.CellsEach`): each on open ground with open ground all round it, six cells
  or more inside the town's edge and three from its quest givers, as far from each other as that many
  fit, the looks handed out in turn. Picked by where the town is on its map, so the same people stand on
  the same cells every time the zone is opened, on every server and in every copy, each copy with its own.
- **They stroll about their own streets**: a walk of up to fourteen cells from home (`StrollCells`),
  inside the town, at a walk a client draws as one (a cell every 280ms, `StrollStepMs`), standing up to
  six seconds between one and the next. A town's buildings are in the way of most walks, so **they
  find their way round them** (`TownWays`: A\* over the town and as far past it as they go, a search's
  cells capped and all of a town's searches between two looks capped, `Towns.LookBudget`). **A town sleeps
  while nobody is near** it (further than its bounds and `WakePastEdgeCells`, 102 more, from everyone),
  as a camp does: its people home and whole, nothing worked out or said about them.
- **Whoever does damage to another player while either of them stands in the town has broken its
  peace, and is wanted** (and to someone else's traveller walking with them, who is a player in this:
  *Escorts*) (`Towns.blowLanded`, told of every blow that lands in the match, wherever it
  lands, `ClientRegistry.struck`, and of every bite of a burn or a poison, by whoever put it there,
  `Vitals`): for twenty seconds from the last such blow (`WantedMs`). A blow that does no damage (a
  hold, a pull, a slow alone) breaks nothing (my call: "attacking" read as hurting). **Striking someone
  wanted breaks nothing**: the one struck first may strike back, and anyone may join in, which is what
  keeps it "mischief" and not murder. A mob's blow, a blow on a mob, a shot left behind by someone who
  has gone, and a fight out in the wilds are no town's business.
- **Every one of its people goes after whoever is wanted** within the town's reach (its bounds and
  thirty cells, `LeashCells`), the nearest of them: a little quicker than they walk (`RushPace`, 1.15
  times its character's pace, so nobody wanted simply walks away; a step straight across the screen two
  of its intervals, as anyone's, `Movement.intervalsFor`: every step at one, they rushed across the screen
  at 2.3 times a player's pace, wearing players' looks, and the owner saw them as bots "running around much
  faster than the typical player speed" as they killed the owner's player nine times in six minutes), round whatever is in the way, and
  strikes with its look's primary every 0.6 seconds (`AttackEveryMs`, a little slower than a player's
  two shots a second) once it is near enough (beside them for a blow that reaches no further, a little
  inside its reach for one that flies) with nothing solid between, aimed where they will be when it
  lands. Twenty-four of them at once kill a ranged character in a second or two and a fighter in a few
  (the test: dead in under ten seconds; on the zones' own maps nearly all of them are on the wanted within ten, below). Leaving the town's reach ends the chase (they
  stand a moment, then go back to their streets), and the twenty seconds end it too; **dying ends being
  wanted**, and the next life starts with nobody after them.
- **They are on everyone's side but the wanted's** (`GameInstance.isTeammate`): no blow of theirs lands
  on anyone else, so a crowd round whoever they are after takes none of it, and nobody else's lands on
  them, so nobody can start a fight with one (a shot flies through). Whoever is wanted can fight back,
  which keeps them wanted. Killed, one drops nothing and scores nothing (`Lives.mobKilled`: no gold, no
  quest kill, no tally), and is back at its home thirty seconds later (`RespawnMs`).
- **Any of them may be hired** (*Hirelings*): F by one of them, and for 2,000 gold they walk with whoever paid them
  for an hour (six at once at the most), another of the town taking their place at their home at once.
- **A death to them is a death like any other**: on the tally, in the feed under "Townsfolk" with the
  look's face, and whoever dies drops their purse where they fell, as anyone does (*Gold*), for the
  crowd that watched. Nothing is carried through a gate: a town's word on someone is its zone's, and a
  wanted player who gets out of reach, waits out a fight's three seconds and crosses arrives wanted by
  nobody (my call). Leaving the world forgets it.
- **Told as a flag on the player** (byte [49], bit 4 of every PLAYER_UPDATE: `Townsfolk.WantedFlag`;
  common/protocol/CLAUDE.md), to everyone in sight, and to the wanted player by TCP as it turns on and
  off, since a datagram lost would leave them not knowing.
- **On the client** (client/render/CLAUDE.md, *The MMO's townsfolk*): one of a town's people is rimmed
  in a friend's sky blue and its plate (its look's name) and health bar are sky blue too, until the town
  wants us, when their rims are red; whoever a town wants has their plate in berry and **WANTED**
  lettered over it, so a bystander sees at a glance who is fair game; and while we are wanted, a pill in a
  notice's berry under the region's name says whose people are after us. They are nobody on the
  scoreboard, and their deaths are no kills (`LiveStandings`, `MatchProgress`).
- **What it costs a zone's server is nothing that shows** (a scratch benchmark on the M4, 2026-11-25,
  each zone's real map, 300 players stepping about its town, the mobs' clock timed alone, warm): **2 to
  4µs a 10ms step with nobody wanted**, the town's look round and two dozen strolls (24 people walking
  about half the time: about two walking players' worth of steps told); **5 to 14µs with all 24 after
  someone**, their ways round the streets found by A\* (10,000 cells a search at the most, 20,000 between
  two looks, `Towns.LookBudget`), the worst step 1.4 to 2.8ms, on the mobs' own thread, never the tick's.
  The first chase in a JVM costs ten times that while the JIT compiles it. In the same runs **every town
  settled its 24 with none stranded** (each home reachable from the region's spawn points), and of the 24,
  **22 to 24 came within striking distance of a wanted player standing anywhere in the town**, half of
  them within 2.7 to 4.4 seconds and the last within ten; those that didn't were fighters held nine cells
  out behind the ring of those who strike from further off. The world bench and the load driver's MMO runs play with nobody in the
  towns (`townsfolk = false`; `GRIDGAME_TOWNSFOLK=off`, which `ops/kubernetes/loadtest.sh` sets for its
  servers unless told `--townsfolk`): their players fight in the regions, which the townsfolk would end.

## Buildings

Every town has a shop, a tavern and a bank whose doors open, each building's inside a zone of its own
(built 2026-11-25, the owner's ask: "allow players to enter 3 different types of buildings: shops,
taverns, and banks. Each should basically act as a new zone which players can enter functionally
speaking. We should have townsfolks in each like how they're in the town so any fights which break
out result in the aggressor getting killed (this effectively makes these \"safe spaces\" much like the
city). We'll eventually add more interactions (buying things in shops, depositing money in the bank
of the given city, and drinking and buying food in the tavern), but for now these should basically be
new zones which can be entered in marked buildings in each city"; asked which towns, they chose all
nine, the seven that are arenas getting buildings of their own).

- **Thirty-six insides, three a town** (`WorldRegistry.MmoInteriors`: `<town>_<building>`, the
  building one of `MmoBuildings`, "shop", "tavern" and "bank"), each a zone as the towns' are: a map of
  its own (`worlds/realm/<town>_<building>.json`, made by `scripts/generate_interiors.py`: scripts/CLAUDE.md,
  *The MMO's world*), played as a world that doesn't end on a zone server, with copies when one fills,
  lingering five minutes after its last player, moved with everyone in it off a server that drains.
  Each has a name of its own, which its map's one region carries, the HUD names as it is gone into and
  the fade through its door letters (`WorldRegistry.mmoZoneTitle`: my names, to be changed at will):

  | Town | Its shop | Its tavern | Its bank |
  |---|---|---|---|
  | The Citadel | Guildhall Provisions | The Crown and Tankard | The Citadel Treasury |
  | The Wildwood | The Forester's Store | The Mossy Stump | The Oaken Vault |
  | The Tundra | The Trapper's Lodge | The Frosted Mead Hall | The Ice Vault |
  | The Archipelago | The Chandlery | The Salty Gull | The Harbour Strongroom |
  | The Necropolis | The Bone Market | The Last Rites | The Crypt Vault |
  | The Colony | The Supply Depot | The Airlock Cantina | The Colony Credit Union |
  | The Cinderlands | The Forge Goods | The Ember Hearth | The Obsidian Vault |
  | The Dunes | The Caravan Bazaar | The Thirsty Camel | The Sandstone Treasury |
  | The Acropolis | The Agora Emporium | The Laurel Cup | The Temple Treasury |
  | The Hollow | The Curio Cabinet | The Headless Horseman | The Count's Coffers |
  | The Tangle | The Floating Market | The Croaking Frog | The Sunken Hoard |
  | The Aerie | The Fletcher's Loft | The Thunderhead | The Sky Vault |
  | The Shogunate | The Lantern Market | The Jade Teahouse | The Rice Exchange |
  | The Metropolis | Byte and Bolt | The Neon Noodle | The Data Vault |
  | The Arcanum | The Apothecary | The Spilt Inkwell | The Vault Below |
  | The Carnival | The Prize Booth | The Greasepaint | The Box Office |
  | The Ironpeaks | The Ironmonger's | The Hammer and Horn | The Strongroom |
  | The Reef | The Beachcomber's | The Diving Bell | The Counting House |

  A CROSSING names them by their place in `WorldRegistry.MmoAllZones`, after the nine, whose numbers
  are as they were; a zone added since goes on the end with its three (the Hollow 36, its shop, tavern
  and bank 37 to 39; the Tangle 40, its three 41 to 43; the Aerie 44, its three 45 to 47; the Shogunate 48, its
  three 49 to 51; the Metropolis 52, its three 53 to 55), so no number moves. A zone added after the adventures
  (below: 56 to 83) goes after them, its three insides and its two adventures after it, from 84 (the Arcanum 84, its
  three 85 to 87, its adventures 88 and 89; the Carnival 90, its three 91 to 93, its adventures 94 and 95; the Ironpeaks
  96, its three 97 to 99, its adventures 100 and 101; the Reef 102, its three 103 to 105, its adventures 106 and 107
  once its wonders are)
  (`WorldRegistry.zonesSinceTheAdventures`; 2026-12-12, plans/mmo-bigger-world-7-zones-groundwork.md): written among
  the fourteen's rows it would have moved every adventure's number. The number is a byte, read unsigned (to 255: a
  client read it signed until then, room for 127, which eight zones more would have passed).
- **The three stand in each town where its heart is** (`scripts/generate_realm.py`, `Block.place_buildings`;
  scripts/CLAUDE.md, *The MMO's world*), each marked: its door's step (`threshold`, a red mat on a
  sandstone slab, which the game lights warm) three cells along its wall and two out from it, on a face
  the game draws (toward +x or +y), its sign beside it against the wall (a tankard, a sack of goods,
  stacks of gold, each on a board of its own colour in a gold rim) and a lamp on the other side. **The
  Citadel and the Acropolis use buildings they had**: the Citadel's shop is the market's warehouse nearest
  the north avenue, its bank the guildhall, its tavern the row of houses facing the market square from the
  west; the Acropolis's bank is the great temple (its door in its front, the column before it gone), its
  shop the stoa on the agora's far side, its tavern the villa nearest the temple. **The Hollow was built
  with its three** (`realm_places.hollow`): its tavern the inn on the square, its shop a house in a row of
  the old town, its bank the castle's gatehouse. **So was the Tangle** (`realm_places.tangle`): its
  tavern a longhouse on its deck in the north-west, its shop the floating market's hall, its bank the
  stone vault behind the Great Tree, under its roots. **And the Aerie** (`realm_places.aerie`): its tavern the
  Valkyries' hall, its door on the hall's east court; its shop a small house of the Mews, its door on the
  lane; its bank the Observatory, its door in its far wing's face on the court of stars. **And the Shogunate**
  (`realm_places.shogunate`): its tavern the Jade Teahouse, the biggest of the tea houses, its door toward the
  street; its shop a house of the market street, its door at its end by the alley; its bank the Rice
  Exchange, across the street from the castle's south bridge. **And the Metropolis** (`realm_places.metropolis`):
  its shop Byte and Bolt, the arcade's first front on its near row, on the corner nearest the plaza, and its
  tavern the Neon Noodle along the same row, both doors on the arcade's street among the signs; its bank the
  Data Vault, its door in the middle wing's face on the Exchange's forecourt of lit glass. **The seven arenas have
  three built for them**, five to nine cells across in the zone's own materials, where there was open
  ground near the middle and the map's rules hold: round the Tundra's frozen pond, in the Wildwood's
  quarters inside the pond's ring path, on three of the Archipelago's islands round the middle one, in
  the middle of three of the Necropolis's walled grave plots (its graves taken up), on the Colony's deck
  round its ring of glass, past the Cinderlands' ring road and its arcs of lava, at the corners of the
  square round the Dunes' great tomb. In the Archipelago and the Necropolis that is 45 to 55 cells from
  the middle: nothing nearer had room. Nothing else in a zone moved but a few loose rocks, snowmen and
  graves cleared for them and five of the Acropolis's cypresses.
- **An inside is a room cut away from its town** (`scripts/generate_interiors.py`): its floor in a ring
  of its town's walls, one plan for each kind of building, nothing past its walls (the client draws a warm
  dark there), and its door a gap three wide in the near wall, the step in it. **Each is a room bigger
  than the screen**, walked about in (since 2026-11-29, the owner's "make the inside of the shops, taverns
  and banks bigger overall": half as big each way before, a room the widest view held whole). A **tavern**
  is 42 by 30 cells of floor: a bar along the back wall's left third with barrels behind it, a hearth
  between two lights with a rug before it, lamps on the walls, five rows of round tables either side of the
  way in, barrels in its corners and against its side walls. A **shop** is 30 by 21: shelves along the back
  wall, a counter standing free (market stalls in the Dunes and the Acropolis), a rack of shelves standing
  free either side of the way in, crates and barrels at the walls, three tables. A **bank** is 36 by 24: a
  counter across the room with a way six wide round each end and the vault behind it five deep, strongboxes
  in a row against the back wall, a red runner from the door between three pairs of columns, banners and a
  light on its side walls and statues in its near corners. Each town's three are in its own walls and floors
  (the Citadel's timber and boards, the Acropolis's marble, the Tundra's bank walled in ice, the
  Colony's in its energy field, the Hollow's bank in castle stone, the Tangle's tavern and shop thatch on
  planks and its bank stone, the Aerie's tavern dressed stone and its shop timber, both on boards,
  its bank marble on flagstones, the Shogunate's tavern and shop white plaster between timbers on boards and
  its bank dressed stone on flagstones, the Metropolis's tavern and shop a tower's lit walls on steel and its
  bank walled in a force field on the deck's teal plate, my and the generator's calls). Every inside is held to every map's
  rules (room to walk and to fight) and its own: one door, its pad against the map's edge, the room
  left only through it, its one region covering every cell of its floor, eight spawn points clear
  of its door.
- **A building's door is a gate** (`Gate.door`; `door: true` on a gate in a map's file): in a town,
  the step before a marked building's door, leading into its inside by that inside's gate `door`; in
  the inside, the doorway back out, leading to the town by the gate named for the building. So it is
  crossed exactly as a gate between zones is (*Crossing*): a step onto its step from off it is going
  in, everything a player has is carried, the frame fades through the building's name, and **nobody
  goes through a door within three seconds of a fight**, so whoever breaks a town's peace can't step
  into the tavern out of the reach of its people (the townsfolk keep them in a fight until they are
  dead). Every arrival is safe for two seconds, inside as at a gate. A door's pad lies wherever the
  door is, against no border: nothing of the zone across is drawn past it, and no light turns toward
  it (`WorldData.skyShare` says nothing of a door).
- **A building's inside is played beside the town it is entered from** (`ZoneDirector.buildingFor`):
  on the server of the copy of the town whose door its player went in by, a copy of its own there (the
  fullest there with a seat, or one opened there), **taking none of that server's room for zones**,
  whatever its room. Whoever is inside has left the town, so the server plays the players it did, in
  two worlds instead of one; and the zone servers' room (a pod of three cores a zone, on Kubernetes)
  is spent on what was measured to need it, a zone's crowd, not on rooms of a few dozen
  (ops/kubernetes/CLAUDE.md, *The zone servers*). A zone server takes the "open" of an inside beyond its
  room (`ZoneHosting.zonesTakingRoom`), and its Agones counter counts only the zones that take room.
  With its town's server gone or draining, an inside goes where anyone going in would (the fullest copy
  with a seat), or is opened beside another copy of its town. No copy of an inside is kept open ahead of
  need: one opens where its first player is, as they come, and a room's map loads in a moment. So **a
  door never refuses** for want of a seat or of room (the ways shut are only ever the nine's), and
  coming back out goes where any crossing into the town goes, the fullest copy of it with a seat: with
  one copy of the town, which is every town short of its 600, the one left.
- **An inside seats a hundred** (`ZoneDirector.BuildingSeats`; my number, unmeasured, from when a room
  was five or six hundred cells of floor and a hundred a crowd; it stayed as the rooms grew to six
  hundred to twelve hundred), so a crowd pouring into one tavern fills copies of
  it a hundred at a time. `--zone-seats` names one to say otherwise ("citadel_tavern=40"); a number for
  every zone is every zone of the nine's.
- **Its people keep its peace as a town's do** (*Townsfolk*): an inside's one region is its town (its
  bounds the room), so its people stand on its floor and whoever does damage to another player inside
  is wanted, and every one of them goes after them. Fewer than a town's, in less room
  (`Townsfolk.InABuilding`: eighteen in a tavern, twelve in a shop, fourteen in a bank, one to every 65,
  47 and 57 cells of open floor: as thick on it as the eight, five and six were in the rooms half as big,
  so the nearest is as near; one to every twelve cells with open floor all round at the most,
  `Towns.CellsEachInside`), wearing the looks of its kind of building
  whichever town it is in (`Townsfolk.buildings`, my picks: a tavern's drinkers and players, the Bard,
  the Barbarian, the Musician, the Pirate, the Chef, the Berserker, the Gambler and the Jester; a shop's
  makers and buyers, the Blacksmith, the Alchemist, the Rogue, the Chef and the Gambler; a bank's guards,
  the Paladin, the Soldier, the Crusader, the Inquisitor, the Gladiator and the Valkyrie), each strolling
  about the room, twice as tough as its look, some who strike from beside whoever they are after and some
  from across the room. In a room every one of them is near: whoever is wanted inside is dead in a few
  seconds (`TownsTest`: under ten).
- **A death inside brings a player back inside** (`worldSpawn`: the spawn points of the region they
  fell in, which is the room's), as a death in a town brings them back in the town; and drops their purse
  there, as anywhere (*Gold*). Nothing else of the world is inside: no mobs, no quest giver, no chest,
  and **no item lying on the floor** (`GameInstance.insideABuilding`, its one region named as a building
  is: the item spawner puts none down there; since 2026-11-29: three a minute up to forty had lain on every
  room's floor, free for the taking beside the shop's keeper who sells them).
- **A shop's keeper sells** (*Shops*, below), **a tavern's barkeep pours a beer** (*Taverns*) **and its pit has its
  fights and its book** (*The tavern's pit*); **nothing else is done inside yet** but being there and keeping the peace:
  no banking or eating (*Not built yet*).
- **On the client** a building's inside is a zone like any other (`WorldRegistry.mmoZoneAt` reads the
  CROSSING's number, the fade letters its name in gold), drawn under a background of its own,
  `indoors`: a warm dark behind the cut-away room, graded as the dark maps are (the art's own colours,
  an ambient of 0.58 the composite lifts to its full brightness and a little under, a hearth's fire, the
  doorway's glow, shots and players lighting it). **Over each door is a plate** (`world/DoorPainter`,
  drawn over the finished frame with the name plates): the kind of building in gold ("Tavern", in the
  player's language) over its own name, and inside, "Way out" over the town it leads to.

## Shops

A town's shop sells, for gold, the items that lie on the ground (built 2026-11-29, the owner's ask: "make it
so you can spend your gold to buy items at the shop. We should be able to buy the same items which drop on
the map. Hearts should be cheap, and the rest should be reasonably expensive so players are mindful that
items are valuable").

- **Eighteen keepers, one behind each shop's counter** (`common/model` `NpcDef`, ids 84 to 97 and each zone's added
  since after its people, the Arcanum's 117, the Carnival's 124, the Ironpeaks' 133 and the Reef's 142, each with
  the building they keep, `keeps`, and a word they say as their card comes up, `greeting`; `NpcDef.keeperOf`,
  `keepers`). One of the world's people as a quest giver is, drawn as a roster character's look, but with no
  quest: their talk is their shop's goods. My picks, every one (who, what they are, the look, the word):

  | Town's shop | Keeper | What they are | Wears |
  |---|---|---|---|
  | The Trapper's Lodge (the Tundra) | Grizzle | Trapper and Trader | the Avalanche |
  | The Forester's Store (the Wildwood) | Burdock | Forager and Peddler | the Beetle |
  | The Chandlery (the Archipelago) | Finn | Ship's Chandler | the Shark |
  | The Bone Market (the Necropolis) | Old Rattles | Bone Merchant | the Skeleton King |
  | Guildhall Provisions (the Citadel) | Flint | Provisioner of the Guildhall | the Golem |
  | The Supply Depot (the Colony) | Nanette | Depot Quartermaster | the Nanoswarm |
  | The Forge Goods (the Cinderlands) | Kiln | Forge Merchant | the Inferno |
  | The Caravan Bazaar (the Dunes) | Selket | Bazaar Trader | the Scorpion |
  | The Agora Emporium (the Acropolis) | Stheno | Merchant of the Agora | the Medusa |
  | The Curio Cabinet (the Hollow) | Ebenezer | Collector of Curios | the Phantom |
  | The Floating Market (the Tangle) | Anansi | Trader of the Floating Market | the Spider |
  | The Fletcher's Loft (the Aerie) | Kestrel | Fletcher | the Hawk |
  | The Lantern Market (the Shogunate) | Mujina | Lantern Seller | the Shapeshifter |
  | Byte and Bolt (the Metropolis) | Patch | Parts Dealer | the Glitcher |
  | The Apothecary (the Arcanum) | Doctor Mortar | Apothecary of the Collegium | the Plague Doctor |
  | The Prize Booth (the Carnival) | Motley | Keeper of the Prize Booth | the Jester |
  | The Ironmonger's (the Ironpeaks) | Torvald Horn | Ironmonger of Anvilgate (a minotaur, who works his iron as well as sells it) | the Minotaur |
  | The Beachcomber's (the Reef) | Flotsam | Beachcomber of Low Water (an old digger with his spade and his lantern, who picked up everything the sea forgot when it went out) | the Gravedigger |

  No look is worn by two keepers, nor by two of one town (`QuestTest`: *Taverns* has the rule). The taverns have their barkeeps (*Taverns*), and
  the banks nobody yet.
- **Where they stand is the shop's map's** (`npcs` in `worlds/realm/<town>_shop.json`;
  `scripts/generate_interiors.py`, `KEEPERS`, `k` in the shop's plan): behind the middle of its counter, the
  counter (or, in the Dunes' bazaar and the Acropolis's emporium, a stall) the cell in front of them toward the
  door, so a buyer stands before it, two or three cells from them, and the counter's top is drawn over the
  keeper's legs. The spawn point that stood behind the counter moved to the room's far left. `map_audit.py`
  (`_keeper_problems`) and `WorldMapsTest` (`everyShopHasItsKeeperBehindItsCounter`, `ZoneDoors.insideProblems`)
  hold every shop to one keeper, who `NpcDef.keeperOf` says it is, on open floor behind its counter, with
  floor walked to from the room before the counter within a talk of them, three cells from every spawn point;
  and every tavern and bank to nobody.
- **What a shop sells, and for how much** (`common/model` `Shop`: `Goods`, `priceOf`; every shop the same,
  my call): every item that lies on the ground, in the order the tray holds them (the keys 1 to 8):

  | Item | Price | What its row says it does |
  |---|---|---|
  | Heart | 25 | Heals you to full health |
  | Star | 200 | Jumps you to where you aim |
  | Gem | 150 | Three shots at once, twice as fast, for five seconds |
  | Shield | 250 | Nothing can hurt you for five seconds |
  | Fence | 150 | A fence three cells wide where you aim |
  | Blood Drop | 200 | Heals you by the damage you deal, for five seconds |
  | Cross | 150 | Heals you and your side near you by half their health |
  | Arrow | 100 | Looses a heavy arrow in a straight line where you aim |

  The numbers are mine, set against what gold comes in (*Gold*): a heart costs no more than any mob that
  lumbers drops (26 to 34), three to five of the ones that run, so one is had after any fight; each of the
  rest about what a quest pays (80 to 870, most 150 to 500: four hearts and more, at least the least a quest
  pays, never more than the most), dearer the more it can turn a fight: the gem and the fence, then the star
  (a way out, carrying a purse that a death drops whole), then the shield, the dearest; of the three added
  2026-12-07 (design/combat.md, *Item Types*), the arrow the cheapest (one shot), the cross a gem's (a heal
  for a party), the blood drop a star's. Eight rows are taller than a 720-line window has room for at the
  card's row height, so a row is as tall as the room allows, down to 44 units (`QuestPanel.goodsRowH`,
  `MinGoodsRowH`), what is in it placed by its height. `ShopTest` holds the
  prices to those rules from the mobs' and the quests' own numbers, so a mob or a quest retuned past them
  says so. What each does is its `ItemType.description`, which the card says beside it (`item.<id>.desc` in
  the catalogs).
- **F by the keeper brings up their goods** (`QuestPanel.openTalk`, which opens the shop for a keeper:
  `openShop`; the prompt over the tray says "F  Buy from Flint"): a card where the talk stands, against the
  window's right side, clear of us and the keeper in the middle. Their portrait, name and word; a row for each
  item, its picture in a well, its name and its price beside a coin on one line, what it does under them, and
  Buy; our purse and how many items we carry at its foot, and Close. **A row we haven't the gold for** has its
  price in berry, its coin dimmed and its Buy dimmed; **with no room to carry more**, every Buy is dimmed and
  the count is in the tray's gold (`10/10 items`). It stays up as we buy, one item a press, until it is closed,
  we walk off, a click lands off it or another key of the game is pressed, as any card. A click on a Buy buys
  one; the arrows (and a controller's pad) go down the rows' Buy buttons to Close and back, F, Enter or A
  pressing the one they are on; F or Enter with the keyboard on nothing closes it.
- **Bought by asking** (`GameClient.buyItem`): a GOLD BUY to the zone's server naming the item and **the price
  the card showed**. Nothing changes on the client until the server says (its purse, its inventory). Without
  the gold, or with no room, nothing is sent and the HUD says why ("Not enough gold: a Shield costs 250",
  "Inventory full: use an item to make room"): the server would say the same.
- **The server judges it** (`server/game` `Shops.shopRequest`, from `ChestRequests`): an item a shop sells, the
  player alive and standing within a talk of a keeper of this zone's (`Shop.keeperNear`: `Quest.TalkCells` and
  the server's `TalkSlackCells`, the nearest who keeps a shop; a quest giver sells nothing), **the price the one
  the player was shown** (a client whose prices aren't the server's is refused, `PRICE`, rather than charged
  what they didn't agree to), the gold in their purse and room in their inventory. **The gold taken and the
  item given are one step** (`Gold.pay`, under the purse's lock, and inside it the inventory's,
  `ItemManager.giveIfRoom`): two requests at once with the gold for one buy one, a pickup on the tick's thread
  at the same moment never makes an eleventh item, and the purse's word goes in its order with every other.
  Bought, the player is told by TCP: their purse (GOLD PURSE, `SPENT`: all they have left, what it cost, what
  it was, where the keeper stands), then the item, as any item put in an inventory (ITEM_UPDATE INVENTORY,
  under the server's own number for it, which is what using it names). The journal says what was bought and
  for how much, `gridgame.items.bought` counts it by item. Refused, the player is told why (GOLD BUY_REFUSED:
  `ShopRefusal`, TOO_FAR, NOT_SOLD, POOR, FULL, DEAD, PRICE), and so are the journal and
  `gridgame.validation.failed` (kind `shop`). A match that is no world takes no request and says nothing.
- **On the client** a purchase is a notice in the gold of news ("Bought a Shield for 250 gold") and the sound of
  coins changing hands (`coins`, the one gold picked up makes), the purse's sum and the tray's count changing
  with the server's word; no gain rises from anywhere. A refusal the player can mend (POOR, FULL, TOO_FAR,
  PRICE) is a notice in a refusal's berry; DEAD and NOT_SOLD say nothing. **Over every keeper's plate hangs a
  coin**, the items' own, bobbing in a soft gold glow, where a quest giver's mark would be (`NpcPainter`):
  what is done here is spent.
- **A fence goes up on no gate's pad, a building's door's among them, nor within two cells of one**
  (`Crossing.FenceClearCells`, `WorldData.nearAPad`, in `ItemRequests.placeFence`; since 2026-11-29). A shop
  sells fences, a fence never comes down in a world that doesn't end (*Not built yet*), and an inside's door is
  three cells wide: one fence across it, or across the floor just inside it, shut whoever was inside in until
  the zone closed. The cells of a fence that are clear of every pad still go up; one with none is given back,
  as any fence the server refuses.
- **Carried and lost as any item**: what is bought is the player's inventory, carried through a gate and
  emptied by a death (design/combat.md, *Item Types*); gold spent is gone from the purse a death would have
  dropped.
- **What it costs a zone's server is a look through its people and a purse's lock a request**: no clock,
  nothing per tick. A building's inside now spawns no items, which is a little less.

## Taverns

A town's tavern pours a cheap beer, drunk there and then, and whoever drinks it is drunk for a while: the room
sways and doubles on their own screen, and everyone sees them sway and hiccup (built 2026-11-29, the owner's ask:
"We just made it so we can buy items from the shop, now we want to make it so you can buy cheap beer from the
tavern. There should be some fun visuals when you drink to make it fun").

- **Eighteen barkeeps, one behind each tavern's bar** (`common/model` `NpcDef`, ids 98 to 111 and each zone's added
  since after its shopkeeper, the Arcanum's 118, the Carnival's 125, the Ironpeaks' 134 and the Reef's 143, each keeping the
  tavern, `keeps`, `keepsTavern`, and saying a word as their card comes up, `greeting`; `NpcDef.keeperOf`). Drawn
  and plated as a shop's keeper is, but with a mug of beer over their plate where a keeper has a coin. My picks,
  every one (who, what they are, the look):

  | Town's tavern | Barkeep | What they are | Wears |
  |---|---|---|---|
  | The Frosted Mead Hall (the Tundra) | Ulfa | Keeper of the Mead Hall | the Fenrir |
  | The Mossy Stump (the Wildwood) | Mother Burl | Brewer of the Stump | the Treant |
  | The Salty Gull (the Archipelago) | Barnacle | Landlord of the Salty Gull | the Kraken |
  | The Last Rites (the Necropolis) | Grimsby | Undertaker and Barkeep | the Ghoul |
  | The Crown and Tankard (the Citadel) | Old Garrick | Landlord, Once a Knight | the Revenant |
  | The Airlock Cantina (the Colony) | Zed | Cantina Bartender | the Voidwalker |
  | The Ember Hearth (the Cinderlands) | Ash, Char and Cinder | Keepers of the Hearth | the Cerberus |
  | The Thirsty Camel (the Dunes) | Zahra | Innkeeper of the Caravans | the Chimera |
  | The Laurel Cup (the Acropolis) | Brontes | Keeper of the Laurel Cup | the Cyclops |
  | The Headless Horseman (the Hollow) | Headless Hal | Landlord of the Horseman | the Dullahan |
  | The Croaking Frog (the Tangle) | Glimmer | Barkeep of the Frog | the Jellyfish |
  | The Thunderhead (the Aerie) | Hoarfrost | Barkeep of the Thunderhead | the Frostbite |
  | The Jade Teahouse (the Shogunate) | Kage | Master of the Teahouse | the Shadowfiend |
  | The Neon Noodle (the Metropolis) | Lumen | Noodle-Bar Cook | the Photon |
  | The Spilt Inkwell (the Arcanum) | Brother Wort | Cellarer of the Refectory | the Monk |
  | The Greasepaint (the Carnival) | Fiametta | Fire-Eater of the Cook Tent (she lights its stoves) | the Pyromancer |
  | The Hammer and Horn (the Ironpeaks) | Haldor | Mead-Warden of the Hammer and Horn | the Berserker |
  | The Diving Bell (the Reef) | Bettany | Keeper of the Diving Bell (a diver in her brass helmet) | the Spaceman |

  **One look is worn twice**: the world's people are 112 and the roster has 111 looks for them (not the Wizard's),
  so Mother Burl wears the Treant's, as Old Oakheart does, adrift in the Archipelago. The thirteen looks nobody wore
  went to the other thirteen. **Every look is worn now**, so each person a zone added since brings wears one someone
  already does (2026-12-12, plans/mmo-bigger-world-7-zones-groundwork.md): `QuestTest` holds a look to nobody else of
  the wearer's own town (its zone and its buildings' insides), to one keeper, to no more wearers than the world's
  count needs (two, until there are more than twice as many people as looks), and never the Wizard's.
- **Where they stand is the tavern's map's** (`npcs` in `worlds/realm/<town>_tavern.json`; `scripts/generate_interiors.py`,
  `KEEPERS`' taverns, `k` in the tavern's plan): behind the middle of the bar, the bar the cell in front of them
  toward the door, so a drinker stands before it, two or three cells from them. The spawn point that stood behind
  the bar moved into the room before it. `map_audit.py` (`_keeper_problems`) and `WorldMapsTest` hold every tavern,
  as every shop, to its one keeper behind its counter, and every bank to nobody.
- **What a tavern pours, and for how much** (`common/model` `Tavern`: `Drinks`, a `Drink` each; every tavern the
  same, my call): a beer, five gold. Cheap, the ask: a fifth of a heart, what the least of the mobs drops (a
  Scarab's five), and six of them, all a barkeep pours anyone at once, for less than the least a quest pays.
  `TavernTest` holds it to those.
- **Drunk there and then, not carried** (my call: a drink is to be drunk at the bar, and an item to carry would
  have taken a slot of the tray and a key of its own, and lain on the ground). Nothing in the game is changed by it:
  not a step, a shot, a blow or an aim; drunk is something to see (the owner's "fun visuals").
- **How drunk is a time** (`Tavern`): each drink puts `MsPerDrink`, forty seconds, more of it in its drinker,
  counted from now or from when the last would wear off, whichever is later; **the drinks in someone** are the
  time left over forty seconds, up (`drinksIn`); and **how drunk** is told as a level (`levelOf`): tipsy at one
  drink, drunk at two or three, smashed at four and more. **Six in them is enough** (`MostDrinks`): no barkeep
  pours a seventh until one has worn off, and says so. Six drinks are four minutes, the first and a half smashed.
  It wears off as the time passes, **a death takes all of it away** (the next life starts sober, as a town's
  wanting someone ends at a death), and it is **carried through a gate and a door** (`Carried.drunkMs`, `drunk` in
  what crosses the control link), so whoever has drunk stumbles out of the tavern into the town still swaying. The
  world gone into afresh starts sober, as it starts with no gold.
- **F by the barkeep brings up their drinks** (`QuestPanel.openTalk`, which opens the tavern's card for a barkeep:
  `openTavern`; the prompt over the tray says "F  Order a drink from Old Garrick"): the shop's card in the same
  place, the barkeep's portrait, name and word, a row for the beer (its mug in a well, its name and price beside a
  coin, what it is under them, and Drink), and at its foot our purse and **how drunk we are**, a word in the beer's
  amber (sober, tipsy, drunk, smashed) and a pip for each drink in us of the six. It stays up as we drink, one a
  press. Drink is dimmed without the gold, or with six in us.
- **Poured by asking** (`GameClient.orderDrink`): a GOLD DRINK to the zone's server naming the drink and the price
  the card showed. Without the gold, or with six in us as far as we know, nothing is sent and the HUD says why
  ("Not enough gold: a Beer costs 5", "Old Garrick won't pour you another: you've had enough"); the server would
  say the same.
- **The server judges it** (`server/game` `Taverns.drinkRequest`, from `ChestRequests`): a drink a tavern pours,
  the player alive and within a talk of a barkeep of this zone's (`Tavern.barkeepNear`, with the server's slack: a
  shopkeeper pours nothing and a barkeep sells nothing), the price the one shown (`PRICE` otherwise), fewer than six
  in them (`HAD_ENOUGH`), and the gold in their purse. **The gold taken and the drink put in them are one step**
  (`Gold.payFor`, under the purse's lock, and inside it the drink, under the drinkers' map's own lock for them,
  `pour`): two orders at once with the gold for one, or room for one more, pour one. Poured, the drinker is told
  their purse by TCP (GOLD PURSE, `DRANK`: what it cost, which drink, where the barkeep stands, how long they are
  drunk for now); **everyone in sight is told it was drunk** (GOLD DRANK: by whom, where, which, how drunk now and
  for how long), the drinker too wherever they are; and how drunk they are as that changes. The journal says what
  was drunk, and `gridgame.drinks.poured` counts it. Refused, the player is told why (GOLD DRINK_REFUSED,
  `ShopRefusal`), and so are the journal and `gridgame.validation.failed` (kind `tavern`).
- **How drunk everyone is goes on every update about them** (`PlayerSync.playerFlags2`: bits 5 and 6 of byte [49],
  `Tavern.flagsOf`), from the server's own list of who has drink in them and until when (`Taverns`); and as a level
  changes (a drink, one wearing off, carried in), everyone in sight is told their state and they by TCP, as a town's
  wanting someone is told. It wears off on the player tick (`wearOff`, every 200ms), told once a change; nobody
  with drink in them, it looks at nobody.
- **On the client** (render/CLAUDE.md, *The MMO's taverns*; `world/DrunkPainter`, `DrunkLook`):
  - **Drinking**, as everyone in sight sees it from the DRANK: the tavern's mug comes up from the drinker's hip to
    their mouth, tips back, three gulps with foam flying off its rim, and down again and gone with a puff of
    bubbles, a second and a half.
  - **Drunk**, as everyone sees it from the level on their updates, eased in over a few seconds as it takes hold
    and out more slowly (`Drunkenness`): their figure sways, leaning from side to side about its feet, the drunker
    the further; past tipsy they **hiccup** now and then, hopping, "hic!" popping out beside their head (in windows
    of 3.2 seconds, each their own: in two windows of five drunk, four of five smashed).
  - **On the drinker's own screen**: the room sways under the HUD (the camera's own sway, so the mouse is read
    into the world where it is drawn and every aim and shot goes where it always did), wobbles as if seen through
    the bottom of a glass, doubles past tipsy (a second image drifting apart and back together), goes warmer and
    rosier, its edges darkening on a slow beat; beer's bubbles rise up the sides of the screen, more the drunker;
    a hiccup jolts the view. A pill beside the purse says how drunk, with a mug rocking in it and a pip for each
    drink left in us. The HUD itself never sways or doubles.
  - A drink is heard as the coins of gold changing hands; nothing else of it is heard yet (*Not built yet*).
- **What it costs a zone's server** is a look through its people and a purse's lock an order, and on the player
  tick a look at whoever has drink in them (nobody, nothing). An update about anyone asks one map whether they are
  drunk, a look that is nothing while nobody is. On the client, drunk, the composite's distortion is drawn (as a
  blast's warp is) and three things more a pixel, and the figures that sway are drawn as sheared quads: nothing
  allocated, and sober, every frame drawn as it was. Measured (render bench in the Citadel's tavern at High, its
  firefight of sixteen, two runs each way back to back, 2026-11-29): building a frame 2.5-2.6 ms drunk or sober, the
  GPU 9.8-9.9 ms sober and 10.0-10.1 drunk (the second read of the scene), 3.7-3.8 KB allocated a frame either way
  (the bench's own); and the golden frames drawn with the composite before the drunk's parts went in and after are
  the same bytes in 389 of the 390 in which we aren't drunk, the last differing only by the wanted pill's dot, whose
  scene timed it on the wall clock (since put on the frame's).

## Hirelings

Any of a town's people may be hired, for gold, to walk with whoever paid them and fight beside them for an hour
(built 2026-12-05 for twelve hours, the owner's ask: "allows the player to pay to hire an NPC to join their party for 12
hours. The player should be able to start a dialog with any NPC to hire them as part of their team. This is
pretty similar to an escort mission the difference is it just makes the NPC help you fight mobs and other players
(they should attack other players after you are damaged by that player or you attack that player)"). Asked, the
owner settled four things: **the town's people are who may be hired** (not the quest givers, keepers, barkeeps or
travellers); **each hirer has their own** (nobody's hire takes anyone from anyone else); **killed, the hire is
over**, the gold spent; and **leaving the world ends it**, as it ends a purse and a quest log (*Not built yet*).
The same day the owner raised it from one to **up to six at a time a player** ("we want up to 6 hirelings at a time
per player"). On 2026-12-07 the owner found them "much stronger than typical characters" and asked for three things:
**the same attributes as a player of their look** ("so fighting them feels the same as a player playing the same
character"), **an hour instead of twelve**, and **a box of the HUD of its own** for the party and their health,
rather than a row of the quests' tracker; and found F thrashing between a townsperson and one of the party (*On the
client*).

- **Who**: any of a town's people (*Townsfolk*), alive, a building's inside's among them, by whoever stands within a
  talk of them (`Quest.TalkCells`; the server allows its slack, `Quest.TalkSlackCells`). Hired, they leave their
  streets: **another of the town takes their place at their home at once** (`Towns.hiredAway`, the town's next
  look: whole, at home, strolling again in a moment), so a town is never short of its people however many are
  hired, and two players may hire the same one a moment apart, each walking off with their own (common/model
  `Hireling`; server/game `Hires`).
- **What it costs, and for how long** (`Hireling.Price`, `ForMs`, both the owner's: "gold should be 2k per hirling
  per hour", 2026-12-07; it was 300 for twelve hours, then for one): **2,000 gold** for an hour, each hireling of a
  party paid for on their own: dearer than anything a shop sells and than any one quest pays, so a hire is saved up
  for over several (`HirelingTest` holds both), and the one thing the world's own bots spend their gold on (*Bots*).
  Paid as hired, not given back: let go, killed or out of the world, the gold is spent.
- **Up to six at a time a player, a party** (`Hireling.MostAtOnce`, the owner's number; refused `PARTY_FULL` with
  all six walking with them; each player's, a party of players having six apiece: *Parties*), **each hired and paid for on their own**, **and none while the town wants the hirer**
  (refused `WANTED`: its people won't work for whoever broke its peace). Each of a party has **a place in it** (0 to
  5, `Hires.Party`): the first free as they are hired, theirs while the hire runs, carried through every gate and
  door, and what both ends name them by (the id one goes by is a zone's, and changes at a gate); **one who falls
  gives their place up at once**, lying where they fell all the same, so another may be hired into it.
- **Hired by asking** (`GameClient.hireFolk`: a GOLD HIRE naming the townsperson and the price the card showed),
  **judged by the server** (`Hires.hireRequest`, from `ChestRequests`): one of this zone's town's people (else
  `NOT_SOLD`), the player alive (`DEAD`), the townsperson alive and within a talk (`TOO_FAR`), the price the one
  there is (`PRICE`), the town not after the player (`WANTED`), a place in their party nobody has (`PARTY_FULL`,
  under a lock of its own so two of a player's requests at once can't both have the last place), and the gold in
  their purse (`POOR`). **The gold taken and the hireling made are one step** (`Gold.payFor`, under the purse's
  lock). Hired, the player is told their purse (GOLD PURSE, `HIRED`: what it cost, the look, where they stood) and
  their hireling (GOLD HIRELING, `HIRED`: their place, the id they go by here, the look, how long is left); the
  journal says it and
  `gridgame.hires` counts it. Refused, the player is told why (HIRE_REFUSED, `ShopRefusal`), and so are the journal
  and `gridgame.validation.failed` (kind `hire`). A match that is no world takes no request and says nothing.
- **They are a player of the match nobody plays**, as a traveller on an escort is: a `Player` with a hireling's id
  (`Hireling.id`, `is`: a mob's, below the travellers', so nothing scores, counts, journals or seats them, and
  `Townsfolk.is` and `Escort.is` don't hold), **wearing the look the townsperson wore**, standing up where the
  townsperson stood.
- **They fight as a player of their look does** (the owner's ask, 2026-12-07): **as tough as one** (`Hireling.healthOf`,
  the look's own health, which `Player.setCharacterId` asks on both ends; the townsperson they were is twice that, and
  they were at first), **their primary as often as one's** (`Hireling.AttackEveryMs`, a player's
  `Constants.SHOOT_COOLDOWN_MS`, half a second, where it was a traveller's 0.8s) and as hard (the look's own blow,
  uncharged, as a tap of it), and **after anyone at their look's own walk** (`Hireling.FightPace`: a chase with one is
  a chase with a player of the look, where it was a traveller's 1.15 times it). What a player has and they haven't:
  the Q, the E and R, which they never cast, and a charged primary. `HiresTest` holds the three to a player's (their
  blows never sooner than a primary's half second and no later than the next look round, a tenth of a second on).
- **They walk as a traveller walks** (server/game `Companions`, which the travellers and the hirelings share since
  2026-12-05: following within `Escort.FollowCells`, at `Hireling.FollowPace` (a traveller's `Escort.Pace`, 1.15) times
  their look's walk, so their hirer seldom waits for them, round what is between, put down beside their hirer past
  `Escort.CatchUpCells` or stuck `Escort.StuckMs`; a step of theirs told under their own lock; a companion's pace is
  its own, `Companion.stepPace`), and go after whoever is in a fight with them as one does: the nearest of whoever is
  in a fight with the party or their hirer within `Hireling.GuardCells` (14) of their hirer, switching to another only
  for one a good deal nearer, struck with their look's primary, aimed where it is going.
- **A party keeps apart** (`Companions.fellowOn`): none of a player's companions (their traveller, their hirelings)
  steps onto, or is put down on, a cell another of theirs stands on, so six round someone are six people and never
  one drawn over another. A step another of theirs is in the way of is waited out, the way kept; following, within
  `Companions.FellowWaitCells` (four cells) of their hirer with only another of theirs in the straight way, they have
  come near enough and look for no way round (a party gathers round its hirer, not in a queue searching), and that
  near they are never counted behind and put down beside them.
- **Who is in a fight with them** (`Hires.hireSawBlow`, which the registry's witness tells of every blow that
  lands, any thread). **A fight of one of a party is all of theirs** (my call):
  - **a mob** after them or their hirer, that struck either or was struck by either within `Hireling.EngagedMs`
    (4s), as a traveller's, or that struck any of the party or was struck by their hirer (`Party.sawMob`: every one
    of them after it);
  - **a player** (or another player's hireling) **who struck their hirer or any of the party, or whom their hirer
    struck**, within `Hireling.FoeMs` (10s, my number) of the last such blow (`Party.foes`, the whole party's): the
    owner's "after you are damaged by that player or you attack that player", and whoever strikes a hireling
    itself. **Their own blows keep no quarrel going**: a player who stops fighting is let be ten seconds after the
    last blow between them and the party or their hirer. None of a party is ever another's quarrel. A town's people
    and the travellers are nobody's quarrel: a hireling never turns on the town that wants their hirer (my call:
    the town's peace stays the town's to keep), nor on a traveller.
- **Whose blows land on whom** (`GameInstance.isTeammate`, asked as whose blow on whom): **theirs on the world's mobs
  and on whoever is in a fight with them** (`Hires.hireMayStrike`), and on nobody else, so they start no fight of
  their own and a stray shot of theirs flies through a bystander; on them, a mob's lands, and **anyone's but their
  hirer's** (another player's hireling's only in a fight with them, by that hireling's own rule), and nothing of a
  town's people's or a traveller's. The mobs set upon them as upon a player (`Mobs.think`).
- **A blow of theirs is their hirer's** (my call, which the owner's "part of their team" reads as):
  - **to a town** (`Towns.blowLanded`): a fight they keep up in a town, where either they or whoever they strike
    stands, breaks its peace for their hirer, who is wanted for it; their blow on someone wanted breaks nothing.
    **Struck in a town, they are a player whose peace was broken**, but **wanted as their hirer is**: whoever
    strikes a wanted player's hireling breaks nothing;
  - **to the tally** (`Lives.recordKill`): a player they strike down is their hirer's kill, and a mob toward their
    hirer's quests (gold falls where it does, as from anyone's kill);
  - **to the world's bots** (`WorldBots.sawBlow`): a bot struck by them turns on their hirer; and none counts a
    hireling beside the one it fights as someone in the way (`bystanderInTheWay`), nor goes after one as it would a mob.
- **Killed, the hire is over** (`Hires.hireFell`, from `Lives.recordKill`): that one's, the rest of the party
  walking on. Everyone in sight sees them die (the KILL a mob's death is told by), their hirer is told (HIRELING,
  `FELL`, naming their place, which is free at once), and they lie where they fell `Hireling.FallenMs` (1.5s) and are
  gone. The striker scores nothing, nothing falls, and the hirer's journal names who did it.
- **Their hirer dying, the whole party falls with them** (dead, and nothing of the hire lost) **and comes back with
  them**, beside them, whole, each on a cell of their own (`Hires.hireFallsWith`, `hireBackWith`, from
  `Lives.respawn`), as a traveller does.
- **The hour up, they go home** (HIRELING, `EXPIRED`), and **let go by their hirer** (GOLD DISMISS, naming
  their place) the same (`DISMISSED`), each hire on its own; a DISMISS of a place nobody has is answered so all the
  same, so a client that thought otherwise forgets, and one of a place no party has (past five, or less than none) is
  refused, nothing said, and journalled.
- **They go wherever their hirer goes**: through a gate or a door, or moved with a zone whose server drains
  (`Carried.hires`, each a `CarriedHire`: their place, the look, what is left of the hire and their health; `hires` in
  what crosses the control link, read back to six at the most and each place once), out of the zone left with their
  hirer and into the next beside them, each in the place they had and on a cell of their own, as hurt as they went
  and safe as long as their hirer is (`Hires.hireArrives`), their hirer told every place of their party as it stands
  there (HIRELING, `SYNC`: the id each goes by there, or nobody, so a client forgets whoever didn't come across). **A
  fight of any of them is their hirer's** at a gate (`Hires.partyInAFight`: `IN_A_FIGHT`). **Leaving the world, the
  hire is over**: going in afresh, nobody walks with anyone (the owner's call; *Not built yet*).
- **On the client** (`client/game/Hires`; client/render/CLAUDE.md, *The MMO's hirelings*):
  - **F by one of a town's people, with nobody of the zone's people and no chest in reach, asks about a hire**
    (`GameClient.hireInReach`: the nearest of a town's people within a talk, and only with none of them in reach the
    nearest of our own hirelings; the prompt over the tray, "F  Hire the Crusader"; a controller's left stick the
    same). **A card up stays on whoever it was opened for while they are within a talk of us**, alive, whoever else
    walks nearer (`GameClient.inHireReach`). Both since 2026-12-07, the owner's bug: by the nearest of either, with a
    party round us one of ours was the nearest by turns as they walked, so the card asking a townsperson closed and F
    opened one of ours, back and forth. **The hire's card** stands where the talk
    does: the townsperson's portrait and look, "Hire for an hour" with a coin and 2,000 at its end (berry while
    we haven't it), what they say of it, a well saying whom and for how long or why not ("6 hirelings at most", the
    town after us, not the gold), and **Hire** (gold while it can be had) and **Not now**. Without the gold, with
    every place of our party taken, or wanted, nothing is sent and the HUD says why, as the server would.
  - **Our hirelings are ours to see**: rimmed in a friend's leaf, their health leaf; one alone with their plate the
    look's name in leaf on a leaf-rimmed pill (`WorldOverlayPainter.Hired`), **two or more with no name over them,
    their health alone** (`HiredInAParty`, my call: six full plates round us buried our own, looked at in
    `hire_party`); anyone else's hireling on a steel-rimmed plate (`HiredByAnother`), so a hireling is told from a
    player by their plate (a quiet difference: the owner's to judge), and rimmed red as the player whose side they
    are on. They are nobody on the scoreboard, and their death is no kill (`LiveStandings`, `MatchProgress`).
  - **Our party is a pane of the HUD of its own** (`hud/PartyPainter`, the owner's ask, 2026-12-07; it was a row of
    the quests' tracker), at the top right while anyone walks with us for hire: PARTY and how many of the six places
    are taken, then a row each in the order of their places, their face, the look's name, how long their hire has
    left, and a bar of their health (leaf, berry under a third; empty while they lie fallen with us). Opaque: a town's
    signs and the name plates showed through it, among its rows. The kill feed, which has the right, begins under it
    (`PartyPainter.feedTop`). The quests' tracker is the quests' alone again.
  - **F with none of a town's people in reach talks to the nearest of our own hirelings** (no prompt: they are always
    beside us; to let one go in a town, step away from its people):
    how long their hire has left over their health, **Close**, and **Dismiss**, which takes a second press within
    three seconds, as giving a quest up does, and lets that one go (by their place).
  - **A notice** for each change: hired (with what it cost), fallen and the hire over (berry), the hour up,
    let go, and each refusal the player can mend.
- **What it costs a zone's server**: a hireling is a traveller's look a tenth of a second and their steps, on the
  mobs' clock, their searches for a way under the same caps as the travellers' (one budget for both:
  `Companions.LookBudget`, `StepBudget`), and a look through their quarrels (none, nothing); a blow anywhere asks
  one map whether its striker or its victim is anyone's hireling or hirer, which is nothing in a zone with nobody
  hired, and a step of any player's companion asks whether another of theirs stands where it goes (their party's six
  places and their traveller, allocating nothing). Not measured with a crowd each walking with six (*Not built yet*).

## Pets

A town's shop sells a pet, a small creature that follows whoever bought it about the world (built 2026-12-09, the
owner's ask: "In MMO mode in the shop we want players to be able to buy pets which follow them around. Similar to other
mechanics if the player leaves MMO mode the pet can disappear for now, we'll eventually make it so things like this
persist but not yet. The pets should be cute to make players want to have a collection of them following. They can have
up to 3 pets at a time"). Nothing to the game: a pet strikes nothing and nothing strikes it, it stands on no cell and
blocks nobody; it is there to be seen, by its owner and everyone in sight of them.

- **Eighteen, each town's shop its own** (common/model `Pet`: `Pet.all`, `soldIn`, `soldBy`; my call: a collection
  is gathered by travelling, and someone followed by a pet of a far town has been there). The creature of each land,
  drawn as a chibi is, with something of its town on it (the corgi's blue kerchief, the penguin's red scarf, an apple on
  the hedgehog's spines, a starfish on the turtle's shell, a heart for Beep's lamp, the fennec's turquoise beads, the
  kitten's collar and bell, the red panda's blossom, the Inkling's mage's hat with a quill in its band, the Balloon
  Pup's bow of the fair's red and white, the horseshoe the Pebble wears for luck, the seahorse's pearls and its crown of a
  scallop shell:
  `scripts/generate_pets.py`; scripts/CLAUDE.md, *Pets*), how each
  goes along its `gait`:

  | Town | Pet | Goes |
  |---|---|---|
  | the Citadel | Corgi Pup | trots |
  | the Tundra | Penguin Chick | waddles |
  | the Wildwood | Hedgehog | trots |
  | the Archipelago | Sea Turtle | waddles |
  | the Necropolis | Ghostling | floats |
  | the Colony | Beep, a little drone | floats |
  | the Cinderlands | Dragonling | flutters |
  | the Dunes | Fennec Fox | trots |
  | the Acropolis | Owlet | flutters |
  | the Hollow | Black Kitten | trots |
  | the Tangle | Tree Frog | hops |
  | the Aerie | Cloud Lamb | floats |
  | the Shogunate | Red Panda | trots |
  | the Metropolis | Axolotl | waddles |
  | the Arcanum | Inkling, a drop of the Spilt Inkwell's ink in a mage's hat | hops |
  | the Carnival | Balloon Pup, a dog twisted out of a pink balloon by a clown of the Ringside | floats |
  | the Ironpeaks | Pebble, a chip off the Sleeping Giant's thumb that woke up, a fir seedling on its top | waddles |
  | the Reef | Seahorse, a foal that never noticed the sea went out and swims through the air | floats |

- **Up to three follow anyone at once** (`Pet.MostAtOnce`, the owner's number), each in a place of their own (0 to 2)
  that both ends name it by; the same pet twice is allowed (three corgis is a collection too). **500 gold each**
  (`Pet.Price`, every shop the same; my number): a quest's pay or two, dearer than any item and a quarter of a
  hireling's hour (`PetTest` holds it there from the quests' own numbers), so the first is had after an errand or two
  and three are something to show. Paid as adopted; let go, the gold isn't given back.
- **Bought at the shop** (`QuestPanel`'s pet card, `openPets`): the shop's card has **Pets** at its head, beside the
  keeper's name, a paw before the word, which turns it to the pets: the keeper's portrait and name, the pet their shop
  sells big in a well (breathing, blinking, sitting now and then, happy as one is adopted), its name, its price beside
  a coin (berry while we haven't it), what it is, and **Adopt** (gold while we have the gold and a place); then **YOUR
  PETS** and how many of the three (gold when all are), that each town's shop has its own, and a row a place, its pet's
  face and name and **Let go** (red, asking for a second press within three seconds, as giving a quest up does), or an
  empty place said so; at its foot our purse, **Goods** back to the shop's card, and Close. The keyboard goes Adopt,
  each Let go there is, Goods, Close; on the shop's card the first Down is still its first Buy, and Up from there its
  Pets. It stays up while we stand by the keeper, as the shop's card does.
- **Adopted by asking** (`GameClient.adoptPet`: a GOLD ADOPT naming the pet the card showed and its price). Without the
  gold, with every place taken, or for another town's pet, nothing is sent and the HUD says why ("Not enough gold: a pet
  costs 500", "3 pets follow you already: let one go first", "That pet is sold in another town"), as the server would.
- **The server judges it** (`server/game` `Pets.petRequest`, from `ChestRequests`): a pet there is (else `NOT_SOLD`), the
  player alive (`DEAD`), standing within a talk of a shop's keeper of this zone and the server's slack (`Shop.keeperNear`:
  `TOO_FAR`), the pet the one that keeper's shop sells (`NOT_SOLD`), the price the one shown (`PRICE`), a place free
  (`PETS_FULL`, `ShopRefusal` 9) and the gold (`POOR`). **The gold taken and the place taken are one step**
  (`Gold.payFor`, under the purse's lock, and inside it the pets' own: two requests at once with the gold or a place for
  one adopt one). Adopted, the player is told their purse (GOLD PURSE, `ADOPTED`: what it cost, which pet, where the
  keeper stands), and they and everyone in sight of them the pets that follow them now (GOLD PETS, `ADOPTED`, naming the
  place and the pet); the journal says it and `gridgame.pets.adopted` counts it. Refused, the player is told why (GOLD
  ADOPT_REFUSED), and the journal and `gridgame.validation.failed` (kind `pet`).
- **Let go from anywhere** (GOLD LET_GO, naming the place: dead or alive, by a shop or not), told as an adoption is
  (PETS, `LET_GO`), and the client says goodbye to it ("Said goodbye to your Corgi Pup"). One of an empty place is
  answered with the pets as they stand (a SYNC, to them alone), so a client that thought otherwise forgets; one of a
  place there is none of is refused, nothing said, and journalled.
- **Who sees them** (*Told only what is near*): whoever is in sight of their owner. A PETS (`SYNC`: the three places
  in its last three bytes, `Pet.pack`) goes with who they are (`PlayerJoinPacket.inWorld`) wherever the pass introduces
  them, by TCP to an arrival and in the tick's datagram otherwise, and again with who they are now and then; a change
  goes to whoever is in sight and to the owner wherever they are. Nobody with none has anything said of them, and a
  zone where nobody has any costs a map lookup an introduction.
- **Kept through a death**: a pet waits where it was, sitting, until its owner is back. **Carried through a gate and a
  door** (`Carried.pets`; `pets` in what crosses the control link, read back to three places, an id that is no pet's
  an empty one: `Pet.cleaned`), each in the place it had; the owner is told their pets as they arrive (a SYNC, nobody
  too, so a client that kept some through the crossing has the zone's word on them), and whoever is in sight with who
  they are. **Leaving the world, they are gone** (`forgetPetsOf`, with the purse and the quests), as the owner asked:
  going in afresh, nobody has any (*Not built yet*).
- **The world's own bots have them too** (`WorldBots.petsOf`): one in three comes into the world followed by one to
  three pets of any town's, picked by its id (no draw of the bots' own random, so nothing else of theirs moves), so a
  player sees pets about the world they could have. A bot never adopts or lets one go.
- **On the client** (client/game `Pets`; client/render/CLAUDE.md, *The MMO's pets*): ours as the server last said
  (`ourPets`), kept through a gate, gone with the match; everyone else's in sight as said (`petsOf`), gone with the zone.
  **Where a pet walks is each client's** (`PetFollow`, from where its owner is drawn: us where the camera draws us,
  anyone else where `RemoteMotion` walks them), nothing of it the server's, so no step of a pet is ever sent:
  - **Following**: a pet walks the trail its owner was drawn along, the first a cell and a fifth behind and each after it
    a cell further, so it goes round whatever its owner went round, and three in a line are a little procession;
  - **Gathering**: its owner still a moment, it goes to a spot beside them (one to the left of them on the screen, one to
    the right, one in front), passing over any that isn't open ground, isn't reached from them in a straight line over
    open ground, or has something standing in front of it down the screen that would hide it; still a while longer, one
    that walks sits down, facing its owner;
  - **too far from where it should be** (a gate, a star, its owner back from a death far away), it is put there with a puff;
  - **alive**: it blinks now and then, and standing by its owner is happy now and then, a heart going up over it; as it
    is adopted, ours or anyone's in sight, it pops in with a puff and is happy, three hearts going up; let go, it goes in
    a puff;
  - **its gait**: a trot bounces a little a stride, a frog hops high and lands between, a waddle leans from side to side,
    a float bobs over the ground and never touches it, a flutter beats its wings at a head's height.
  A pet is drawn among the walls and the players by where it stands (a corgi behind a tree is behind it), its shadow on
  the ground under it (smaller and fainter the higher it floats), at every tier: it is something its owner paid for, not
  the world's look.
- **What it costs**: on the zone's server, a map lookup an introduction and two locks a request, nothing per tick; on
  the wire, a 64-byte packet with who someone is when they have pets; on a client, a few arrays for up to 48 owners in
  sight, a sheet of 8.9 MB of graphics memory (`sprites/pets.png`: 17 pets of 6 poses, at four texels a unit since the
  sprite quality pass, 1.8 MB before it), and a frame's walk of everyone's
  pets allocating nothing (`PetFollowTest`): fifty-one pets in a busy frame of the Citadel at High cost its making a
  tenth of a millisecond at the most and the GPU nothing past the bench's own spread (render/CLAUDE.md, *The MMO's pets*).

## Parties

Players may ask one another into a party, and a party is **one side** (built 2026-12-08, the owner's ask: "in the MMO
mode you can ask another player to join your party which makes it so you're on the same team. Hirlings stay capped to 6
per player so a party of players can have 6x hirelings per player"). Built from that alone: every number below, and
most of the shape (who asks, the card, what a fight of one is), are my calls, to be tweaked.

- **Up to six players a party** (common/model `Parties.MostPlayers`, my number), **each with their own hirelings, up to
  six apiece** (*Hirelings*: `Hireling.MostAtOnce` is still each player's), so a party of six walks with up to
  thirty-six hirelings besides. Nothing of a hire is shared: each hirer's party of hirelings is their own, paid for by
  them, let go by them, carried through gates by them.
- **Kept by the central server** (server/cluster `PartyDirector`), since a party's players cross from zone to zone and
  from server to server: whoever asks first **leads** it, and only its leader asks anyone in or puts anyone out;
  anyone leaves it. Every zone server is told each party as it changes (`party`: its number and its members, each
  their id, name, character, the zone they are in and whether they lead it; with none, it is no more) and all of them as
  it registers (`parties`), and holds what it was last told (`ZoneHosting.partyByPlayer`), which every blow there asks
  (*One side*, below). The party is told to each of its members wherever they are, by their zone (PARTY: a MEMBER
  each, then END), as it changes and as they arrive anywhere.
- **Asking** (`GameClient.askToParty`, PARTY ASK): someone in sight within `Parties.AskCells` (12 cells, the server
  allowing `AskSlackCells`, 3, more) who plays a player: never a mob, one of a town's people, a traveller or anyone's
  hireling. The zone holds an ask to what it can see (server/game `Fellows.partyRequest`: someone it has, not the
  asker, near enough, not one of the asker's party already, the asker leading theirs if they are in one and it not
  full), and sends the rest on (`party-ask`), where the central server holds it to the rest (both in the world, the
  one asked in no party, the asker's party with room and theirs to ask from). **The ask stands a minute**
  (`Parties.AskStandsMs`): the one asked is told who asks (WORD ASKED, a notice, "P to answer", and a row in the
  party's pane while it stands), and the asker that it went (ASK_SENT). Several may ask one player at once.
- **Answered** (PARTY ANSWER, from P's card): no, and the asker is told (DECLINED); yes, while the ask stands, the
  asker may still ask anyone in (in no party, or leading theirs: an ask made from no party by someone who has joined
  another since asks nobody into that one, whose leader never asked) and their party has room, and the one asked leaves any party they made meanwhile and joins it (a party of the two of
  them if the asker was in none, the asker leading it). Everyone in it told who came in (JOINED), the one who came in
  whose it is (YOU_JOINED).
- **Leaving** (PARTY LEAVE), **put out by its leader** (PUT_OUT), and **out of the world** (by any way out of it:
  `ZoneDirector.onOutOfTheWorld`), a player is out of their party, each still in it told who (LEFT, PUT_OUT), whoever
  was put out told so; a leader's party goes to whoever came in after them first (LEADS); **a party of one is none**.
  Going in again after a lost zone server is no leaving (the player never left the world). Nothing outlives a visit, as
  a hire and a purse don't (*Not built yet*).
- **One side** (`Fellows.areFellows`, which `GameInstance.isTeammate` asks first of every blow): **no blow, splash,
  burn or trap of a member lands on another, nor on another's hirelings or traveller, nor theirs on them**; their
  barriers stop nothing of each other's; a cross held up heals them and their hirelings
  (`ItemEffects.healsAlongside`). Whose side a hireling or a traveller is on is their player's (`Fellows.sideOf`). It
  asks one map of the zone server's (a volatile read first: nothing for a world nobody in it is in a party).
- **A fight of one of them is every one's hirelings'** (`Hires.hireSawBlow`, my call, as "a fight of one of a party
  [of hirelings] is all of theirs"): whoever strikes a member or one of a member's hirelings, and whoever a member
  strikes, is a quarrel of every member's hirelings in that zone (`fellowsQuarrelWith`); a mob in a fight with any of
  them is one every member's hirelings go after (`fellowsSawMob`); each still only within `Hireling.GuardCells` of
  their own hirer. A member is never a quarrel, whatever struck whom before they joined.
- **Copies of a zone**: whoever goes into a zone open more than once goes to the copy most of their party is in, if it
  has a seat, before the fullest (`ZoneDirector.fellowsCopy`, by `PartyDirector.fellowsOf`, which the director reads
  without the parties' lock: their lock is taken before its, never after), so a party walking through a gate together
  isn't split between two copies of the zone across (*Copies of a zone*). A building's inside the same.
- **The world's own bots join nobody's party** (my call): asked, one says no a moment later (two to six seconds,
  `Parties.BotAnswersLeastMs`, `MostMs`, on the mobs' clock: `Fellows.tickFellows`), as a player who didn't want to
  would, and nothing is sent to the central server, which has never heard of them.
- **Not where no central server keeps parties**: a world with no zone rules (a match) takes no request and says nothing;
  one whose zone server has no central server to send it to refuses it (NOT_HERE).
- **On the client** (client/game `Fellows`, render `PartyPanel`, hud `PartyPainter`):
  - **Our party** (`fellowship`, us among it) as our zone last said it, taken whole at its END; a crossing keeps it
    (the next zone says it again as we arrive), a match afresh forgets it. **A member is a friend to see**: rimmed in
    leaf as our hireling is, their own name on a leaf-rimmed plate and their health leaf (`WorldOverlayPainter.Fellow`),
    their traps drawn as ours are, their barrier stopping nothing of ours in flight.
  - **P brings up the party's card** (`PartyPanel`, where the talk stands, against the window's right side): an ask
    standing for us with **Join** and **Not now**; our party, a row each, its leader's name in gold, with **Put out** on
    the others' rows while we lead it; the nearest few in sight we may ask (`askable`: four at the most, nearest first)
    with **Ask**, while we may ask anyone; **Leave party** and **Close**. Its keys: P and Esc close it, the arrows go
    through its buttons, Enter and Space press; a click off it puts it away.
  - **The party's pane** (the hirelings' pane at the top right, `PartyPainter`): PARTY and how many of the six of our
    party of players (or, in none, of our hirelings), a row each for the rest of our party (their face, their name, the
    leader's in gold, the zone they are in while it is another, a bar of their health while they are in sight), then
    HIRED and our hirelings' rows as before, then an ask standing for us (who, and P). The kill feed begins under it.
  - **A notice for each word** (the gold's notices: asked, the ask sent, joined, left, put out, a no, leading now, and
    each refusal the player can mend), and what is plainly refused said here and not sent (one of ours already, not
    our party's leader, a full party).
- **What it costs**: on the central server a map of the parties and a message to every zone server at each change (a
  few a minute, a few hundred bytes); on a zone server a map lookup a blow (nothing in a world with no party), and a
  fight's quarrel told to each member's hirelings there.

## The tavern's pit

Every town's tavern has a pit: whoever is in the tavern challenges the room to a bout, others take its seats, the room
bets on who wins, the bout is fought as an arena's match on a match server while anyone else in the tavern may watch
it, and the book pays out as it ends (built 2026-12-07, the owner's ask: "In MMO mode we want to allow for betting on
arena matches inside the tavern. Players should be able to offer odds and bet on the outcome. We should allow players
to challenge each other to 1v1, 3v3 and FFA matches. Each tavern should allow for 1 match type at a time and other
players should be able to spectate the match while it's on. We should reuse match servers same as a typical arena
match when these matches are played. After a game is over, players are paid out based on the outcome (i.e. losing
players lose the money they bet, winning players win what they're owed)"; built while the owner was away: every
number and most of the shape below are my calls, to be tweaked).

- **One challenge at a time a tavern** (the owner's "1 match type at a time"), whichever copy of the tavern its
  players are in: the pit is the central server's (`server/cluster/ArenaDirector`), keyed by the tavern's name, and
  every open copy of the tavern is told it.
- **Three kinds of bout** (common/model `Arena`): a **duel** (1v1: two seats, a free-for-all of two, three minutes),
  **three a side** (3v3: six seats, three a team, the match's Teams of three, four minutes) and a **free-for-all**
  (three to six seats, four minutes). Each is fought on one of the arenas' small maps, picked at random by kind
  (`Arena.mapsOf`: the Crucible, the Crypt, the Tomb for a duel; the Cell, the Snowglobe, the Crucible for three a
  side; the four for a free-for-all).
- **A challenge's life** (`Arena`'s phases):
  1. **Posted** (GATHERING): its challenger in its first seat, everyone in the tavern told. Three minutes to fill
     (`Arena.GatherMs`), or it lapses. A seat is taken (a duel's or a free-for-all's first free one; three a side's on
     the team asked for) and given up; the challenger's seat given up calls it off, and so does the challenger. A
     fighter who walks out of the tavern gives up their seat (the challenger: called off).
  2. **The book open** (BETTING): as a duel's or three a side's seats are all taken, or as a free-for-all's
     challenger says once three or more are seated (Begin; all six begin it by themselves). A minute
     (`Arena.BettingMs`). **A fighter leaving the tavern now calls everything off**, every coin back: the bets were
     made on a bout that won't be fought.
  3. **Out to the pit** (STARTING): the book closes, what nobody backed of each offer goes back to whoever offered it,
     and every fighter is taken out of the tavern (as through a door: below). Whoever can't be (gone, or dead and not
     back within fifteen seconds: `ArenaDirector.OutMs`) is out of the bout; fewer than two sides left is called off.
     The bout is launched as any lobby's match is (`RemoteMatches.launch`: a lobby of the arenas' own,
     `LobbyManager.createArenaLobby`, matchType `Lobby.Arena`, its players the fighters in seat order, each as the
     character they play in the world, three a side's on the teams they sat on: `Lobby.fixedTeams`, carried to the
     match server in its spec).
  4. **Fought** (FIGHTING): a match like any other, its opening and its clock, on a match server's slots
     (`MatchSpec.slotsFor`: a slot). **Watched** meanwhile by whoever in the tavern asks (Watch).
  5. **Settled** (SETTLED): the book paid out, who won shown in the tavern for half a minute (`Arena.SettledMs`) or
     until a new challenge is posted, which may be at once.
- **Who won** (`Arena.winnerOf`), from the match's standings as its end places them (design/match-flow.md, *Who
  wins*): the side placed first alone among the fighters who stayed in it. **A side none of whose fighters stayed has
  lost**: a duel's fighter who left (or never came) loses whatever the score, and a free-for-all's leaver can't win.
  Two placed first, a draw, is no winner, nor is nobody staying, and **no winner gives everyone back what they put
  in**. A bout one side alone is left standing in is ended there and then (`RemoteMatch.endNow`), won by that side.
- **The book is an exchange** (the owner's "offer odds and bet on the outcome"; common/model `ArenaBook`):
  - **Offering odds**: a player puts up gold behind odds on a side winning, from a ladder of thirteen (`Arena.Ladder`:
    1/4, 1/3, 1/2, 4/5, evens, 6/4, 2/1, 5/2, 3/1, 4/1, 5/1, 8/1, 10/1). The gold is what they would pay out.
  - **Backing**: anyone else stakes gold on an offer, up to what its gold still covers (`Arena.coveredBy`: the biggest
    stake whose win, rounded down, is no more than what is left). A stake at 2/1 wins twice itself.
  - **Settled**: a backer of the side that won has their stake back and what it won, out of the offer's gold; an
    offer on a side that lost keeps its own gold and takes the stakes on it; with no winner everyone has back all they
    put in. **What is paid out is, to the coin, what was put in** (`ArenaBook.settle`; `ArenaTest` settles four hundred
    random books every way and counts). An offer can be taken off while the book is open (Take off: what nobody backed
    of it back), and what nobody backed of any offer comes back as the book closes.
  - **Between ten gold and a million** a stake or an offer's gold (`Arena.LeastStake`, `MostStake`); **twelve offers
    and forty bets a bout** (`MostOffers`, `MostBets`: what everyone in the tavern is told at each change).
  - **A fighter bets only on their own side winning** (`Arena.mayBack`, `mayLay`): they may back their own side, and
    offer odds on the other side of a bout of two sides (which is backing their own); never on their own side's win
    (which pays them for losing), and in a free-for-all no odds at all (another's losing can be anyone's winning).
    Nobody backs their own offer. Two friends throwing a bout to win a stranger's odds is the stranger's risk, as at
    any bookmaker's: there is no catching it.
  - No house: the room makes the market (the owner asked for players' odds). Nothing is taken off the top, and no
    gold comes from nowhere.
- **Stakes are out of the purse at once** (server/game `Arenas`, `Gold.payFor`: a PURSE that STAKED): a stake, or the
  gold behind odds, leaves the purse as it is asked, before the central server judges it, so nothing in the book is in
  a purse a death would drop. **Refused, every coin comes back with the refusal**; and every payout goes back into
  whoever's purse wherever they are (`ZoneDirector.tellPlayer`): the zone they are in (a PURSE from the BOOK and the
  book's word), or, on their way somewhere or away at a bout, into what they carry, the word told them as they arrive.
  Someone who has left the world has left their winnings with it (a purse is the visit's: *Gold*).
- **Fighters and watchers leave the tavern for the bout and come back to it**, as through a door (`Arenas.toArena`:
  CROSSING TO_THE_ARENA, the cut; what they carry held by the central server as an arrival **away**,
  `ZoneDirector.wentToArena`), everything they carry kept as it was (their purse, items, quests, hirelings, a traveller,
  what they have drunk: a hire's hour and a drink's minutes stand still meanwhile), and nothing of it in the bout,
  which is a match's own life: full health, no items but what lie on its map. **Back** a moment after the bout ends
  (`Arena.ResultMs`, six seconds of its scoreboard), or at once for whoever leaves it (`ZoneDirector.backFromArena`:
  CROSSING FROM_THE_ARENA from the central server, then the tavern as an arrival that starts the client's world
  afresh, GAME_STARTING with what they carried: `ZoneArrival.fresh`), at one of the tavern's spawn points; a copy of
  the tavern beside its town opened for them if theirs closed meanwhile. Nobody is away past `Arena.MostAwayMs`
  (fifteen minutes) whatever becomes of a bout.
- **Watching**: anyone in the tavern but its fighters, while the bout is fought (Watch). Taken out as a fighter is,
  given a ticket to the bout's match server (`RemoteMatch.watch`: "watch", "watching", MATCH_ASSIGN) and admitted
  there as a **watcher** (server/game `Watchers`): told everything the match's players are (every broadcast, both
  transports), sent the match as it stands as a rejoiner is, with everyone's kills and deaths so far, and nobody in it:
  not struck, counted, scored or drawn. Leaving (Esc, Stop watching: an ARENA LEAVE to the match server, "left"), and
  the bout's end, send them back to the tavern.
- **A fighter leaving the bout** (Esc, Leave the fight; or their connection to it lost, or never coming within 30s) is
  out of it, a forfeit, and back in the tavern at once.
- **Bouts are played on match servers**, as a lobby's match is (the owner's "reuse match servers"): with a control
  port, on the match servers registered there; in a server started alone, on the zone server it starts inside itself,
  given slots of matches for them (`GameServer.OwnArenaSlots`, fourteen: a pit a tavern), where a lobby's match is
  still played in the server itself as it always was. A bout's results are kept as any match's (`MatchEnd.recordRemote`,
  match type 7), rated by nobody; `gridgame.arena.bouts` counts them by how they ended, `gridgame.arena.gold` the gold
  put into books.
- **On the client** (client/game `Pits`, render `PitPanel`, hud `PitPainter`):
  - **A pane at the top** while we are in a tavern: THE PIT, the kind of bout, how it stands (its challenger and seats,
    the time to fill, bets closing, the fight's time left, who won) and **B**, which brings up its card.
  - **The card** (B, where the talk stands): the seats (three a side's in their teams' sky blue and berry); with
    nothing on, a button for each kind of bout; filling, Join (Join Blue, Join Red), Leave seat, Call it off, Begin; the
    book open, a row for each offer (whose, its odds, on whom, what it still covers) with **Bet** (ours: Take off), our
    stake's − and + (10 to 100,000), and odds of our own (‹ side ›, ‹ odds ›, Offer, with our stake behind them);
    fought, **Watch the fight**; and what we have in the book, our purse and Close. Its keys: B and Esc close it, the
    arrows go through its buttons, Enter and Space press.
  - **The book's word** a notice under the pane for five seconds: on the book, refused and why, given back, won (with
    what it paid and came to), lost, no winner.
  - **At a bout**: a match's HUD and Tab's scoreboard. Watching, nothing of ours is drawn (no tray, score or ring), a
    pill names whom the camera is on, A and D (or a click) put it on another fighter, and nothing we press is a step, a
    shot or a cast. As it ends its scoreboard comes up by itself with who won over it ("Back to the tavern in a
    moment"), never the menus'. Who won is the book's winner (`GameClient.boutWinner`, by `Arena.winnerOf`: whoever
    left the bout is no longer in the match), never just the scoreboard's first: a fighter two kills up who forfeits is
    placed first on it, and was named the winner over the bout's end while the book paid the other side (until
    2026-12-08).
- **What it costs**: on the central server a look at each pit four times a second (its fighters still in the tavern,
  its deadlines) and its book's changes; on a tavern's zone server a request's purse lock and the pit told to its
  room at each change (a STATE, a SEAT a seat, an OFFER_STATE an offer, a BET a bet, an END: eighty packets to each in
  the room at the very most, a few times a minute); a bout a match server's slot; a watcher one more player's worth of
  sending in the match. Nothing measured.
- **Not built yet**: anything a pit's bout carries out of it (nothing of the bout is kept but its gold: no kills, no
  title); bets on more than who wins (a margin, first blood); the room offered odds by the house when nobody offers
  any; a challenge naming whom it challenges (it is the room's); in-play betting; the world's own bots in a tavern;
  someone in a bout told of the book's changes (they are in the bout); sounds of the pit's own (a stake is heard as
  coins); a crowd of watchers measured.

## Adventures

The owner's, 2026-12-08: "we want to add special enterances to each spectacle similar to how players can enter the
tavern, bank and shop in each town. These \"adventures\" will contain many mobs and require precise play to complete. In
most cases the player will either need to amass an army of hirlings or team up with a friend to complete the adventure.
For now, we'll work on scaffolding - we want to make it so there is an enterence at each spectacle that takes the player
into a distinct location. For now, we can just make each a long hall where tons of mobs spawn and slowly approach the
player so they can just mow down mob waves. We'll eventually expand each to fit the theme of the zone, have different
difficulties, and have multi-part quests inside." What is here is that scaffolding.

- **Thirty-six adventures, one beneath each wonder** (`WorldRegistry.MmoAdventures`: `<zone>_<wonder>`, the wonder by
  its key in scripts/realm_wonders.py, "necropolis_wyrms_rest"), each a zone of its own as a building's inside is: a map
  of its own (`worlds/realm/<zone>_<wonder>.json`, made by `scripts/generate_adventures.py`: scripts/CLAUDE.md, *The
  MMO's world*), played as a world that doesn't end on a zone server. Each is called beneath its wonder
  (`WorldRegistry.mmoZoneTitle`: "Beneath the Wyrm's Rest", "Beneath Old Jack"), which its map's one region carries, the
  HUD names as it is gone into and the fade through its door letters. A CROSSING names them after every zone and inside
  there was (56 to 83, two a zone in the zones' order: `WorldRegistryTest` pins every place), so no number moves; a zone
  added since has its two after its own insides (*Buildings*): the Arcanum's, beneath the Unfinished Spell and the
  Stacks, 88 and 89; the Carnival's, beneath the Grand Wheel and the Laughing Gate, 94 and 95; the Ironpeaks', beneath the
  Sleeping Giant and the Great Lift, 100 and 101; the Reef's, beneath the Maelstrom and the Pearl, 106 and 107, the last.
- **The way down is a door at the wonder** (`scripts/generate_realm.py`, `Block.place_adventure_doors`): a pad of the
  gates' rune floor three cells by two (the slabs set with runes of light a gatehouse is paved with, which the game
  lights: it reads as a way through from a screen away on any ground), a gate with `door` named for the wonder and leading
  to its adventure's door out, and over it a plate (`world/DoorPainter`): "Adventure" in gold over the adventure's name,
  as a building's door says "Tavern" over its own. It is crossed as any door is (*Crossing*, *Buildings*): everything a
  player has goes with them, **their hirelings among it**, and nobody goes through within three seconds of a fight. Where
  it stands is found, not laid by hand, and **after everything else in the zone**, on open ground that stays open ground,
  so nothing else in any zone moved (each zone's map changed in its two pads' twelve cells and its gates' list, checked
  zone by zone): in its wonder's disc (or, with no room there, no more than ten cells past its edge: the Kraken's Reach's,
  whose deck is under the kraken's arms but at its pier's mouth, stands where the pier comes ashore), on the roomy
  ground with a cell of open ground all round it and round where whoever comes back up stands (three cells in front of
  it, down the screen), out from under every one of the wonder's landmarks' pictures (the ground is drawn before them),
  45 cells from every camp's middle as every arrival is (and from every spot for the chest where it can be: the Moon
  Lotus's deck is all within 45 of one, and its arrival is 24 from it, outside its guards' aggro but inside their
  leash), and **walked round, never through**: with the pad taken as cover, the ground round the wonder held to the
  maps' rules is no tighter, so a pad never narrows a way anyone walks along to the rest of the wonder (fourteen of the
  first spots, nearest each wonder's middle, did: the Moon Lotus's, on its boardwalk five wide, would have taken whoever
  walked out to the lotus down into the hall). Of those places, the nearest the wonder's middle.
- **A hall is the same for all thirty-six for now**: a cut-away room as a building's inside is (`indoors` past its
  walls), 21 cells across and 120 long, running up the screen from its door (a doorway three wide of the same rune floor
  in its near wall, its one gate, `door`, leading back to the wonder's door), pairs of pillars every 24 cells down it
  and lights along its side walls, in its zone's stone (the walls, floor and light of its town's bank: the Necropolis's
  castle stone and lanterns, the Colony's force field on steel). Whoever comes in stands four cells inside the door; a
  death brings them back at its spawn points near the door (its one region's: `worldSpawn`), as a death anywhere brings
  them back in the region they fell in. **Nobody of a town is in it** (`Towns.settleTowns` passes over a map with waves),
  so there is no peace to keep; **no item lies on its floor** (as in a building), and there are no camps, chest or
  people.
- **Its waves** (server/game `Waves`; common/model `Adventure`, `WaveSpawn`): the map says what they are (`waves`: the
  mobs, by name, and the rectangle of the hall's far end, eight rows deep, where each begins), the zone's own mobs, **the
  land the wonder stands in first** (its nearest camp's) and then the zone's others, nearest camp first, a wave of one
  kind at a time in that turn and round again.
  - The first wave begins `Adventure.FirstWaveMs` (6 s) after the first player comes into the hall; each after it
    `Adventure.BreatherMs` (8 s) after the last is cleared, every one of it dead. There is no last wave: they come until
    the party leaves or falls.
  - **A wave is so much health of its kind** (`Adventure.sizeOf`): 600 for the first and 250 more each wave after,
    divided by what one of its kind has, two at the least and thirty at the most. So the Tundra's Penguins come by the
    dozen and its Yetis three at a time, and every wave is more than the last of its kind. Stood across the far end,
    spread over it, on cells with open floor all round.
  - **They march** (`MobCamp.marching`): a wave's mobs have no camp's leash or reach. Each goes after the nearest player
    worth going after anywhere in the hall (a hireling or a traveller as a player is), slowly while they are further than
    `Adventure.MarchCells` (7) off, each step `Adventure.MarchPace` (2.5) times its own, then at its own pace, striking
    as any mob strikes. With nobody to go after (everyone safe a moment after arriving, or dead) it stands, and mends
    nothing. Hirelings fight them as they fight any mob in a fight with their party (`Mobs.forEachMobAfter` takes a
    marching camp wherever it is).
  - **A wave's mobs stay dead** (they are no camp's to bring back), **drop no gold and count toward no quest**
    (`Lives.mobKilled`: a hall would otherwise be a mill of both; what an adventure pays is still to be made). A kind's
    mobs are the same players every wave of it, as a chest's guards are (`Mobs.standWave`): made as a wave first needs
    more of them than have been made, the rest brought back at their new homes, whole.
  - **Whenever every player in the hall is dead at once, the party has fallen**: what is left of the wave falls where it
    stands, and the waves begin again from the first `Adventure.AgainMs` (10 s) later, once they are back by the door.
    **Nobody left in the hall forgets it all**: a copy lingers its five minutes as any zone does, and whoever comes into
    it next begins from the first wave.
  - **Everyone in the hall is told how its waves stand** (GameEvent.WAVE, `WaveWord`: COMING, UNDER_WAY with how many are
    left, CLEARED, FALLEN, with the seconds to the next), by TCP as each changes and to each arrival. **A pill under the
    region's name says it** (`hud/RegionPainter`, the client's `AdventureWaves`): "Wave 3: 10 left" in gold, "Wave 4 in
    6s", "Wave 2 cleared: the next in 8s", and "Your party fell: the waves begin again in 9s" in berry.
- **A copy a party, never a stranger's** (`ZoneDirector.adventureFor`): whoever goes down goes into the copy their party
  of players (*Parties*) is in or on its way to, if it has a seat (`ZoneDirector.AdventureSeats`, a party's six; their
  hirelings take none); else a copy nobody is in on the server of the zone they came from (one lingering since its last
  left, its waves forgotten), or one opened there. So two who are no party go down into halls of their own, and two who
  are go down into one. **Played beside the zone it is entered from, taking none of a server's room for zones**, as a
  building's inside is (`isMmoBeyondADoor`): whoever is in one has left the zone; never a copy kept ahead, never its door
  shut. Coming back up goes where any crossing into its zone goes.
- **On the client** an adventure is a building's inside to the renderer (`indoors`: none of the world's wind, wildlife
  or clouds' shadows), its name lettered as it is gone into in its zone's colours (`RegionPainter.zoneFace`). The zone's
  map (Tab) words a wonder's door "Adventure" in the wonders' violet, and a hall's door "Way out".
- **What it costs**: a hall nobody is in is a world on its server's clocks with nothing in it, as a lingering building is;
  one with a party in it is that party and up to thirty mobs, the mobs' clock's look once every 100 ms, a camp's worth of
  thinking. With a copy for every party, a server hosting a busy zone may host many halls beside it. Nothing measured.
- **My calls, which the owner hasn't seen** (2026-12-08): a copy a party, never shared with strangers; the rune floor for
  the door; the door found by the generator, where it stands at each wonder and that it may stand ten cells off one; the
  names ("Beneath the ..."); the hall's size, plan and stone; the waves' numbers (6, 8 and 10 seconds; 600 health and 250
  more a wave; 2 to 30; a march at 2.5 times a step until seven cells off); waves without end; a fallen party starting
  again from the first wave; no gold, no quest kills and no items in a hall; the waves' mobs the zone's own, its wonder's
  land first.
- **Not built yet** (*Not built yet*): each hall in its zone's theme, laid out for its wonder; difficulties; a quest
  inside, in parts; an end to the waves, and anything an adventure pays; the hall's own sounds; a lobby of the party at
  the door (it is gone down one at a time); the world's own bots going down (none do); a crowd of halls measured on a
  zone server.

## Bots

Each zone has bots of its own walking it as its players do, so a world with nobody else in it doesn't
feel empty (built 2026-11-28, the owner's ask: "In MMO mode the world can feel empty when other players
aren't online. Each zone, at minimum, should have some bots around who are walking around killing mobs as
if they are doing quests. Players should run into bots regularly but not constantly. Some ratio of the bots
should be passive, and only look to kill you if you initiate violence but others should be aggressive and
try to kill you as soon as you see them. These bots are intended to mimic having other players online
wholistically"), and made thirty a zone the same day, the owner's word on the ten: "The MMO bots
calculation was wrong in our recent iteration on how often you will see a bot character. We need more bots
per zone as right now you hardly ever bump into them" (*How many*). And made to react, move and roam as a
player does on 2026-11-29, the owner's word after playing it: "There seems to be a bug with bots in the MMO
mode where they can attack right as they are stunned. Generally too, the bots play too non-human like in that
they react and move around way faster than a human would react. We can keep the arena mode bots exactly the
same but MMO bots should be tweaked. They should also explore the world more randomly when questing instead
of going to and from camps where they often overlap with each other" (*As a player reacts*, *Its ways about
the zone*; a lobby's bots are as they were: what the world's bots press and how is theirs alone, through
`BotCombat`'s and `BotItems`' parameters whose defaults are the lobbies'). And made to **go where the zone's
players are**, sixty-six of them, on 2026-12-12 (plans/mmo-bigger-world-6-play.md: the zones four times as
wide, where the same thirty in sixteen times the ground were met a quarter as often; *Where players are*,
*How many*, *They come and go*). Every number here is my call, measured where it says so.

- **A bot is a player of the zone's match that nobody plays** (`server/bots/WorldBots`, run by the zone's
  `GameInstance` as its `botController`): a `Player` in the registry wearing a character a player could
  pick (`CharacterDef.all`, none twice in a zone where a few tries find another), as tough as a player of
  it, with a name a player could have given themselves (`WorldBotNames`: an account's letters, a name
  alone, with a number, two words run together or joined, a handle in lower case, a title, now and then a
  flourish; none twice in the zone, and nobody's in it). **Nothing on the client tells one from a player,
  and nothing is meant to**: it is told to whoever is in sight of it as a player is (*Told only what is
  near*: who it is, its steps as steps), drawn, named and health-barred as a player is, in the kill feed,
  struck, killed and scored as anyone. Its id is a lobby's
  bot's from 2^39 (`WorldBot.id`, `WorldBot.is`: `TeamAssignment.isBot` holds for it and `Mob.is`
  doesn't), which is how the server tells it apart: `playerCount` leaves it out, the telemetry of which
  characters are played doesn't count it, and the zone's director never hears of it (it counts the
  arrivals it sent), so a zone with only bots in it closes as an empty one does. It comes into the world
  with a few kills and deaths on its tally already (none to two, one that sets upon whoever it sees up to
  eight; none to four deaths), as someone who had been playing a while would.
- **It acts out the zone's quests** (an `Errand` a giver of the zone's map has, *Quests*; never a
  traveller's escort, nor the chest): walks to the quest's giver and stands by them a moment (1.5 to 4.5
  seconds, within their talking distance), out to the land whose mob they ask for, and clears its camps
  one after another, one that has a mob alive and not the one it cleared last: **the nearer the likelier,
  but far from always the nearest** (each camp's distance taken as anything from 0.6 to 1.4 of itself,
  `CampPickLeast`, `CampPickMost`), and seldom one another of the zone's bots is at or on its way to (its
  distance three times over, `CampTakenFactor`): each took the nearest, give or take a fifth, and a land's
  bots walked one round of it on top of each other ("going to and from camps where they often overlap with
  each other"). **Four times in ten it is done with a camp it cleared it wanders the land a while first**
  (`RoamShare`), to a spot of its own (open ground 38 to 64 cells off one of the land's camps, past every
  camp's reach and out of the town, the straight way there clear of every other camp's reach: wandering, one
  walked through the camp of someone it had just left it to, `landSpot`), and picks the next camp from there;
  never on leaving a camp to someone else, which it leaves for another straight away. Of two quests drawn it
  takes the one fewer of the zone's bots are on, so they spread over its lands rather than crowd one. It means
  to kill a third to two thirds of what the giver asks for, three at the least, and any of
  that mob that dies while it fights it counts. **A camp is the first comer's**, as players leave it them,
  **and a bot sees who is at one as a player does, coming up to it**: within twenty cells of its middle
  (`CampLookCells`: a screen's reach of whoever fights there), anyone else at it (within 24 cells of its
  middle), and it turns for another of the land's and lets that one be a minute (`LetCampBeMs`); nobody,
  and it is its own until it moves on. It sets upon none of a camp's mobs before that (`campClaimed`): from
  further off it set upon a mob of the camp of someone it hadn't yet looked for. (It used to know from
  across the zone who was at every camp, and so never came near anyone hunting: a player at a camp saw
  a bot a fiftieth of the time, *How many*.) **It picks up the gold its kills drop**, and any lying
  within twelve cells of it (a pile it can't get to in six seconds is let be). Back at the giver, it is
  paid as a player handing the quest in is, its share of the quest's pay by the kills it made (into its
  purse, *Gold*), and takes another; a third of the time, handing one in in town, it stands about the
  town a while first (8 to 45 seconds, strolling its streets). With nothing of its land left to hunt
  (cleared, or someone else's), it takes what it has back, or another quest.
- **Now and then it goes exploring**, as players do between quests: one time in five it is done with a
  quest, or comes into the world (`ExploreShare`; never twice running), it sets off to see two to four
  places one after another (`explore`, `wander`): one of the zone's wonders six times in ten (*Wonders*: what
  they are made for), otherwise a spot out in one of its lands, as it wanders a land hunting; each looked
  about three to nine seconds once it is within three cells of it, and then a quest. It fights whatever comes
  after it on the way, as anyone does. (Seventy-two times in the zone suite's fourteen zones' four minutes,
  one to eight a zone.)
- **Where players are.** With anyone in the zone, whatever a bot chooses it chooses leaning toward what is
  near a player (`WorldBots.pull`; where each player stands is noted as they are counted, once a second, the
  first sixty-four of them): anything further than 600 cells from every player (`PlayerNearCells`: half a
  minute's walk) is as likely as it ever was, and anything nearer likelier **by the square of how many times
  nearer than that it is**, down to 150 cells (`PlayerCloseCells`), within which one place is as likely as
  another, sixteen times what is far from them all. So:
  - **the quest it takes next** is drawn by the square of that for its land's camp nearest a player
    (`drawErrand`): a quest whose land a player is out in, hundreds of times before one whose land nobody is
    near; of two drawn the one fewer bots are on, as ever;
  - **the part of the land it sets out for** is a camp near a player, the nearer likelier (`nextCamp`,
    its first of a quest, or its next whenever it stands further than 600 cells from them all: a land is a
    thousand cells across, and its giver may stand at the other end of it);
  - **its next camp** after that is the nearest to itself as ever, each camp's distance divided by the same
    (a camp twice as near a player counts as four times as near the bot), so a land's bots drift to the part
    of it the players are in and hunt the camps round them;
  - **hunting a land no part of which is near any player, it goes on to another of its quests whose land
    is**, as a player with several in their log hunts where the hunting is: at its next camp, straight out
    to that land with no walk to its giver first, and what it killed for the quest it left paid when it next
    hands one in (`Wanderer.owed`); 40 to 180 times in a zone's twenty minutes;
  - **a place to see** is the wonder near a player well before the one that isn't, and the land's spot the
    same (`drawWonder`, `drawCamp`);
  - **one arriving comes in by the way in nearest one of them** (any of them, as likely as another): a
    gate's arrival, or in the hub its town.

  **With nobody in the zone they go where they always went** (the same draws: a zone's bots as its world
  begins are where they were). **And none walks at a player or after one**: what it goes to is a camp, a
  giver, a wonder, a spot of a land, which stay where they are; within 150 cells of someone it has no
  reason to come nearer; a camp a player is at is theirs, left to them as it is come up to. What it does
  to a zone (the yardstick's twenty minutes, *How many*): of sixty-six, thirty-one to forty-one are within
  600 cells of the one player in the Citadel and the Archipelago at any moment and nineteen to thirty-two in
  the Hollow, where there were six to twelve of thirty.
- **It fights as a careful player does**, with the lobbies' bots' hands (`BotCombat`, `BotItems`, through
  a `BotController` of its own that never runs: its primary every 0.7 to 1.1 seconds with a little wobble,
  Q and E where they fit, R, a heart, a shield, a gem, but never a fence: a world's fences never come down)
  and a walk of its own: **at a player's pace** (Movement: twenty cells a second for a pace of one; a
  lobby's bot walks at half that), **a step straight across the screen taking two intervals, as a
  player's does** (`Movement.intervalsFor`: across the screen a step goes twice as far on it as one down
  it, and a player's A or D alone is taken at twice the interval; the world's bots took every step at one,
  and ran across the screen at twice anyone's pace, which the owner saw: "bots are moving around the MMO
  map way faster than their typical move speed"), a step as it falls due, a look round every tenth of a
  second.
  - One that fights from range keeps out of reach of every mob after it (a blow's reach and two cells
    more, three from one that lumbers: a heavy one's blow is most of its life, and its move held a moment,
    *As a player reacts*, it was cornered among trees by an Ogre two cells further in) and whoever it fights
    over half the range it likes to fight from, looking
    eight intervals' walk round itself for the way out (`backOff`: a step at a time it was cornered among
    trees; and each cell by the time it takes to reach, a step across the screen two, since a mob takes
    every step at one interval and gains on it there: counted in steps, it backed off across the screen
    from Ogres among trees and was struck); it keeps fighting whatever is after it however hurt, since
    nothing slow catches it.
  - One that fights from beside them goes into a camp of mobs that lumber only nearly whole (nine tenths),
    into any other no less than seven tenths, and walks off a fight with mobs below four tenths or before
    the next blow of the heaviest after it could kill it (its damage and fifteen), to mend; but never off
    a quick one (as quick as seven tenths of a player's pace), which would bite it all the way, and walking
    off, it goes twenty cells from the middle of what is after it first (from the home of the nearest of
    them, when that middle is where it stands: one with a mob on its own cell walked off to where it stood,
    and stood there until it was dead).
  - **A mob on its own cell** (one walked onto it) it steps off first, whatever it fights from: from there
    it has no way to strike it, and one stood there striking nowhere until it was dead.
  - **On its way to a giver or back to one, or going out of the zone, it fights only a quick mob after it**
    and walks on from the rest, as a player passing through would: one stopped to fight a Snapping Turtle
    on its way to take a quest, and was chomped to death by it again and again (a few of the zone's
    characters, again and again, were most of its bots' deaths, with ten as with thirty).
  - Mending, it stands out of reach of every camp until it is nine tenths whole (regeneration, as
    anyone's: two hundredths a second), then goes back to what it was about.
  - A mob of a camp it has had no shot at for six seconds (across water, behind rock) it lets be for half
    a minute; never one after it, which comes to it (let be, one walked up to a bot unwatched and struck
    it). At a camp's middle with nothing of it to fight for six seconds (its mobs off after someone else),
    it moves on.
- **As a player reacts.** Each bot takes its own time to see something and act on it, a fifth to two fifths
  of a second (`ReactLeastMs`, `ReactMostMs`), and nothing it does is quicker than that: the world's bots did
  everything in the look after it happened, a tenth of a second, and in the owner's own session (their
  recording, read with the report tool) shot twelve times while stunned and three times a tenth of a second
  after a stun ended, and a Pilot killed them with three bullets, a napalm strike and a heavy bullet loosed in
  one instant, 120 milliseconds into its stun.
  - **Held (frozen, stunned, knocked into the air) it does nothing**: no attack, cast, R or item, no step,
    no barrier turned, and nothing more until its reaction after the hold ends (`think`: a stun is a freeze by
    another name, `Player.tryStun`, and the world's bots never asked; a lobby's bot's tick asks, and its
    match's are as they were).
  - **Struck, it turns on whoever struck it once it has taken the blow in**: its reaction from the first of
    their blows (from the last, a striker whose blows came quicker than that would never be turned on).
  - **One that sets upon whoever it sees notices them first**: its reaction and up to half a second more
    after they come into its sight (`NoticeMoreMs`), keeping its eye on them while they stay there however
    someone else comes nearer; it set upon them in the look they came into it.
  - **Something new to fight, it brings its aim round before it presses anything**: its reaction, half of it
    from someone it was fighting to someone else; and from fighting nothing it goes on as it was going that
    long before it moves as the fight has it (`turnedTo`).
  - **One thing at a time**: R, Q, E, its primary or an item, and its hands busy a sixth to a third of a
    second after each (`PressLeastMs`, `PressMostMs`; `BotCombat.tryUseAbilities` and `BotItems.tryUseItems`
    with `oneAtATime`). A lobby's bot presses all that fit in one tick.
  - **It aims where it saw them its reaction ago**, carried on the way they were going then (`see`: a look's
    ring of where it saw them, the way read over a fifth of a second, carried no further than six cells):
    someone walking straight on is aimed at where they are; someone who turns, stops or jumps, where they
    would have been, until it has seen it. It turned on a dodge the moment it was made. It raises a barrier
    only against someone who can shoot at it from where they stand, never at the sight of a shot already on
    its way (`seesShotsComing`): no player's eyes and hands raise one at a shot six cells off.
  - **Its moves in a fight are held as a player holds a key**: a step one way three tenths to two thirds of
    a second (`HoldLeastMs`, `HoldMostMs`), standing to strike a fifth to a half (`StandLeastMs`,
    `StandMostMs`), and only then chosen afresh; chosen afresh at every step, it went two steps one way and
    turned twice a second, in and out at the edge of where it wanted whoever it fought and back and forth
    round them. A held move is dropped at once when something comes nearer than it keeps them (held whatever
    came, the world's bots were struck down by mobs three times as often), or it has drifted further than it
    fights from; backing off is held only while each step gains ground and no further than three cells past
    where it keeps them (`RetreatPastCells`); a held step blocked (a tree, a wall's corner) slides an eighth
    of a turn either side (`slide`). It doesn't walk in at whoever is coming at it while they are within its
    shot's reach and two cells (`comingAt`): it backed off from a mob past where it wanted it, walked in
    again, in and out by turns, where a player lets it come and strikes. It sets off round whoever it fights
    one time in ten it chooses a move in their reach (`StrafeShare`; it was four in a hundred steps), the
    same way round as the last time two times in three (`StrafeTurnShare`), and by the nearest of the eight
    ways to straight across the way to them (each axis's sign alone was an eighth of a turn off it as often as
    not, and held a moment, it walked one out of its reach). On its way about the zone it walks straight at
    a cell of its way until it is there, and only then picks the next (`walkStep`, `wayK`): picked afresh at
    every step, it went a step this way and a step that, as no key held down does.
  - **Measured** (`WorldBotsRoamTest`, five real zones, five minutes each of thirty bots, a look every 50ms;
    2026-11-29): in their fights they turned at a right angle or more 2.4 times a second, went 2.2 steps one
    way, and flicked straight back after a step or two half a time a second, as they were; and now 0.9 to 1.1
    times a second, 4.4 to 4.5 steps, and 0.16 flicks a second (over the bots' seeds). The owner, in the fights
    of their own session, turned a fifth of a time a second or less and went four to six steps one way (as a
    fighter from beside them, charging): the bots are calmer than they were, not yet as calm as that.
  - **What it costs them**: a bot that waits on its reaction and holds its moves is slower to answer what
    comes at it. Over six zones, four minutes of thirty bots each (2026-11-29), the old rules saw 83 to 90 of
    them die, and these 86 to 105, every new rule on; the zone suite's fourteen zones, 133 as they were and 167
    now, its bots handing in 284 quests where they handed in 331, spending more of their time walking ways of
    their own, wandering their lands and exploring.
- **Most leave everyone be unless struck.** Whoever strikes one is fought until one of them is dead, or
  they have been further than thirty cells for three seconds, have gone, or are standing in a town nobody
  there wants them in: a player's blow every time, whatever they meant by it ("only look to kill you if you
  initiate violence"); another bot's only if that bot is after it (a shot at a mob that caught it on the way
  is nothing to it, or bots fighting side by side would turn on each other), once it has taken the blow in
  (*As a player reacts*). The blow is told by the registry's witness, as the towns are told (`sawBlow`),
  and held fifteen seconds from the last.
- **One in five sets upon whoever it sees** (`AggressiveOneIn`), once it has noticed them (*As a player
  reacts*): anyone within sixteen cells, about what a screen shows each way, out in the wilds: a player every time, another of the world's bots one time in
  eighteen (`SetUponBotsOneIn`, rolled as it first sees them, and kept a minute and a half: it is the players
  it is there for, and a zone whose bots killed each other on sight was a zone of corpses; it sees others as
  often as there are bots about, so the odds go with `Most`, six for every ten, which keeps a bot's fights
  with others as few as they were with ten a zone), never anyone safe (an arrival's two
  seconds) or going through a gate, and not while it is below six tenths of its health, mending, going, or
  wanted. Below a fifth of its health in a fight with a player, either kind walks off toward its town, where
  whoever follows it in and strikes it is the town's to deal with.
- **No bot starts a fight in a town** (*Townsfolk*): it sets upon nobody while it stands in one and nobody
  standing in one, strikes nobody from one nor anyone in one but someone the town wants already (whom anyone
  may strike), and steps out of the town to strike someone outside it. A bot wanted all the same (a stray
  blow) walks out of the town's reach (its bounds and its people's leash) the nearest way there is open
  ground, or to the nearest gate, and does nothing else until it is.
- **It holds its fire while someone else stands in the way**, in a town or out of one: anyone but whoever it
  fights and whoever struck it lately (a player, another of the world's bots, someone's traveller; in a town,
  anyone but whom the town wants already, whom anyone may strike) as near the line of the shot from it on
  through whoever it shoots at as the shot strikes across it (its hit circle, 1.8 cells for most) and seven
  tenths of a cell more (`BystanderCells`), from just behind it to as far past the end of the shot's flight
  (a shot that pierces flies on through whoever it was at, and its circle reaches past its range: one struck
  someone a step past it), and as far again as the shot may stray there (its primary's wobble, about seven
  degrees, `BotController.AIM_INACCURACY_RAD`; its Q and E with the half of a fan of theirs too: its primary
  is held for whoever its own line would reach, its Q and E for whoever theirs would), or within four and a
  half cells of whoever it shoots at (a blast spreads). Out in the wilds a stray shot is a fight with whoever
  it strikes, and with thirty a zone, side by side at its camps and on its ways, half the bots that died were
  struck down by another's stray shots; in a town it is someone the town keeps the peace for, and would make
  it wanted. **But the traveller walking with whoever it fights is nobody in the way out in the wilds** (with
  neither the bot nor the traveller in a town; in one, striking them would make it wanted, so they are as
  anyone else there): the fight is with their player already, a step or two from them wherever they go, and
  anyone but their player may strike a traveller down (*Escorts*), so its shots go at their player whether
  the traveller is beside them or between and may strike them down. Held for (until 2026-11-29), a bot
  fighting someone on an escort never loosed a thing at them and followed them about until they killed it
  (the owner's session: a Serpent at their heels for seventeen seconds, and again once it came back, a Rogue
  beside them, a Cryomancer standing still, none with a shot; "bots do not know how to act and get stuck when
  a player is escorting"); someone else's traveller is in the way as anyone is. **A shot held is no shot
  had**: a mob of its camp it holds its fire at for someone beside it (a player fighting it there, their
  traveller) is let be once it has had no shot at it for `NoShotMs`, as one across water is, and it goes on
  to the rest of its camp or the next. Held fire counted as a shot, it stood at its camp holding its fire
  for as long as they fought there. A probe of a player taking a traveller out camp to camp in the
  Shogunate, the Citadel and the Wildwood and striking every bot that came near (five minutes each): the
  bots fighting them went three seconds and more with no shot 82 to 94% of the time before, 12 to 39%
  after; the travellers struck down went from 0 to 2 a zone (mobs) to 3 to 21, most by those bots' shots,
  the player in it never fighting back.
- **Its gold is a player's** (*Gold*): a purse, everything it picks up off the ground and every quest it
  hands in in it, **all of it dropped where it falls**, and gone with it when it leaves. One that has
  killed players carries theirs: killing one is worth it.
- **It saves its gold for a hireling** (*Hirelings*; the owner's ask, 2026-12-07: "bots should aim to spend their gold
  on hiring a hirling"), the one thing it spends gold on. Each time it decides what to do next (a quest handed in, a
  stand about its town or a look round the wilds over, an arrival) with the price of one in its purse
  (`Hireling.Price`, 2,000) and fewer than `MostHired` walking with it (six, as many as a player may have: the
  owner's "bots should be allowed to hire up to the same 6 limit as players", 2026-12-07, where it was one, my call),
  each saved up for and hired on its own, it goes to the nearest of its
  town's people, alive and in the town, walking on from a slow mob as it does on its way to a giver; stands by them
  a moment, as it stands by a giver; and hires them (`WorldBots.hireSomeone`, `GameInstance.botHires`: the hire
  judged on the rules a player's is, but a refusal the journal's alone, since no client asked). Someone else if they
  stroll off, can't be got to or the hire isn't had; given up after `HireGiveUpMs` (a minute) or as soon as it no
  longer means to hire (its gold dropped at a death, its town after it, whose people won't work for it), and not
  tried again for `HireAgainMs` (two minutes). Its hireling walks and fights with it as with anyone, falls and comes
  back with it, and goes when it goes. **Its own hireling is nobody in the way**: its blows pass through them
  (`GameInstance.isTeammate`), and held for them, with one always a step or two off, it would hardly have fired.
  **Measured** (2026-12-07, a one-off probe: the Citadel, the Wildwood and the Hollow, forty minutes each, thirty bots):
  eleven to thirteen hires a zone, the first seven to twelve minutes in, a dozen to fifteen bots a zone holding the
  price at some time, one to five walking with a hireling at once; of thirty hires, twenty-two ended with the
  hireling killed by the mobs of the camps their bot cleared (as tough as a player of their look, and never mending
  as their bot does), a median of three and a half minutes after the hire (24 seconds to six and a half minutes),
  and the rest went with their bot or were walking still. Allowed six (the same probe again): eleven to fourteen
  hires a zone, the biggest party a bot had three, and a zone's hirelings at once six at the most and one or one and
  a half on average after the first ten minutes: the gold comes slowly and they fall quickly, so a zone's crowd of
  bots' hirelings stays small (what thirty parties of six would cost a zone's server is unmeasured, and doesn't
  happen).
- **It dies as anyone does**, the death on its tally and its killer's kill, and comes back in its town
  (`worldSpawn`) to go on with what it was about: a bot dies about every eight minutes (2026-11-28, thirty a
  zone in every zone, ten minutes each, a player among them), as one did with ten, most of them hunting.
- **How many**: sixty-six a zone while nobody but them is in it (thirty until 2026-12-12, while a zone was 720
  cells across), **one fewer for every player in it, three at the least** (`Most`, `Fewest`: the zone
  counts everyone with a connection once a second). A copy of a zone has its own.
  - **Ten were first measured from the bots' own places, and that was wrong.** Each bot stood in for
    someone doing quests, and the measure said someone else was on the screen 12.7% of the time and someone
    new came every 53 seconds; the owner met them hardly ever. The bots walk the same ways (the zone's ways
    toward the town) to the same givers and lands, so they meet each other on those ways and nobody else;
    they wait about their town; each one kept away from any camp someone was at, knowing it from across the
    zone, so nobody hunting at one saw a bot come by; and its "someone new" counted only whoever came within
    twenty cells between two looks a second apart from further than thirty (one who walked up was never
    new). Measured from where a player is, the ten were on the screen **4 to 5% of the time, 2% at a camp**.
  - **Measured from a player's place** (`WorldBotsMeetTest`, and the survey that chose thirty: every zone,
    ten minutes each after one to set off): a player of the zone, counted as one (the zone keeps a bot
    fewer), its camp left it by whoever comes up to it, walking out to a land, from camp to camp of it (half a
    minute to a minute at each, where a player fights) and back to a giver out there or to the town, the
    shortest way and as straight as it goes, at a player's pace. On the screen is within twenty cells (a
    window of 1440 by 900 at the camera's widest shows as many cells); someone new, a bot coming onto it who
    wasn't on it in the last half minute.

    | A zone's bots | On the screen | Someone new | Walking | At a camp | By a giver or in the town |
    |---|---|---|---|---|---|
    | ten, as they were | 4.7% | every 76s | 6%, every 27s | 2.1%, every 232s | 36%, every 16s |
    | thirty | **10 to 15%** | **every 13 to 18s** | 13 to 22%, every 6 to 10s | 6.5 to 10%, every 21 to 43s | 54 to 78%, every 6s |
    | thirty, roaming (2026-11-29, three runs of the meet test) | 11.6 to 12.1% | every 17 to 23s | 16 to 18%, every 7 to 9s | 5 to 8%, every 30 to 45s | 33 to 73% |

    Spread over the wilds by ways of their own (*Its ways*), and a fifth of them off exploring at a time,
    they are about as often on a player's screen as they were, met a little less often by a giver or in the
    town, where they crowded before.

    **In zones four times as wide** (2026-12-11, plans/mmo-bigger-world-5-world.md: the same thirty bots in
    sixteen times the ground, nothing of them changed), the same test, two runs: someone on the screen **3.5 to
    3.8%** of the time, someone new **every 53 to 58s**; at a camp 0.8 to 2.1%, every two and a half to twelve
    minutes. The owner's "regularly" was not met, and a bot told to go was a long time going (*They come and
    go*).

    **So they go where the players are, and there are sixty-six** (2026-12-12,
    plans/mmo-bigger-world-6-play.md: the overview's call 5, bots near players before more of them). The
    yardstick is the same player's stand-in in **three zones, twenty minutes each after one to set off**
    (`WorldBotsMeetTest`: the Citadel; one ringed by water, the Archipelago; one closed in by ranges, the
    Hollow), and what is asked of it is someone on the screen between a tenth and a sixth of the time and
    someone new every half minute at the least. Each step measured on the same three (three runs of each
    for thirty, five of sixty, thirteen of sixty-six; a zone's twenty minutes vary by a third either way
    from run to run, by where the player's quests happen to take them):

    | A zone's bots | The Citadel | The Archipelago | The Hollow | The three | Someone new |
    |---|---|---|---|---|---|
    | thirty, going where they always went (as the widening left them) | 3.2% (0.9 to 6.1) | 5.9% (2.7 to 7.9) | 3.8% (3.1 to 5.1) | 4.3% | every 30 to 133s |
    | thirty, going where the players are | 8.0% (6.7 to 10.0) | 11.3% (8.3 to 13.9) | 5.2% (5.0 to 5.6) | 8.2% | every 20 to 33s |
    | sixty, going where the players are | 11.6% (8.9 to 16.7) | 14.0% (10.8 to 20.3) | 9.1% (7.3 to 10.6) | 11.6% | every 10 to 21s |
    | **sixty-six** | **13.5%** (9.5 to 17.8) | **16.0%** (9.4 to 23.1) | **10.6%** (6.4 to 13.9) | **13.4%** (10.6 to 15.5 a run) | **every 9 to 19s** |
    | sixty-six, going where they always went (the rule taken out) | 5.2, 10.5% | 13.0, 4.6% | 10.4, 5.9% | 9.5, 7.0% | every 17 to 52s |

    Forty minutes of each at sixty-six: 14.4%, 18.3% and 13.3%, someone new every 10 to 11 seconds. With
    the rule taken out the bots are a tenth fewer on the screen and come by half as often (someone new
    every 24 to 36 seconds where it is 10 to 13 with it), and half as many of them are near the player (25
    to 27% of the zone's bots within 600 cells of them, where it is 47 to 52%).

    At sixty-six every one of the three is inside the tenth and the sixth on average, and the three together
    an eighth (13.4% over thirteen runs), which is where thirty were in a zone 720 across (11.6 to 12.1%,
    someone new every 17 to 23 seconds, above), and was on the world before this one as it then was: thirty
    on it, measured by the same test the same morning, 17.8%, 18.9% and 12.7%. At sixty the Hollow was a
    point under the tenth. Walking, the player has someone on the
    screen 10 to 36% of the time and someone new every 4 to 10 seconds; at a camp 4 to 14% and someone new
    every quarter minute to a minute (the Hollow none to 9%, and in some runs minutes between); by a giver or
    in the town a third to four fifths. **The zones differ more than the number of bots can mend**: the
    Archipelago's ground is two thirds of the Citadel's and its ways are boardwalks, so its bots are met a
    fifth oftener; the Hollow's two hollows are a long walk apart through one gorge, so fewer of its bots are
    where the player is at any moment (some twenty-three of sixty-six within 600 cells, where the other two
    have thirty-five). Sixty-six is the least that has all three in the band on average; no more than 120
    was the plan's bound. A bot dies about every eight or nine minutes, as it always has (120 to 185 deaths
    in a zone's twenty minutes of sixty-six). A zone with more than a handful of players spread over
    its lands has its bots spread with them, as thin as these would be going where they always went, and
    then it has the players.

    A player hunting each camp a minute and a half to three: 2% of the time and someone new every 165s with
    ten as they were, 7% and every 22s with thirty. **Regularly, not constantly**: a new face every quarter
    minute or so, most of them passing by (half of them for a second or two at the screen's edge), and most
    of the time nobody; more in a town, which everyone passes through. Twenty had 12% and every 25 seconds
    and forty 17% and every 12 (both before the last of the rules above), with forty keeping only three camps
    in ten whole and twenty five in ten; thirty keeps four in ten whole and half their mobs alive.
- **They come and go.** As the world begins they are about it already, as though they had been all along:
  a sixth in its town, a tenth by a giver, more than half out in their quest's land, each somewhere of its
  own between its camps (a land spot, as it wanders a land: stood on the ways out from the town to a camp,
  they began on top of each other), a fifth on their way back from one, every one of them out of every camp's reach (a few tries for each, a quest and a
  place drawn afresh each, the last in its town: with thirty, all of a land's camps too near others for a
  place out of every camp's reach on their ways left a zone one short). After that, while the zone has fewer
  than it is to have, one comes in every five to fifteen seconds (`ArriveEveryMs`, well ahead of thirty
  going at the end of their stays, one every forty seconds or so): through a gate, at its arrival, as
  from the zone across (with a little gold), or in the hub half the time where players come into the world
  (with none; **with players in the zone, by whichever way in is nearest one of them**, *Where players
  are*), safe its two seconds as every arrival is, and off to take a quest. Each stays ten to thirty
  minutes, then goes as it hands a quest in or stops standing about: out through one of the zone's
  gates (walking there and onto its pad, seen to go as a player crossing is) or, in its town, two times in
  five logging out where it stands. Players coming, one goes a second (whichever is due first and not in a
  fight). One stranded where its
  town can't be walked to from (a blink over water) logs out after fifteen seconds.
  **One told to go goes** (`leave`; since 2026-12-12). In a zone 720 cells across a gate was half a minute
  off and every going bot was out within three; four times as wide, walking to the gate nearest as the crow
  flies, through every camp between, and beginning again from its town at every death, four zones of seven
  emptied in 76 to 306 seconds, the Cinderlands not in ten minutes and one of the Necropolis's bots not in
  thirty (plans/mmo-bigger-world-5-world.md). Now:
  - **by the gate nearest by the walk** (`nearestExit`: each gate's own table of ways says how long the way
    to it is on foot, a step across the screen two, `WorldWays.walk`; the tables are asked for as the zone's
    bots begin, where each was made as the first bot went out by it), which in a zone of islands, of a ring
    round a lake or of an arm wound twice round is often not the nearest as the crow flies;
  - **hurt, it mends first**, out of the camps' reach, as it would before anything else;
  - **by places of its own clear of the camps**, as it goes anywhere far (*Its ways*), fighting only a quick
    mob after it and walking on from the rest;
  - **struck down on the way, it is gone**: logged out, as a player who was leaving anyway doesn't come back
    to walk it again, its gold on the ground where it fell;
  - **still about it four minutes on, it logs out where it stands** (`LeaveGiveUpMs`), whatever it is about:
    a way it can't find, its town after it, a quick mob after it across water that neither can reach the
    other over (which is what the one that was thirty minutes going was at).

  **Measured** (`WorldBotsZonesTest`: every zone, sixty-six players coming in at once and sixty-three bots
  told to go, one a second, wherever each stands; two runs): every one gone 81 to 210 seconds after the
  test's four minutes in every zone (four minutes at the most from being told), 37 to 60 of them out by a
  gate, none to five logging out in the town, **2 to 26 struck down on the way** (the Tundra, the
  Cinderlands and the Hollow the most, twenty and more: told in the middle of a hunt, a bot is a minute or
  two's walk from a gate through country where one of them dies every eight minutes whatever it is doing)
  and none to two giving the way up. The suite holds that every one of them goes, and most by a gate or in the town.
- **Five chests' guards in a zone are no more in their way than the one was**: the bots keep clear of camps by
  a list that leaves the chests' guards out (`begin`: `!c.guard`), and with five packs in a zone 720 cells
  across they walked into them (plans/mmo-bigger-world-3-server.md). In zones four times as wide, five packs
  are a third as thick on the ground as the one was, and the yardstick counts it: sixty-six bots spend
  **0.00 to 0.27% of their time within fourteen cells of a standing chest** (where its guards set upon
  whoever comes; 0.05% on average over fourteen runs of the three zones), where thirty on the world before,
  with its one chest, spent 0.01 to 0.19%. So the list is left as it is.
- **Its ways** (`WorldWays`): from every cell of the zone's ground, the step toward its town, found once as
  its bots are first run (breadth first over the whole ground, a byte a cell, 640KB a zone; 9MB for a zone
  of 2,960, and each gate's as much); a way between
  two cells is the two ways toward the town until they meet. **A table is never made on the mobs' clock**
  (since 2026-12-11): it is one walk over all the zone's ground, 14ms for a zone 800 cells a side and 0.22s
  for one of 3,200 that can all be walked (the Citadel laid 4 by 4 and joined), on a clock due every 10ms that
  runs every mob, townsperson, hireling and bot of the zone. Each is asked of a thread of the process's own
  (`world-ways`, one, so zones opened together have theirs made in turn) and looked for at each tick: a
  zone's bots are about it from the tick that finds its town's made (a quarter of a second after it opens,
  where they were there at its first tick), and a bot going out by a gate whose table isn't made yet goes
  by the tables there are, or its own short search, as it does where a table has no way. Between the town and anywhere that is the
  shortest there is; out in open country it goes round by the town, so a gate a bot goes out by gets a
  table of its own (its arrival the source, made as the first goes out by it), a long way takes the shortest
  of the tables made, and a way of a hundred cells or less is the towns' A* box's (`TownWays`, 129 cells
  across, put round both ends, its scratch the clock's), as is every step in a fight. **A way further than
  a hundred cells (to a giver, a camp, a spot of its land, a place to see) goes by places of its own**
  (`pickVia`): one 45 to 85 cells on toward the goal and up to nearly half that to one side, on open ground
  past every camp's reach, a leg the box's, then the next from there while the goal is still that far
  (one the box finds no way to, across water or round a ridge, given up for the goal itself, never by the
  ways home, which go round by the town; and one it gets no nearer given up too). By the zone's ways every
  bot between two places far apart went round by the ways toward the town, and they walked the same few
  tracks on top of each other. It walks straight at a cell of its way, the furthest of the next ten the
  straight way to is open, until it is there (or that way shuts), finds its way again when it is moved off
  it, and gives up a goal it has got no further along its way to in twelve seconds (its way found again
  every three). **Measured** (`WorldBotsRoamTest`, *As a player reacts*, its other half): out in the wilds
  a bot had another within twelve cells 19 to 24% of the time and spent 45 to 46% of it on blocks five
  or more of them walked, and in five minutes they stood on 56 to 57% of the wilds' blocks; now 7 to 8%,
  17 to 22%, and 74 to 76%. The lobbies' bots'
  searches (`BotPaths`) have scratch arrays the world's size: 18MB a zone.
- **Where it runs**: on the zone's mobs' clock (`Mobs.tickMobs` calls `onMobsClock`, after the mobs, the
  towns' people and the travellers), so it reads the camps and who their mobs are after on the thread that
  changes them. It journals a line as each comes and goes, and any error it caught and carried on from.
  **A zone has them on a server whose main turns them on** (`WorldBots.enabled`: `ServerMain` and
  `MatchServerMain` set it unless told `GRIDGAME_WORLD_BOTS=off`), and only a zone with camps
  (`MatchLauncher.openWorld`): a building's inside and a lobby's match have none, and so does every
  server a test makes unless the test says so, the world bench (which opens no zone by the launcher) and
  the load test (`ops/kubernetes/loadtest.sh`, unless `--world-bots`).
- **What it costs a zone's server is nothing that shows**: the Citadel, the Wildwood and the Metropolis
  each played five minutes on a clock of the test's own (2026-11-28, the M4, warm, three times by turns)
  took 145 to 165ms of real time without bots, 435 to 565ms with ten and 760 to 865ms with thirty (once
  1,100), the bots, the camps they wake and the fights they have together: with thirty, two and a third
  milliseconds of a core every second of the zone's, a quarter of a percent (ten were a tenth). What they
  cost whoever is in sight of them is what as many players walking and fighting would.
  **In zones four times as wide, with a player in them and sixty-six bots going where they are**
  (2026-12-12, `WorldBotsMeetTest.whatAZonesBotsCostItsServer`: the same three zones, five minutes each with
  the yardstick's player out questing, after a minute to set off, none, thirty and sixty-six bots by turns,
  three rounds after one to warm up, the M4): the zone's clocks took 1.05 to 1.20 s of real time with no bots
  (the Metropolis 1.58 to 1.65: its 929 camps), 2.17 to 2.43 s with thirty (the Metropolis 3.05 to 3.19) and
  **3.35 to 3.91 s with sixty-six** (the Metropolis 4.02 to 4.27). So the bots cost a zone **0.8 to 0.9% of a
  core** at sixty-six and 0.4 to 0.5% at thirty: three times what thirty cost in a zone 720 cells across, by
  the camps they wake over sixteen times the ground and the fights they have, which is a hundredth of a core
  a zone; fourteen zones, an eighth of one. A bot costs about what it did (0.013% of a core each, against
  0.008%). Nothing else of a zone's server changes for them: the zone keeps one fewer for every player, so a
  zone with players in it costs no more in bots, and a full one has three.
- **Their hirelings**: a bot hires up to six (*It saves its gold for a hireling*), and at sixty-six a zone
  has **none to two walking with its bots on average, five at the most at once** (the yardstick's twenty
  minutes, and forty: the first hired seven to twelve minutes in, most killed by the camps their bot clears
  within minutes, as with thirty), not the four hundred that sixty-six parties of six would be.

## Told only what is near

A match tells every player everything that happens in it: what that costs grows with the square of
its players, and a world of hundreds was past what one server sends (*How many it holds*). The
world tells each player what happens **in sight of them** and nothing of the rest
(`GameInstance.tellOnlyWhoIsNear`, which `MatchLauncher.openWorld` sets; server/game `Nearby`).

- **Sight is cells** (`common/model/Sight`). The world is cut into sight cells, nine units a side,
  along the screen's axes, not the map's: the view is isometric, so what a window shows is a
  rectangle in `x - y` and `x + y` and a diamond on the map, and cells square to the map would have
  to cover that diamond's corners, half again as much ground as anyone sees and every packet about
  it. A player is told of the cells within six (`Sight.Reach`) of the one the server has them in,
  which holds until they are two units past its edge (`Sight.settle`: walking up and down an edge
  isn't a strip of the world sent at every turn). So two players within 52 units of each other along
  both axes (`Sight.Certain`) are always told of each other, and none more than 64 apart ever: a
  1440p window's widest view is 40 by 45 from its middle.
- **A bigger window is drawn closer in.** In the world a window shows no further than
  `Sight.Certain` less a figure's width from its middle (`Sight.zoomToFit`, in `GLGameRenderer`):
  one wider or taller than that is zoomed in until it fits, or its edges would show ground where
  someone stands and nobody is drawn. A 1080p or 1440p window is as it is in a match; 2560x1600 is
  109%, an ultrawide 3440x1440 117%, a 4K one at 100% scaling 147%.
- **Who someone is comes with the pets that follow them** (*Pets*): wherever the pass introduces a player with any,
  a GOLD PETS goes after their join and state, and again with their join now and then; nothing for anyone with none.
- **Everything said waits for the tick's end, and is decided in one place, in one order.** A
  broadcast is kept with where it happened (`Nearby.tell`: an update where its player is, a shot's
  packets where the shot is, an item, trap or fence where it lies, a kill where the victim fell, chat
  where its speaker stands), and as the projectile tick ends `Nearby.pass` gives each to whoever is
  in sight of it, by UDP into their datagram of the tick and by TCP a frame each, in the order said.
  What has no place (a match's clock) still goes to everyone. Doing it in one place and one order is
  what keeps a player's picture whole: what comes into their sight is read off the world and sent
  before anything said since is, so nothing is told of a thing they were never shown, and nothing
  shown is missed going. (A TCP packet no longer overtakes the tick's datagram here; a kill still
  says where the victim fell.)
- **Decided on the tick's thread, handed out on the sockets'** (plans/mmo-scale-2-relays.md, *The
  cut*; built 2026-11-22). The pass is cut in two. The world's half, on the tick's thread, reads
  the world (who stands where, what lies there, who each player is and how), makes every packet,
  numbered in the order it always was, and writes what each of its steps says, in that order, on the
  tick's tape (`Tape`): a listener turned into another cell, or gone; a packet to one player; who and
  how someone is, to whoever their step brought them into sight of; that they went out of sight;
  something said in a cell. The listeners' halves (`Listeners`), one for each of the server's UDP
  sockets with the players that socket sends to, each play the whole tape on that socket's own
  thread: which of their players hear each entry, kept for their datagram or written by TCP, then
  signed and sent. A half looks only in the cells round an entry that have any of its own players
  (a bit a cell, kept as they turn): with a quarter of the listeners each, most of the 169 round
  anything are empty in a fight spread out. So the tick's thread does none of the work that grows with how many hear each
  thing, which was two thirds of it (*How many it holds*). Every player is sent byte for byte what
  one pass on the tick's thread sent them: a join, a state or a going is still made only when
  someone is to be told it (the world keeps its own table of who listens where, to know), and a half
  numbers nothing. A half plays the tapes in the order written, a tick's never before the one before
  it, and a tape is written again only once every half has played it, so the next tick may begin
  while a half still hands out the last. A half more than eight ticks behind (`Listeners.MaxBehind`:
  its thread isn't keeping up) plays a tick keeping only its players' cells and what goes by TCP,
  and drops that tick's datagrams, counted, as a socket's backlog drops them: what goes by datagram
  is mended within moments. `GRIDGAME_HAND_OUT=beside` plays each half on a thread beside its
  socket's (measured within a step of the sockets' own everywhere, the sockets' a fifth more in a
  crowd: *How many it holds*), and `tick` on the tick's thread, as before.
- **Nothing is kept of what any player knows.** Who is told what is worked out from where each
  stands, by a rule the client keeps to as well (below): there is no list a player of who they have
  been shown. What the pass does each tick:
  1. finds everyone's sight cell, and the cell it has each connected player in;
  2. tells a player whose cell changed which it is now (GAME_EVENT `SIGHT`, by TCP), then what
     that brought into sight: who stands there (who they are and how: a join and their state) and
     the items, traps and fences lying there (by TCP);
  3. makes a player who stepped into another cell known to whoever is in sight of them now and
     wasn't (the same join and state), and tells whoever no longer is that they are out of sight
     (GAME_EVENT `OUT_OF_SIGHT`);
  4. says everyone again to whoever is in sight, every 2.5s (`Sight.SayAgainMs`): how they are, and
     every other time who they are;
  5. hands out what was said since the last tick.
- **Who someone is, how they are and that they have gone go by datagram, and may be lost**: that is
  what 4 is for, and it is also all that tells of someone standing still, or dead (whose client
  says nothing). Only an arrival's first sight of the world comes by TCP, whole. By TCP a respawn
  into a crowd was two frames and two signatures a bystander.
- **A kill and a respawn go by TCP to whom they concern** — the victim and the killer, the one
  brought back, wherever they are — **and with the datagram to everyone else who saw**. A match
  tells everyone both by TCP (design/networking.md, *Position authority*); here a death in a crowd
  was a frame to each of hundreds, most of what the world sent that way. A bystander who loses the
  datagram hears the dead said again, dead, within 2.5s. A trap's owner is told of it wherever
  they are (their client counts their traps), and whoever picked an item up that they did.
- **Word of a player goes where the player is as the tick ends**, not where each update says they
  were: their steps, their state and their leaving all go to whoever is in sight of the cell the
  pass has just found them in (a leaver's, the last it found them in), who are exactly who it has
  made them known to. Sent by its own place, a step into someone's sight and out again within one
  tick left them standing on that screen with nobody to say they had gone.
- **A join there carries the player's kills and deaths** (`PlayerJoinPacket.inWorld`, where its
  timestamp goes): nobody hears every kill, so no client could count them as a match's do.

### The client's side

`client/game/InSight`. The server's first `SIGHT` is what makes a world told by range of it
(`toldByRange`); until then, and in every match, nothing below happens.

- **`players` is who is in sight**, so everything that draws or counts players is unchanged.
  Someone who goes out of sight is kept apart (512 at most, the longest unheard-of going first), so
  the kill feed still names them and they are themselves when they come back.
- **Out of sight** is: our own cell moved and no longer reaches where we last heard they were
  (worked out here, by the server's rule: it says nothing); the server said they stepped out
  (`OUT_OF_SIGHT`, unless we have newer word of them); or nothing was heard of them for 6s
  (`Sight.SilentMs`: two sayings lost, and a second).
- **Back in sight** is the first newer word of them: a join (which there says who someone is, again
  and again, and changes nothing else about a player we have), an update, or a step.
- **What lies out of sight is forgotten as our cell moves**: items, traps (never our own) and the
  fences put up there, each put back to what stood before (`WorldState.handleTileUpdate` notes it).
  Nothing more would be said of any of it, its going included; walked back to, it is sent again.
- **A leaver is gone and forgotten**, and nothing older than their leaving is taken after it
  (in a match they are kept for the scoreboard).

### A step is eleven bytes

Told by range, two thousand players still cost 1.8 Gbit/s and more datagrams than one thread
sends, nearly all of it steps and the per-tick position of every shot. So in the world:

- **A plain step is told as a step** (`PLAYER_STEP`, `PlayerStepPacket`; `Nearby.stepOrState`):
  eleven bytes in the tick's datagram for an update's 64 — its number, the player's alias and where
  they are. The alias is the short number the world has for a player while they are in it
  (`Nearby.aliasOf`), which every whole update about them carries (PLAYER_UPDATE [33-36]). An
  update goes as a step only if nothing about the player but their place differs from their last
  whole update told, and nothing is on them at all: an effect's flag is a lease each whole update
  renews (a shield, a gem, a phase), or comes with how long it has left. Every eighth in a row goes
  whole all the same, so whoever lost the datagram with their state has it within a few steps. A
  client drops a step it can't place (an alias it hasn't been told the owner of), and a step about
  someone it has met and lost sight of brings them back.
- **A shot flying straight is told every third tick** (`ProjectileEffects.MoveToldEvery`), not
  every one. Every client flies a projectile on from its last word at its own speed
  (client/game/CLAUDE.md, *Flown between the server's ticks*), no more than four ticks past it, so
  the ticks between said nothing it didn't know: drawn frame for frame as when told every tick
  (`ProjectileFlightTest`). A turn (a bounce, a boomerang's way back) is told the tick it comes,
  and its end always. The price: with one of those lost, six ticks pass without word, and the shot
  waits out two of them before going on (60ms, on a network that loses datagrams).
- **With too much waiting on the socket, datagrams are dropped** (`Outbox`, 32MB:
  `gridgame.packets.dropped` `udp_backlog`), in a match as in the world. Kept, a server saying more
  than its UDP thread sends grew its backlog until it had no memory left, every update seconds old
  by then; dropped, it is a lossy network, and what is lost is said again within moments.

## How many it holds

```bash
OTEL_SDK_DISABLED=true bazel run //src/test/scala/com/gridgame/server:world_bench -- --spread=world --players=2000,2500,3000
OTEL_SDK_DISABLED=true bazel run //src/test/scala/com/gridgame/server:world_bench -- --spread=density:100 --find
ops/kubernetes/worldbench.sh /tmp/wb --pin=4-7 -- --spread=world --find     # the same in Linux (ops/kubernetes/CLAUDE.md)
```

The world bench (src/test/CLAUDE.md) plays a zone of the Realm with that many in it (the hub's, or
`--map=`. **Until 2026-12-11 its default was the world's whole map**, `the_realm.json`, which went that
day (*The world*): every number below said to be "over the whole Realm", and the `spread` scenario's
(`--spread=world`: then every region's spawn points across fourteen regions, now the one zone's region's),
was measured on that map and has no map to be measured on again; a zone's own numbers are *A zone's seats*
and after): a real `GameInstance` on
its own clocks, every player walking (three in ten standing still, saying where they are twice a
second), firing their primary twice a second and beating once a second, through the match's own
handler and validator; everything sent through the real `Outbox` down the server's own UDP sockets
(`--udp-threads`, as many as it binds: design/networking.md, *Several sockets, a thread each*) on
loopback to sockets of the players', and TCP down a channel a player. It is a harder world than
players make: every one fights all the time and is dead within seconds. Its players' packets reach
the match one of two ways: handed to it by a thread of the bench's (`--inbound=direct`, the
default), which leaves out their way in, or (`--inbound=udp`) as signed datagrams through the
server's real `UdpHandler`s on the UDP threads (the session, the address, the signature, the rate
limit, the replay window), as a client's come.

**A stage holds** (the yardstick: `plans/mmo-scale-0-overview.md`) if, over its 20s after 8s to
settle, under 0.1% of datagrams were dropped (the server's, at its socket's backlog; with
`--inbound=udp` the players' too, on their way in); the tick took under 15ms on average and its
99th percentile was no more than 5ms later than the latest an idle 30ms timer of the bench's own
beside it ran in the same window (what that timer is late by is the machine's: a Mac coalesces
timers by up to 10ms, more or less from one minute to the next, and Docker's VM ran the tick a few
ms behind it at any load); no one thread of the server (the tick's, each UDP thread, a TCP loop,
the match's other clocks) used over 0.70 of a core; and collecting garbage took
under 5% of the time. Otherwise it is **full**, and the bench says what filled. `--find` adds 500
players a stage until one is full, then halves in on the edge, and says the last that held.

| Scenario | `--spread=` | What it answers |
|---|---|---|
| `spread` | `world` | the Realm as players spread over it: every region's spawn points, so twice the players are twice as many in sight of each and what is sent grows with the square |
| `brawl` | `density:100` | players a server holds at a fixed, heavy fight: spread evenly over a square round the hub sized, by the sight cells' own rule over its open ground, for about a hundred in sight of each however many there are (the dead put back where they belong) |
| `crowd` | `hub` | everyone in the hub: how big one fight gets |

**What the client holds of a zone, 2026-12-11** (plans/mmo-bigger-world-2-client.md: the client made
ready for a zone four times as wide, before any is made). Measured on the Citadel laid 4 by 4
(`scripts/tile_zone.py citadel 4`: 3,200 cells a side, 10.24 million cells, a little bigger than a zone of
2,960 will be), the build before against this one:

| | before | now |
|---|---|---|
| A zone ready to draw, of the heap | 205 MB (20 bytes a cell) | **102 MB** (9.9: the map's tiles 4, its terrain's tables 5, the Tab map's picture 0.6 and what a big array wastes of the heap's regions); 63.6 MB for one of 2,400, where the picture is two cells a texel as a real zone's will be (11.0 a cell: 97 MB at 2,960) |
| Loaded and made ready | 0.89 s; 1.5 s the first a JVM makes | **0.43 to 0.48 s**; 1.0 s the first |
| The heap at its most while it is made | 223 to 270 MB over where it began | 176 to 184 |
| Two zones in hand (one drawn, the one across the nearest gate ready beside it) | 410 MB live, 494 at the most | **217 MB** live in the renderer (`render_bench --ahead=`); 209 live and 284 at the most in the probe |
| A frame's build there against today's Citadel | the same | the same (2.36 to 2.52 ms against 2.48 to 2.60, the pairs alternated on a machine then running slow; 1.49 against 1.45 an hour before), and as much allocated (4.6 KB) |
| Graphics memory there against today's Citadel | 334 MB against 216 | 219 MB against 216; the process 1,031 MB against 850 (958 against 852 with the heap kept as the client keeps it), where it was 1,309 against 857 |

How each was come by is in client/render/CLAUDE.md (*A map's tables are made by whoever loads it*, *The
zone's map Tab holds up*), and what the client keeps in hand ahead of a gate in *Crossing*. The client's heap
is capped at 768 MB (client/CLAUDE.md, *JVM heap*). **Frames on today's world are what they were** before
any of it (the live bench standing, through a gate and in and out of a building, against the build of
2026-12-10: the same within what two runs of one build differ by; at 1080 lines 60 a second and one to
seven late a minute in each).

**...and on the real zones as made, 2026-12-12** (plans/mmo-bigger-world-6-play.md, its second half): in the wide
Citadel's town on the render bench, with the heap as the client keeps it, 102.7 MB of heap live (the Citadel 800
across: 22.6 to 27.6), 194.7 with the Dunes held ready beside it as near a gate, and 285 at the most while one is
being made ready, of the client's 768; a frame built as quickly as in the Citadel 800 across (1.13 ms against
1.16 to 1.19); the process 949 MB, and 1,148 with the two zones (844 to 890), of which the window's own surfaces
are 205 MB at 4480x2404 and graphics 224 (client/CLAUDE.md, *What a client takes in the MMO's world*). **A
world's first frame** is 2.2 to 2.4 ms to build through a gate and 1.0 to 3.1 out of a door, where it was 13.5 to
19.3 and 10.4 to 11.8 in these zones and 7.4 to 11.4 and 6.6 to 9.3 in the world before (client/render/CLAUDE.md,
*A world's first frame*). **The live bench in each of the fourteen zones** (`GRIDGAME_ENTRY_ZONE=<zone>` on
the server: from its town, five minutes hunting and four through its nearest gate and on, 1080 lines, High, the
world's sixty-six bots a zone in it): 60.0 frames a second in all 28 runs, 0.2 to 2.6 late a minute (the world
before was 1 to 7 at the same lines), a frame built in 0.65 to 0.95 ms, the longest 3.4 to 10.9 ms (a
collection, a projectile's look drawn the first time, the pets' sheet); 23 crossings, each first frame 1.4 to
4.3 ms and none missing a refresh; a shot of ours answered in 13 to 20 ms at the median and 27 to 31 at the 90th
percentile; nowhere the autopilot stood stuck (every run's line in plans/mmo-bigger-world-progress.md, row 6b).

**A zone four times as wide on its server, 2026-12-11** (plans/mmo-bigger-world-3-server.md: the zone's
server made ready for a zone of 2,960 cells a side, before any is made). Measured on the Citadel laid 4 by 4
(`scripts/tile_zone.py citadel 4`: 3,200 a side, 640 camps of 2,480 mobs where today's has 40 of 155, 192
spots for a chest), each number back to back with today's Citadel on the same build: the M4 itself (macOS, not
Docker's Linux as *A zone's seats* below, so its numbers are not that table's), four UDP threads, the players'
packets handed in, Docker's VM of another session's running beside it.

| The world bench (`--find`: the last stage that held, and what filled the next) | today's Citadel | the Citadel four times as wide |
|---|---|---|
| `crowd` (everyone in the hub) | 1,000 (573 in sight of each); 1,050 drops datagrams | 1,000 (616); 1,050 drops datagrams |
| `spread` (the region's spawn points) | 700 (355); 750 drops 0.1% | 750 (400); 800 drops 0.2% |
| `brawl` (a hundred in sight of each) | 3,500 (a UDP thread at 0.68 of a core); held twice more of three at 3,500, full once at 0.74 | 3,250; 3,500 full three times of three, a UDP thread at 0.71 to 0.74 |
| The tick at 600 in `crowd`, `spread`; at 3,000 in `brawl` | 0.58, 0.64 ms; 2.36 ms | 0.64, 0.65 ms; 2.50 ms |
| The mobs' clock at 3,000 and 5,000 in `brawl`, of a core | 0.05, 0.12 | 0.05, 0.12 |

- **A zone holds what today's holds**: the same in a crowd, within a stage of the search either way spread
  over its town or evenly, each filled by the same thing (datagrams dropped at the sockets, or a UDP thread
  past 0.70 of a core). Its tick is 5 to 10% longer in a fight of thousands (a twentieth of a millisecond at
  a zone's seats), which is what lies on its ground: everything lying in the zone is looked through for
  whoever walks into a new sight cell (`Nearby.lyingOnTheGround`: 640 items where there were 40), not yet by
  place.
- **Before it was made ready** (the build before, the same bench): the tick was 0.4 to 0.5 ms longer on the
  wide zone at every stage (1.01 ms against 0.60 at 600 in a crowd, 2.92 against 2.40 at 3,000 in a brawl)
  and the mobs' clock half as busy again (0.17 of a core against 0.11 at 5,000): its 2,500 mobs, asleep,
  walked five times a tick, and every player measured against every one of its 640 camps a look (*Mobs*:
  asleep, a camp's mobs are out of what the ticks walk; the look asks each player only the camps near them).
- **A zone with nobody in it, and with one player out in its wilds** (nine camps awake round them), what its
  clocks use of a core (the tick's, the players', the mobs'; no bots):

  | | today's Citadel | four times as wide |
  |---|---|---|
  | nobody, before | 1.33% | 8.0% (its tick 2.1 ms of every 30) |
  | nobody, now | 0.62% | 0.66% |
  | one player in its wilds, before | 1.45% | 7.6% |
  | one player in its wilds, now | 1.08% | 1.17% |

  **Of the 0.6%, 0.4% is three timers waking** (every 10, 30 and 200 ms): a thread of the JVM that wakes on
  a timer to do nothing costs 28 to 30 microseconds a time on this Mac (measured: 0.30% of a core at 10 ms),
  whatever the zone. So an empty zone is not under a tenth of a percent of a core, which the plan asked, and
  won't be while its clocks tick at those rates with nobody there: what is left to save is the waking, not
  the work (its clocks slowed while nobody is in it; not built).
- **With its own thirty bots and nobody else**: 6.3% of a core (85 camps awake) against today's zone's 3.9%
  (34 of its 41 awake): the same bots over sixteen times the ground wake two and a half times the camps.
- **A zone opens** (its map read, its mobs, chests and people stood, its first items laid, its clocks begun)
  in 0.30 s the first a JVM opens and 0.12 s after; today's in 0.17 s and 0.05 s. A table of its ways
  (`WorldWays`) is 0.12 s where all of it can be walked (the Citadel 4 by 4 joined, 5.07 million cells
  reached), made off the mobs' clock (*Bots*).
- **Its heap** (the JVM's own, G1, a heap of 1 GiB): 84 MB after a collection with 300 of the bench's
  players and 88 to 95 MB with 600, against today's 37 MB and 37 to 65 MB: 39 MB of it the map's tiles (four
  bytes a cell; a byte a cell would be 10 MB, not done: no pod needs it), the rest its 2,500 mobs and its
  sight cells. With its own bots, a table of its ways for its town and one for each gate they have gone out
  by, 10 MB each (five at the most in the Citadel). So a zone's pod is as it was (one zone, a heap of 1 GiB:
  ops/kubernetes/CLAUDE.md, *The zone servers*), and what must change is a pod of five zones (the local
  cluster's), 512 MB of heap for five such zones and their tables: 2 GiB a pod now.

**The world as made four times as wide, 2026-12-12** (plans/mmo-bigger-world-6-play.md: the zones made again at
2,880 cells, row 5, measured on their server). The Citadel as made (2,960 cells a side with its apron, 718 camps of
2,652 mobs, a chest in each of five lands, 300 items a batch on its ground) against the Citadel of the world before
(800 a side, 41 camps), by turns, each `--find`'s last stage held: the M4 (macOS), four UDP threads, the players'
packets handed in, as row 3's block above; Docker's VM of another session's beside it.

| The world bench (`--find`) | the Citadel before | the Citadel as made |
|---|---|---|
| `crowd` (everyone in its town) | 1,000 (600 in sight of each, 2.29 cores); 1,050 drops 0.9% | 1,000 (597, 2.29 cores); 1,050 drops 1.1% |
| `spread` (its town's spawn points) | 750 (360 in sight of each, 1.35 cores), and 750 again (400); 800 drops 0.4 to 0.8% | 600 (319, 1.13 cores), and 850 the second time (480, 1.76 cores); the next stage drops 0.2 to 0.3% |
| `brawl` (a hundred in sight of each) | 3,400 (2.98 cores); 3,500 a UDP thread at 0.70 | 3,250 (2.86 cores); 3,400 three UDP threads at 0.71 to 0.73 |
| The heap after a collection at 600 in `spread` (`-Xmx1g`, G1) | 53 to 55 MB | 108 to 113 MB |

- **A zone as made holds what the zone before held**: the same crowd, filled the same way (datagrams dropped at the
  sockets), a brawl within a stage of the search (a UDP thread past 0.70 of a core on both, as row 3's tiled zone),
  and a spread over its town's spawn points the same within the edge's own swing (the new zone's 600 and 850 in two
  runs, the old's 750 twice: near the edge a stage's drops come and go, ±100 a run, as below).
- **Its heap is twice the old zone's**: its tiles (35 MB, four bytes a cell), its 2,652 mobs and its 600 items lying.
  **With its own bots** it holds a table of its ways for its town and one for each gate, all of them asked for as the
  bots begin (*Bots*, *They come and go*), 8.8 MB each: 44 MB in the Citadel's four gates and its town, so about
  155 MB with 600 players in it. **A zone's pod is as it was** (one zone, a heap of 1 GiB:
  ops/kubernetes/CLAUDE.md, *The zone servers*), and the local cluster's pod of five zones at 2 GiB (row 3's) has room
  for five such zones and their bots' tables (780 MB).
- **What a zone seats stays 600** (`ZoneDirector.Seats`): its seats are of its town's crowd and spread, measured in
  Linux below, and its town is the size it always was (the crowd here the same to the player, the spread within its swing).
  What a zone four times as wide could hold of players spread over all of it, which is where they now are most of
  the time, is more than its seats by far (a brawl's 3,250 are spread at a hundred in sight of each), and was not
  what limits it.
- **Its bots cost 0.8 to 0.9% of a core a zone** at sixty-six (*Bots*, *What it costs*), a hundredth of what a
  zone's seats cost at 600.
- **The load test from real clients (`ops/kubernetes/loadtest.sh --mmo --cross`) was not run on the zones as made**:
  Docker's VM on this machine had no memory for three zone servers of wide zones beside another session's cluster
  (plans/mmo-bigger-world-progress.md, *Row 6a*). Its numbers below are the zones of 2026-11-22 to 2026-11-26.

**A zone's seats, 2026-11-22** (plan 3's phase 2: *Cut into zones*). What one zone server holds of a
zone: the world bench playing the zone's own map (`--map=realm/<zone>.json`), its `crowd` everyone in
its region, its `spread` over its region's spawn points, its `brawl` evenly round its region's middle
(past what a hundred in sight of each can be had on a zone's ground, about 1,300 players, the whole
zone evenly, so more in sight); `--find`'s last stage held, Linux in Docker's VM pinned to four CPUs,
four UDP threads, the hand-out on the sockets' threads, each a JVM of its own from a first stage well
below the edge (250 players, 500 in `brawl`), the kind cluster paused. The Citadel's zone, the hub's,
and the Tundra's, for the large maps' (every other region is about its size and shape):

| Zone | Players' packets | `crowd` (in sight) | `spread` (in sight) | `brawl` (in sight) | What fills |
|---|---|---|---|---|---|
| The Citadel's | by UDP | 1,350 (1,075) | 1,100 (775) | 4,500 (355) | the way in (0.2-0.4% lost), and a crowd's datagrams dropped |
| The Citadel's | handed in | 1,000 (673) | 900 (589) | 5,500 (439) | datagrams dropped (0.1-0.7%) |
| The Tundra's | by UDP | 1,000 (661) | 1,000 (708) | 4,500 (328) | datagrams dropped (7-9%); in `brawl` the way in |
| The Tundra's | handed in | 1,100 (750) | 1,100 (827) | 5,500 (396) | datagrams dropped (0.4-1.2%) |

- **In a zone nearly everyone is in sight of nearly everyone.** A region is a few screens across and
  its zone not many more, so a zone's `spread` is a crowd: 1,000 players over the Tundra's spawn points
  are 708 in sight of each, where 1,000 over the whole Realm's were 27. A zone server holds a zone's
  crowd where it held the Realm's (1,000-1,350 here, 1,000-1,250 there: *Handed out off the tick*),
  filling the same ways: a crowd's bursts of datagrams dropped at the sockets, or the players' lost on
  the way in. Near that edge the drops come and go, ±100 a run, which is why the Citadel held more by
  UDP than handed in and the Tundra less.
- **Spread evenly over a whole zone**, 4,500 (by UDP) to 5,500 (handed in), 330-440 in sight of each,
  1.7-2.7 cores, 6-9 Gbit/s: what fills is the way in, or datagrams dropped.
- **The zones measured were 300 to 330 cells a side; since 2026-11-23 they were 480 to 510, and since
  2026-11-26 they are 720 to 750, each a shape of its own** (*The world*: wilds four times as wide,
  then half as wide again, with 1.7 times the camps in them: nothing here has been measured on them). `crowd` and `spread` are of a zone's region, which is the size
  it was (the Citadel's and the Acropolis's a fifth wider), so those rows and the seats taken from
  them stand. Spread evenly over a whole zone, the same players have two and a half times the ground
  and so about two fifths as many in sight of each: that row would be higher now, and hasn't been
  measured again.
- **A zone seats 600** (`ZoneDirector.Seats`, every zone the same): three fifths of the lower of the
  two zones' `spread` and `crowd` by UDP (the deployable case: the players' packets come by UDP, and a
  node's own `rmem_max`), the Tundra's 1,000 (the Citadel held 1,100). The two fifths kept back are for
  a cloud's cores, slower than the M4's the bench ran on; for its network, since a zone's crowd of a
  thousand sends over two gigabits a second; and for the edge moving ±100 between runs. At 600 a
  zone's crowd is about 330 in sight of each, half a core, 0.8 Gbit/s, 1.3 Mbit/s a player
  (the stages at 500 and 750). The seats are a copy's (*Copies of a zone*): held at the door and at every
  gate, which go to a copy with a seat, or one opened, and refuse only when no copy has one and no zone
  server has room for another (*Crossing*), and carried to the copy's server with "open" (its lobby's seats
  there). `GRIDGAME_ZONE_SEATS` on the central server changes them.
- **Nine zones seated 5,400 together** before copies (phase 4: the world's lobby's seats then), which was
  not a measurement of nine at once: what each holds is measured on its own, and what zones on servers of
  their own cost each other is below (*The world: nine zones on servers of their own*). With copies a zone
  seats 600 a copy, as many copies as the zone servers have room for (*The world with copies*, below). A
  server started alone plays every zone and copy on the zone server inside it, one process: what nine
  zones at once hold on one machine hasn't been measured.

**The world: nine zones on servers of their own, 2026-11-22** (plan 3's phase 4: on Kubernetes a zone
server a pod, ops/kubernetes/CLAUDE.md, *The zone servers*). **Before copies the world held 5,400: nine zones
of 600 seats, a sum of measured parts**: what one zone server holds of a zone (*A zone's seats*, above), times
the zones, on the strength of zones on servers of their own costing each other next to nothing, which is
what this machine can show. Nine zone servers at their seats need nine servers' worth of four cores and
~0.8 Gbit/s each, which this laptop hasn't; no rented hardware was used (the owner's call,
plans/mmo-scale-0-overview.md, *Decisions*, 6), so the total is an estimate built from measurements, not
a measurement. Three zones at once, each on a server of its own on CPUs of its own in Docker's VM:

- **Real clients** (`loadtest.sh --zone-servers=3 -- --in=citadel,wildwood,colony`: 100 players in each
  of the Citadel, the Wildwood and the Colony, against 100 in one of them alone, alternated twice; the
  machine held steady by a busy loop on a CPU none of them used, since an idle VM runs every vCPU two to
  three times slower: ops/kubernetes/CLAUDE.md, *Zones on servers of their own*): a zone with two busy
  neighbours cost its server 0.062-0.070 of a core against 0.056-0.062 alone, its tick 0.20ms against
  0.12-0.14ms (of 30), its ticks' 99th percentile ≤4-9ms late against ≤3-4ms, round trips p99 1-2ms
  alone; nothing filled, nobody out of a zone. What they shared on one machine, the VM's kernel and
  network bridge and the driver beside them, cost a tenth; on a cluster they share the central server
  alone (1-3% of a core at 300 players).
- **At a zone's seats** (the world bench, three at once: a zone each over its region's spawn points, two
  CPUs each, the players' packets by UDP, 450 and 600 players, 170-390 in sight of each, the machine held
  steady, alone and together, twice): every stage held beside the other two as it did alone, ticks' p99
  ≤2-3ms late either way, nothing dropped; each server used a fifth to a quarter more CPU beside the others
  (0.244-0.282 of a core at 600 against 0.201-0.228), one laptop's caches, memory and VM network.
- **So the world is its zones' sum**, on servers of their own: nothing any zone does fills another's
  server, and what they share in a cluster is the central server (its cost a crossing and a login:
  *What a crossing costs*). What the sum leaves out: nine zones' worth of network (0.8 Gbit/s a zone at its
  seats in a crowd) and the central server's logins, both untested at that size.

| The world | Seats | How it is known |
|---|---|---|
| nine zones on nine zone servers (Kubernetes: a zone a pod) | **5,400** (9 × 600) | a sum of measured parts: a zone server's hold of a zone (phase 2), three at once costing each other a tenth to a quarter of their CPU and nothing that fills (phase 4); not run nine at once, nor on rented machines |
| with copies (phase 5), on Kubernetes as deployed | **10,000** (the central server's cap; the zone fleet's twenty zones would seat 12,000) | below, *The world with copies* |

**The world with copies, 2026-11-22** (plan 3's phase 5: *Copies of a zone*). A zone no longer caps the
world: whoever goes into a full one goes to another copy of it, on another server, so the world holds 600
a copy for as many copies as the zone servers have room for, and **what caps it is the zone servers'
room and the central server**:

- **Copies of the hub cost what as many zones do.** The world bench playing the Citadel's zone twice at
  once, a copy each on two CPUs of its own (2-3 and 4-5) with four UDP threads and the players' packets by
  UDP, stages of 300, 450 and 600 over its region's spawn points (130-350 in sight of each), the machine
  held steady, against copy one alone, twice (`worldbench.sh --name=`): **every stage held beside the
  other copy as it did alone**, its tick 0.76-0.80ms at 600 against 0.80-1.01ms alone, its 99th percentile
  ≤2-5ms late either way, nothing dropped, each server 0.222-0.247 of a core at 600 against 0.213-0.219
  alone (a tenth more: one laptop's caches and VM network, as three zones cost each other, above). Two
  copies of the hub at their seats hold 1,200, each as one does.
  With real clients (`loadtest.sh --zone-servers=3 --zone-seats=citadel=150 -- --stages=150,300
  --in=citadel`, the machine held steady, twice: ops/kubernetes/CLAUDE.md, *Copies of the hub, from real
  clients*): 150 filled copy one, copy two was opened on another server as it passed 135, the next 150
  filled that, and a third was opened ahead and idled; each copy's tick was 0.20ms beside the other as copy
  one's was alone, its server 0.080-0.090 of a core against 0.076-0.078, nobody out of the world.
- **The zone servers' room**: 600 a copy, as many copies as there is room for. On Kubernetes as deployed
  the zone fleet's `maxCapacity` is twenty zones (ops/kubernetes/CLAUDE.md, *The zone servers*), 12,000
  seats if every one were full, which the fill order makes them before another is opened; a server
  started alone has room for eighteen in one process, which holds about one zone's crowd.
- **The central server**, which every player in the world keeps a session on and sends a heartbeat a
  second, and every login, going in and crossing goes through: one process, the world's lobby, and the next
  limit. Its own cap, `ZoneDirector.WorldSeats` (10,000 by default, `GRIDGAME_WORLD_SEATS`), is what the
  world seats as deployed. With 150 and 300 real clients in the world it used 1-2% of a core either way
  (inside the noise), 7-10MiB more memory for each 150 (its heap's live set barely moved: what a player
  costs it is mostly their connection's), and a sign-up or a login by password 0.2-0.25 of a core-second
  (bcrypt; a login by refresh token is a hash). By a straight line from 300, 10,000 in the world would
  cost it up to about a core and 0.5-0.7GB besides its own ~180MB: within its pod's 1Gi limit, not by
  much, and over the quarter core it requests (ops/kubernetes/CLAUDE.md, *The central server's cap*); and
  ten thousand logging in again by password at once, a thousand or two core-seconds. Not run past 300:
  this machine's driver holds that many real clients.

| What caps the world | As deployed | To hold more |
|---|---|---|
| a copy's seats | 600 (`ZoneDirector.Seats`) | `GRIDGAME_ZONE_SEATS`: spread out, a zone server held 4,500-5,500 (*A zone's seats*) |
| the zone servers' room | 20 zones on Kubernetes (`maxCapacity`), 12,000 seats | raise `maxCapacity`, and the nodes for its pods |
| the central server | **10,000** (`WorldSeats`) | `GRIDGAME_WORLD_SEATS`, with its pod's request and limits; past one process, nothing yet |

Since the Ironpeaks (2026-12-13), the seventeenth zone, every zone full once is 10,200, past the central server's
10,000, and since the Reef (the same day), the eighteenth and the grid's last, 10,800: it is the central server that
binds the world first, as it already did of the zones' copies, and raising it is its pod's, the owner's call (left at
10,000: `ZoneDirectorTest` holds the cap over the fourteen's 8,400, the world it was set for; the fleet's `maxCapacity`
is twenty-four zones since, 14,400 seats).

**The world's server alone, 2026-11-23: whether relays are worth building** (plans/mmo-scale-2-relays.md,
*Before building anything*). Relay servers would take a world's telling (the listeners' halves, the signing
and sending, the way in) onto servers of their own, leaving the world's server its tick: the simulation,
deciding who is told what, and writing the tape. What that server alone holds is the world bench with
nothing handed out and nothing sent (`--hand-out=none --send=none`: each tick's tape written and let go of,
the Outbox counting what it would have sent), the players' packets handed in (under relays the way in is
the relays'). Against the whole server, the same jar, back to back (Linux in Docker's VM pinned to four
CPUs, four UDP threads, a busy loop on a fifth, the kind cluster paused; `--find` from well below each edge;
"in sight" is how many each player has in sight, counted from where they stand):

| Map | Scenario | The whole server (in sight) | The world's server alone (in sight) | Alone ÷ whole | What fills alone |
|---|---|---|---|---|---|
| The Citadel's zone | `crowd` | 1,250 (930) | 16,500 (16,100) | 13× | the respawns clock, 0.73 of a core |
| The Citadel's zone | `spread` | 1,000 (750) | 16,500 (16,130) | 16× | the respawns clock |
| The Tundra's zone | `crowd` | 1,250 (940) | 16,500 (16,340) | 13× | the respawns clock |
| The Tundra's zone | `spread` | 1,000 (760) | 16,000 (15,650) | 16× | the respawns clock |
| The Citadel's zone | `brawl` (the whole zone, evenly) | 5,000 (350) | 14,000 (1,000) | 2.8× | the tick, 15.8ms (0.5 of a core) |
| The Realm | `spread` | 5,750 (420) | 16,000 (1,570) | 2.8× | the respawns clock |
| The Realm | `brawl` | 7,500 (99) | 13,000 (99) | 1.7× | the tick, 15ms (0.48 of a core) |

- **In a zone, where everyone is in sight of nearly everyone, the world's server alone holds thirteen to
  sixteen times what the whole server does.** A zone's crowd fills the whole server on its sending
  (datagrams dropped, 0.5-4%, with the server at 0.5-1.2 cores and its tick at 0.03 of a core) while the
  simulation has room for sixteen thousand; then its respawns clock fills: placing the dead looks at
  everyone in the zone once a death, and in a crowd of sixteen thousand everyone fighting dies every few
  seconds. By the plan's rule (several times what the whole server holds: go on), relays, on the server's
  numbers. Spread evenly over a whole zone, or over the whole Realm, the simulation itself fills sooner:
  under three times, `brawl` over the Realm under twice (the tick's own work, ~1.1µs a player a tick).
- **But a crowd the server alone holds is one no player could be sent.** A relay spreads the sending over
  machines; each player is still sent everyone in their sight. Measured with the halves handing out and the
  Outbox sending nowhere (`--send=none --hand-out=beside`), what each player of a zone's crowd would be sent:

  | Players in a zone's crowd | In sight of each | Each is sent | Datagrams a second each |
  |---|---|---|---|
  | 600 (a copy's seats) | 340-350 | 1.2 Mbit/s | 140 |
  | 1,250 (the whole server's edge) | 950-1,000 | 2.7 Mbit/s | 300 |
  | 2,000 | 1,710-1,750 | 4.5-4.6 Mbit/s | 490-510 |
  | 3,000 | 2,630-2,740 | 7.1-7.2 Mbit/s | 770 |
  | 5,000 | 4,650-4,770 | 11.8-12.2 Mbit/s | 1,270-1,300 |
  | 16,500 (the server alone's edge) | 16,100 | ~42 Mbit/s (2.6 kbit/s a player in sight) | ~4,400 |

  The figure judged by: **2 Mbit/s a player**, steady, which a zone's crowd reaches at about 950 players
  (690 in sight each): fewer than one zone server already holds (1,250). So a zone's crowd is capped by what
  its players can take before it is by its server, and relays would raise a ceiling nobody can reach.
  Players spread evenly over a whole zone are sent less each (4-5 kbit/s a player in sight, 1.5 Mbit/s at
  5,000), and reach 2 Mbit/s at about 7,300: half again what one server holds that way, short of the rule's
  several times, and not how players gather (a copy's seats are set by its crowd: *A zone's seats*).
  **Relays are not built** (plan 2's phases 2-4).
- **How the answer moves with the figure**: at 5 Mbit/s a player a zone's crowd could be ~2,200 with relays
  (1.7× what one server holds) and an evenly filled zone what its simulation holds (14,000, 2.8×); a crowd
  twice the size at ~6 Mbit/s, three times at ~9, each player then shown two or three thousand others on
  one screen, which no client has been measured drawing (*Not built yet*).
- **What would change it**: telling each player less — a cap on how many are in sight, and less to send of
  each (*Not built yet*). With each player's share bounded, a crowd past what one server sends would be one
  its players could take, and relays (or simply more of these levers) would buy it: to be measured then.

**Two cheap levers on the sockets' threads, 2026-11-23** (plan 2's *After phase 1*, built since relays
weren't). A listeners' half looks only in the cells round each thing said that have any of its own
listeners (*Told only what is near*), and a socket's thread counts what it sends in the metrics once a slab
rather than a datagram at a time (common/observability/CLAUDE.md). Neither changes a byte anyone is sent (the
split's transcript, 4 seeds × 600 ticks, the same digests before and after with 1, 3 and 4 sockets). At fixed
stages, the build before and each lever back to back, two rounds, the players' packets handed in (each UDP
thread's share of a core, the mean of four; the process's cores):

| Stage | Before | Looking only in occupied cells | And counting by the slab |
|---|---|---|---|
| The Citadel's zone, `brawl` 4,500 | 0.510, 3.08 | 0.489, 2.94 | 0.465, 2.81 |
| The Realm, `spread` 5,500 | 0.550, 3.41 | 0.514, 3.21 | 0.502, 3.13 |
| The Realm, `brawl` 9,000 (past every edge) | 0.556, 3.95; 3.2% dropped | 0.516, 3.77; 0.5% | 0.503, 3.71; 0.7% |
| The Citadel's zone, `crowd` 1,250 | 0.194, 1.13 | 0.194, 1.15 | 0.192, 1.12 |

Where players are spread out a server spends 5-9% less, which is a step or two more held where its CPUs or
UDP threads fill; a zone's crowd, where every cell is occupied, is as it was, and so are a copy's seats. (What
each holds by `--find` wasn't measured: plan 2's status note.)

**What a crossing costs, 2026-11-22** (plan 3's phase 3: *Crossing*). Real clients walking gate to
gate through three zones, each on a zone server of its own (`e2e:load_driver --mmo --cross`;
ops/kubernetes/CLAUDE.md, *Crossing, from real clients*): from the Citadel north into the Wildwood
and straight back, across the Citadel to its east gate, into the Colony and straight back, and round
again, firing at whoever is in sight but not near a gate. Docker's VM, each zone server pinned to a
CPU of its own, the central server and the driver on five others, a minute's hold at each stage, three
runs; and the same world with nobody crossing, back to back, for the central server's CPU without it:

| Players | Crossings a second | In neither zone p50 / p99 / worst | Refused in a fight | The central server's cores (without crossing) |
|---|---|---|---|---|
| 100 | 6.4-6.5 | 11 / 27-30 / 31-32ms | 276-282 a minute | 0.044-0.048 (0.044) |
| 200 | 7.4-7.6 | 7-9 / 16-20 / 18-52ms | 357-410 a minute | 0.030-0.036 (0.030-0.032) |

- **The time in neither zone** (from the client's CROSSING to the next zone's join echo placing it) is
  10ms at the median here, where the network takes no time: the director's few messages, a TLS
  handshake, the ticket's login and the zone sent. A real network adds three round trips to it (TCP's
  handshake, TLS 1.3's, the login): at a 40ms round trip, about 130ms, against the plan's aim of half
  a second; the fade's 160ms to dark hides most of it.
- **What a crossing costs the central server is lost in what it does anyway** (the sessions and the
  heartbeats of the same players): its CPU with crossing was what it was without, within 0.006 of a
  core, so at most a millisecond a crossing, and likely far less. Every crossing goes through it, as
  every login does; at this cost it is not what limits the world.
- **Nothing was lost or made on the way.** Of 2,579 crossings compared (each player's health, items and
  kills and deaths as their client had them at the cut, against half a second after the next zone
  placed them), health was the same or more by what regeneration gives in that time in all but two,
  the items the same in all but one, and the tally the same in every one. The one of those printed in
  full was the client's own view lagging the server's before the cut, which the next zone set right
  (ops/kubernetes/CLAUDE.md, *Crossing, from real clients*); the other two weren't printed, and fit
  the same, or an item picked up in the tick before the step, whose word is handed out after the
  cut. With everyone's hands off and who everyone is said again, the kills and deaths each player was
  shown of everyone else were their own, every one (8,003 of 8,003); mid-fight a tick-old kill is
  still on its way to whoever saw it (1-2% of what each is shown, at any moment).
- Nobody was out of the world at any moment; the gates refused only for fights (the zones seat 600,
  and three were open).

**Played on a zone server, 2026-11-22** (plan 3's phase 1: *Going in, and leaving*). The world bench plays
a `GameInstance` in a process of its own, which this doesn't change: its rows below hold for a zone
server. What a zone server changes is the way in and the connections, measured with real clients
(`e2e:load_driver --mmo`: 100, 200 and 300 in the world, 38-43 in sight of each at 300; Docker's VM,
the server pinned to four CPUs; the build before back to back, twice; ops/kubernetes/CLAUDE.md, *The
MMO's world, from real clients*): **it costs what it did**. The world on the zone server inside a server
started alone, 0.24 / 0.28 / 0.28-0.29 cores against 0.23-0.24 / 0.26-0.27 / 0.26-0.27 on the server
itself before (a second server's sockets and threads in the process, a second session a player), round
trips p99 4ms against 5ms at 300, ticks as late as before or less; on a zone server of its own, 0.26
there and 0.03-0.05 on the central server, which keeps the sessions.

**Handed out off the tick, 2026-11-22** (plan 2's phase 1, in one process: the pass cut in two, its
handing out on the sockets' threads, *Told only what is near*): `--find`'s last stage held, the build
before (plan 1's, four UDP threads) run back to back with it, each a JVM of its own; Linux in Docker's
VM pinned to four of its CPUs, four UDP threads. By UDP each from a first stage well below the limit
(a JVM's first stage near it can lose datagrams on the way in, and a find never climbs back past a
first stage that failed); the cores and bandwidth are the split's own at its held stage (every row,
and the halves beside the sockets', `GRIDGAME_HAND_OUT=beside`, within a step of these: the log):

| Scenario | Players' packets | Before | After (in sight) | What fills after | Cores, out after |
|---|---|---|---|---|---|
| `spread` | handed in | 4,500 | 5,500 (365) | the four CPUs (the process 3.3-3.6 cores): halves behind, 0.2% dropped | 2.51, 7.25 Gbit/s |
| `brawl` | handed in | 5,500 | 9,000 (108) | the tick again (14ms at 9,000) and the four CPUs | 2.69, 5.19 Gbit/s |
| `crowd` | handed in | 800 | 1,000 (684) | 0.9% dropped | 0.75, 2.13 Gbit/s |
| `spread` | by UDP | 5,000 | 4,650 (280) | the way in, 0.2% | 1.47, 5.05 Gbit/s |
| `brawl` | by UDP | 6,250 | 6,500 (107) | the way in, 0.5% | 1.81, 3.69 Gbit/s |
| `crowd` | by UDP | 1,000 | 1,250 (934) | 0.2% dropped | 0.96, 3.47 Gbit/s |
| `spread` | by UDP, the node's `rmem_max` 8MB | 5,250 | 6,250 (455) | the way in, 0.3% | 2.78, 9.48 Gbit/s |
| `brawl` | by UDP, the node's `rmem_max` 8MB | 6,250 | 8,500 (107) | the way in, 0.1%, and the tick 19ms | 2.93, 4.79 Gbit/s |

- **The tick fell to a third.** At 4,750 in `spread` (handed in, fixed stages, twice): 11.3ms
  before, 3.9-4.2ms after, its thread from 0.36 of a core to 0.11; each UDP thread from 0.25 to 0.31,
  the server's cores the same (1.45 against 1.43): the handing out costs on four threads what it did
  on one. With one half on the tick (`GRIDGAME_HAND_OUT=tick`) it cost nothing: 11.1-11.4ms.
- **Handed in, a server holds a fifth more in `spread` and two thirds more in `brawl`**; what fills
  then is the four CPUs (the bench's own players and receivers on them too) and, in `brawl`, the tick
  again, its simulation and deciding (14ms at 9,000).
- **By UDP, the way in is what fills first** (each socket's receive buffer: 416KB, `net.core.rmem_max`),
  in `spread` before the split as after it; a socket's thread that hands out a tick doesn't read
  meanwhile, and the split holds a step less there (4,650 against 5,000; beside the sockets, the
  same). In `brawl` the tick filled before the way in, and the split holds a step more. **With the
  node's `rmem_max` raised** (no pod can: ops/kubernetes/CLAUDE.md) the way in has room, and the split
  holds a fifth more in `spread` (6,250) and a third more in `brawl` (8,500).
- **A crowd holds a quarter more** (1,000 handed in, 1,250 by UDP): there each thing said goes to
  most of the world, and its handing out is most of the work.
- **On a Mac, a step less**, where its two UDP threads are what fill (`spread` 2,750 against 3,000
  handed in, `brawl` 3,000 against 3,250, by UDP 2,500 / 2,650 against 2,650 / 2,750; a crowd the
  same or more): the halves add to them. Beside the sockets (`GRIDGAME_HAND_OUT=beside`) a Mac holds
  what it did. A server whose UDP threads fill before its tick is better off beside.

**With several UDP threads, 2026-11-21** (plan 1: several sockets a thread each, the tick's
datagrams signed on their threads, epoll in Linux): `--find`'s last stage held, the build before
(one thread, the tick signing) run back to back with it, each a JVM of its own; the M4, and Linux in
Docker's VM pinned to four of its CPUs. "In sight" is at four threads; the cores and bandwidth are
the server's own at four threads' held stage (every row: `plans/mmo-scale-0-overview.md`, the log):

| Scenario | Where | Players' packets | Before | 1 thread | 2 | 4 (in sight) | What fills at 4 | Cores, out at 4 |
|---|---|---|---|---|---|---|---|---|
| `spread` | Linux | by UDP | 2,150 | 2,250-2,500 | 3,500 | 4,500 (289) | the way in, 0.1% | 1.49, 4.96 Gbit/s |
| `brawl` | Linux | by UDP | 2,900 | 2,350-2,750 | 4,500 | 6,000 (106) | the tick, 15.4ms | 1.57, 3.41 Gbit/s |
| `crowd` | Linux | by UDP | 600 | 700 | 900 | 950 (642) | 5.5% dropped | 0.64, 2.10 Gbit/s |
| `spread` | Linux | handed in | 3,400 | 3,750 | 4,150 | 4,750 (307) | ticks late: p99 50ms | 1.45, 5.52 Gbit/s |
| `brawl` | Linux | handed in | 3,650 | 5,750 | 6,250 | 5,750 (106) | the tick, 15.5ms | 1.30, 3.26 Gbit/s |
| `crowd` | Linux | handed in | 600 | 600 | 700 | 850 (560) | 1.6% dropped | 0.57, 1.55 Gbit/s |
| `spread` | Mac | by UDP | 2,250 | 1,900 | 2,750 | 2,750 (142) | UDP thread 1, 0.72 (all that arrives) | 2.67, 1.77 Gbit/s |
| `brawl` | Mac | by UDP | 2,100 | 1,600 | 3,000 | 3,000 (106) | UDP thread 1, 0.73 | 2.65, 1.71 Gbit/s |
| `crowd` | Mac | by UDP | 500 | 600 | 700 | 1,000 (766) | the UDP threads, 0.73-0.81 | 2.71, 2.40 Gbit/s |
| `spread` | Mac | handed in | 2,350 | 2,000 | 3,000 | 3,000 (154) | the UDP threads, 0.81 | 2.86, 2.09 Gbit/s |
| `brawl` | Mac | handed in | 2,250 | 1,800 | 3,400 | 3,500 (106) | the UDP threads, 0.72-0.76 | 3.05, 2.01 Gbit/s |
| `crowd` | Mac | handed in | 500 | 700 | 700 | 1,000 (689) | a UDP thread, 0.72 | 2.56, 2.26 Gbit/s |

(One thread by UDP in Linux is a range: at the rule's 0.1% the way in's losses swing between runs, so
those two were measured again at fixed stages, twice; the rest are each a single `--find`.)

- **In Linux the tick was what filled, and signing off it is what freed it.** Signed on the tick,
  four threads held no more than one had (3,250 against 3,400 in `spread`, the tick at 15ms: 40% of
  it was the signature and the hand-off to Netty). Signed on the sockets' threads, the tick at
  3,400 fell from 14.6ms to 7.7ms, and four threads hold 4,750. What fills next is the tick again:
  its mean in `brawl` at ~6,000, its lateness in `spread` at ~4,900 (its mean 12ms; four CPUs
  shared with the bench's own players and receivers), or the way in at its 0.1%.
- **By UDP a server holds twice what it did** (4,500 / 6,000 / 950): each socket is a receive buffer
  of its own, Linux shares what arrives among them by sender, and epoll costs each datagram less.
  The node's `net.core.rmem_max` is the cheapest lever left: raised to 8MB (the 4MB asked granted),
  `spread` by UDP holds 5,000 with four threads and 3,650 with one. A pod can't set it.
- **One thread does no better than before, and on a Mac worse**: it signs as well as sends and
  reads. On a Mac 2,000 against 2,350 in `spread`; in Linux by UDP the same 2,250-2,500. Signing on
  the tick instead held no better there (measured at fixed stages, both ways twice). A server binds
  one only on two cores or fewer, and a match server's pod (its JVM held to two).
- **On a Mac two threads do what four do**: its loopback takes twice as long over each datagram with
  four sending (`spread` 3,000 either way, 1.6 cores against 2.9).
- **A crowd holds 850-1,000** (560-770 in sight of each), where 600 did. Its drops were never the
  kernel's: signed on the tick, every datagram was a write task, and at times 25-29K of them (five or
  six ticks' worth) waited on the one UDP thread, each tick's burst then pushing its backlog past the
  mark (plans/mmo-scale-1-udp-threads.md has the timeline).
- **A server sends 5-6 Gbit/s at Linux's limits now** (600,000-730,000 datagrams a second): the
  machine needs the network for it.

**The baseline, 2026-11-21**, one UDP thread, before plan 1: the M4 (macOS 26, JDK 21), and Linux in
Docker's VM on it, the bench pinned to four of its CPUs (`ops/kubernetes/worldbench.sh --pin=4-7`).
`--find`'s last stage held and first full; "in sight" is how many players each packet went to; the
cores and the bandwidth are the server's own at the stage that held:

| Scenario | Where | Players' packets | Held (in sight) | Full at | What filled | Cores | Out |
|---|---|---|---|---|---|---|---|
| `spread` | Mac | handed in | 2,350 (109) | 2,400 | the UDP thread, 0.70 of a core | 0.98 | 1.28 Gbit/s |
| `spread` | Mac | by UDP | 2,150 (92) | 2,250 | the way in: 0.12% of the players' datagrams lost | 0.91 | 1.04 Gbit/s |
| `spread` | Linux | handed in | 3,400 (192) | 3,500 | the tick, 15.4ms on average | 1.04 | 2.79 Gbit/s |
| `spread` | Linux | by UDP | 2,400 (109) | 2,500 | the way in: 0.1% lost | 0.64 | 1.31 Gbit/s |
| `brawl` | Mac | handed in | 2,350 (105) | 2,400 | the UDP thread, 0.71 | 1.00 | 1.33 Gbit/s |
| `brawl` | Mac | by UDP | 2,000 (105) | 2,100 | the UDP thread, 0.71 | 0.95 | 1.15 Gbit/s |
| `brawl` | Linux | handed in | 3,650 (106) | 3,750 | the tick, 15.1ms | 0.96 | 2.09 Gbit/s |
| `brawl` | Linux | by UDP | 3,000 (107) | 3,150 | the way in: 0.7% lost | 0.89 | 1.73 Gbit/s |
| `crowd` | Mac | handed in | 600 (331) | 650 | 17% of datagrams dropped, the UDP thread at 0.38 | 0.51 | 761 Mbit/s |
| `crowd` | Mac | by UDP | 600 (332) | 650 | 22% dropped | 0.51 | 745 Mbit/s |
| `crowd` | Linux | handed in | 600 (335) | 650 | 17% dropped, the UDP thread at 0.2 | 0.34 | 764 Mbit/s |
| `crowd` | Linux | by UDP | 700 (403) | 750 | 21% dropped | 0.40 | 1.04 Gbit/s |

The same runs' fixed stages, the players' packets handed in (cores, of them the UDP thread's, the
tick's mean, out):

| Players | Mac | Linux |
|---|---|---|
| `spread` 2,000 (76 in sight) | held: 0.72, 0.48, 5.7ms, 838 Mbit/s | held: 0.46, 0.17, 7.2ms, 846 Mbit/s |
| `spread` 2,500 (117) | full: the UDP thread 0.74 | held: 0.61, 0.26, 8.8ms, 1.43 Gbit/s |
| `spread` 3,000 (155) | full: 10% dropped, the UDP thread 0.95 | held: 0.83, 0.36, 11.7ms, 2.11 Gbit/s |
| `crowd` 400 (180) | held: 0.33, 0.24, 2.1ms, 327 Mbit/s | held: 0.26, 0.11, 3.9ms, 325 Mbit/s |
| `crowd` 600 (320) | held: 0.49, 0.37, 3.0ms, 740 Mbit/s | held: 0.33, 0.15, 4.9ms, 743 Mbit/s |
| `crowd` 800 (480) | full: 22% dropped, the UDP thread 0.49 | full: 5% dropped, the UDP thread 0.20 |

- **What filled first depended on the machine** (before plan 1). On a Mac it was the UDP thread,
  at ~175,000 datagrams a second at 0.70 of a core (~4µs each). In Linux a datagram costs that thread a third as much
  (~1.3µs: 350,000 a second at 0.46 at 3,400 in `spread`), and **the tick fills first**: its mean
  passes 15ms (half its 30) at ~3,500 in `spread` and ~3,700 in `brawl`, its thread at half a core.
- **The way in** costs the UDP thread ~3µs a datagram (the session, the signature, the rate limit,
  the replay window, the match's handler): ~20,000 a second from 2,000 players, 0.06 of a core.
  Counted, what holds falls by a tenth to a sixth on the Mac and by a sixth to three tenths in Linux,
  where the first thing lost is a player's datagram: the socket's receive buffer (Linux holds it to
  `net.core.rmem_max`, ~416KB here) fills while the loop sends a tick's datagrams.
- **A crowd dropped datagrams with its UDP thread under half busy**: 650 and more in the hub. It was
  taken then for the kernel refusing a crowd's bursts; it wasn't (plan 1 measured it: the one
  thread's queue of write tasks fell ticks behind). Near that edge the drops come and go: ±100.

**Before the yardstick** (read off the bench by hand on 2026-11-21, not judged by the rule; the
players' packets handed in directly, and no heartbeats): the M4, the server's own threads:

| Players | Told | In sight of each | Cores | of them the UDP thread | Out, in all | Each |
|---|---|---|---|---|---|---|
| 100 | everything | 100 | 0.25 | 0.19 | 236 Mbit/s | 2.4 Mbit/s |
| 200 | everything | 200 | 0.50 | 0.41 | 889 Mbit/s | 4.4 Mbit/s |
| 400 | everything | 400 | the UDP thread full, three datagrams in ten dropped | | | |
| 100 | by range | 3 | 0.11 | 0.04 | 4 Mbit/s | 38 kbit/s |
| 400 | by range | 11 | 0.24 | 0.13 | 38 Mbit/s | 95 kbit/s |
| 1,000 | by range | 27 | 0.33 | 0.21 | 190 Mbit/s | 190 kbit/s |
| 2,000 | by range | 73 | 0.68 | 0.46 | 826 Mbit/s | 413 kbit/s |
| 3,000 | by range | 139 | 1.33 | 0.93, 4% dropped | 1.9 Gbit/s | 623 kbit/s |

- **What it costs is its crowds, not its players.** "In sight of each" is how many players a
  packet goes to; with twice the players on the same spawn points, twice as many are in sight of
  each. Everyone in the hub at once, 400 are 156 in sight of each (0.31 cores, 730 kbit/s each) and
  800 are 473 (0.76 cores, 1.7 Mbit/s each, the first datagrams dropped). With nobody firing, 4,000
  spread over the world are 108 in sight of each and 0.97 cores, 208 kbit/s each.
- **One thread sent a process's datagrams** then, and on this Mac it was what filled first: about
  250,000 a second. At 3,000 in this bench it was full and the excess dropped (the server stayed up
  and its ticks on time: 10ms each, of 30). Several do now: the tables above.
- **The world seated 1,000** then (`Constants.MMO_MAX_PLAYERS`, and `GRIDGAME_WORLD_PLAYERS` to say
  otherwise): half of what was measured held, for a cloud's slower cores and for the way in (which,
  measured since, takes a sixth to three tenths off). Both are gone since 2026-11-22, when the zones
  came to be played: each zone seats its own, and the world what they seat together (*A zone's seats*).
- **What the same bench said along the way**, each at 2,000: told by range alone, 2.0 cores and
  1.84 Gbit/s; placing the dead no longer measuring every spawn point against everyone in the
  world, and the grids' keys no longer colliding (a `Long` of `x` and `y` in its halves hashes to
  `x ^ y`, the same for a whole diagonal of a big map), 1.35 cores; a shot told every third tick,
  1.06 cores and 1.27 Gbit/s; a step in eleven bytes, 0.86 cores and 838 Mbit/s; a kill and a
  respawn by datagram to bystanders, 0.68 cores (TCP's threads from 0.17 of a core to 0.02).

## The zone's map

**Tab (a controller's Back) holds up a map of the zone we are in**, where a match holds up its
scoreboard (built 2026-11-29; the owner's ask: "when we press tab it should show an overhead view of the
present zone map to help players navigate the world", the scoreboard being no use there, our kills and
deaths staying in the corner). Held, it is up over most of the screen, between the HUD's top row and its
tray, which stay showing; let go of, it goes; the game goes on under it, as under the scoreboard
(`hud/ZoneMapPainter`; client/render/CLAUDE.md, *The zone's map Tab holds up*). The Esc menu's hint says
"Tab: Map" in the world.

- **The zone from above, laid as the match lays it**: a diamond with the map's cell (0, 0) at its top, so
  up on the map is up on the screen and a way walked on the screen is the same way on the map (a map
  north-up would have had every player turning it in their head through 45 degrees). The whole zone,
  fitted to the card (2,880 cells of its own ground and its apron: two and a half cells to a pixel of a
  1440x900 window; a cell was a pixel and a half of it while a zone was 720 across), no zoom and no panning
  (my call, made when a zone's town was a hand across the card: it is a thumbnail's width now, and the zone's
  shape, its roads, rivers and lakes read as they did once its camps are no longer all drawn: below). Its ground is its tiles' colours, a texel a cell, a little under them so the
  marks over it stand out (its pools further: the Aerie's sea of cloud glared off the card), what stands up
  lit from the top left (rock by its levels, walls, houses and trees a little) and shading its lee, so the
  ranges and the towns' walls read as standing; its roads, rivers and lakes show as they are. The apron
  past each border, the next zone's ground, darkened and fading out to nothing, a hairline at the border.
- **On it**: **us**, a gold arrow the way we last went, a ring beating out from it; **the town**, ringed in
  gold and named over its ring, and in it the doors of its shop (a coin), tavern (a mug) and bank (a chest);
  **each gate out**, a well with an arrow pointing out through it, and the name of the zone across, inside
  the border from it; **everyone of the zone's people**, each where they stand, in a well with the mark the
  world hangs over them (a gold `!` for a quest to take, a gold `?` for one to hand in, a grey `?` for one
  under way, a dot for none: the givers out in the wilds, whom nothing else pointed to, as much as the
  town's), but a traveller out with someone (their spot is empty for us, as in the world: *Escorts*);
  **the wonders**, a violet star and the name (my call: before they are found too, since a find is lettered
  every visit and nothing keeps one yet, *Not built yet*); **the camps of mobs, not every one** (2026-12-12,
  plans/mmo-bigger-world-6-play.md: in a zone four times as wide, 563 to 929 of them drawn as dots were a carpet
  over every land, a quest's land of them a mass of berry round the town, and the town a thumbnail under it):
  **every camp of a mob a quest of ours still wants killed**, a berry dot over its land (where to hunt), **the
  three of those nearest us larger, a ring beating out from each** (the way to go), and **the other camps only
  round us**, a screen or two, wholly within 60 cells and fading out by 100 (what is about to be met:
  `ZoneMapLayout.NearCells`, `nearestWanted`); none of a quest once every kill is made: then it is the giver's
  gold `?` to look for. Of the plan's answers, looked at for every zone in the golden frames' scenes, a quest's
  land drawn as a tint was a wash over the very ground it is to read, and its camps as dots say where they are;
  and **an escort's way home**, the gate the
  traveller with us goes through next (the one the quests' tracker names) ringed in gold and beating, its
  zone's name in gold, or in their home zone the town.
- **Never on it: the chest**, whose hiding is for finding (*The chest*), nor gold on the ground, **nor
  anyone else**: the map is the zone's, not who is in it, and the client knows only who is in sight anyway.
- **In a building** it is the room, drawn cell by cell (a dozen units a cell at most: the room's few dozen
  cells, filtered, were a blur), its keeper's coin or mug, and the way out named.
- **What it costs**: its picture, and what is marked on it, are made by whoever loads the zone's map
  (`ZoneMaps`, `ZoneMapMarks`, which `TerrainTables.prepare` calls: the zone loaded ahead of a gate on the
  loader's thread, the first one on the packet thread), 10 to 32 ms of a thread that isn't the render thread
  (0.1 s for a zone four times as wide), kept with the map; handed to the GPU in the frames after the zone's
  first, a band of rows a frame behind the fade (about a megabyte a frame: a dozen frames for a zone four times
  as wide; the rest at once if Tab is held first), 3.4 MB of graphics memory with its two halvings (11.5 for a
  zone four times as wide), the last zone's given back. Handed over whole in the zone's first frame, as it was
  until 2026-12-12, it was 3 to 9 ms of that frame (client/render/CLAUDE.md, *A world's first frame*). **A texel of it is a cell while the map is 1,536 cells
  across or less, and past that a square of several** (`ZoneMaps.scaleFor`: two a side for a zone 2,960
  across, their blend), so a zone four times as wide is 11.5 MB there and on the heap where a texel a cell
  would be 46; on the biggest screen the card shows such a zone at two thirds of a pixel a cell down the
  screen, and what the GPU drew then was already its first halving more than the picture itself. Everything
  on the map is placed by cells whatever the picture's scale. Held up over the render bench's fight in the Citadel at
  High on the 4480x2404 iMac (`--map=realm/citadel.json --at=285,292 --mmo --scoreboard`, alternated with
  it down), a frame took the CPU 2.46 to 2.53 ms either way and the GPU about 0.2 ms more, allocating
  nothing more; its marks' states are worked out again only when our quests change. In a zone four times as
  wide, every camp drawn cost a frame 0.4 to 0.75 ms more to build while the card was up; with the camps drawn
  as above, 0.05 (the wide Citadel's town at 1080 lines: 0.99 to 1.00 ms held up against 0.93 to 1.06 down,
  where the build before held it up in 1.37 to 1.43).
- `ZoneMapsTest` (the picture: a cell's tile's colour, what stands up lit and its lee shaded, the apron
  fading out, its texture's padding and halvings, made once a map by whoever loads it and only for the
  world's, every zone and inside of it with one and every gate on a side of its own ground) and
  `ZoneMapLayoutTest` (client/render: the map laid as the match lays it, inside its box and centred, a room
  never more than so much a cell, each gate's arrow out across its own border, a camp marked while a quest
  still wants its mob, an escort's next gate the tracker's and never a door of the same name); the golden
  frames' `zone_map_<zone>` (each zone's from its town, a quest under way and one ready),
  `zone_map_escort`, `zone_map_wilds` and `zone_map_inside` are how it looks.

## How it looks

- **The light, the weather and what shows past the world's edge follow the region the player stands
  in** (`GLGameRenderer`: `world.regionAt` each frame, `setGrade`). A region crossed into eases the
  grade over (bloom, vignette, the lights' gain and the ambient light, two thirds of the way in half
  a second, `easeGrade`): walking into the Necropolis is dusk falling, not a switch thrown; snow
  falls in the Tundra, embers rise in the Cinderlands, leaves drift down through the Hollow, fireflies
  drift up through the Tangle, petals come down on a breeze through the Shogunate and rain through the
  Metropolis (nothing falls in the Aerie). A new world's grade is set at once, so
  every map a lobby plays (which has no regions) is drawn exactly as before.
- **In a zone the light turns toward the next zone's as its ground does** (`blendTowardTheNextZone`,
  `WorldData.skyShare`; *The world*, above): within 220 cells of a border the grade is the zone's own
  mixed with the grade of the sky its gate there names, by the share of the ground that is already
  that zone's, a half on the border, where the zone across takes over at a half of its own. The
  numbers only (bloom, vignette, the lights' gain, the ambient light): the weather that falls and the
  sky that shows past the border stay the zone's own, and change behind the fade through the gate.
- **The HUD names the region** where a match's clock goes (`hud/RegionPainter`): a pill with a pin in
  the region's colours, "THE WILDS" between them, **or the wonder we stand in** (*Wonders*), which is named
  the same way and, walked into, lettered big under a line of its own, DISCOVERED, in its zone's colours
  (`RegionTitles.discovered`). Walking into a region announces it, its name
  lettered big where a kill is announced, in its theme's colours (the hub gold, the volcano ember,
  the night violet, the sea and space sky, the snow dusk, the green leaf, the Hollow's pumpkin, the
  Tangle's firefly green, the Aerie's brass on midnight blue, the Shogunate's blossom pink, the Metropolis's
  neon, cyan down to magenta, on its night's violet). A
  region left and come
  back to within twenty seconds isn't announced again, nor anything before the server has placed us
  (`hud/RegionTitles` says which is named and which lettered, and when). A new world takes down
  whatever was lettered in the last: until 2026-11-23 a zone come into through a gate had the region
  last walked into lettered over it, a zone or more behind (the Citadel's name as we came into the
  Wildwood, and into the Archipelago after it).
- **Through a gate the frame fades through the next zone's name** (`ZoneChangeState`, drawn by
  `GLGameRenderer` and `hud/RegionPainter`): dark over 160ms from the moment the zone left says we are
  crossing, held dark while we are in neither zone, light again over 450ms once the next zone has
  placed us (never before the dark would have been whole, and the next zone never drawn half dark:
  wholly dark from the moment its world is set), the view put where the next zone placed us at once,
  and the zone's name lettered a quarter of the way down the screen in its region's colours all the
  while and half a second after: the announcement of its region, which walking into it from the gate
  doesn't make again.
- The render bench draws it: `--map=realm/<zone>.json --at=x,y --mmo` (client/CLAUDE.md).
- **The Hollow is drawn at dusk** (`dusk`, a background's row: render/CLAUDE.md, *A background is a
  row*): violet overhead through rose to a band of orange, a harvest moon low and big, three ranks of
  hills near black with bare trees along the nearest and a castle on the farthest, two of its windows
  lit; graded with the dark ones (shots carry light, lanterns matter), its ambient 0.56, a shade lighter
  than the night's for its warm ground; its weather leaves, orange, red and gold, turning as they fall
  (`ParticleSystem.KIND_LEAF`); its name lettered in pumpkin on violet (`Face.Pumpkin`). The cauldrons
  in its briars throw a green light.
- **The Tangle is drawn under the canopy** (`jungle`, a background's row): deep green overhead, light
  falling in shafts through gaps in the leaves, three ranks of great trunks fading into a green haze with
  the canopy's scallops over them and vines hanging down; graded with the bright ones (its ambient 0.58,
  darker than the meadow's for the shade, lighter than the night's), its weather fireflies, green-gold
  motes that rise a little, drift sideways and go out (`Fireflies`, a weather row like the embers', fewer
  and slower);
  its name lettered in mint on a jungle green (`Face.Jungle`). Its glowing toadstools light the ground
  round them a cool green (`TerrainPainter`), the town's lamps among them, and its black water shows a
  reflection as water does.
- **The Aerie is drawn above the weather** (`clouds`, a background's row): all sky, a deep clear blue
  overhead paling to the horizon, the sun high with a thin halo, and below the horizon not hills but the
  tops of a sea of cloud in three ranks, the far one blue with distance, two far peaks standing out of it;
  graded with the bright ones at the sky's own ambient (0.625), nothing falling; its name lettered in brass
  inked in midnight blue (`Face.Brass`). **Its sea is cloud** (`cloud`, a pool flown over as water is, the
  lowest ground but open space: `GroundEdges`), and **whatever ground meets it stands on a drop of bare rock**
  where its edge faces the camera, as tall as the space deck's hull, whatever riser the ground has of its
  own (grass its soil, gravel none), the cloud carrying a soft blue shade round the foot of it: peaks
  standing out of the cloud. Its lightning rods light the ground round them a pale blue (`TerrainPainter`).
- **The Shogunate is drawn in spring** (`blossom`, a background's row): a pale clear blue going to peach and
  pink at the horizon, a few soft clouds; the mountain large and off to one side, blue-violet, its right
  flank in shade and a white cap with a ragged foot; before it ranks of low hills, the far one blue-grey with
  a pagoda's outline on it, the next pink with blossom along its top, the nearest a darker blue-grey; graded
  with the bright ones at the sky's own ambient (0.625); its weather petals, ten a second, pink, coming down
  slowly on a breeze, each a petal turning as it falls (`Petals`, snow's weather in another colour,
  `ParticleSystem.KIND_PETAL`); its name lettered in blossom pink inked in midnight (`Face.Blossom`). Its stone
  lanterns light the ground round them as a lamp does (`TerrainPainter`), and **nobody builds a snowman on
  its mountain**: where a mountain's snowy tops have a snowman now and then, the Shogunate's have a boulder
  (`Cliffs.crown` under a sky in `Cliffs.NoSnowmenUnder`, the sky of the zone whose ground a cell is,
  `WorldData.skyOfGround`, so its range seen from the Archipelago's apron has none either; my call: under
  blossom a snowman said winter).
- **The Metropolis is drawn at night in the rain** (`cityscape`, a background's row, the one no map used:
  re-classed for it, 2026-11-28): the sky the city's skyline was drawn under before, a night over ranks of
  towers with lit windows, now with neon signs on a third of the far towers in four colours, red beacons on
  their tops, a band of magenta glow along the horizon and the rain's haze low over it; graded with the dark
  ones (`Lit`: shots carry light, its masts and signs matter), its ambient 0.50, the night's and a shade
  under, for a city whose own lights are what lights it (my call; the render audit's edges were not measured
  on its grounds); its weather rain, thirty drops a second falling fast and slanting a little, each a thin
  soft streak drawn out along its fall (`Rain`, `ParticleSystem.KIND_RAIN`), never brighter than the ground
  under it; its name lettered in neon, cyan down to magenta, inked in its night's violet (`Face.Neon`). Its neon signs light the ground
  round them in their own colours (magenta, cyan, amber, green), its vending machines a little cold white,
  its reactor's coolant a pulsing acid green (a light to every third cell each way), and its masts as the
  Colony's do (`TerrainPainter`); nobody builds a snowman on its towers (`Cliffs.NoSnowmenUnder`). Its
  ground meets in the soft inked edges every ground with a layer does: its asphalt has one (`GroundEdges`,
  over the pavings, under ice; no riser, no shore), and so has its coolant (a pool, under the pavings, a
  pale acid foam where anything meets it); steel and lit glass, built in pieces, are laid only square to the
  grid (scripts/CLAUDE.md, *What the Metropolis's taught*). The busiest view of it on a 4K screen asks for
  108 of the terrain's lights, in the reactor park, 93 of them its force fields' faint glows, the weakest
  light there is: past the 96 a frame keeps, so a dozen of those glows go and nothing stronger (counted from
  its map, every view of it, by `TerrainPainter`'s rules).
- **The Arcanum is drawn in a violet twilight** (`arcane`, a background's row of its own, 2026-12-12,
  plans/mmo-bigger-world-zone-arcanum.md): indigo overhead through violet to a band of rose gold at the horizon, stars
  in the indigo, two ribbons of the aether's light across it drifting slowly (pale cyan and violet), and shards of the
  broken country floating in it at three depths, the aether's glow under each; graded with the dark ones (`Lit`) at
  an ambient of 0.60, between the Hollow's dusk and the day, bright enough to read every figure (my call); its
  weather motes, five a second, pale cyan going violet, rising slowly and going out (`Motes`: the fireflies' kind);
  its name lettered lilac going to gold, inked in indigo (`Face.Arcane`). Its rune stones light the ground round them
  in the runes' cyan, its alchemists' glassware in its brew's green or violet, and its aether, the chasms between its
  shards, a faint cyan going violet at a light to every fifth cell each way (a chasm is hundreds of cells, and the
  shards' edges over it are what the light is for), with a soft cyan glow where anything meets it (`TerrainPainter`,
  `GroundEdges`: the aether a pool with a layer of its own over the coolant's, the gloam, its violet grass, a ground
  with one on top of them all, spilling over everything; the glimmer, gloam with motes of light in it, and the pages,
  flagstones with loose pages blown over them, details of the gloam and of the flagstones); nobody builds a snowman on
  its crags (`Cliffs.NoSnowmenUnder`); nothing is mirrored in the aether.
- **The Carnival is drawn in a rose dusk** (`carnival`, a background's row of its own, 2026-12-12,
  plans/mmo-bigger-world-zone-carnival.md): indigo overhead through violet to a band of warm rose and peach at the
  horizon, a few stars; along the horizon the fair far off over the sea, the points of big tops and a great wheel turning
  slowly with its bulbs lit round its rim, dark against the glow; swags of lantern lights strung low across it,
  twinkling; and now and then a firework bursting high up and fading, three on times of their own. Graded with the dark
  ones (`Lit`) at an ambient of 0.58, between the Hollow's dusk and the Arcanum's twilight (my call: its festoons are its
  light, the warm night beside the Metropolis's cold one); its weather confetti, six flecks a second, red through orange
  to gold, tumbling slowly down (`Confetti`: the petals' kind, fewer and smaller); its name lettered cream going to gold
  and a candy red, inked in plum (`Face.Carnival`). Its festoons light the ground round them warm gold (`TerrainPainter`;
  `GroundEdges`: its turf, a ground with a layer on top of them all, spilling over everything, and its boards, a paving
  over the cobbles with a riser of dark piles over the water; the sawdust, the path strewn with sawdust and straw, a
  detail of the path); nobody builds a snowman on its downs' chalk (`Cliffs.NoSnowmenUnder`).
- **The Ironpeaks are drawn under a cold overcast** (`ironpeaks`, a background's row of its own, 2026-12-13,
  plans/mmo-bigger-world-zone-ironpeaks.md): low grey-blue cloud overhead, paler toward the horizon, two ranks of dark
  peaks against it, the far ones blue with snow on their tops and the near ones iron grey, smoke leaning from chimneys at
  their feet and forges glowing there, each breathing on a time of its own. Graded with the dark ones (`Lit`) at an
  ambient of 0.62, a shade over the Arcanum's twilight and under the day (my call: a dull day its forges and braziers
  light); no clouds' shadows (an overcast has no sun); its weather soot, eight dark flecks a second drifting down and
  sideways (`Soot`: snow's kind, fewer, darker, never light); its name lettered pale steel going to rust and a forge's
  orange, inked in iron (`Face.Iron`). Its forges light the ground round them a forge's orange, flickering
  (`TerrainPainter`; `GroundEdges`: its slag, a ground with a layer over the dirt's, and its hexstone, the giants'
  causeway's columns' tops, a paving over the boards with a riser of dark column faces; its needles a detail of the
  dirt); nobody builds a snowman on its worked mountains (`Cliffs.NoSnowmenUnder`), though their peaks rise to snow.
- **The Reef is drawn in full daylight** (`reef`, a background's row of its own, 2026-12-13,
  plans/mmo-bigger-world-zone-reef.md): a clear sky pale toward the horizon, the sun high, a few soft clouds drifting; on
  the horizon the sea held back, a long wall of turquoise water deep at its foot, its crest breaking white along it; ranks
  of dry seabed before it, the far one pearl-blue with distance and coral heads standing along it, the next coral pink with
  a wreck's masts on it, the nearest pearl sand; gulls wheeling over it all. Graded as the bright ones are (`Bright`) at
  the sky's own ambient, 0.625; nothing falls; clouds' shadows cross its ground (an open daylight sky); its name lettered
  pearl going to turquoise and a coral pink, inked in a deep sea's blue (`Face.Reef`). Its shell lamps light the ground
  round them a pearly pink, breathing slowly (`TerrainPainter`: in daylight only as much as the bright grade lets a light
  show; `GroundEdges`: its seabed, a ground with a layer over the sand's, its coral grit and its stranded weed details of
  it, and the drowned city's mosaics, a paving over the hexstone); its kelp sways with the wind as trees do (`Wind`); no
  snowman stands on its rock (`Cliffs.NoSnowmenUnder`: the sea's floor), though its walls' crags rise pale.
- **A zone lives** (*Curios*, *Wildlife*; client/render/CLAUDE.md, *A world that lives*): its curios turn,
  smoke and sway; what grows in it leans with gusts of wind that travel across it, a wood going over as a
  wave; under an open daylight sky (not the Necropolis's night, the Hollow's dusk, the Tangle's canopy, the
  Cinderlands' ash, the Colony's dark or the Metropolis's rain) the shadows of clouds drift over the ground and
  everyone on it; and it has wildlife, which minds whoever walks by. All of it only in the MMO's world and not
  in a building; at Low none of it but the curios themselves, which are the map's.
- **The world is first times, and none of them is a frame's to pay for.** A frame of a zone costs
  what a frame of an arena does; what the world has that a match doesn't is a new map at every gate
  and door, and someone new in sight every few seconds, for as long as it is played. Each used to be
  made in the frame that first needed it, and that frame stood: a map's rock and ground tables
  (78 and 21 ms), a character's sheet (6 to 22 ms). They are made by whoever loads the map, and on
  a loader's thread, and the live bench (`live_bench --mmo`, client/CLAUDE.md) walks a zone to see
  that it stays so: render/CLAUDE.md, *Nothing is made in a frame that could have been made before
  it* (with the screen on, at 1080 lines: 11 frames of a minute late and four of them by two
  refreshes before, 3 and none now, an arena's 5 and none). The same walk has a shot of ours answered as soon as in a match (15 ms at the middle, 30 at
  the 90th percentile, on one machine), and the packet thread at a tenth of a percent of a core.
- **A mob is drawn as a player is** (*Mobs*): its sheet, its shadow, its name and health over its
  head, its blow as the attack it was made from in the colours of what strikes with it (a block of
  ice from a Yeti or a Snowman, a fist of fire from a Magma Brute, a boulder from a Colossus, claws,
  bites and pecks, a cyan bolt from a drone, a snowball, a spit of water, a bronze feather, the Kitsune's
  foxfire in its tails' blue, the Adbot's shard an advertisement's amber flash: a shared blow is drawn by who
  strikes with it, and a thrower past 127 is
  anyone's id but -1, `GLProjectileRenderers.getRenderer`). The golden frames' `mobs_<zone>_<land>` scenes are
  each land's mob at a camp of its own, eighty of them, each blow knowing whose it is as a client's copy
  does.
- **A quest giver is drawn as the character whose look they wear, and told from one at a glance**
  (*Quests*): the gold rim and ring, the plate with their own name and what they are, the `!` or `?`
  over it. The golden frames' `quest_giver_<zone>` scenes are each zone's first on their own ground,
  `quest_giver_<key>` (`quest_giver_hollis` … `quest_giver_floss`) the other seventy-nine where each
  stands, the town's beside its first and the wilds' by their ways and the fourteen travellers by them, and
  `quest_talk_offer`,
  `_underway`, `_ready`, `_thanks`, `quest_talk_wilds`, `quest_tracker`, `quest_tracker_long`,
  `quest_log`, `quest_log_many`, `quest_log_scrolled` and `quest_log_empty` the HUD's part.
- **A traveller walking with someone is drawn as the world's people are** (*Escorts*): the givers' gold
  rim, their own name in gold on a gold-rimmed plate, and their health under it. The golden frames'
  `quest_giver_nessa` ... `quest_giver_kodama` are each where they wait; `escort_talk_offer`,
  `escort_walking` (with us out of the Citadel, her spot empty, the tracker's way home),
  `escort_fight` (at a camp, a blow of hers in the air), `escort_failed` (fallen: the notice, and her back
  where she waited under her `!`), `escort_taken` (out with someone else: her spot empty, she beside them,
  and what we are told asking for her), `escort_home` (her thanks up as she comes home) and `escort_log`
  are the rest.
- **Gold is a coin and a number, and the chest a chest** (*Gold*, *The chest*): coins lying on the
  ground where something died, more of them the more there is and a fortune with its sum over it,
  the purse under our score, each gain rising from where it was earned, the chest on its cell, dull
  red while a guard lives and glinting gold once it can be opened. The golden frames'
  `gold_chest_<zone>` scenes are each zone's on its own ground, `gold_chest_opened`, `gold_drops`
  and `gold_dropped` the moments.

## Not built yet

- **The adventures themselves** (*Adventures*: the scaffolding is built): each hall in its zone's theme and laid out for
  its wonder, rather than one long hall in its zone's stone; difficulties; quests inside it, in parts; an end to its
  waves and what it pays (its mobs drop nothing now, and count toward nothing); the party gathered at the door and gone
  down together; the hall's sounds; the world's own bots going down; what many halls beside a busy zone cost its server.
- **More of the wonders** (*Wonders*, the first of them): **a discovery kept, and worth something** (a
  wonder walked into is DISCOVERED every visit, and pays nothing: a tally of the thirty-six, gold or a
  title for the first time, are the obvious things, and want what a visit keeps to be kept); **the way
  shown** in the world itself (the zone's map shows each, named, and the trails to them: *The zone's map*;
  a word from the town's people would too); a sound as one is found, and for what burns or hums in them;
  a wonder's landmarks that move (a curio's do, by `frames` and `sway`: *Curios*; the wonders' are each still one
  picture, its glow rising and falling over it); a landmark fading for whoever else it hides, not only
  us; what stands tall seen from further off than a screen; and the render bench run standing in one.
- **More of the life in it** (*Curios*, *Wildlife*): **a sound for any of it** (a mill's creak, birds going
  up, a frog's plop, the wind itself), which would do as much again as the pictures; creatures bigger than a
  bird (deer, a herd grazing, which want room and a way of keeping out of fights); wildlife the server knows
  of, so that two players see the same rabbit bolt (it is each client's own); a curio that answers whoever
  walks up to it (a bell that rings, a door that opens); things crossing the sky bigger than birds (an
  airship's shadow, a dragon's); weather that comes and goes; grass that parts round whoever walks through it.
- **A land's name on the HUD**: a zone's wilds are five lands, its sub-areas
  (*The world*), each with a name in the generator (the mire, the burnt forest, the lost city), a
  part of the zone's shape to itself and a mob of its own (*Mobs*), and the HUD still says THE WILDS
  in all of them. The map says which land each camp stands in (`Camp.area`) and nothing else of
  where they lie (a land's edge wanders, so a disc as a region has won't do), and the names want
  words in each language. Until it does, a quest's words are all that say where its mob lives.
- **The seats and the benches' rows were measured on the maps before 2026-11-24** (*How many it
  holds*, *A zone's seats*): a zone's own ground is the size it was and a region is unchanged, so what
  a zone seats stands; its map is forty cells bigger past each border (the apron, which costs the
  server its tiles and nothing each tick), and the passes are where a crowd crossing would now stand,
  which nothing has measured.
- **Less to send**: a shot's position in a dozen bytes as a step's is, and players far across the
  screen told at half the rate. (More threads sending is built: design/networking.md, *Several
  sockets, a thread each*.)
- **The rest of the world on many servers** (plans/mmo-scale-3-regions.md; the overview,
  `plans/mmo-scale-0-overview.md`, has the log of what the game holds as each part lands). Built: the
  zones, their gates and seats, crossing, a fleet of zone servers on Kubernetes, a zone a pod, whose
  drained servers move their zones, and copies of a full zone (*Cut into zones*, *Crossing*, *A zone
  server drained*, *Copies of a zone*; ops/kubernetes/CLAUDE.md, *The zone servers*). Not yet: placing a
  zone by how busy each server is rather than by its room for zones (each zone server's status line says
  it, zone by zone; the director doesn't read it yet); a copy kept ahead given up for a zone someone is
  walking into when no server has room for both (it holds its room until the copies it is ahead of empty);
  and parties, by which a copy would be chosen before the fullest.
- **Relays** (the telling handed to servers of its own beside a world: plan 2, `plans/mmo-scale-2-relays.md`):
  measured and not built (*How many it holds*, *The world's server alone*). A zone's simulation alone holds
  thirteen to sixteen times what its whole server does, but a crowd past what one server sends already
  sends each player more than they can be counted on to take: relays would raise a ceiling no player can
  reach. Worth measuring again once each player is told less (below).
- **The central server is one process**, which every login, crossing and heartbeat of everyone in the
  world goes through and which keeps every player's session: its own cap (`ZoneDirector.WorldSeats`) is
  what the world takes at once however many zone servers there are (*How many it holds*, *The world with
  copies*).
- **What a zone's players carry is lost with a zone server that crashes** (or is cut off): they go back
  in at the hub afresh. One drained moves them with their zone. Nor does anything carried outlive a
  visit (below).
- **A crowd past what one screen should be told**: nothing yet caps how many are in sight, so a
  thousand in the hub is a thousand told of each other, each sent ~2.6 kbit/s for every one of them (2.7
  Mbit/s at 1,250 in a zone's crowd). This, not any server, is what caps a crowd now (*The world's server
  alone*): a cap on how many are in sight (the nearest few hundred, the rest less often or not at all), and
  less to send of each (a shot's position in a dozen bytes, as a step's is; far players at half the rate),
  are what would let one copy seat more, and only then would relays buy anything.
- **A world bigger than 1,000 cells a side**: a `Position` is held to `Constants.GRID_SIZE`
  (1,000), and a step carries two bytes of each (65,535).
- **Fences never come down**: in a world that doesn't end they gather for as long as anyone is in
  it. Since a shop sells them none goes up on or beside a gate's pad or a door (*Shops*), but a pass is
  eleven cells wide, and four fences across one stand there for good.
- **A map of the world** to find one's way by: the zone's map is built (*The zone's map*), the world's
  sixteen zones together, which way each lies from the next, are not; nor a way to zoom into the zone's or
  move it about, a mark of our own put on it, the lands' names on it, or anyone else on it (whoever is with
  us: there are no parties yet).
- **More of the gold** (*Gold*, *The chest*, the first of it): **somewhere to put it** (it is spent at a
  shop since 2026-11-29: *Shops*): now that a death drops all of it, a purse is only ever what its player
  has kept alive with, and nothing makes it safe but spending it; **kept past a visit** (a purse
  is the zone's while its player is in the world, as a quest log is: the same question, and the same
  answer when it comes); **gold told with the tick's datagram** where many are in sight (a pile is
  two TCP frames to each watcher, falling and going, which in a zone's crowd is what a KILL was
  moved to the datagram for: not measured with a crowd killing one another for it); a say on whether
  the chest's hoard should fall on the ground too, and whether someone who leaves the world in a
  fight should drop theirs; a chest that is more than its guards to open (a key a quest gives, a lock that
  takes a moment, a trap), more than one kind of it, and one that moves if nobody finds it; others'
  gold on the scoreboard; the sounds judged by ear (they were made to the audit's numbers and heard
  by nobody: scripts/SOUNDS.md); and every number played and moved (what a mob drops, a quest pays
  and a chest holds, five minutes between chests, how far from a way a chest hides).
- **More of the quests** (*Quests*, the first of them): **kept past a visit** (a log is the zone's while its player is in the world, and gone
  when they leave: it wants the central server to keep it by account, sent to a zone with an arrival
  and back as it changes, and a say on whether it is the account's or the character's); **a kill
  shared** by everyone who fought the mob, where now it is the last blow's; more than one quest a
  giver (a giver's quests are a list already, `QuestDef.givenBy`, and the talk opens on the first not
  handed in), quests that follow one another, and other kinds than killing (the model has one kind:
  `QuestDef` is a mob and a count); **sheets of their own** for the sixty givers, who wear roster
  characters' looks; a sound for a quest taken and one handed in; **the way to a giver shown** in
  the world itself (the zone's map shows each where they stand, with their mark: *The zone's map*; a word
  from the town's givers would do it, and the land's name on the HUD would help); and
  the sixty counts played and moved (the thirty-six of 2026-11-27, and the Hollow's five, the Tangle's
  and the Aerie's, were given theirs by the share of their land's mobs, and have been played by nobody).
- **More of the escorts** (*Escorts*, the first of them): **kept past a visit**, as the quests' log is
  (a traveller taken home is home for that visit; going in afresh, they wait in their towns again);
  **the way shown** further than the next gate (the zone's map rings it, as the tracker names it: *The
  zone's map*; a map of the world would show the whole way home); more than one a
  town, escorts that follow one another (taken home, a traveller with an errand for someone there),
  travellers who walk at their own pace and have to be waited for, and ones that fight back at a player
  who strikes them; who has a traveller named on their plate (the clients told only that someone has
  them, and whom by id) and who struck yours down on its notice (the server's journal says it); a
  traveller's escort held for its player through a lost connection (going in afresh lets them go);
  their own words as they walk (they say nothing but on the cards) and a sound as they fall and come home;
  and every number played and moved (three times as tough, 300 a gate, how near they keep, how far they
  go after a mob, how often they strike).
- **More of the mobs** (*Mobs*): abilities, which a mob
  has none of; the sixty played and their numbers moved (the thirty-six that came with the lands, and
  the Hollow's five, the Tangle's and the Aerie's, were given theirs by the two kinds' bands, and have been fought by
  nobody); sounds and blows
  drawn for them alone (each uses the nearest the roster has, and mobs that strike alike share a
  blow); a name plate that tells a mob from a
  player at a glance (it is the mob's name over a health bar, as a player's is their character's);
  and the yardstick's rows run again with a crowd fighting at the camps (the mobs' own clock is
  measured, *Mobs*, and is under half a percent of a core with every camp awake; what a crowd is sent
  about the mobs in its sight is not).
- **More of the townsfolk** (*Townsfolk*, the first of them): every number played and moved (how many a
  town has, how tough, how quick, twenty seconds wanted, the thirty-cell reach); sheets of their own and
  what they say (they wear roster characters' looks, and are silent); whether a blow that only holds,
  pulls or slows should break the peace; whether a wanted player should be carried wanted through a gate;
  a sound as a town turns on someone; what they cost a zone's server measured with a crowd in the hub,
  and the yardstick's rows run again with them in it.
- **More of the buildings** (*Buildings*, the first of them): what each is for, which the owner said
  comes next: depositing gold in the bank of the town (which would make a purse safe from a death: the
  bank of a town, so whose bank holds what is a question for then), and buying food in a tavern (its drink
  is built: *Taverns*), someone behind each bank's counter (a keeper, `NpcDef.keeps`, as a shop and a tavern
  have);
  every number played and moved (a hundred seats, eight, five and six people inside); a sound for a door;
  what an inside costs measured with a crowd in it beside its town on one server.
- **More of the shops** (*Shops*, the first of them): every price played and moved (my numbers, set against
  gold's, played by nobody); goods of a town's own, or dearer and cheaper from town to town; selling back, and
  buying more than one at a press; the world's own bots buying (they carry gold, and spend none); sheets of
  their own for the keepers, who wear roster characters' looks, and words of their own as each sale is made;
  a sound of its own for a purchase (it is the coins of gold picked up); and the keeper's plate and the shop's
  card kept from covering each other on a narrow window.
- **More of the taverns** (*Taverns*, the first of them): every number played and moved (five gold, forty
  seconds a drink, six at once, the levels' bounds; how far the room sways and doubles, how often anyone
  hiccups: mine, looked at in still frames and not yet played); more to drink (a drink of a town's own, food,
  rounds bought for someone else), and whether drink should do anything but look so (an aim that wanders, a
  step that staggers: the owner asked for visuals, and nothing in the game is changed by it); sounds of their
  own (a gulp, a hiccup: a drink is heard as coins); sheets of their own for the barkeeps, who wear roster
  characters' looks (one of them twice); and the world's own bots taking a drink (they carry gold, and spend none).
- **More of the pits** (*The tavern's pit*, the first of them): every number played and moved (a minute's book, three
  minutes to fill, the bouts' lengths and maps, the ladder's odds, ten gold to a million, twelve offers and forty bets);
  the rest of its *Not built yet*.
- **More of the hirelings** (*Hirelings*, the first of them): **kept past a visit** (the owner's call for now: a hire
  ends as its hirer leaves the world, its hour up or not, as a purse and a quest log do; keeping one wants the central
  server to keep it by account, and the hour to run on the wall's clock, not the zone's); hirelings of the
  quest givers, keepers and barkeeps (the owner chose the town's people); orders for a party or one of it (stay,
  follow, hold fire), and a hireling who fights the town that wants their hirer; words of their own (a townsperson's
  name, a greeting, a line as they fall); the world's own bots hiring one; who hired someone else's on their plate
  (the clients are told only that they are someone's, by their id); every number played and moved (2,000 gold for
  the hour, six at once, ten seconds a quarrel, a fight of one the party's); their Q, E and R, and a charged primary, which
  a player of their look has; letting one go from the party's pane (F by them is the way, and in a town F asks its
  people first); and what a crowd each walking with six costs a zone's server, measured (a traveller's cost is:
  *Escorts*).
- **More of the bots** (*Bots*, the first of them): every number played and moved (sixty-six a zone and one
  fewer a player, three at the least, after ten were met hardly ever and thirty a quarter as often in zones four
  times as wide; how near a player counts as near and how much it pulls; how long a going bot is about it; one in five setting upon whoever it
  sees, sixteen cells off; a bot in eighteen of those it sees; how hurt before it walks off; how long it
  stays; how near a camp before it looks who is at it); **words**: they say nothing in
  the chat, as a player now and then would (a greeting, "gg", a call for help at a camp), which is the one
  thing left a player could tell them by; crossing for real (a bot going out through a gate is gone, and
  the one coming in through the zone across is another, where it could be the same one carrying what it
  had); parties of two or three, as friends play; a chest opened, a traveller taken home, now and then;
  more character in how each plays (some greedier for gold, some that never leave town, some that hunt
  the hunters); and bots that know whom they have met (a bot that has killed you may come back for more).
- **More of the parties** (*Parties*, the first of them): every number played and moved (six players, a minute an
  ask, twelve cells to ask from, a bot's no in two to six seconds); **kept past a visit**, and through a lost zone
  server's going in again by a client that left; **a member's whereabouts** told to the rest (where they are in the
  zone, on the zone's map Tab holds up; their health out of sight): a member out of sight is a name and nothing more;
  kills shared toward a quest, gold shared, a quest taken for the party; a party's chat; the leader handing it on by
  choice; a controller's way to the card (P only); the key in the menu Esc brings up; the world's own bots in parties
  of their own (*More of the bots*), and saying yes now and then; asking someone by name from anywhere; a member's
  hirelings told apart from anyone else's on the client (a fellow's are on someone else's steel plate: the client isn't
  told whose a hireling is); and what a crowd of parties costs, measured.
- **More of the pets** (*Pets*, the first of them): **kept past a visit**, a collection kept by account (the owner's
  "we'll eventually make it so things like this persist but not yet": the central server would keep it, as it would a
  purse); every number played and moved (500 gold, three at once, a pet a town, the same pet twice); names of a player's
  own for theirs, and over them; a way to let one go from anywhere but the shop's card (F by one of ours, or the party's
  pane); their sounds (a yip, a hoot, a beep); a pet that does something (fetches gold off the ground, cheers a kill,
  cowers in a fight); pets for the world's own bots that they adopt in a shop, not come in with; and what a zone's crowd
  each followed by three costs a client (`--pets --spread=screen` with a hundred players), and the server's word on them
  with a crowd, measured.
- **Nothing is kept** between visits: health, items, kills, quests, gold and pets start afresh each time.

## Tests

The adventures (*Adventures*): `WorldRegistryTest` (common: two a zone, each `<zone>_<wonder>`, beneath its zone, named
beneath its wonder, no building's inside and no zone of the grid, its map's name within WORLD_INFO's 55 bytes, and every
one's number pinned, 56 to 83); `WorldMapsTest` (common/world: every wonder with a door down at it, in it or ten cells
off its edge, out in the wilds and out of every camp's reach, its pad three by two of rune floor on the roomy ground,
walked onto, its arrival clear, paired with its hall's door; the buildings' doors before the wonders'; every hall a room
as an inside is, one door of rune floor back up, left by nothing else, one region over its floor, nobody in it, its
waves of its zone's mobs, the land its wonder stands in first, beginning half the hall from its door on open floor; each
broken by hand on a copy of the Necropolis's zone or its hall); `WavesTest` (server, a hall of the test's own on a clock
of the test's own: nothing while nobody is in it, the first wave a moment after the first comes in, at its far end, of
its size; marching at whoever is in the hall ninety cells off, slowly, and striking once near; a cleared wave bringing
the next after a breather, the same mobs back for a kind's next wave; the whole party fallen clearing the hall and wave
one again; an empty hall forgetting its waves; an arrival told how they stand; a wave's mob killed dropping no gold and
not coming back; a zone with no waves having none; four rules broken by hand, each caught: the leash, the slow march, no
gold, no coming back); `ZoneDirectorTest` (a copy of the hall for Ann on the hub's own server whatever its room, a copy
of her own for Cat, a stranger, Bob into Ann's, his party's, and Dan into the copy Cat left; hosted as a building is,
the case fails); `GameClientWavesTest` (client: each word as it comes, the seconds to the next counted down and
rounded up, a hall an adventure only in the world, forgotten with a new world or match) and `HudWordsTest` (render: the
pill's words in every language); `RealNetworkTest.aPlayerGoesDownIntoTheHallBeneathTheKingsbladeAndMeetsItsWaves` (e2e: a real client
through the Kingsblade's door, the hall's first wave said coming and then under way, and back up at the wonder's door);
and the golden frames `adventure_door_wyrms_rest`, `adventure_door_krakens_reach`, `adventure_wave`,
`adventure_wave_coming` and `adventure_fallen`.

The taverns' pits (*The tavern's pit*): `ArenaTest` (common/model: the kinds and their seats, the ladder of odds and
what an offer's gold covers, who may bet on what, the book's seats, offers, bets and closing, four hundred random books
settled every way paying out exactly what was put in, and who won, a side none of whose fighters stayed losing);
`ArenaDirectorTest` (server/, the central server's side on a clock of the test's own, against a zones' director and
match servers of the test's: one challenge at a time, its seats, a lapse, a fighter leaving the tavern, every refusal's
gold given back, the book closing, the bout launched as a lobby of the arenas' and watched, a forfeit ending a bout one
side is left standing in, every fighter leaving it or its server lost giving everything back, the book's word to
someone away kept until they arrive, a seat given up, a call-off and a begin only the challenger's while it gathers, an
offer taken off, one asked out who couldn't be taken); `ArenasTest` (server/, the zone's side: a request held to a
tavern, the living and a kind there is and sent on; a stake out of the purse at once within the book's bounds, and
every coin back with nobody keeping the pit; the pit told the room and an arrival; the book's word paid before it is
said; out to a bout as through a door, the dead once they are back); `GameClientPitTest` (client/: the pit taken whole at its END, asking only in a
tavern and with the gold, a trip to a bout and back, watching with the keys only changing whom we watch, leaving a bout
for the tavern, the card through B, who won as the book is settled: a fighter who left lost however they were
placed); `PacketRoundTripTest` (ARENA); and `TavernPitTest` (e2e: a GameServer started
alone and three real clients in the Citadel's tavern, a duel challenged, refusals with their gold back, odds offered and
backed, the bout fought on the zone server's match slots and watched, its end paid out, everyone back in the tavern and
every purse the same on both ends, in about twelve seconds). Six of seven rules broken by hand were caught; the seventh
(the standing sides' own check in `winnerOf`) changes nothing the standings' filter after it doesn't already.

Curios and wildlife: `WorldMapsTest` (common/world: every zone's curios, fourteen to forty of five kinds or
more, none more than its kind's most, each out of the town and clear of the wonders, the camps, the chest's
spots, the people and the gates' arrivals, a walk from the next, with open ground five cells all round what it
stands on, or for one in the water open water round it and a shore in sight; every curio drawn standing
somewhere; `ZoneWonders` telling a curio in a wonder from a landmark in none, broken by hand),
`render/LandmarkDefTest` (one that moves shows its pictures in turn, each landmark in its own time, round the
hour with none skipped; the index's `frames`, `fps` and `sway` read; every picture as tall as its frames, each
clear at its top and foot), `render/WildlifeTest` (a lobby's map has none; a meadow of the Citadel's has what
lives on each of its grounds; the same every visit and on every client, nothing kept out of sight; only what
is near alive; half at Medium and none at Low; a rabbit bolting, stopping, hidden when chased, staying gone
while someone stands on its home and back after; a flock going up together when one bird alone is walked up
to, gone, and back where it stood; nothing ever standing where nothing could, eight people wandering a
minute and a half; nothing but what flies or pecks in a town; a frame of it allocating nothing; and every
real zone with wildlife on its own ground, on between a fortieth and a quarter of its plots: each rule broken
by hand and caught), `render/WildlifeSpritesTest` (the sheet the grid its index says, every kind's look in
it and no look nobody wears, every pose drawn in its cell and clear of its edge), `render/WindTest` (a lean
between upright and right over, the same for everyone and still on a stopped clock, a gust's crest moving
downwind, two neighbours out of step, only what grows moved) and `gl/RenderQualityTest` (the wind and the
wildlife by tier).

Wonders: `WorldMapsTest` (common/world: every zone's two, by name, out in its wilds, each with a landmark
standing in it and nothing of the zone's in it or in a mob's reach of it; `ZoneWonders`, the map audit's
rules on the maps the game loads, each broken by hand on a copy of the Necropolis's zone; no lobby's map
with one), `WorldLoaderTest` (a map's `wonders` and `landmarks` read, which wonder a cell is in),
`TileTest` (a landmark's footing: cover, nothing drawn, the ground round it under it however far in),
`LandmarkDefTest` (client/render: the strips a landmark is drawn in and how deep each is; the art against
its index), `RegionTitlesTest` (a wonder named and lettered as found), and the golden frames'
`wonder_<zone>_1` and `_2`.

Buildings: `WorldRegistryTest` (common: the three in every town, each inside named `<town>_<building>`,
its town and kind read back from it, its map's file; every zone a name of its own; the nine's numbers as
they were, the Hollow's, the Tangle's, the Aerie's, the Shogunate's and the Metropolis's and their insides' after them, a zone
added after the adventures past every one of them with its insides and its adventures after it, and every zone's number fitting
a CROSSING's byte read unsigned, a number of none the hub's), `TownsfolkTest`
(an inside's people by the name its region has, its kind's looks and count, some who strike from beside and
some from across the room, and a town no room), `TownsTest` (server: a tavern's inside settled with its
eight on its floor, the same every time, a fight in it its striker's death within ten seconds and nothing on
whoever stood by; a door in the middle of a town crossed by a step onto its step as a gate is, the CROSSING
naming the inside by its number, and refused, put back and told why while the stepper is in a fight, whom
the town wants), `ZoneDirectorTest` (an inside's seats, and a setting of seats for every zone leaving them
alone; through the tavern's door into its inside, opened on the server of the town she left though its room
is the town's, and back out to the town at the tavern's door, opened where there is room; with two copies of
the town on two servers, the tavern opened beside the copy each comes from, a copy of its own though the
other's has seats, and none kept ahead; no door ever among the ways shut), `GameClientZoneTest` (the cut
through a door naming the inside, the fade lettering its name), `WorldMapsTest` (every town's three doors in
order after its gates, each paired with its inside's door out and back, its step all threshold against a
wall, unwalked into from no nook, its sign beside it, an arrival clear of it; every inside held to the maps'
rules and to its own, one door at the map's edge, nothing walked or shot out but through it, its region over
its floor, its spawn points clear of the door: each broken by hand on copies of the Citadel and its tavern),
`WorldLoaderTest` and `MapEditorTest` (a door read, and kept by the editor), `ZoneServerTest` (e2e: a zone
server with room for one zone, the hub's, taking the tavern beside it, and a player walking in and back out
to the tavern's door) and `RealNetworkTest` (e2e, on the zone server inside a server started alone: a real
client walking from the Citadel's tavern's door into the Crown and Tankard, standing inside its door among
its people, and back out where she went in). Each rule was broken by hand to see its test fail. How it looks
is the golden frames' `doors_<zone>` (each town's tavern door as someone comes out of it) and
`inside_<town>_<building>` (all forty-two rooms, each shop's keeper behind its counter since 2026-11-29).

Shops: `ShopTest` (common: every item that lies on the ground sold, once, in the tray's order, each with
a price and words for what it does; a heart the cheapest and no more than any mob that lumbers drops, the
rest four hearts and more, at least the least a quest pays and no more than the most, the shield the
dearest; the gem's and the shield's five seconds the constants'; a keeper for every town's shop, in the
order the insides are, alone in it, with a word and no quest, ids after everyone with a quest, nobody keeping
a tavern, a bank or a zone; a buyer within a talk of the nearest keeper, the server's slack, a quest giver
selling nothing), `QuestTest` (a keeper has no quest; the givers six a zone as before), `ContentCatalogTest`
(each keeper's word and each item's words in English as the model says and in every language), `ShopsTest`
(server, on a clock of the test's own, a room of the test's own named as the Citadel's shop with Flint at
its counter and Captain Aldric across it: a shield bought, the purse's word then the item's, its number
the server's own, the journal's line; everything a shop sells at its price down to the last coin, then
refused; a coin short refused, nothing taken or given, and bought with it; a full inventory refused,
nothing taken; six and a half cells off the keeper taken and seven refused, by a quest giver refused; no
keeper in the zone, the dead, an item no shop sells and every price but the shop's refused, each in the
journal; nothing said in a match; a heart bought and used; a purse's words in order with gold picked up
between; two asking at once with the gold for one, a hundred and fifty times, one bought; a pickup at the
moment of buying, a hundred and fifty times, never an eleventh item and only what was given paid for; no
item spawned on a building's floor and ten on a town's; no fence on a door's pad or within two cells of it,
given back, three cells in put up, one off its corner running toward it only its cells clear of the door:
fifteen rules broken by hand, every one caught), `QuestPanelTest` (render: a keeper's talk their goods, each
row's Buy asking for one of its item and the card staying up, Close asking nothing, the keyboard down the
rows to Close and back, F with nothing on the keyboard closing it, laid out on four windows against the
right and its controls inside it one under another, put away as we walk off, by someone else or a click
off it), `GameClientShopTest` (the client through the real keyboard handler: F by the keeper their goods,
the keyboard down to the shield and F buying it at its price, nothing changed until the server says; its
word our gold, a notice of what was bought, coins heard, no gain rising, someone else's nothing; without the
gold or the room nothing asked and the HUD saying why, a use making room; nobody to buy from by a quest
giver or too far from the keeper; a refusal the player can mend said, one they can't or someone else's
not), `WorldMapsTest` (every shop's keeper the one person in it, behind its counter, someone to buy from
before it, three cells from every spawn point; nobody in a tavern or a bank; each broken by hand on a copy
of the Citadel's shop), `PacketRoundTripTest` (a BUY, a PURSE that SPENT, every refusal) and
`RealNetworkTest` (e2e, on the zone server inside a server started alone: a real client walking through
the Citadel's shop's door, Flint where both ends' maps stand him, a shield and two hearts bought with 300
gold, both ends agreeing on her purse and her inventory, a fourth not asked for, a heart used). How it looks
is the golden frames' `shop_keeper_<town>` (each keeper behind their counter, the coin over their plate, the
prompt), `shop_card` (the gold for all of it), `shop_card_poor` (the gold for some, the keyboard on a row),
`shop_card_full` (no room), `shop_bought` and `shop_too_poor`; `--lang=ko` and `zh_CN` for how the words fit.

Parties (*Parties*): `PartyDirectorTest` (server, in `server.cluster`, on a clock of the test's own, against a zones'
director of the test's and zone servers that note what they are told: an ask answered making a party, its asker
leading it, every zone server told it once and each member as who they are and where; every refusal (nobody, ourselves,
one of ours already, not the leader, one in a party already, no ask standing, a full party, one asked before it filled
finding it full, putting out by anyone but its leader or of anyone not in it); a no told its asker; an ask standing on
its last millisecond and lapsed past it; leaving handing a leader's party on, a party of one none; putting out; out of
the world out of it and its asks lapsing; saying yes out of a party one made meanwhile; a member arriving in another
zone told again, and nothing told when nothing changed), `PartiesTest` (server, a zone of the test's own with a town
and a camp of rats, the central server's table given by a `ZoneRules` of the test's: fellows and their hirelings on
one side every way round and a shot of one flying through another, struck once out of it; a fellow's hirelings after
whoever strikes any of the party, whom they strike and a rat in a fight with them, and a member never a quarrel; a
cross healing fellows and their hirelings and no stranger; an ask held here (nobody, ourselves, a mob, too far, one of
ours, not the leader, full) and the rest sent on; refused with nobody keeping parties; a world's bot saying no in two
to six seconds and nothing sent on; an arrival and each member told the party), `PacketRoundTripTest` (each request,
a member, an END, a word with a refusal's why and an ask's character, a name cut at a whole character, an action there
isn't refused), `GameClientPartyTest` (client: the party taken whole at its END, another's nothing to us; each word a
notice and an ask standing its minute, answered once; asking sent to the zone and what is plainly refused said here;
whoever may be asked near, a player, none of ours, nearest first, four at the most; P's card through the real keyboard
handler, Ask, Join, Leave and Put out sending what they say, Enter pressing the button the arrows are on; a fellow's
trap drawn as ours, a match afresh forgetting the party). Thirteen rules broken by hand, each caught (*Parties*). How it
looks is the golden frames' `party_pane` and `party_card`. End to end, `RealNetworkTest.twoMakeAPartyAndAreOneSideUntilOneLeaves`
(three real clients in the world on the zone server inside a server started alone: an ask from one through her zone
and the central server to another, his yes back, the party told to both, the zone's server holding them one side and
the third nobody's, his leaving told to both).

Pets: `PetTest` (common: eighteen, one a zone, each town's shop's its own and every keeper selling theirs; three at
once; a price within what quests pay, over every item and under a hireling's hour; three places packed in three bytes and
made good), `PetsTest` (server, on a clock of the test's own, a shop of the test's own: a town's pet adopted, the purse's
word then the pets'; three of one kind and a fourth refused, one let go and its place the next one's; each refusal
(another town's pet, an id that is none, another price, too far, dead, poor) taking nothing; two at once with the gold
for one adopting one, a hundred and fifty rounds; let go from anywhere, dead, an empty place answered and a made-up one
refused; kept through a death and its life after, carried out through a gate and across the control link and back,
told to the owner as they arrive, none too; gone with a leaver; nothing in a match; whoever is in sight told an adoption
and nobody out of sight, someone walking into sight told the pets after who they are, said again, and an owner walking
up to someone introduced with theirs; a third of the world's own bots with pets: eight rules broken by hand, each caught),
`RealNetworkTest.twoWalkIntoTheCitadelsShopAndOneAdoptsAPetTheOtherSees` (e2e, two real clients over real sockets: a
corgi adopted at Flint's counter, followed by it on her screen, the server's and the other's standing by, carried out
through the door into the town, and the other, out after her, told it with who she is), `HudWordsTest` (render: the pet
card's words, every pet's name and row and every notice of a pet's, in every language; a key taken out of the Korean
caught), `GameClientPetTest` (client, through the real keyboard handler: the shop's card's Pets, Adopt asking and nothing changed
until the server's word, its purse said and heard as coins, its pets ours; nothing asked without the gold, a place or at
another town's shop, and why; Let go on a second press; each refusal said; everyone else's pets theirs, ours kept through
a gate's cut and everyone else's forgotten, all of it with a new match), `QuestPanelTest` (the pet card: Pets and Goods,
Adopt asking for each keeper's own pet, Let go only on a second press within three seconds, the keyboard, laid out
against the right with its controls apart at every size with nought to three pets, put away walking off),
`PetFollowTest` (render, frame by frame with no window: three behind their owner round a wall's corner, on open ground,
in order and apart; gathered beside them, each a spot of its own, either side, facing them, sitting later; a spot in a
wall, across a stall or hidden behind one passed over; put down with a puff far off; one adopted popping in happy, one
let go puffing out; an owner out of sight forgotten; each gait; blinks and hearts, each pet in its own time; waiting
while its owner is down; ten thousand frames of twenty owners allocating nothing: four rules and the stall's broken by
hand, each caught), `PetSpritesTest` (the sheet the index's grid, a row a pet, every pose drawn clear of its cell's edge,
on its feet and a picture of its own: it found the turtle's flippers and the owlet sitting below the line, and the
frog's landing and sitting the same picture as its standing), `PacketRoundTripTest` (an ADOPT of every pet, a PURSE
that ADOPTED, each refusal, a PETS of every change in every place, a LET_GO of every place), `ReportPacketsTest` (each
named), and the golden frames `pets_gathered`, `pets_floating`, `pets_all`, `shop_card_pets`, `pet_card`,
`pet_card_full`, `pet_adopted`.

Hirelings: `HirelingTest` (common: a hireling told by their id alone, a mob's and nobody else's of the world's; as
tough as a player of their look for every look a town wears, on both ends, a blow as often as a player's primary; an
hour, which the wire carries; a price over every shop's item
and within what quests pay; hired from within a talk and the server's slack), `HiresTest` (server, on a clock of the
test's own, a town of the test's own round the hub with a camp of rats out in its wilds and Captain Aldric: one of the
town's people hired, the purse's word and the hireling's, a player of the match wearing their look and as tough as a
player of it (half the townsperson), the townsperson home at the next look; fighting as a player of their look does
(as tough, a blow every half second and no later than the next look round, their look's own walk after anyone and a
traveller's following); each refusal (poor, too far, another price, nobody for hire, wanted, dead, a full
party, a dead townsperson) taking nothing; a party of six each in a place of their own, a seventh refused, none on
another's cell or their hirer's following, stopping or put down, one let go by their place and the place hired again,
a place no party has refused; a fight of one of the party all of theirs (a player's blow and a rat's), none of their
blows on one another; one killed, their place free at once; following and put down beside their hirer; the rats fought and their kills
counting toward their hirer's quest; a player who strikes the hirer gone after and struck and a bystander never, whom
the hirer strikes and whoever strikes the hireling a fight too, a quarrel over ten seconds after its last blow; whose
blows land on whom, another's hireling's only in a fight; a hireling's blow in a town the hirer's breaking its peace,
a blow on one in a town breaking it unless their hirer is wanted; killed, the hire over and nobody scoring, someone new
hired after; a kill of a player the hirer's; the mobs setting upon them; the party falling with the hirer and back with
them, each on a cell of their own; the hire's end and letting go by place, every place told an arrival, and one carried
in never longer than a hire; through a gate carrying each one's place, look, what is left and their health, by the
control link and back (a place twice or one no party has held to what one may be), into the places they had, their
fight keeping the hirer off it; gone with a leaver; nothing in a match: twelve rules broken by hand, every one caught,
the quarrels' time once both its checks were, twelve of the party's since, and on 2026-12-07 the old rules put back
one at a time (twice as tough, a blow every 0.8s, a traveller's pace in a chase, twelve hours), each caught), `PacketRoundTripTest`
(a HIRE, a PURSE that HIRED, a HIRELING of every change in every place, every refusal, a DISMISS of every place, whom
in [44-59] and the place in [60]), `QuestPanelTest`
(render: the hire's card, Hire asking and Not now putting it away, laid out as the talk is; our own's, Dismiss on a
second press within three seconds, naming whom; staying up while whoever it is for is in reach and put away once
they aren't), `GameClientHireTest` (the client
through the real keyboard handler: F by one of a town's people their hire, Hire asked at its price and nothing changed
until the server says, Esc and walking off putting it away; its word our gold, a notice, coins heard, who walks with us
in which place and for how long, a word of a place no party has taken nowhere; a party of six by place, the soonest
hire's time, one's end leaving the rest; the hire's end said three ways; without the gold, with a full party or wanted
nothing asked and the HUD saying why; F by our own hireling their card and Dismiss on a second press naming their
place; each refusal the player can mend said; a gate keeping the party but the ids, which the next zone says, an empty
place's word forgetting whoever didn't come across, and a new match forgetting it; by a townsperson with two of ours
walking about us, nearer by turns, F asking the townsperson and the card staying on them, F with none of the town in
reach talking to ours and that card staying on ours as a townsperson strolls up, put away out of reach (the owner's bug,
2026-12-07: the old rule put back, the nearest of either and a card closing once another was nearest, caught both
ways); five of its rules broken by hand, every one caught). The golden frames' `hire_prompt`, `hire_card`,
`hire_card_poor`, `hire_card_full`, `hire_walking`, `hire_party` (the party's pane with six, the kill feed under it),
`hire_card_own` and `hire_fight`.

Taverns: `TavernTest` (common: a beer, the one drink, cheaper than a heart and no dearer than the least a mob
drops, six for less than the least a quest pays; how many drinks so much time is and each level on the millisecond
it begins; six enough and a seventh poured once one has worn off; another's time counted from now or from the last;
the level in two bits of their own, none a town's wanting someone uses; a barkeep for every town's tavern, in the
order the insides are, alone in it, with a word and no quest, ids after the shopkeepers'; a drinker within a talk
of the nearest barkeep, the server's slack, a shopkeeper and a quest giver pouring nothing and a barkeep selling
nothing; the look eased in, out more slowly, from wherever it had got to, and reset), `QuestTest` (a look never
someone else's of their own town nor another keeper's, nor worn by more than the world's count needs), `TavernsTest` (server, on a clock of
the test's own, a room of the test's own named as the Citadel's tavern with Old Garrick at its bar and Flint
across it: a beer poured, the purse's word and then everyone's DRANK and the level, the journal's line; six adding
up level by level, told only as it changed, a seventh refused until one has worn off, to the millisecond; drink
wearing off on the player tick, each level told once to the drinker and everyone else, then nothing; every update
about them saying how drunk and nothing else of it; each refusal and nothing taken; a barkeep selling no items; a
room with no barkeep; nothing said in a match; a death sobering them, the next life told sober and drinking afresh
from one; carried out through a door, by the control link and back, into the town and told there, an arrival
afresh sober; a leaver forgotten; two at once with the gold for one, and with room for one more, a hundred and
fifty times each, one poured: five rules broken by hand, every one caught), `PacketRoundTripTest` (a DRINK, a
PURSE that DRANK, a DRANK at every level, every refusal), `QuestPanelTest` (render: a barkeep's talk their drinks,
Drink asking for one and the card staying up, the keyboard, laid out on four windows, put away as we walk off),
`DrunkLookTest` (render: nothing of it sober; a figure's lean and sway within bounds, never jumping, each their own;
hiccups only past tipsy and about as often as meant, the same for anyone drawing them, a room's at many moments;
the drinker's view swaying and doubling within bounds and not at all tipsy; nothing allocated),
`GameClientTavernTest` (the client through the real keyboard handler: F by the barkeep their drinks, Drink asked
at its price and nothing changed until the server says; its word our gold, a "Cheers!", coins heard, how long for;
the DRANK ours and someone else's; how drunk from the updates, eased; without the gold or with six in us nothing
asked and the HUD saying why; each refusal the player can mend said; nothing poured by a shopkeeper; our death and
a new match sobering us), `ContentCatalogTest` and `MessageCatalogTest` (each barkeep's word and the beer's words in
every language, no plain apostrophe in formatted text), `WorldMapsTest` (every tavern's barkeep the one person in
it behind its bar; a tavern with nobody and a bank with somebody each found) and `RealNetworkTest` (e2e, two real
clients walking through the Citadel's tavern's door, Alice drinking two beers and drunk on both screens, Bob seeing
her drink each, and Alice walking back out into the town still drunk on both ends). How it looks is the golden
frames' `tavern_keeper_<town>` (each barkeep behind their bar, the mug over their plate, the prompt), `tavern_card`,
`tavern_card_tipsy` (the pill beside the purse, the notice), `tavern_had_enough`, `tavern_drinking` (the mug at our
mouth mid-gulp), `tavern_tipsy`, `tavern_drunk` and `tavern_smashed` (the room swaying, wobbling and doubling for us
more and more, a crowd at the bar, hiccups) and `tavern_crowd` (the same crowd as a sober drinker sees it);
`--lang=ko` and `zh_CN` for how the words fit.

Bots: `WorldBotTest` (common: one told by its id alone from a player, a lobby's bot, a mob, a town's
people and a traveller, the id a bot's and no mob's, a server's numbers coming round), `WorldBotsTest`
(server, on a clock of the test's own, a zone of the test's own with a town, a giver in it and his rats'
camp outside it, a giver out in the wilds and his Ogres' camp, and a gate: **a table of the zone's ways
never made on the mobs' clock** (whoever makes them the test's own, which holds each back: three seconds of
the zone played with its town's asked for once and not made, no bot about it, its mobs going on and nothing
said to stderr; made, its bots about it from the next tick; a bot sent out by the gate with the gate's table
asked for and never made, out through it all the same; it fails with a table made as it is asked for), a zone with its bots about it
as its world begins, as many as it has with nobody else in it, each a player of the match with a character
a player could pick and a name an account could have, none twice, no connection, on open ground out of
every camp's reach, about the zone, nobody counting them as players, run on the world's mobs' clock; none
in a world with no camps, and none until a server's main turns them on; walking at a player's pace (twice
a lobby's bot's), and straight across the screen at half the cells a second, as a player's A or D (the
same pace on the screen); a quest taken from its giver standing by him, its rats' camp cleared, their gold picked
up, handed in by him and paid, and on to the next; a player left be until she strikes it, then fought back
and struck; one that sets upon whoever it sees leaving her be further off than it sees and setting upon her
within it; nobody set upon in a town, from one, or across its edge from either side, but someone the town
wants, and not with someone it doesn't want in the way of the shot, breaking nothing; out of the town to
strike someone outside it, no shot of its loosed inside; holding its fire out in the wilds too while someone
stands between it and whoever it fights (it strafes round her, behind her too, where an arrow that pierces
flies on through her to him), striking her once he has gone and never him; its primary held for someone
three cells off its line far down it (its wobble) and not six off, its fan for him six off and not twelve;
set upon someone taking Nessa home, out in the wilds, loosing at him with her at his side (it never did),
never held for her lined up between them out there and held for her in a town, and held for her as anyone
when it fights someone else; a mob of its camp it holds its fire at for someone beside it (its camp's one
rat, the rat after him) let be within `NoShotMs` and three seconds, never struck past him, and not turned
on again (it stood there with its fire held as long as he did);
coming up to a camp someone is at (within twenty cells of its middle, on her screen), never into it, none
of her rats struck, and off to something else; on its way to a giver, walking on from a slow Ogre after it
and never stopping to fight it; off the cell of an Ogre it fights that walked onto it, and striking it;
mending, walking off an Ogre on its own cell (a camp of one Ogre); struck back only at another bot that is after it,
not at a stray blow of one that isn't; gold walked over and taken, and all of it dropped where it fell;
among trees, from range, no blow of a camp of Ogres landing on it over a minute and a half, three
layouts, nor of a second Ogre coming up on its other side while it fights the first; a mob after it never given up for want of a shot (a wall from edge to edge between them); mending
out of reach before going back in (hurt enough to stay out of a camp of Ogres and not enough to walk off a fight);
gold behind a wall gone on for though the way round takes it further off than it looks for gold; going out by a gate, from its pad, seen to go, the shortest way (the
gate's own table, from further than its own search goes), walking off a slow mob after it on the way; a
camp whose mobs are off after someone else left for something else; wanted, out of the town's reach the
way open (straight out being off the map); one fewer bot for every player who comes, never fewer than the
least, and back again as they go, through the gate or where players come in, safe a moment; told to
whoever is in sight as a player is, its name and character; names an account could have, none twice, mostly
words; and as a player reacts: stunned with everything ready, nothing loosed, no step, dash, blink, phase or
barrier while held nor in the moment after (a Pilot: it loosed at 200, 500 and 700ms into the stun with the
rule taken out), and back at it once it has come to; struck, not turned on the striker in its reaction and
turned on them just after, its first shot no sooner than twice its reaction from the blow; a Pilot with R,
Q, E and its primary all fitting pressing them a sixth of a second apart at the least, over seventy seconds
(every press told by what it looses: a fan's three bullets one press, a fan, a strike and a primary on one
millisecond three); aiming at someone walking straight on, on down their old way just after they turn back,
and at them again once it has seen it; in a fight with someone sidestepping as a player does, its moves
held (1.6 sharp turns a second at the most, 3.4 steps a run at the least: 2.0 to 2.1 and 2.8 to 2.9 chosen
afresh at every step, 0.9 to 1.3 and 3.8 to 4.5 held); and its ways: four bots hunting one land from one
spot after three camps of their own at the least (all the nearest, as it was); six setting off from one
place for one giver far off by ways of their own, three times the cells of the longest walked between them
(one way, six times over, as it was); exploring, a few places each on open ground out of every camp's reach,
the zone's wonder among most bots', walked to in turn, each looked about a while, then a quest; and its gold:
short of a hireling's price on with its quests, at the price off to its town's nearest person, by them a moment and
one hired, the gold spent, the price again and a second hired, and with six walking with it none more (its gold
kept); wanted by its town, or with nobody of it alive,
on with its quests, its gold kept; its fire not held for its own hireling on its line and held for someone else
there, and a player hiring by no bot's way (each rule put back the old way, and caught). Every case
plays the same from its seed; `--test_env=GRIDGAME_BOTS_SEED=<seed>` plays them all from another, and nine
seeds passed; and where players are, 2026-12-12: a quest whose land a player is in taken before another's, the
part of its land near a player set out for, its next camp the one toward them, a quest whose land is near them
gone on to from one whose land isn't, the wonder and the land's spot near them gone to see, an arrival by the
way in nearest them, with nobody in the zone none of it; and one told to go: struck down on the way and gone,
by the gate nearest by the walk and not as the crow flies, mending first, and logging out where it stands
four minutes on: each rule taken out and caught by its case, and the nine seeds passed again),
`WorldBotsZonesTest` (every zone's real map, four minutes each, its sixty-six bots and then as many players
come: as many as it has as it opens, none in a camp's reach, no error, nobody standing twenty seconds doing
nothing, quests handed in, few goals given up, none stranded, its items a batch by its ground and a chest in
each of its lands, the least it has staying once players come, **every one of the rest gone, and counted as it
went** (most by a gate or in the town: *They come and go*; all of them through its gates within three minutes
while a zone was 720 cells across, and most of them within ten but not all, four times as wide before one told
to go went), deaths now and then and not every minute, and bots off exploring, one a zone
at the least in all), `WorldBotsRoamTest` (five real zones, five minutes each of the zone's bots, a look every
50ms: out in the wilds another bot within twelve cells no more than 12% of the time, no more than 30% of it
on blocks five or more walked, and a sixteenth of 65% of the wilds' blocks stood on at the least (65% of them while a zone was 720 cells across: thirty bots stood in an eighth of a zone's in five minutes four times as wide, and sixty-six in a fifth to a quarter); in their fights 1.4
sharp turns a second at the most, 0.3 flicks straight back after a step or two, 3.6 steps a run at the
least; each of which the bots as they were broke: *As a player reacts*, *Its ways*), `WorldBotsMeetTest` (a player out
questing in three of the zones, the Citadel, the Archipelago and the Hollow, twenty minutes each after one to
set off, a player of the zone and counted as one, measured from where they are, *How many*: the three together
someone on the screen between a twelfth and a fifth of the time and someone new every twenty seconds, each zone
a twentieth to 27% and every half minute, and two fifths and more of the zone's bots within 600 cells of the
player; the yardstick's tenth to sixth is the mean of many runs, 13.4% over thirteen, and a run varies by a
couple of points. It was at least 8% and every minute in seven zones of five minutes while a zone was 720 cells
across (over nine runs 10 to 15%, every 13 to 18 seconds), and zones four times as wide had 3.5 to 3.8% and
every 53 to 58 seconds with the bots as they were). Each rule
was broken by hand to see a test fail (thirty-one: twenty-six caught; the five left are rules another rule
mostly keeps: the town check in two layers, the keep-out measured against every mob after it where backing
off already steps away from all of them, two camps both given up on by turns, which no test map has, and two
of a wanted bot's ways out of town, which the nearest gate rescues); and the ten rules of thirty a zone (a
camp seen only coming up to it, none of its mobs set upon before, a slow mob walked on from on the way to a
giver, off a mob's cell, walking off one on its own cell, fire held in the wilds, past a shot's range, for
its wobble and for its fan) each caught by its own case; and the rules of 2026-11-29 (nothing while held, one
press at a time, its reaction before it turns on a striker, noticing someone first, aiming where it saw them, its
moves held, the camps spread over, ways of its own) each taken out and caught by its own case. The first measure of how often someone meets
them, each bot a stand-in for someone doing quests, held ten a zone to "someone in sight 6% to 25% of the
time" and passed, while a player met them hardly ever: what a test measures from is the rule it holds.

Townsfolk: `TownsfolkTest` (common: one told from a player, a lobby's bot and a mob by its id alone and
a mob's id holding for it too; twice as tough as its look, on both ends; every zone's town people of its
own, a few kinds, nobody twice, some who strike from beside whoever they are after and some from across
the street, no two towns the same; everyone who lives in a town a roster character whose primary hurts
and flies, standing off within its reach), `TownsTest` (server, on a clock of the test's own, a town of
its own with players standing where the test puts them: a town settled as its world begins, the same
people on the same cells every time, spread over it, nobody counting them as players, run on the mobs'
clock, and none in a match on the same map; asleep, its people out of what the ticks walk, and among it again from the moment someone arrives in it and while it is awake (it fails with an arrival stirring nobody); asleep while nobody is near, awake as someone comes within
reach, asleep again; strolling about their homes in the town and after nobody; one rushing at the wanted
straight across the screen half the cells a second of its rush (a step across it two intervals); a blow in town making its
striker wanted and nobody else, the striker told by TCP and the one struck seeing it, striking back and
joining in breaking nothing; a fight out of every town no town's business, a blow from outside at
someone in it and from inside at someone outside each breaking it; a mob's blow (one strayed into the
town), a blow on a mob, on oneself, by nobody, of no damage, or a townsperson's own breaking nothing; the wanted killed within ten seconds with nothing
landing on a bystander beside them, their death counted, no longer wanted, nobody after anyone, and
back in their next life wanted by nobody; a wall across the town, the wanted behind it, and everyone from
the far side come round its ends and striking them; none of them firing into a wall at someone in their
reach behind it; their side everyone's but the wanted's, a shot of
someone else's flying through one and breaking nothing, the wanted's landing and keeping them wanted
longer; out of the town's reach given up on and everyone back about their homes; wanted to the last
millisecond of their time and no longer, forgiven by the next look, a blow struck again keeping them wanted, and told so; a burn's bite in
town a blow of whoever put it there; one killed scoring nothing and back at its home, whole, in its time;
leaving the world forgetting it), `GameClientTownsfolkTest` (the client: one in sight as a player is and
tougher than its look; whoever a town wants so by the server's word, among the other flags, and no
longer once dead; us too, the town we were nearest, our death ending it, and a crossing's cut and a new
match forgetting it; a townsperson's death no kill, no run, nothing in the feed; its kill of us our death
under "Townsfolk" with its look's face; nobody on the scoreboard). Each of 39 rules was broken by hand,
a line at a time, and every one failed a test (four first got through, and their tests were made to
stand on them: a mob that is really in the town, the last millisecond on the clock alone, a wall between).

Escorts: `EscortTest` (common: a traveller told by their id alone from a player, a lobby's bot, a mob and a
town's people, the id saying which traveller, a world's numbers coming round; three times as tough as their
look on both ends; the way home a gate at a time, each step a neighbour nearer, from every zone to every
other, and round a grid's empty cell, never into it), `QuestTest` (one waiting in every zone and one taken
to every zone, but a zone whose ring of travellers isn't whole yet, `Escort.ringless`, empty since the Metropolis closed the last ring, each wearing a look
of their home town's people and none of the town they wait in, a gate or two from home, no mob, nothing
said under way, no thanks; an escort picked up, failed as they fall and no longer held, picked up afresh
and brought home, never taken or handed in as a quest to kill is, one at a time, given up),
`GoldTest` (300 a gate), `EscortsTest` (server, on a clock of the test's own: taken from where they waited
by whoever stands by them, a player of the match nobody plays and counts, three times as tough; following
straight across the screen at half the cells a second of their walk (a step across it two intervals); refused
from a cell too far, from another zone, dead, and while another walks with them; **one player in the
world at a time**: refused to anyone else while someone has them, free the moment they fall (their body
still lying there), are given up or their player leaves, and another traveller anyone's still; everyone in
the zone told whether they are out at the next look, once, and every arrival as they come; a take held to
whom the central server says has them, which is told as a take begins and as an escort fails, is given
up or comes home, and a take it calls off undone and the player told; following, and put down beside a
player far off; setting upon the rats setting upon their player, their kill their player's quest's; struck
by a mob's blow and any player's but their own player's (a shot of their player's flying through them,
another's striking them), their own landing on no player, a town's people or another traveller; struck
down by another player and the escort failed as from a rat's, the KILL naming who, nobody scoring and
nothing falling; whoever strikes them in a town wanted, and out in the wilds not; killed by a rat, the
escort failed and said so, gone after a moment, carried nowhere, and taken afresh whole from where they
waited; falling with their player and back beside them as they come back, nothing lost; home in their own
town, the escort done and paid, gone after a moment, and no other zone's town home; through a gate,
carried by their health, as JSON and back, out beside their player across it as hurt as they went and
safe, the next zone saying who walks with them; a fight of theirs keeping their player off the pad and
three seconds on through; gone with an escort given up and with their player leaving; none in a match),
`ZoneDirectorTest` (who has each traveller, kept by the central server and told every zone server as it
changes and each as it registers; a second take of one someone has called off where its player is, and
their word that it is over changing nothing; through a gate still theirs; free as their escort ends, as
they go in again afresh and as they leave the world; a take by someone out of the world nobody's),
`PacketRoundTripTest` (an escort's id in a STATE, AWAY both ways, and the new words), `ContentCatalogTest` (the
travellers' and their escorts' words in every language, nothing under way, no thanks), `WorldMapsTest` (each town's traveller
in its town, nobody of the wilds one, and the way home between every two zones through the zones' own
gates), `GameClientEscortsTest` (the client: who walks with us the server's word, each change said, a
refusal naming who walks with us already, and one that someone else has them; the traveller no longer
where they waited while they walk with us, are home or are out with anyone the zone says, and talked to
again once fallen, F offering them afresh; a gate keeping the escort, forgetting which of the zone left's
travellers are out, and the next zone saying who walks with us; the gate the tracker names; a new match
forgetting it; the homecoming card's life). End to end, `RealNetworkTest.aPlayerTakesATravellerHomeThroughAGate`
over real sockets and the real director: Bob told Nessa is out with Alice and refused her, still refused
once Alice has taken her into the Necropolis, and taking her once she is home. How they look is the golden
frames' `escort_*` and `quest_giver_<traveller>`.

Quests: `QuestTest` (common: five in every zone with one quest each, a quest for every mob and each
mob one quest's, the zones' first givers' for the first nine, no look twice in a town nor the Wizard's, the counts
by the kind of mob and no title too long for the tracker; a log's rules, a quest taken once, counting its own mob while
active and no further than it asks, handed in only with every kill, given up only while active, and a
log said by someone else kept inside them; who is near enough to talk to), `QuestsTest` (server, on a
clock of the test's own: taken by whoever stands by its giver and nobody a cell further than the
server's slack; a giver of another zone, a quest there isn't and the dead refused; a kill counted for
whoever struck the last blow and nobody else, told as a kill, and nothing for someone without the
quest or for another mob; no further than it asks; handed in only with every kill, by its giver, once;
given up from anywhere, its kills lost; an arrival told to forget their log, a log carried out through
a gate, as JSON and back, put back and sent whole by the zone across, and going on from where it was;
a leaver forgotten; a match with none; a refusal in the journal), `WorldMapsTest` (every zone's givers:
the code's six for that zone and nobody else, three in its town (its traveller among them: *Escorts*), its first straight before the middle of
its region and the other in front of it too, three out in its wilds each in the land whose mob they
ask for, `ZoneNpcs`' rules, their quest for a mob of the zone's and for no more of it than the zone
has (it was no less than two thirds of them either, until a land held hundreds), someone out in the wilds with
four camps of their mob within 400 cells (thirteen and more each, as they stand; a giver moved beside another
land's camp furthest from their own is caught: 2026-12-12), every camp's middle and chest's spot out of reach of whoever stands talking
to anyone, the town's second asking for what lives nearest the town (a camp of its mob within ten cells
of the town's nearest camp: the nearest alone was a coin toss of a cell or two, and in the Tundra, the
Necropolis, the Citadel and the Dunes two lands' camps are that near); each rule broken by hand on a
copy of the Citadel's zone, a giver of the town and one of the wilds; nobody on a lobby's map),
`WorldLoaderTest` and `MapEditorTest` (a zone's people read, which land someone out in its wilds
stands in among it, and kept by the editor),
`PacketRoundTripTest` (a QUEST's every action and field, an action there isn't refused),
`ContentCatalogTest` (every giver's and quest's words in the English catalog as the model has them,
and all of them in every other language), `GameClientQuestsTest` (the client, through the real
keyboard and mouse handlers: its log the server's word and nothing else, each change said and a sync
said quietly, word about someone else nothing, the refusals a player can mend said; whoever we stand
by, and nobody outside the world; asking sent to the zone's server and changing nothing here; kept
through a gate, forgotten by a new match; F talking and then taking, handing in from the same key, Esc
closing a card before it brings up the menu, L, a quest given up on a second press, any other key
closing a card and still doing what it does, a click on a card working it and one off it closing it,
neither a shot, the wheel over the log scrolling it a row a notch, a trackpad's fractions added up, and
off it nothing), `QuestPanelTest` (the cards with no window: the talk's four stages and what its
button asks at each, laid out inside its card and clear of the middle of any window, a press and
release on one button, the log's rows in order and as many as a short window has room for, a log
longer than its window scrolled by the wheel to either end and no further, by the keyboard's way down
its rows a row at a time into view and up again, from Close to the last row, its buttons giving up the
quest their row shows, the keyboard's row let go of by the wheel, opened again from the top; giving up
only on a second press within three seconds, the keyboard about both, a card put away once we are no
longer by whoever it is with), `TextLinesTest` (a giver's sentences broken at spaces, between the
characters of a script without them, never before a closing mark), `ZoneDirectorTest` and
`ZoneServerTest` (a quest log among what is carried: across the control link, through a gate to
another server and with a zone that is moved, the client's log the next zone's), and `RealNetworkTest`
(e2e, a real client over real sockets: the Citadel's giver where both ends' maps say; his quest
refused from across the plaza and taken beside him; a rat shot dead counted on the server and on her
screen; the last of them making it ready; not handed in from the fields, handed in beside him, done
on both ends). Each rule was broken by hand to see its test fail (twenty-eight of them: none
missed). How it looks is the golden frames' `quest_*` scenes (*How it looks*).

Gold: `GoldTest` (common: every mob drops some and nobody else does, one tougher and hitting as hard
never less, a coin for so much health and so much of its blow, the ones that lumber twice the ones
that run and more, the nine sums as they stand; every quest's pay what it asks for, in tens, more for
more of its mob and for a harder one; a purse only growing, and no further than it holds; the
ground's numbers and the chest's, to the cell it is opened from), `GoldTest` (server, on a clock of
the test's own: a mob's gold on the ground where it fell, told to whoever can see it, in nobody's
purse and not its killer's, taken by whoever walks over it first, told as all they have, what they
picked up and where it lay, its going told to everyone; a Yeti's several rats'; taken at the
millisecond it has settled and not the one before, from two cells and not three, by the nearer of
two, by no mob and nobody dead; gone at the millisecond it has lain a minute, to nobody; no more than
three hundred piles, the one that lay longest making way; laid beside water it would have fallen in;
whoever dies dropping all they carry where they fell, their purse empty and they told what they
dropped, the pile there for their killer, who is paid nothing for the kill itself; back alive and
there first, theirs again; nothing dropped by someone with nothing; told only to whoever is in sight
of it, with how long ago it fell to whoever walks into sight later, its taking to whoever saw it and
nobody else; a quest's pay as it is handed in, after the quest is
said done, where its giver stands, and nothing for one a kill short or handed in twice; a purse
carried out through a gate, as JSON and back, put back by the zone across and told quietly, an
arrival at the hub told they have none, a leaver's forgotten; and the chest: one from the world's
first moment at one of the map's spots, its hoard in bounds, one more of the nearest camp's mob than
that camp has round it and none on it, a chest in another camp's land guarded by that land's and the
last kind's left dead where they fell; opened only by someone alive standing by it with every guard dead, from
the last cell of the server's slack and not a cell further, once, all of it the opener's and everyone
told who opened it, its guards' gold lying where each fell; each guard's fall and each one's coming
back told as how many guard it; an opened
chest's guards dead for good, its camp no camp of the world's; the next five minutes on, numbered
after it, never where the last stood, the same guards alive at homes round it, six times over; none
put down while someone is near every other spot, and at the one they leave; a zone with no mobs with
a chest nobody guards, and one with a single spot with its chest there every time; told only to
whoever is in sight, once, and again walked back to, its opening to whoever saw and nobody across the
zone; **a chest in each of a zone's lands at once, in a zone with the ground for it** (a map of two lands,
the orchards' two spots and the taiga's one, 1,100 cells a side; the same two lands in a zone of 420 with one
chest at any of the three spots, as zones always had: it fails with a chest a land whatever the ground, and
with one chest however much; in the wide one, one standing in each as the world begins, numbered apart, each guarded by its own land's mob,
a guard's fall told of its own chest and nothing of the other, each told to whoever comes into sight of
it; the orchards' opened six times over, its next at the orchards' other spot each time with the same rats,
the taiga's standing all along with its own yetis, their camp a camp of the world's still and none of them
fallen for the orchards'; then the taiga's opened and back at its one spot, the orchards' standing as it
stood; all of the above on maps of one land, where it is one chest as it was: it fails with every camp of
guards dropped as one is stood, with another land's guards taken for guards with no chest, with only the
first land given a chest, and with only the first chest told to whoever walks into sight); none of it in a
match, where a death drops nothing), `ZoneChestsTest` (server, every real zone on a clock of the test's own,
2026-12-12: a land of chests for each of its five lands, every spot some land's and two and more in each, a
chest standing in each at one of its own spots with that land's guards; walked land by land, each opened, gone
from its land with every other land's where it stood, and the next at another of that land's spots once its time
away is up), `WorldMapsTest` (every zone's spots: five to twelve, `ZoneChests`'
rules, out of its region, whoever stands by one out of reach of every camp's mobs; each rule broken by
hand on a copy of the Citadel's zone; none on a lobby's map), `WorldLoaderTest` and `MapEditorTest`
(a zone's spots read, and kept by the editor), `PacketRoundTripTest` (a GOLD's every action and
field, a pile's age as far as it goes, a taking by nobody, which of a purse's words are gains, an
action there isn't refused), `GameClientGoldTest` (the client, through the real keyboard
handler: its purse the server's word, each gain kept in order for the renderer and heard, a few coins
or a great deal, a purse told again taken quietly, word of someone else's nothing; dying emptying it,
the HUD saying what we dropped, no gain shown and nothing heard; gold on the ground kept while the
server says so, when it fell worked back from its word, a fortune's sum made for the renderer and a
rat's not, the same pile said again one pile, gone when taken and its going kept (by us, by another,
by nobody), one never seen not seen to go, forgotten out of sight, through a gate and by a new match;
the chest in sight
as the server says, its guards' count, gone when opened, older word of it nothing, the next zone's
numbered afresh, forgotten out of sight; **two lands' chests in sight at once both kept**, the nearer the
one drawn and asked about, word of one changing that one alone, one opened and the other standing on
whichever was numbered first, older word of the opened one still nothing, a refusal's GONE taking its own
chest and no other, the one in reach found among them, all forgotten at a crossing's cut and the next
zone's numbers its own (it fails with an opening taking every chest numbered below it, and with the first
said shown for the nearest); F asking the zone's server by the chest's number from the
last cell of its reach and changing nothing here, nothing asked while it is guarded and the HUD
saying why, the talk first when someone is there to talk to, nothing from the dead or outside the
world; the refusals a player can mend said; gold kept through a gate and the chest not, neither by a
new match), `ItemSpritesTest` (the coin and the chest in the items' atlas: in their cells, the chest
on one foot shut and open where its painter stands it, the coin gold), `ZoneDirectorTest` and
`ZoneServerTest` (a purse among what is carried: across the control link, through a gate to another
server and with a zone that is moved, the client's count the next zone's), and `RealNetworkTest`
(e2e, a real client over real sockets: no gold and no word of a chest at the hub; a rat killed, its
gold on the server's ground and in nobody's purse, nothing of it on her screen from the hub; put down
eight cells off, told it lies there; put down on it, hers on both ends and off the ground on both;
put down 24 cells from the chest, told of it, where both ends' maps have a spot, and of its guards;
beside it with its guards alive, nothing asked and the HUD saying why; its guards killed, the chest
unguarded on her screen, what fell in her reach hers and the rest still lying; opened, the hoard hers
on both ends and the chest gone from both; killed there, her purse empty on both ends, all of it on
the ground where she fell and on her screen, the HUD saying what she dropped; alive again at the
Citadel with none of it, put down where she fell, all of it hers again; and a quest handed in paying
what it says). Each rule was broken by hand
to see its test fail, a line of the model, the wire, the server or the client changed and its suite
run: sixty of them first, of which one wasn't caught, a second check that a match has no chest,
which the world's beginning already makes; then forty-three for gold on the ground and a death's
drop, of which one wasn't at first (any player in reach of a pile taking it, not the nearest: the
test's two players happened to be looked at in the order that hid it, and now stand either way
round). How it looks is the golden frames'
`gold_chest_<zone>` (each zone's chest on its own ground, guarded in four and free in five),
`gold_chest_opened`, `gold_drops` (piles of every size, one falling, one just taken) and
`gold_dropped`.

Mobs: `MobsTest` (server, on a clock of the test's own: a camp filled as its world begins, the same
cells every time, and none in a lobby's match; **every one of the sixty, at a camp of its own,
setting upon whoever comes within its reach and landing its own blow again and again, for that blow's
damage and no oftener than it may, the ones that shoot from where they stand off** (broken by hand: a
Wisp standing off past its throw and a snowball that flies two cells each struck nobody); asleep while nobody is near and nothing said of it,
awake a cell inside `Mob.WakeCells`; **asleep, out of what the ticks walk** (none of a camp's mobs among
those awake from the world's first moment, every one of them still in the registry and found by its id;
all of them back among those awake at the look that wakes their camp, and told to whoever then walks into
sight of them, who and how each is; out again as it sleeps: it fails with the camp's resting or its
stirring taken out), someone put down beside a camp asleep set upon from the next look and their shot
landing on one of its mobs, **an arrival beside a camp asleep told of its mobs in the world's next pass**
with no look between (the camp not yet awake, its mobs walked all the same; one gone before any look and the
mobs rested again by it; one arriving far off stirring nothing: it fails with an arrival stirring nobody, and
with the mobs never rested again), and **the look round waking exactly the camps someone is near** (two hundred
camps over a map 1,500 across, fourteen players put down at random, on its corners and on the lines between
the squares the camps are kept by, sixty times over: each camp awake, and whom it may go after, as every
player against every camp makes them; it fails with a looker asking no square past its own toward the east); strolling no further than a stroll from home, at a stroll's pace,
after nobody, every mob's stroll slower than its chase and none slower than a step every 300ms; setting upon whoever comes within its reach and nobody further off, each blow its own
damage and no sooner than its wait after the last, the first 0.4s after it turned on them even put
down beside it; five of a camp crowding their prey each on a cell of its own and none on the prey's; a Yeti's eight cells a
second and fifty a blow against a Jackal's seventeen and ten, and a Jackal straight across the screen half its cells
a second (its pace on the screen, a step across it two intervals); hurt, turning on whoever is near enough
to have done it; followed well past its leash, no further than its chase, giving up whoever leaves
it, home and whole after; nobody outside the leash gone after; no mob's blow landing on another while the same blow from a player does;
a mob killed scoring nothing, told once, back at its home 45s on and not three; its dead counted back
while its camp sleeps; a camp going to sleep home and whole; a mob's kill a death on its victim's
tally; an arrival still safe left alone; rooted, not walking, and stunned, not striking; round a wall
to its prey; never onto a gate's pad; and whoever is in sight told of a mob as of a player, who is out
of sight nothing), `MobRosterTest` (common: the sixty ids after the roster's, those past 127 among them, each
served by its id and nobody's pick, told from a player and from a lobby's bot by its id, the two
kinds' bands of pace, blow and health, the ones that shoot throwing no further than seven cells and
standing inside that, no hit over 55, each blow a type no character throws and shared only within a
kind, every sheet there and inside its tile and its frame), `WorldMapsTest` (every zone's camps:
sixteen at the least (the most, sixty, went with the zones made four times as wide: a zone has hundreds), as thick over its wilds as they always were (1.3 to 1.95 to ten thousand cells
walked), each saying which of the zone's lands it stands in and every zone's in five lands with two
or more in each, **one kind of mob in all of a land's camps and as many to each, five kinds a zone,
some that lumber and some that run in every zone, and every one of the sixty living in one land
of one zone**, few of the ones that lumber to a camp and more of the ones that run, out of its
region, and `ZoneCamps`' rules, scripts/map_audit.py's `camp_problems`: on the
zone's own ground, mostly open, room for its mobs, no two overlapping, 45 cells from every spawn
point and every gate's arrival; and its own, from the mobs' numbers: no two so near that a fight at
one, kept inside its leash, is in reach of the other; each broken by hand on a copy of the Citadel's
zone; no lobby's map with any), `WorldLoaderTest` and `MapEditorTest` (camps read, and kept by the editor),
`GameClientMobsTest` (the client: a mob in sight as a player is, with its own health and name; its
death a death and nothing else, no kill, run, title or feed line, nor first blood; back alive at its
camp; its kill of us our death, the feed and the death screen naming it; nobody on the scoreboard;
every mob's blow with a look and a sound), `ContentCatalogTest` (a name for each mob in the
catalog), and `RealNetworkTest` (e2e, over real sockets on the zone's own clocks: a real client told
of a camp's rats from 24 cells off, as what they are, and seeing them stroll; one shot dead from out
of their reach, dead on her screen and no kill of hers; and, put down among them, bitten to death, the
death on her tally and in her feed under the rat's name, and back in the Citadel). Each rule was
broken by hand to see its test fail. How they look is the golden frames' `mobs_<zone>_<land>`,
sixty scenes: each land's mob at a camp of its own, on its own ground, a blow of its in the air
(client/render/CLAUDE.md, *Golden frames*).

`MmoButtonTest` (the way in on the real screens: the top bar's tab bringing up the world's page and
asking nothing, the lobby left first; the world asked for once, as the character picked on the page or
the one last picked; a refusal said on the page, its way in open again), `RegionTitlesTest` (the HUD's
region named and lettered, frame by frame from a client going in and through gates: nothing before
the server places us, a region come back to within twenty seconds not lettered again, nor the zone's
region walked into from its gate, and no zone behind ever lettered in the next), `MmoWorldTest`
(server: through `GameServer` as clients drive it and the zone server inside it, each
going in by a ticket, each told only what is near them, and one walked through a gate into the next zone
there and back), `GameClientMmoTest` and `GameClientResetTest`
(the client's side: a zone server inside the one logged in to reached as that one is, the world's
server lost and gone into again, the chat saying why, refused or lost again as soon and out),
`WorldMapsTest` (the world against the maps' rules, its regions and hub; each of its zones against
the same, cut cell for cell from it, one region each and the hub only in the Citadel's, and against
its own rules, `ZoneBorders`: every pad open ground against the edge of the zone's own ground, an
arrival clear of the pads, nothing walked or shot off that ground but through a pad, every gate's pair
leading back, each rule broken by hand on a copy of the Citadel's zone too; its apron forty cells past
each border and none at the sea, no cell of it walked or flown over), `WorldLoaderTest` (regions read,
and which one a cell is in; a zone's gates, and which pad a cell is on; a map's `bounds`, its apron
drawn and nobody's to stand on or shoot over, the light turning from the edge of its own ground),
`ProjectileTerrainTest` and the client's `ProjectileFlightTest` (a shot ending where a zone's own
ground does, on the server and as the client flies it), `MapEditorTest` (the editor keeps all three,
the zones among the maps it saves and reads back), `RealNetworkTest` (two
players in it over real sockets, on the zone server inside a server started alone, on its own clocks:
in each other's sight and told who the other is, one put down a region away and neither told of the
other, back and in sight again, one walking through the Citadel's north gate into the Wildwood and
back, seen to go and standing at each gate's arrival, the last to leave closing it), `ZoneServerTest`
(e2e: a central server with a control port and zone servers registered on it, real clients: the world
played on a zone server and gone into by a ticket, which is good once, and one nobody gave refused; a
zone server stopped and its players back in at the hub on another, the chat saying why, never in the
lobby browser; one player's connection to it dropping alone, the same, into the world still there; a
zone server drained, its zone moved to another with both its players carrying what they had and
standing where they stood, never out of the world, and the drained server stopping; a
crossing into the zone across on another server carrying health, effects, inventory, cooldowns, R and
the tally to the gate's pair, and back; a crossing refused in a fight and let through three seconds
after; an arrival safe for two seconds and no longer, or until they act; a shot left behind killing,
and the kill the crosser's where she is now; a full zone refusing at its gate while no server has room
for another copy of it; a zone opened by its first arrival and closed a linger after its last, the
world's lobby kept while it lingers; and copies: a full hub refusing at the door only until a zone server
with room registers, a second copy of it opened there at once and the next going into it, a world of its
own; and a full hub's second copy opened ahead on the other server, the next two in it, nothing of either
copy seen in the other, a death in copy two brought back in copy two, and copy two, emptied once copy one
is no longer past nine tenths, closing as copy one plays on), `ZoneDirectorTest`
(server: the central server's side, against zone servers the test scripts: every zone's seats, a setting
of them read or refused, and the world's the central server's own cap, which server opens a zone, a
player told where only once expected, two arriving as
the zone opens sharing it, an "expect" never answered, a server failing to open one, a zone server
going away, going in again and a word about the arrival before, the last out closing it and a
linger, waiting for a server with room; a crossing expected across the gate carrying what it carried,
two crossing into a zone as it opens, one into a zone no server has room for going to the hub carrying
what it had and told so, one as the zone across loses its server, a kill by a shot left behind going to
wherever its maker is, a full hub refusing going in but not someone in the world already, every zone
server told which ways are shut as that changes, the last zone to close letting the world's lobby
go; a zone server draining: its zone opened again elsewhere and "move" sent only once it is open,
everyone a new arrival there on the cell they stood on carrying what they carried, anyone going in
meanwhile sent there, the zone left closed at once, a zone waiting for a server with room, an empty one
closed and one not yet open opened elsewhere; and copies: copy two opened on another server as copy one
passes nine tenths of its seats and not at them, copy one filled before anyone goes to copy two, a gate
and going in each to the fullest copy with a seat, back in after a lost server the same, an empty copy
closed a linger after it emptied but never while it is the one kept ahead, a full hub opening a copy of
itself as a server with room registers and refusing at the door only with none, and a draining server's
copy moved into another copy with room for everyone in it (their seats kept for them meanwhile) or into
one opened for them when none has; each rule broken by hand and seen failing), `ZoneServerAgonesTest` (a zone server's `zones`
counter, Allocated while a zone is open or lingering and Ready after, its room for zones from the counter,
its status line's zones) and `GameClientZoneTest` (the client's side of a crossing: the cut forgetting the zone and keeping
our own life, nothing of the zone left taken after it nor sent to it, what the next zone says before
the cut waiting for it, the join echo placing us and its inventory ours, a refusal said and the pad a
wall while we know it won't let us through, a crossing
that comes to nothing going in again at the hub, a kill made in a zone we left named by whom they
played, and the frame fading through the zone's name) and `GameClientMapsAheadTest` (the maps in the
client's hand ahead of a gate, on maps of the test's own under the registry's names with a loader that
counts what it is asked for: a gate's reach by the zone's size (40 cells in a zone 800 across, 148 in one of
2,960, and the client going by the map it is in); the zone across loaded once we are within reach of its
gate, once however many
steps, on the loaders' thread; one zone's map in hand and never two, the nearer gate's taking its place only
when it is nearer by the margin; kept a little past its gate's reach and then let go, and not begun again
until we are back in reach; the rooms behind the doors in reach beside it, a room never taking a zone's
place; the zone we leave kept and taken back the very map it was, the zone across kept in its turn, each
read once in all; a zone left and walked away from let go; a town's zone kept while we are in its building,
at the far end of a room longer than any gate's reach, and never read again behind the door; twenty thousand
looks allocating nothing; a map let go before the loaders got to it never read at all (the loaders held busy
on another by the test); every map let go with the world; a map kept made ready again by the app's own
only once the next world is drawn, on the loaders' thread, never the world being drawn; nine rules broken
by hand, each caught).

Told by range: `SightTest` (common: the cells, what a cell reaches, the hold, two players within
`Sight.Certain` always told of each other whatever way each walked, the zoom a window is fitted
with), `NearbyTest` (server: who hears a step, a shot, a blow, a kill, a respawn, a trap's end; what
an arrival is sent and who is told of them; what walking brings into sight and takes out of it;
everyone said again; a step told as a step and anything else whole; a shot told every third tick and
a bounce at once; and, over thousands of random steps, jumps, arrivals and leavers, every player's
client — a model of it, reading TCP before the tick's datagram and after — knowing exactly who and
what is in its sight after every tick; again with the listeners in three halves on threads of their
own, `nearby_test_3_halves`; all of it on a world with a gate, players crossing out through it among
the leavers, or moved out with the zone (its server draining), and arriving through it, carrying what
they had, among the arrivals), `NearbyThreadsTest` (server: the same world played twice from a seed,
its halves in the tick and on threads held back while it ticks on, every player sent the same bytes;
a half too far behind dropping those ticks' datagrams and nothing else; a world closed with ticks
waiting on its halves sending none of them; nothing handed out on the tick's thread),
`GameClientSightTest` (the client: the server's cell, a join
saying who, out of sight by the server's word, our own cell and silence, back as themselves, steps,
leavers, what lies out of sight forgotten and a fence put back), `PacketBatchTest` and
`PacketRoundTripTest` (a step's eleven bytes among whole packets), `ProjectileFlightTest` (a shot
told every third tick drawn where it was told every one), `TickDatagramsTest` (datagrams dropped
past the socket's backlog). Each of these rules was broken by hand to see its test fail.
