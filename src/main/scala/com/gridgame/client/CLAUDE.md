# client

The game client. Its menus are JavaFX (login, lobbies, character select, scoreboard); a match is
drawn with OpenGL 3.3 core into a GLFW window of its own. Every package is a Bazel library and
depends only on the ones above it (BUILD.bazel here):

```
gl                   OpenGL and GLFW primitives, knowing nothing of the game        (gl/CLAUDE.md)
audio, i18n, net     sound (audio/CLAUDE.md), the UI's text, the connection to the server (held
                     to the identity met there before: KnownServers, PinnedTrustManager; every
                     datagram from it a tick's packets under one signature, PacketBatch), where
                     "Remember me" keeps a login (LoginStore), what a match's recording is told
                     of every packet (PacketTap) and a problem report's own connection
                     (UploadConnection)
diagnostics          the client's log on disk, the match it is recording, the moments marked in
                     it, what went wrong, the run before this one if it crashed, and the problem
                     reports made of them, waiting in the outbox     (design/diagnostics.md); and
                     how the JVM keeps its heap (HeapTuning: *JVM heap*, below)
game                 GameClient: everything the client knows and does in a session  (game/CLAUDE.md)
render/projectiles   how every projectile type is drawn                    (render/projectiles/CLAUDE.md)
render/blasts        how every explosion and splash is drawn               (render/blasts/CLAUDE.md)
render               the renderer: core, the painters (world/, hud/), GLGameRenderer (render/CLAUDE.md)
input                keyboard, mouse, controller
ui, ui/screens       the menus' theme and widgets, and a class per screen   (ui/CLAUDE.md)
devtools             the benches (the render bench, the live bench, the menus'), the render audit, the
                     golden frames, the projectile gallery
.                    ClientMain (the JavaFX app, which also logs in and stays logged in:
                     design/networking.md, *Staying logged in*) and MatchWindow (the match's window)
```

The binaries sit on the libraries and add each platform's JavaFX and native jars, which the
libraries only compile against: `client` and the dev tools the build machine's (a Mac's, Linux's on
x86_64 or arm64, Windows'), and `client_windows`, `client_linux` and `client_linux_arm64` their own
system's, from any machine; `client_lib` is every library, with the build machine's jars, for the
tests.

## The two windows

When a match starts, `MatchWindow.open` hides the JavaFX stage and creates a GLFW window with an
OpenGL context. The game loop runs as a JavaFX `AnimationTimer` (it fires on the main thread, which
on macOS both GLFW and OpenGL require): it polls GLFW's events, updates the input handlers and the
controller, and has the renderer draw a frame. On game over the screen that follows (the
scoreboard, or the lobby browser if the match was left) is built on the stage while it is still
hidden, then the GLFW window is hidden and the stage shown again, on it, whole (ui/CLAUDE.md,
*Coming back from a match*); the
window is destroyed a couple of seconds later, once macOS has finished with it (`GLWindow.retire`:
destroyed straight away in macOS's own full screen, it crashed the client). Everything the renderer
reads of the game is the `GameClient`'s, which the packet thread writes (game/CLAUDE.md).

- **GLFW window swap** — hiding JavaFX Stage and creating a GLFW window avoids FBO→WritableImage pixel-copy overhead. Both use Cocoa NSWindows on macOS and coexist safely, as long as the GLFW one is never destroyed while AppKit is still busy with it (gl/CLAUDE.md, *A window macOS may still be using is retired*).
- **AnimationTimer game loop** — fires on the FX Application Thread (main thread on macOS), which is required for both GLFW and OpenGL calls. No threading complexity. On a Mac JavaFX's pulse follows the display, and the swap doesn't wait for the refresh as well (gl/CLAUDE.md, *On a Mac the match's swap doesn't wait for the refresh*). Each frame is timed on the display's cadence, not when the pulse happened to fire (`gl/FramePacer`: gl/CLAUDE.md, *A frame is timed on the display's cadence*), and everything moving is placed at that time (render/CLAUDE.md, *Everything moving is placed at the frame's time*).
- **The menus open in front** — since macOS 14 an app launched from a terminal may not take the front itself, and the menus' first window came up behind the terminal, as if the client had hidden itself. `ClientMain.bringToFront` floats the stage above everything for 400ms after it is first shown (it stays at the front when it comes down) and asks AWT's `Desktop.requestForeground` to activate the app.
- **JavaFX UI retained** — Login, lobby, character selection, and scoreboard remain in JavaFX. Only in-game rendering uses OpenGL.
- **The match draws its own pointer** — over the GLFW window the system's is hidden and the renderer draws a crosshair after each frame, where the mouse is, while the window has the focus (render/CLAUDE.md, *The pointer is ours*). The menus keep the system's, and so does the menu Esc brings up in a match.
- **Esc brings up a menu, Tab holds up the scoreboard** (in the MMO's world, the zone's map) — both drawn by the renderer over the match, which goes on under them: the menu has the graphics settings (the quality, the resolution, the camera's zoom) and the way out of the match, and has the keyboard, mouse and controller while it is up; the scoreboard, or the zone's map, is up while Tab is held, and the game is played under it (render/CLAUDE.md, *The menu Esc brings up*, *The scoreboard Tab holds up*, *The zone's map Tab holds up*; design/mmo.md, *The zone's map*). `MatchWindow` hands the input handlers the renderer's `menu`, and the renderer whether Tab (or a controller's Back) is held.
- **In the MMO's world F talks to a quest giver and L brings up the quest log** — two cards the renderer draws over the HUD (render/CLAUDE.md, *The MMO's quests*; design/mmo.md, *Quests*); and by a town's shopkeeper F brings up their goods, a third card, whose Buy asks the zone's server for one (render/CLAUDE.md, *The MMO's shops*; design/mmo.md, *Shops*). Unlike the menu they don't take the game away: the match goes on, any key of the game closes a card and does what it does, and only a click is the card's while it is up (and the mouse's wheel, which scrolls the log over it: `MatchWindow` hands the wheel to `GLMouseHandler.onScroll`). `MatchWindow` hands the input handlers the renderer's `quests` as it hands them its `menu`. **With nobody to talk to, F opens the zone's chest of gold** when we stand by it (`GameClient.openChest`; a controller's left stick pressed: render/CLAUDE.md, *The MMO's gold*; design/mmo.md, *The chest*).
- **The match is recorded, and a failed frame doesn't close the game** — each frame, every key and button, and four times a second what the client thinks of us go into the match's recording for a problem report, allocating nothing; F8 marks the moment with a picture of the frame, read back before the swap (`MatchWindow.markMoment`), and the last fifteen seconds of small ones the window keeps as it goes (`gl/FrameHistory`, read back through pixel buffers without waiting); a frame long after the last is noticed. A frame that throws takes the window down and brings the menus back with the report offered, where it used to quit the app (design/diagnostics.md).

## Diagnostics

`ClientMain.main` sets them up before anything else (`Diagnostics.install`): from then on everything
the client prints goes to `client.log` in the player's settings folder as well as the console, a
watch is kept on the JavaFX thread for freezes, an exception nothing catches is logged and noted, and
a run that never closed properly is found and offered as a report after the next login. The app's
clients are given `Diagnostics.packetTap` (`ClientMain.newGameClient`), which records a match from
its GAME_STARTING to its end; a dev tool's or a test's client, and any process that never calls
`install`, records nothing and writes nothing there. All of it: design/diagnostics.md.

`report_replay` (devtools `ReportReplay`, on `ReplaySession`, the part without a window) redraws any
moment of a reported match through the real GameClient and GLGameRenderer, from its recording; its
keys, headless options and limits are in design/diagnostics.md, *Reading a report*.

## On Linux

The same code runs on Linux (x86_64 and arm64, Chromebooks' Linux among them), with these things
of its own, each found running the client there:

- **Both windows are X11's.** JavaFX's always are (on a Wayland desktop, through XWayland), and
  GLFW is told to be too wherever there is an X display (gl/CLAUDE.md, *On Linux, GLFW runs on
  X11*).
- **Both are one app's.** JavaFX names its windows after the Application's class
  (`com.gridgame.client.ClientMain`, its X11 class), and `MatchWindow` gives the match's window the
  same (`GLWindow`'s `windowClass`): a desktop groups windows by it and finds their launcher by it,
  so the menus and the match share one entry and one icon in a dock or a Chromebook's shelf. The
  `.deb`'s menu entry claims that class (`StartupWMClass`). Under GLFW's own name, its title, the
  match was a second app.
- **The menus' stage is maximized as well as given the screen's size** (`ClientMain.start`, and
  `MapEditorApp`). Under openbox (LXDE's and LXQt's window manager) JavaFX's GTK window given a size
  settled on 200x200 as it was shown, whatever the size; maximized, it filled the screen under
  openbox, metacity, xfwm4, fluxbox and icewm, as sized it did under all but openbox. Without a
  window manager, sizes stuck either way. The same with JavaFX 21.0.12.
- **The match is as big as the menus on a scaled desktop.** X11 leaves an app to scale itself, and
  GLFW sizes windows in the screen's pixels: on a desktop at 200% the match's window filled a
  quarter of the screen and drew everything half size. `MatchWindow` gives it the menus' scale
  (gl/CLAUDE.md, *On Linux, GLFW runs on X11*). And `--quality=low` leaves the menus at that scale
  (`prism.allowhidpi` is left alone on Linux), where elsewhere it draws them at 1x for the system
  to scale up: on Linux nothing did, and they came out half size.
- **No AWT toolkit.** `setDockIcon` (the Mac's dock) asks AWT about a taskbar only on a Mac: on
  Linux the question started AWT's X11 toolkit, a thread (`AWT-XAWT`) and a display connection of
  its own, to answer no, and with it GTK warned `XSetErrorHandler() called with a GDK error trap
  pushed` at every start (Xlib's error handler is the whole process's, and the toolkit sets it).
  GLFW sets it for a moment around some of its calls, and the warning can still turn up now and
  then in a match (it did once, at no action in particular, in the matches played to test this):
  GTK only warns. The match's text is still drawn with AWT's fonts, which need no toolkit.

What it was checked on (2026-10-16, Docker on this Mac), all under Xvfb with Mesa's llvmpipe
(OpenGL 4.5 core) and openbox: the arm64 jar through sign-up, a practice match (moving, shooting, Q,
F11 and back, Esc twice to the scoreboard), a second match, and the window's close button quitting
the app; the x86_64 jar, emulated, through sign-up and a match; at 200% (`GDK_SCALE=2` on a
3200x1800 screen) the menus, a match, the pointer and the aim, and `--quality=low`'s menus; the
`.deb`s of both processors installed on a bare Debian 12 and played from there, the arm64 one
upgraded and removed too, and the map editor's beside it; the map editor's jar; JavaFX on XWayland
under weston (a probe for GLFW there: gl/CLAUDE.md). Not on a Chromebook, a real GPU, Wayland's own
scaling, or with sound: the containers have no sound card, and the client goes silent without one,
as anywhere.

## Memory and performance

The target is an old machine with little RAM. Three dev tools measure it, and any change that
could move these numbers should be checked with them rather than guessed at:

```bash
# A busy match (16 players, 150 projectiles of every type, each thrown by a character who
# throws it, deaths, explosions) through the
# real GLGameRenderer in a real window, no server: frame CPU/GPU time, bytes allocated per
# frame on the render thread, GC count, process footprint. --quality=, --players=,
# --projectiles=, --w= --h=, --screenshot=out.png. --travelling throws only projectiles that
# travel: without it the ground slams, never retired, are 120 of the 150 a few seconds in
# (render/CLAUDE.md, *The render bench's projectiles are mostly ground slams*). --effects puts a
# status effect on every player (frozen, stunned, poisoned, burning, rooted, slowed, boosted;
# every other stunned one knocked up into the air over and over),
# which the default scene has none of — off by default so the numbers below stay comparable.
# --barriers has every fourth player hold a barrier up, turning and being struck, half of them
# allies, and
# --traps scatters 30 traps of every kind, half ours and half an enemy's, some arming, some
# going off. --divider raises the wall a Teams match opens with, beside the local player, and
# --ceasefire holds every attack the way a free-for-all's opening does (=<seconds> on either to
# watch it end). --aim has us charge a shot all through the run (as the Tidecaller, begun again
# every five seconds, the aim turning), so its lane on the ground is in the frame, and --hold=<kind>
# has us aim an attack of that kind (the primary held, or a shot, blast, fan, dash, blink or trap
# taken up and never cast, as the first character with one), its aim turning round us. --hits makes
# every blow a player takes a projectile's hit (21 a second), so the hits' flashes and the blood they
# draw are in the frame (render/CLAUDE.md, *A hit draws blood*). --kills has a kill every 70 frames,
# every other one ours, so the kill feed, a kill of ours announced and our run of kills in a row are in
# the frame (render/CLAUDE.md, *A kill is announced*). The pointer is
# drawn over every frame, circling the screen, as the match's window draws it. --history keeps the
# last seconds as a match's window does for a problem report (gl/FrameHistory) and says what capturing
# cost, the swap after a capture too (with --nofinish: the swap is timed apart, `swap (wall)`, and it
# is the swap that waits if anything read the window back before it: gl/CLAUDE.md, *The history is
# read back at the top of a frame*); --history-out=dir writes the frames kept, to look at. --scoreboard holds the scoreboard Tab
# holds up over every frame (with --mmo, on a zone's map, the zone's map Tab holds up there instead), --menu the menu Esc brings up, and --zoom=100..200 is the camera's zoom
# (render/CLAUDE.md, *The camera's zoom*). --mmo draws the HUD as the MMO's world has it: with
# --map=realm/<zone>.json --at=x,y, the region stood in named and announced, and graded as its own
# (design/mmo.md; --map= takes a map anywhere by its whole path too, a scratch zone's, and --zone= says
# which zone such a map is: scripts/CLAUDE.md, *A big zone to measure on*; --ahead=<map> holds another map
# ready to draw beside the one drawn, as the client holds the zone across the nearest gate, and the heap's
# line is then two maps in hand); with it, --gold puts the MMO's gold in the frame: its chest two cells from us,
# guarded and free by turns, our purse, and gold earned every twenty frames rising round us
# (render/CLAUDE.md, *The MMO's gold*). --drunk has us smashed all through the run (the view swaying, wobbling and
# doubling in the composite's distortion, beer's bubbles up the screen, the pill beside the purse) and every player
# drunk at one of the four levels by turns, swaying and hiccupping, one of them drinking every forty frames
# (render/CLAUDE.md, *The MMO's taverns*). --pets (with --mmo) has us and every player followed by three of the MMO's
# pets, walked after them as they step about (render/CLAUDE.md, *The MMO's pets*). --spread=screen puts the --players= anywhere on the screen, not within ten cells
# of us, and keeps them there: what a zone's crowd of that many looks like (--map=realm/citadel.json
# --at=town --mmo; --at=x,y stands us on the open ground nearest to it, and says so if that is another cell,
# and --at= takes a place of the map's own by name, which is there the next time the world is made: town, camp or
# camp:<n>, gate:<side>, wonder or wonder:<n>, giver).
# --still draws the MMO's world as it stood before it lived (no wind, no wildlife, no clouds' shadows at any
# tier), to measure what they cost against: alternate runs with and without it (render/CLAUDE.md, *A world that lives*).
# `GPU's own time` is a timer query round each frame; --nofinish leaves out the glFinish that waits for
# its end (and the timer with it, which makes the swap wait the same way). **What a part of the frame costs the GPU is only to be read with frames back to back**
# (`--jvm_flag=-Djavafx.animation.fullspeed=true`, before the bench's own flags): paced at 60 an M4's
# GPU slows its clock to the work, and a part switched off saves nothing that shows
# (render/CLAUDE.md, *What the GPU's time goes to*).
bazel run //src/main/scala/com/gridgame/client:render_bench -- --quality=low

# A real session, played by an autopilot, against a server already running (start one from a
# scratch directory, where it keeps its accounts: `bazel-bin/.../server/server 25599`, with a
# `worlds` there): a real GameClient signs up and goes into the MMO's world (--mmo) or a
# free-for-all against --bots= on map --map= (its number in WorldRegistry), and is walked about by
# the keyboard handler's own keys, from camp to camp of a zone and through its town, or from place to
# place of an arena, shooting at whoever comes near; the frame loop is the match's window's. What the
# render bench can't say, since it stands still in a scene it made up with nothing on the wire: how
# far apart the frames came and how many came late, what a frame took through its swap (`frame
# through swap`: what a match's recording calls a frame's making, and where a wait on the GPU shows
# with --nofinish), what each thread of the client used and
# allocated (the packet thread's, the loaders'), the collections, how long the server took to answer
# a shot of ours, how far apart others' steps were heard and the heartbeats' round trips (--host= and
# --port= for a server elsewhere: the local Kubernetes' is 127.0.0.1:25570), and the frames that took longest to
# build, each with what came with it (a sheet uploaded, a collection, another map, someone into
# sight) and where the render thread was while it ran long (its stack, sampled every millisecond
# from five into a frame, by a thread of its own), and each world's first frame apart (through a gate,
# in at a door, out of one: its build, the longest of the thirty after it, and where all of it went,
# sampled every fifth of a millisecond from its start), and the heap: the most used and committed while
# measured, and what is live after a collection once it is over. --seconds= --warmup= --csv= (every frame, with
# where we stood), --stand (nowhere), --cross (to the nearest gate and through it, then the next
# zone's town and on; --toward=<zones> is a route: of a zone's gates into the zones it names, the one into
# the zone named last, by way of each zone's town and never a camp, so --toward=metropolis,arcanum walks the
# gate between the two both ways, town to town, and
# --toward=colony,metropolis,arcanum goes from the hub to the Arcanum; in a zone with a gate into a zone named, its
# legs go town, gate, town, gate, never a camp, and its town is the zone's own where it isn't the hub: once it took a
# point anywhere on the map and walked a busy zone's camps to it), --doors (in and out of a town's
# buildings), --wonders (to each of the zone's wonders in turn, by the way the bench finds over the map, each one reached
# said in its log with when, and in the summary: a new zone's walked to), --via=x,y/x,y/... (to each of those cells
# of the zone the walk starts in, in turn and round again, each reached said in its log and the summary, and straight out
# by the door of any building it strays into on the way: a zone's lands walked out to, its far arms, which the camp to camp
# legs, nearest first, never reach in a session), --hunt (standing to fight at each
# camp it comes to, as a player hunting its mobs does, where without it we shoot in passing),
# --still (the MMO's world without its wind, wildlife and clouds' shadows, to measure them against),
# --nohistory (without the last seconds a match's window keeps for a problem report, which the bench
# keeps as the window does), --nofinish (no glFinish, as a
# match's window draws), --character=, --lang=, and the settings' own (--quality=, --resolution=:
# at --resolution=1080 the GPU has room on a big screen, and a late frame is a stall and nothing
# else). **Compare a match with the world back to back, with the screen on and kept on**: locked, or
# five minutes idle with the screen saver up, JavaFX's pulse is a timer or the GPU is shared, and how
# far apart frames came means nothing (what a frame took to build still does); `caffeinate -d -u -t
# 1500` holds both off. To compare two builds, compile the old classes beside the new and give the
# launcher `--main_advice_classpath=<dir>` before any other flag (it reads its own flags first).
bazel run //src/main/scala/com/gridgame/client:live_bench -- --port=25599 --mmo

# The JavaFX menus: the character select screen (the panel on a page as the lobby screens frame
# it: the world behind it, the top bar), then a match start (stage hidden), a second visit, and
# the same screen idle — live/committed heap, CPU, footprint for each phase.
bazel run //src/main/scala/com/gridgame/client:ui_bench
```

On macOS both print the footprint as Activity Monitor counts it, split into `graphics`
(GPU memory), `IOSurface` (window surfaces), and `VM_ALLOCATE` (mostly the Java heap); the render
bench also prints `driver graphics`, the graphics memory the driver owns rather than the game's
textures and buffers, which is where a window's buffers are counted (gl/CLAUDE.md, *The window
has no depth or stencil buffer*).

What keeps a frame's CPU and GPU cost down, what is made before the frame that would have had to
make it, and what to measure: render/CLAUDE.md (*Performance*); the menus: ui/CLAUDE.md.

### What a client takes in the MMO's world
Measured 2026-12-12 on the M4 (4480x2404, High), the client's own heap (`-Xms64m -Xmx768m`, `--jvm_flag=`
before the render bench's flags), with the zones four times as wide (2,960 cells a side):

| | the heap, live after a collection | committed | the process (graphics, IOSurface, the heap's VM_ALLOCATE) |
|---|---|---|---|
| The render bench in a zone 800 across (the Citadel before 2026-12-11), 6 players | 22.6 to 27.6 MB | 77 to 94 | 844 to 890 MB (216, 205, 166 to 172) |
| ...in the wide Citadel's town | 102.7 MB | 176 | 949 MB (224, 205, 244) |
| ...with the zone across a gate held ready beside it (`--ahead=`: as near a gate, and in a crossing) | 194.7 MB | 336 | 1,148 MB (224, 205, 400); 1,091 at 1080 lines (187 of graphics) |
| The live bench, a session in each of the fourteen zones (five minutes hunting, four through its nearest gate and on: 28 runs) | 133 to 143 MB at a run's end, 230 with the zone across a gate in hand; at most 239 to 484 used while it played | 248 to 496 | 1,038 to 1,536 MB (273 to 301, 205, 294 to 583) |

- **Against the heap's cap of 768 MB** the most a wide zone holds live is about 200 MB with the next zone in
  hand, and 285 at the very most while that one is being made ready (render/CLAUDE.md, *A map's tables are made
  by whoever loads it*): a zone is 96 to 99 MB of it, eleven bytes a cell. The cap stands as it is.
- **What the process takes is mostly the screen's, not the world's.** The window's own surfaces (`IOSurface`)
  are 205 MB at 4480x2404 whatever is drawn, 110 in a window of 1600x900 and 70 in one of 1280x720; the scene's
  targets (`graphics`) go by the resolution and the quality (216 MB at the display's own lines, 179 at 1080,
  159 at Low). The same session in a 1280x720 window was 654 MB where it was 862 at the display's own size.
- **The render bench's 850 MB on the old Citadel, where 640 was read on 2026-12-10** (row 2's question,
  plans/mmo-bigger-world-progress.md): the bench's own window, and 30 to 40 MB of art. The build before the
  sprite quality pass (`0dd3d57`), the build after it (`5fe2684`) and the tree, each with its own art, the
  same flags, by turns: 823 and 832 MB, 862 and 869, 844 and 853 (graphics 211, 216, 216; malloc 96 to 97,
  112, 101 to 103; the heap the same). The same build in a 1280x720 window, 654. Nothing of the machine's.
- **An old machine with little RAM**: in a 1280x720 window the session in a zone 800 across was 654 MB; a
  zone four times as wide is about 80 MB more live (100 where it was 22), and two near a gate 170 more, with
  what the heap commits over them. **Nothing cheap gives a real share back without
  changing what a frame waits for**: the Tab map's picture off the heap once on the GPU (11.5 MB a zone; but a
  zone kept in hand has it made again on the loaders' thread each time it is made ready, and in and out of a
  door within that tenth of a second the world's first frame would make it on the render thread);
  `WorldData`'s tiles as bytes (35 MB a zone to 9; 78 constructions of a map in 52 files, most of them tests);
  the rock's three tables kept for the rock's cells alone (`TerrainTables.whole`, `crowns`, `grounds`: 26 MB a
  zone, nearly all of it noughts, but every rock cell drawn would look its bytes up). And what the heap
  commits at a crossing's peak stays committed in a match, where nothing collects on a timer by design
  (*JVM heap*, below): in a crossing the live bench's heap reached 310 to 478 MB used and 316 to 496 committed
  for 138 to 143 live, and the committed part stays. A concurrent collection asked for behind a crossing's dark
  would give most of that back with pauses of a few milliseconds there (`System.gc()` with
  `-XX:+ExplicitGCInvokesConcurrent`, which only a JVM flag in every launcher and packaging script turns on), at
  the price of committing it again at the next crossing: the owner's call whether an old machine wants it. Each is
  listed for whoever needs it, none done.

### JVM heap
The heap is capped and started small (`-Xms64m -Xmx768m` in the client's `jvm_flags`, and
passed through `--java-options` by `scripts/build_macos_app.sh` / `build_windows_exe.ps1` /
`build_linux_package.sh`);
the live set is well under 100MB in a match, and in the MMO's world about 110 MB with a zone ready to
draw, 96 to 99 MB of it the zone (2,960 cells a side since 2026-12-11, eleven bytes a cell; a zone 800 a
side was 12 MB, and the live set 21), and about 200 with the zone across the nearest gate in hand beside
it (render/CLAUDE.md, *A map's tables are made by whoever loads it*; *What a client takes in the MMO's
world*, above).
`diagnostics/HeapTuning` sets, at runtime so it applies to
`java -jar` too, `G1PeriodicGCInterval=30000` and `Min/MaxHeapFreeRatio=10/30`: HotSpot only
returns memory after a concurrent cycle or full GC, which a game this light on allocation
rarely triggers, so without them the heap stayed at its high-water mark in the menus. **The
timer is the menus' only**: `MatchWindow` turns it off as a match's window opens and on again as
it closes, since in a match, which fills the heap once a minute or two, it was the only thing
collecting, two pauses of 2 to 6 ms every 30 seconds (render/CLAUDE.md, *In a match nothing is
collected on a timer*).

## Packaging the apps

### macOS: proper app name/icon in Dock & Cmd+Tab

`bazel run` launches the JVM directly, so macOS shows "java" as the app name/icon
in the Dock, Cmd+Tab switcher, and Force Quit dialog — there is no supported Java
API to override that for an unbundled process (see `ClientMain.setDockIcon` /
`-Xdock:name` in `client/BUILD.bazel`, which only cover the title bar and best-effort
Dock icon). To get "Grid Game" / "Grid Game Map Editor" with the wizard icon
everywhere, build a real `.app` bundle via `jpackage`:

```bash
# Requires a JDK 14+ with jpackage on PATH (e.g. brew install openjdk)
scripts/build_macos_app.sh client       # -> dist/macos/Grid Game.app
scripts/build_macos_app.sh mapeditor    # -> dist/macos/Grid Game Map Editor.app

open "dist/macos/Grid Game.app"
```

The script builds the target's `_deploy.jar` (already carries `sprites/`, `worlds/`,
`fonts/`, `i18n/` on its classpath) and wraps it with `sprites/icon_wizard.icns` via
`jpackage --type app-image`. `dist/` is gitignored — regenerate locally as needed.

The client's bundle says it is a game (`--mac-app-category action-games`, which is
`LSApplicationCategoryType` in its Info.plist; jpackage's own is utilities): macOS 14 and later
gives a game in full screen Game Mode, first call on the CPU and the GPU with whatever else is
running held back. Only a bundle can say so, so `bazel run` never has it. That the key is
written was checked (2026-11-26); Game Mode coming on (its controller in the menu bar, F11 in
the packaged app) was not, from a session with no eyes on the screen.

### Windows: standalone .exe with a bundled runtime

The `_windows` Bazel targets (`client_windows`, `mapeditor_windows`) cross-build fine
from any OS — Bazel just packages the Windows-native LWJGL/JavaFX jars onto the
classpath, and only those (see *Bazel* in the root CLAUDE.md). But turning that into a real `.exe` (bundled JRE, no separate Java install
needed, our icon baked into the executable, optional Start Menu installer) requires
`jpackage`, and **jpackage does not cross-compile** — it must run ON Windows, since it
links a native Windows launcher against the local JDK's runtime image. This can't be
produced from this (macOS) checkout; it needs to run on a Windows machine or a
`windows-latest` CI runner.

```powershell
# On Windows, with a JDK 14+ (jpackage) and Bazel installed:
python3 scripts\generate_icon.py                # -> sprites\icon_wizard.ico (cross-platform via Pillow)
.\scripts\build_windows_exe.ps1                  # -> dist\windows\Grid Game\Grid Game.exe
.\scripts\build_windows_exe.ps1 -Target mapeditor
.\scripts\build_windows_exe.ps1 -Installer       # WiX Toolset v3 installer (Start Menu/desktop shortcut, uninstaller)
```

`-Installer` requires the WiX Toolset v3 (`candle.exe`/`light.exe`) on `PATH`; without
it, the default `--type app-image` build still produces a fully standalone, icon'd,
double-click-able `.exe` folder — just without an installer wizard. `sprites/icon_wizard.ico`
is already committed (Pillow can write `.ico` cross-platform, unlike `.icns`), so only
the jpackage step itself needs a Windows box.

### Linux and Chromebooks: the app with its own runtime, and a .deb

```bash
scripts/build_linux_package.sh                          # the client for x86_64 (or this Linux's processor)
scripts/build_linux_package.sh --arch arm64 --deb       # for arm64, and its .deb
scripts/build_linux_package.sh mapeditor --deb          # the map editor
#  -> dist/linux/<arch>/Grid Game/bin/Grid Game            the app, run where it is
#     dist/linux/grid-game-linux-<arch>.tar.gz              the same, to unpack anywhere
#     dist/linux/grid-game_1.0-<build>_<amd64|arm64>.deb    with --deb
```

The script builds `client_linux` or `client_linux_arm64`'s deploy jar here, then runs jpackage on
Linux, of that processor: on this machine if it is one, with a JDK 21 (and `dpkg-deb` and
`fakeroot` for `--deb`), and otherwise in a Docker container (`eclipse-temurin:21-jdk-jammy`, pulled
the first time, 1.3GB), which Docker Desktop on a Mac runs for either processor, x86_64 emulated (a
minute and a half for arm64 here, three for x86_64). jpackage doesn't cross-package, but Docker
gives it the Linux it needs, so both packages come from this Mac. What it makes, and why:

- **Its own runtime, cut down**: every JDK module but the incubating ones, without debug
  information, man pages or headers (170MB where the whole JDK, which the Mac and Windows
  scripts bundle, is 300). Modules aren't picked one by one: the game reaches some only now and
  then (the elliptic curves of the server's TLS are a module of their own in Java 21).
- **The `.deb` is how a Chromebook gets it**: with Linux turned on (Settings > About ChromeOS >
  Developers), a double-click in the Files app installs it, and the game is in the launcher. It
  depends on the libraries the game loads (GTK 3, libGL and Mesa's drivers, the X11 libraries GLFW
  loads, ALSA), by the names Debian 12 and Ubuntu 22.04 give them, which the "t64" packages of later
  releases provide, and on nothing else: its `control` is the script's own. jpackage's adds what it
  finds the runtime linking, by the names of the system it runs on, and built on Ubuntu 24.04 that
  was `libasound2t64`, which Debian 12 doesn't have: that package wouldn't have installed on a
  Chromebook. Built on 24.04 with the script's, it installed and ran on Debian 12. 101MB (arm64),
  231MB installed.
- **Its menu entry claims the game's windows** (`StartupWMClass=com.gridgame.client.ClientMain`,
  *On Linux* above), and is put in `/usr/share/applications` by the package's own `postinst` and
  taken out by its `prerm`: jpackage's use `xdg-desktop-menu`, which refuses wherever there is no
  `/etc/xdg/menus` (only a desktop's menu packages make one), and with it the whole install
  failed on a bare Debian 12. There `/usr/share/applications` may not be there yet either, and the
  `postinst` makes it (without, the install failed again on a fresh one).
- **Each build is a newer version** (`1.0-<UTC minute it was built>`), so installing a new `.deb`
  over an old one upgrades it: at the same version apt would call it installed and keep the old.

The deploy jars alone (`client_linux_deploy.jar`, `client_linux_arm64_deploy.jar`) run on any Linux
with Java 21 and a desktop: `java -Xms64m -Xmx768m -jar …`.
