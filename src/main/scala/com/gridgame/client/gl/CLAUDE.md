# client/gl

The OpenGL and GLFW primitives the renderer draws with. Nothing here knows about the game: the
batches, shaders, textures, fonts, the window, the post-processor, the light map, the quality tiers,
the GPU profiler.

## The files

| File | Purpose |
|------|---------|
| `ShapeBatch.scala` | Batched colored 2D primitives: fillRect, fillOval, fillOvalSoft, fillPolygon (**convex only**), fillFan (star-shaped outline, fanned from an explicit centre — stars, sunbursts, faceted hulls), fillFanShaded (the same outline shaded in three in one layer, 2n + 1 vertices: its centre, a body from part of the way out, a rim at the outline — a splat glossy at its heart and darkening to its ink at its edge, where an ink fan, a fill and a gloss were three layers blended in turn), fillFanGradient (the same outline shaded from its centre's colour to its outline's, n + 1 vertices and n triangles, a third of fillFanShaded's indices — the blasts' clouds of fire and smoke, a scorch), fillRibbon (a band given as an outer run plus the inner run reversed — crescent blades), fillRibbonGradient (the same band shaded across it, one colour and alpha along its outer run and another along its inner — a cut white-hot at its edge, the smear behind it), fillArcBand (ring segment with an alpha ramp — gauges, crescents, shockwaves), fillStarFlare (4-point glint), fillRoundedRect(Gradient), strokeLine, strokeLineSoft, and the joined strokes — strokeArc, strokeOval, strokePolygon, strokeRect, strokeRoundedRect, strokePolyline, strokePolylineTapered, strokePolylineVar (a width and an alpha of its own at every point — a limb, a comet tail, a bolt's channel), strokePolylineVarShaded (the same band in one colour along one edge and another along the other — a limb lit along its side toward the light and in shade along its far side, where a body with a stripe of light and one of shade was three bands) (see *Strokes are one band*); and the smooth shapes, whose edges fade over a pixel — fillOvalSmooth, strokeOvalSmooth, strokePathSmooth (a path stroked, open or closed, an alpha at every point, offset to lie beside it), fillRibbonSmooth (fillRibbon's band with an alpha at every point), and the HUD's panes: fillRoundedRectSmooth (a gradient from top to foot), strokeRoundedRectSmooth (a rim inside the edge, its alpha from top to foot) and shadowRoundedRect (a soft shadow round one) (see *Smooth edges*). Oval segment counts follow the oval's size on screen (`pixelsPerUnit`, set per pass). Every shape writes each vertex once and its triangles as indices (see *A shape's vertices are shared*). Supports additive blend mode toggle, plus an alpha multiplier and a scale-about-pivot applied to every vertex (`setAlphaMultiplier` / `setScaleAbout`; reset by `begin`). |
| `DrawStream.scala` | The vertices and triangles both batches build, staged in order and drawn as one draw call until the projection or the blend state changes, or a sprite wants a fifth texture (the main stream; any other, a second); its shader draws a shape's vertex (texture coordinate `UNTEXTURED`) in its colour and a sprite's as its texel tinted, from the texture on the unit its vertex names. Shadows GL's blend state, so a change draws what is waiting under the state it was asked for (see *One stream for shapes and sprites*, *A draw samples up to four textures*). |
| `TextureUnits.scala` | Which texture unit each texture the sprites waiting in a stream sample is on, up to four (no GL: `TextureUnitsTest`; *A draw samples up to four textures*) |
| `SpriteBatch.scala` | Batched textured quads with per-vertex tint/alpha, four vertices and two triangles a quad, and `drawQuad` for any four corners (the ground's diamonds), whose colour a batch made with a shader of its own can read as four numbers a quad (the ground's edges carry the layers round their cell in it), and `drawGradient` for part of a texture tinted from one colour along its top to another along its foot (a band of a lettered title's face). Flushes on texture change. `setBlending(false)` for opaque geometry. |
| `ShaderProgram.scala` | GLSL shader compilation + embedded shader source: BloomExtract, GaussianBlur, Composite (bloom+vignette+overlay, a program per combination of its parts: `compositeFrag`) |
| `PostProcessor.scala` | Post-processing FBO pipeline: Scene FBO → Bloom extract (half-res) → (at High the wide glow's quarter-res pair) → Blur H → Blur V, the wide glow added in → Composite (the bloom's targets half the size again for a dense scene: *The bloom of a dense scene*, `DenseBloom.scala`, which has its numbers and no GL). `GRIDGAME_HOLECHECK=1` clears the scene to magenta, so any pixel the terrain leaves uncovered shows. |
| `GradeLut.scala` | The composite's grade (tint, contrast, tone curve, saturation) as a 48^3 table a tone curve, made on the GPU by the composite's own lines and read in one fetch at Low (*Post-Processing*; `GradeLutTest`) |
| `GLTexture.scala` | PNG loading via STB image → GL texture (`loadInspected` lets the caller measure or amend the pixels before upload; `decode` hands them to a texture built out of them). FBO creation for render-to-texture. `padTransparent` (colour into transparent texels, cell by cell; `padTransparentRings` for many rings at once) and mipmapped atlases: `allocate`, `upload` and `halve` build one a piece at a time with halvings of its own, in small scratch buffers (`allocPixels`/`freePixels`), which the tile atlas needs (render/CLAUDE.md, *The terrain is filtered as the characters are*). `fromArgb` makes one of an AWT picture's pixels (the pointer's). `clearLevels` clears every level of an allocated one on the GPU (an atlas filled a piece at a time is read half a texel past each piece), and `copyPixels` keeps decoded pixels past `decode` (the character atlas's sheets, made ready on a thread of their own: render/CLAUDE.md, *A character's sheet costs a frame an upload*). `createCoverage`/`uploadCoverage`: a texture of coverage alone, a byte a texel, swizzled so a sprite batch reads it as white at that alpha (DisplayFont's letters, in a quarter of an RGBA atlas's memory). |
| `GLFontRenderer.scala` | AWT-based font rasterization → GL texture atlas. Rasterized at the display's pixel density (`pixelScale`) so text is sharp on HiDPI screens; metrics and sizes in units; every draw takes a `scale`. Outlined text with drop shadows, and a heavy eight-copy outline for text over the world. Three sizes (14/22/44) for everything, and the HUD's: 12 and 17, and 26 in Exo 2 Black, the numbers' face (a face of its own: `chain`, `style`, derived plain, since its black is its own weight; and a smaller page, `pageDim`). `digitsCentredOn` places a number in a box by its digits' ink (see *Rules*). |
| `DisplayFont.scala` | Titles lettered as the menus letter theirs (ui/Widgets.displayTitle): Exo 2 Black Italic, each letter inked all round and casting a hard shadow straight down, its face lit from above in three stops (`Face`: the scoreboard's gold, sky, leaf and dusk, and the HUD's ember, berry and violet). A letter is rasterized once at the display's density as two pictures of coverage, its face and its face grown by the ink (stroked as wide as the outline both ways, joined round), and a line is drawn in three passes over its letters, ink dropped by the shadow, ink, face, so one italic capital's ink never covers its neighbour's face; a face is tinted in bands at the gradient's stops, measured from the baseline. `drawGlint` runs light over a line's letters. The HUD's kill titles, FIGHT!, the respawn's seconds, GAME OVER (render/CLAUDE.md, *A kill is announced*) |
| `GLWindow.scala` | GLFW window create/show/resize, and its end: `retire` (hidden for good) then `GLWindow.destroySettled` once macOS has finished with it, or `destroy` at once for a window macOS can't still be using (see *A window macOS may still be using is retired*); a blank system cursor over it for a game that draws its own pointer (`hideSystemCursor`, not `GLFW_CURSOR_HIDDEN`: see render/CLAUDE.md, *The pointer is ours*), the system's again over a menu of its own (`showSystemCursor`), and whether the mouse is over it with the focus, and where (`readPointer`, `onPointerMoved`); on Linux, the app it belongs to (`windowClass`) and the screen's pixels a unit (`unitScale`) (see *On Linux, GLFW runs on X11*) |
| `GLFWManager.scala` | Singleton `ensureInitialized()` shared by ControllerHandler and GLWindow, which on Linux puts GLFW on X11; `terminate` leaves GLFW to the process's exit while a retired window is still waiting |
| `LightSystem.scala` | The dynamic light map (quarter-res soft blobs, multiplied in by the composite) and `LightPool`, which keeps a busy frame's strongest lights; and shade (`addShade`: up to sixteen soft ovals a frame where the ambient is less and a little bluer, laid over the cleared map before the lights are added: a cloud's shadow, render/CLAUDE.md, *A world that lives*) |
| `GpuProfiler.scala` | Dev tool: fragments shaded and GPU time per frame phase, with `GRIDGAME_GPU_PROFILE=1` |
| `FramePacer.scala` | When each frame of a window is drawn for: on the display's cadence, not when its loop happened to wake (see *A frame is timed on the display's cadence*) |
| `FrameHistory.scala` | The last fifteen seconds of what a window showed, small: every quarter second the window blitted into a 480-pixel framebuffer before the swap, that read into a pixel buffer object as the next frame begins (*The history is read back at the top of a frame*), mapped three frames on (`nglMapBufferRange`, nothing allocated) and copied into a pooled buffer, which a thread of its own encodes as a JPEG (stb). A problem report takes them with a mark, a freeze or a failed frame (design/diagnostics.md, *The seconds before*); the render bench's `--history` measures it. Relies on the renderer never leaving the scissor test on |
| `Matrix4.scala` | Orthographic projection matrix |
| `TextureRegion.scala` | Case class for (texture, u, v, u2, v2) sub-regions |

## A frame is timed on the display's cadence

A frame is begun when the window's loop wakes (the match's is a JavaFX AnimationTimer, on JavaFX's
pulse, which follows the display: below) and shown at one of the display's refreshes. The waking
wanders: on a 60 Hz iMac the match's frames began 15.7 to 17.7ms apart (1st to 99th percentile, sd
0.5ms) while the refreshes that showed them were 16.67ms apart, and everything moving placed by when
its frame began was drawn up to a millisecond too far on in one frame and as much too short in the
next. So `FramePacer` gives each frame the last one's time plus as many refreshes
(GLFW's video mode; 60 Hz when it is unknown) as have passed, when the gap is that to within 3ms (or
0.4 of a refresh, above 133 Hz), pulled a tenth of the way toward when it really began: it keeps the
loop's phase and its pace (a display a little off its nominal rate included) without its wander. A
loop on another cadence, its gaps off a whole number of refreshes by the same amount frame after
frame (no vsync, a 60 fps loop on a 144 Hz screen, a loop that doesn't keep up), is taken as it
comes, as is a gap of more than four refreshes (a stall). `MatchWindow` paces its frames with one and
hands the time to the client (render/CLAUDE.md, *Everything moving is placed at the frame's time*);
the gap it really took is what the match's recording and a hitch are told. `FramePacerTest` pins
it.

JavaFX's pulse is the display's own on macOS (QuantumToolkit's `nativeSystemVsync`, a CVDisplayLink
glass makes as it starts) only if that link could be made: with the screen locked or the display
asleep it can't (`CVDisplayLinkCreateWithActiveCGDisplays error: -6661` in the log), and JavaFX
pulses on a timer instead, every 16-18ms whatever the display does. A dev tool run then (a bench, a
measurement of frame timing) sees frames a player never would, so measure timing with the screen
on.

**On a Mac the match's swap doesn't wait for the refresh** (`MatchWindow`, `GLWindow.setVsync`).
JavaFX's pulse already follows the display there, and it skips a pulse while the one before is still
running: with vsync on, a swap waiting for the refresh ran past the next pulse whenever the frame
finished late in its refresh, that pulse was skipped, and the frame came a refresh late. Measured in
a free-for-all against five bots on the Hive (4480x2404), the swap took 8-14ms and now and then 22, and
frames came a refresh late 37 and 110 times in 2,400 at High, and 782 times at Medium, where the
GPU's part of a frame was half as long; with no vsync, 13 to 27 times at High (frames the GPU took 13ms
or more over, in a fight: the frame's whole budget at that size) and 4 at Medium. The swap still
takes about as long as the GPU's part of the frame. Only where JavaFX's pulse is the display's
(QuantumToolkit's `nativeSystemVsync`, read by reflection; it isn't with the screen locked), and only
on a Mac: elsewhere JavaFX's pulse is a timer of its own, and vsync is what keeps frames on the
refresh.

## The history is read back at the top of a frame

`FrameHistory.capture` blits the finished frame into its small framebuffer before the swap, and
`beginFrame` reads that into a pixel buffer object at the top of the *next* frame, before anything
is drawn. Both used to happen in `capture`: blit, then the read, then the swap. The read itself
returned at once (the render bench timed the capture at under a millisecond, which is why it was
taken for free), but **the swap after it waited for the GPU to finish the frame**: 10.7 ms on
average, 13.4 at most, where a swap otherwise takes 0.4 (M4, OpenGL on Metal, High at 1080 lines;
`render_bench --nofinish --history`, which times the swap and the swap after a capture apart). So
four times a second a frame took 8 to 16 ms to make instead of 2, and whenever the GPU had more than
a refresh's worth still to do, in a fight or beside another program drawing, the next pulse was
missed: a frame skipped.

That was found in a player's own recording (2026-11-26, the MMO's world, hunting a camp's mobs, High
and then Low at 1080 lines): 5.3% of frames made in 8 to 16 ms, 250 to 268 ms apart, and every gap
of 33 ms in five minutes straight after one of them that ran to 16 to 24. No bench had it: the
render bench times a frame to before its swap, and the live bench kept no history. The live bench
keeps one now and times a frame through its swap, as a match's recording does (`frame through
swap`). Hunting in the MMO's world, two minutes each, the old class put first on the classpath and
the new alternated (`live_bench --mmo --hunt --nofinish`):

| | frames over 8 ms in the making | over 16 | p99 | refreshes skipped (a gap over 25 ms) |
|---|---|---|---|---|
| High at 1080 lines, read before the swap (two runs) | 427, 444 | 9, 17 | 15.0, 15.1 ms | 3, 5 |
| High at 1080 lines, read at the next frame's top (two) | 1, 1 | 0, 0 | 3.7, 3.6 ms | 0, 0 |
| Low, read before the swap | 104 | 0 | 10.3 ms | 1 |
| Low, read at the next frame's top | 1 | 0 | 3.5 ms | 2 |
| On the local Kubernetes (kind: a zone server in Docker's VM), High at 1080 lines, read before the swap | 420 | 21 | 15.3 ms | 17 |
| The same, read at the next frame's top (two) | 1, 4 | 0, 3 | 3.8, 3.8 ms | 0, 2 |

(The gaps left are 22 to 29 ms after a frame made in a millisecond: a pulse that came late, not a
frame that ran long.) It was the same stall on the cluster as off it, and nothing of the network's:
the player's own hour there had every one of 7,319 heartbeats answered (a round trip 2.2 ms at the
median, 5.8 at the 99th percentile, 34 at most), no datagram landing within 5 ms of the one before
it (nothing held and let go together), no correction of where they stood, no shot unanswered (23
ms at the median, 33 at most), and the zone server's own ticks no more than 5 ms late at the 99th
percentile; the bench's shots, others' steps and round trips came the same from the cluster as from
a server on the Mac itself. **Anything that reads the window back belongs at the top of a frame**, when
the GPU has nothing of ours queued: a read, a query's result, a `glFinish`. The render bench's own
timer query round the frame does the same to the swap (0.4 ms became 11), so it is left out with
`--nofinish`. F8's picture of the frame (`MatchWindow.markMoment`) still reads the whole window
before the swap and waits for it: once, at the player's asking.

## A window macOS may still be using is retired

`glfwDestroyWindow` frees GLFW's record of a window while AppKit can still hold the NSWindow and
GLFW's view in it: measured, both lived on 50-200ms after it returned, windowed, in F11's full
screen and in macOS's own. GLFW's view reads that record whenever AppKit asks it anything
(`-[GLFWContentView isOpaque]` is `[window->ns.object isOpaque]`). In macOS's own full screen (the
green button, ⌃⌘F) AppKit is still taking the window out of it when `glfwDestroyWindow` returns,
and redraws the view on the way: a Core Animation commit asked the view whether it was opaque, and
the client crashed in `objc_msgSend` at the end of a match (2026-10-09). So a match's window is
never destroyed at once (`MatchWindow`):

- `GLWindow.retire` takes it off the screen, so the menus come straight back. It puts the
  system's arrow back first; in GLFW's own full screen (F11) it turns auto-iconify off, or losing
  the focus as it hides would minimise it into the Dock, and leaves that full screen once hidden, so
  a display mode GLFW changed is put back while the record still exists. On macOS it then closes
  the NSWindow, as `glfwDestroyWindow` would, with `releasedWhenClosed` off so it stays alive for
  GLFW, which still needs it and only ever releases it by closing it; `destroy` releases it after
  `glfwDestroyWindow`. Hidden alone, a window stays in macOS's own full screen, its Space with it,
  for good; taken out with `toggleFullScreen:`, AppKit puts it back on the screen, over the menus,
  as the animation ends. Closed, the Space goes and nothing comes back.
- `GLWindow.destroySettled`, every quarter second from `MatchWindow`, destroys it once it is out of
  macOS's own full screen (asked of AppKit, `styleMask`: GLFW has no word for that full screen) and
  has been off the screen two seconds; AppKit dropped its own references to it 0.2-0.7s after the
  close. It also puts back away any retired window AppKit has shown again, which it does to one
  closed while it was still going into its full screen: the Space goes, the window stays on screen.
- `GLFWManager.terminate` leaves GLFW to the process's exit while one is still waiting, since
  `glfwTerminate` destroys every window there is.

It was rare because macOS 26 zeroes a freed block: the view mostly read nil and nothing happened,
and it crashed when the block had been handed out again first, here to the scoreboard being built
in the same moment. Under `MallocZeroOnFree=0 MallocScribble=1` freed memory reads `0x55…` instead,
and every stale read crashes. A throwaway harness that opened a `GLWindow` from JavaFX, put it in a
full screen and closed it as `MatchWindow` does, run that way: destroyed at once, a window in
macOS's own full screen crashed at the first close in 6 runs of 6; retired, 22 closes in 22
survived: 17 in macOS's own full screen (4 with a new match opened 0.3s after the last, 5 closed
while it was still going into it), 3 in F11's and 2 in a window. No Space was left behind, and no
window came back but the one AppKit shows again mid-transition, put away within 0.3s.

## On Linux, GLFW runs on X11

LWJGL's GLFW (3.5 before release, in LWJGL 3.3.4) has both of Linux's display systems in it, and
given the choice takes Wayland wherever there is one: GNOME and KDE now, a Chromebook's Linux.
JavaFX's windows are always X11's, on a Wayland desktop through XWayland, so `GLFWManager` has GLFW
use X11 too wherever there is an X display (`DISPLAY`), and only otherwise choose for itself. On
Wayland GLFW can neither give a window its icon nor place it, and `GLWindow` does both (`setIcon`,
the centring in `create`): each printed a GLFW error with a stack trace, in a probe doing as
`GLWindow` does under weston with XWayland (2026-10-16). On X11 there both did their job, and the
context (OpenGL 4.5 core, Mesa) was the same.

Two things X11 leaves to the app, which macOS's GLFW does itself:

- **Whose window it is.** A desktop groups windows, and finds their launcher, by their X11 class
  (`WM_CLASS`; a Wayland app id). GLFW names a window after its title unless told, so `GLWindow`
  takes a `windowClass`, and the client gives the name JavaFX gives the menus' windows
  (client/CLAUDE.md, *On Linux*).
- **How big a unit is.** On X11, GLFW sizes a window and places the pointer in the screen's pixels,
  where a desktop scaled to 200% has every app draw twice the size. Given the size of the menus
  in their units, the match's window filled a quarter of such a screen, and everything in it was
  drawn half size. `unitScale` (the menus' scale, JavaFX's `Screen.getOutputScaleX`, on Linux) makes
  the window that many pixels a unit and gives its size and the pointer in units, as macOS gives
  points: the framebuffer is in pixels, so the renderer sees a HiDPI screen as on a Mac (fonts at
  `fbWidth / width`, the quality tiers' `sceneScale`). With `GDK_SCALE=2` on a 3200x1800 screen
  (Xvfb), the window then filled the screen, laid out as at 1600x900, its text sharp, its pointer
  and aim where the mouse was. Windows sizes a window in pixels too, and likely has the same
  trouble; `unitScale` is left at 1 there, unchecked.

## The window has no depth or stencil buffer

Nothing is drawn with a depth or a stencil test: the world is drawn in painter's order into the
post-processor's targets, which have neither, and the window only takes the composite, the
overlay over the world and the HUD. So `GLWindow.create` asks GLFW for neither buffer
(`GLFW_DEPTH_BITS` and `GLFW_STENCIL_BITS` 0). GLFW's defaults ask for both, and macOS gave the
window 32 bits of depth and 8 of stencil a pixel, held for the whole match: 18MB of graphics
memory at 2560x1440, 56MB at 4480x2520. Measured with `footprint` on a match's frames at
2560x1440, the driver's own graphics memory (`Owned physical footprint (unmapped) (graphics)`,
which the render bench prints as `driver graphics`) went from 65 to 46MB; every golden frame is
byte for byte what it was.

## Batch Management
`RenderContext` has `beginShapes()` / `beginSprites()` / `endAll()`, which every painter draws through, to minimize state transitions. Only one batch (shape or sprite) is active at a time; calling `beginShapes()` while the sprite batch is active suspends the sprite batch and resumes the shape batch on the same stream, and vice versa, which draws nothing by itself. A batch's own `begin` and `end` (and `endAll`) still draw everything waiting, so code that binds a framebuffer, sets a viewport or uses another program between them is drawn where and how it was.

### One stream for shapes and sprites
The renderer's `ShapeBatch` and `SpriteBatch` write into one `DrawStream`: the same vertex layout
(position, texture coordinate, colour: a shape's vertex carries `DrawStream.UNTEXTURED`), one
shader whose fragment is the shape's colour or the sprite's texel times its colour (the very
expressions the two shaders had), one pair of rings. A draw call is made only when what the GPU
must know changes: the projection, the blend state, or a fifth texture for the sprites waiting
(below, *A draw samples up to four textures*; it was any other texture). The two batches used to be a stream each, so every switch between them was a draw
call, and the depth pass switches at every wall and shot: a busy frame (the Hive, 16 players, 150
projectiles that travel) made about 205 draw calls, of which ~105 were switches; it now makes
60-70. GL's blend state is shadowed (`DrawStream.blendAdditive` / `blendEnabled`): a batch sets it
where it used to call `glBlendFunc` / `glEnable`, and only a real change draws what is waiting
first, under the state it was asked for, so each triangle is drawn exactly as before — including
where one batch left the state for the other (sprites begun after additive shapes draw additive,
as they always did). Every golden frame at every tier is byte for byte what the two-stream build
drew (the projectile and blast gallery's 83 sheets differ from the build before both changes only
by the composite's three single pixels, below). Measured back to back (2026-11-08, M4, 4480x2404, Low, four pairs):
frame build CPU 1.88 → 1.74 ms; the GPU slightly less. A shape's vertex is 32 bytes where it was
24, which is why it isn't more: on a machine where a draw call costs more than here it is. Code
that sets GL's blend state itself must leave it as it found it (the composite does) or tell the
stream (`blendChangedElsewhere`); a new context resets the shadow (`GLWindow.create`).

### A draw samples up to four textures
The depth pass draws a diagonal of the map at a time: its walls and props from the tile atlas, then
whoever stands on it from the characters' atlas, an item from the items', a rabbit from the
wildlife's, and back to the tile atlas for the next diagonal. With one texture to a draw, each of those
changes was a draw call: 63 of the 93 a frame in the Citadel's town at High (16 players, 15 shots), 54 of
78 in the Wildwood at Medium, 43 of 70 in an arena at Low. So the main stream's sprites may sample four
textures between them (`DrawStream.UNITS`), each bound to a texture unit of its own as the draw is
made (`TextureUnits` says which: the unit a texture is on already, or the first free), and a vertex
carries its sprite's unit as a ninth float. A change of texture is a draw only when a fifth is wanted:
29, 24 and 27 draws a frame in those three, none of them for a texture.

- **Two programs.** A draw whose sprites sample two textures or more is made with `FRAG_UNITS`, a branch
  a unit choosing the texture (a sprite's vertices all name one unit, so a 2x2 block of fragments takes
  one branch, and samples with its derivatives as ever); a draw of one texture, or of shapes alone, is
  made with `FRAG`, the program every draw was made with, its texture on unit 0. One program for all
  cost the GPU 2% more in the town than the build before (its branches in every fragment of the ground
  and the HUD, which are one texture each); with two, it costs less.
- **The same pixels.** The texel is the same texture's at the same coordinates, times the same colour,
  and the triangles are drawn in the order they were asked for: every golden frame at every tier is byte
  for byte what the build before drew.
- **Nothing is drawn into while it is on a unit a program names.** That is GL's feedback loop (what is
  drawn is undefined), and `FRAG_UNITS` names all four units whether a draw samples them or not: the
  composite leaves the scene, the bloom and the light map on units 0 to 2, and the light map is drawn
  into again the next frame. A draw made with it unbinds each of units 1 to 3 it doesn't sample that may
  hold a texture (`unitHeld`; the post-processor says it bound them: `texturesBoundElsewhere`), and binds
  unit 0 last, so that the unit left active, which a texture is bound to for an upload, is 0 as before.
  `FRAG` names unit 0 alone, as it always did.
- **A stream made without the second program** (the ground's edges, the projectile gallery's) has one
  unit, and draws at every change of texture, as before.

Measured back to back (2026-12-08, M4, 4480x2404, frames back to back, four alternated pairs each, the
old classes against the new):

| Scene | draws a frame | frame build, CPU | GPU's own time |
|---|---|---|---|
| The Citadel's town, High (`--map=realm/citadel.json --at=406,422 --mmo --projectiles=15`) | 93 → 29 | 1.19 → 1.11 ms | 5.03 → 4.80 ms |
| The Wildwood, Medium (`--map=realm/wildwood.json --at=490,470 --mmo --projectiles=15`) | 78 → 24 | 1.13 → 1.03 | 3.88 → 3.70 |
| The Hive, Low (16 players, 15 shots, effects, 4 blasts, hits, kills) | 70 → 27 | 1.15 → 1.06 | 2.94 → 2.90 |
| The Hive, High, 150 shots, 12 blasts, barriers, traps | | 2.27 → 2.25 | 8.75 → 8.54 |

The CPU's saving is the driver's work for each draw and each mapping of the rings; the GPU's, what
a draw costs it to begin. Paced at sixty, as a player plays, neither shows on this machine, which has
room to spare at either end. On a driver where a draw costs more than Apple's it should be more (not
measured: only this Mac was at hand). Allocation is what it was.

**Never upload a batch with a plain `glBufferSubData` at offset 0.** `ShapeBatch.flush` /
`SpriteBatch.flush` append into a GPU ring buffer and map it with
`GL_MAP_UNSYNCHRONIZED_BIT | GL_MAP_INVALIDATE_RANGE_BIT`, orphaning the whole store when
the ring wraps. Rewriting bytes a queued draw still reads makes the driver stall until that
draw retires: measured per flush on this machine, plain `glBufferSubData` costs **70us**
whatever the offset, orphan+`glBufferSubData` 3.7us, and the unsynchronized mapped range
**0.4us**. At ~110 flushes a frame that difference was the whole frame budget — a single
330-vertex HUD flush was stalling for 1.7ms. The ring plus orphan-on-wrap is what makes
`UNSYNCHRONIZED` safe: no byte is ever rewritten while a draw that reads it is in flight.

Both batches map with `nglMapBufferRange` (a raw address) rather than `glMapBufferRange`,
which wraps every mapping in a new `ByteBuffer` because each flush maps a different range,
and write vertices with `MemoryUtil.memPutFloat` into their staging memory rather than
`FloatBuffer.put`. That makes a primitive's cost its arithmetic: the puts' limit checks and
position stores were the largest single cost of building a busy frame. Every primitive must
reserve its vertices and indices with `ensureCapacity` before writing them; `vertex` and `tri`
only have a backstop.

**A shape's vertices are shared.** Every `ShapeBatch` primitive writes each of its vertices once
and then its triangles as 16-bit indices into them, counted from the flush's first vertex
(`glDrawElementsBaseVertex`), into a second ring beside the vertices' (mapped the same way): a fan
of n triangles is n + 2 vertices where it was 3n, a band of n quads (a ring, a stroke, an arc) 2n + 2
where it was 6n, a rect 4 where it was 6. A sprite is four vertices, its two triangles from one
element buffer made once for every flush. The triangles are the ones drawn before, in the same
order, from the same floats: a shared vertex is the same expression on the same inputs in every
triangle that uses it (the closing point of an oval is still its own vertex, since the table's
sin(2π) is -2.4e-16, not 0). So the frame is the same to the bit, which is what keeps this true:
every golden frame at every tier, and the projectile gallery's sheets of every projectile and every
blast, compared byte for byte with the build before. A new primitive keeps it so by writing its
vertices in the order its triangles first use them and its triangles in the order it would have
drawn them. `polyStroke` and `smoothMitres` work out each edge's normal once (`edgeNormals`) for
the points at both its ends, which each used to work it out for themselves, to the same floats;
the rounded rectangles' corners come from tables made once with the arithmetic each point used.
Measured back to back on the Hive (High, 2560x1440, 16 players, 150 projectiles that travel,
four alternating pairs): 259,000 shape vertices a frame became 112,000 and 11,000 sprite vertices
7,300, and a frame took a fifth less CPU to build (mean 2.01 → 1.59 ms, median 1.81 → 1.38),
allocating nothing more. Of the 130 or so draws a frame, about 75 are a switch between the shape
and the sprite batch and 40 an additive toggle (a blast's sparks, mostly); each is a draw call,
which on this machine is where the driver spends most of its time.

## Rules the primitives follow

- **Fonts are rasterized at the display's pixel density** (`GLFontRenderer`'s `pixelScale`,
  made again if the window moves to another screen): rasterized at 1x and magnified, all text
  on a HiDPI screen — the HUD included — was soft.
- **A glyph is made before the frame that first draws it** where that can be known. One made on
  demand is rasterized by AWT and uploaded into its page inside the frame, 0.3 to 1 ms each, into a
  page the frame is being drawn from. So a font is given what it will write as it is made
  (`prewarm`): the language's catalog (`Messages.currentCodepoints`), printable ASCII for a name
  (`GLFontRenderer.Ascii`), and for the two fonts that only write numbers their figures and signs
  (`Figures`: the damage numbers' and the HUD's had none made, and the first blow, cooldown or
  gold of a match made them where it fell). `DisplayFont.prewarm` is the titles'. A glyph's place in
  its page depends on what was made before it, so a change to what is prewarmed moves text's edges
  by a level or two of 255 in the golden frames, and nothing else.
- **A number in a box is placed by its ink, not by its line** (`GLFontRenderer.digitsCentredOn`).
  Every font in the chain draws on the tallest one's baseline, Noto's, so a line is much taller
  than Exo 2's digits and they sit low in it: at 44, 7 units lower than Exo 2 alone would put
  them, in a line 66 tall. The K/D counts, drawn a fixed 18 below the top of their 56-unit
  panel, hung half out of its bottom.
- **Strokes are one band** — `strokeOval`, `strokeArc`, `strokePolygon`, `strokeRect`,
  `strokeRoundedRect` and `strokePolyline(Tapered)` build one strip whose neighbouring segments
  share their edges (ovals as a band between an inner and an outer ellipse, polygons and
  polylines mitred at every corner). They used to be a separate quad per segment, which overlap
  on the outside of every bend and leave a notch inside it: with any alpha below 1 every joint
  blended twice, so rings, auras and shields came out beaded, the wave crescents' rims dashed,
  and lightning a chain of translucent rectangles. Anything drawn as a chain of `strokeLine`s
  that bends and isn't opaque has the same fault — use `strokePolyline`.
- **Oval segment counts follow their size on screen** (`ShapeBatch.curveSegments`): enough that
  no chord strays a pixel from the curve, and no more, from `pixelsPerUnit`, which the renderer
  sets for each pass. A ring 30 units across was a visible sixteen-sided polygon on a HiDPI
  screen, and a spark a few pixels wide was given twenty segments. Now big ovals get more and
  small ones fewer, and at Low the whole world is drawn smaller, so a weak machine builds a
  fraction of the vertices. A request under 10 is a shape (a hexagon drawn as a 6-segment oval)
  and is left alone.
- **A busy frame keeps its strongest lights** (`LightPool`) — it holds 96, and when full a new
  light replaces the weakest if it is stronger. It used to drop whatever came after the 96th, in
  depth order: an explosion's flash, added last, went missing in exactly the fights that have
  explosions, and lights blinked as entities moved between cells. `LightPoolTest` pins it.
- **Smooth edges** — every shape above has a hard edge, which a pixel is either inside or not, so
  a curve or a slanted line is a staircase, and at Low, under a pixel a unit, a coarse one. The
  smooth shapes (`fillOvalSmooth`, `strokeOvalSmooth`, `strokePathSmooth`, `fillRibbonSmooth`) fade
  each edge out over one pixel of the target (`pixelsPerUnit`), centred on the edge: a fill is inset
  by half a pixel and ringed by a band from its alpha to none, a stroke is a core with such a band
  either side, and a line thinner than a pixel is drawn a pixel wide and as much fainter. A smooth
  edge shows a polygon's corners a staircase hid (a dot drawn with eight segments read as an
  octagon), so their ovals take as many segments as keep every chord within a quarter of a pixel of
  the curve, up to 256 (turned step by step past the sine table's 64). Their paths are mitred as
  *Strokes are one band*'s are, and pointed out of a closed path whichever way round it runs, so
  `strokePathSmooth`'s `offset` can lay an ink line just outside a rim. They cost about three times
  a hard stroke's vertices, so they are for what the eye rests on: our aim (render/CLAUDE.md, *An aim
  is drawn in one hand*), and the HUD, whose panes are rounded rectangles drawn smooth
  (`fillRoundedRectSmooth`, `strokeRoundedRectSmooth`, `shadowRoundedRect`: each corner a quarter turn
  in as many segments as keep its chords within a quarter of a pixel, every point's fade laid along its
  corner's own radius). Hard-edged, their corners were staircases beside the menus' smooth glass.
- **A filled outline is only as good as its triangulation** — `ShapeBatch.fillPolygon` fans
  from vertex 0, which is right for a convex part and wrong, silently, for everything else:
  the stroked outline beside it keeps tracing the true shape, so the result reads as a
  rendering glitch rather than as geometry the renderer cannot express. That is why a
  throwing star built as a polar radius per vertex came out as a crumpled dart, and why
  both crescent blades filled their own hollow and read as grey slabs. `fillFan` (fan from
  the centre the radii were measured from) and `fillRibbon` (quad per segment across a
  band) cover the two shapes that kept being asked for, and `GRIDGAME_POLYCHECK=1` makes
  the failure loud instead of silent. The same flag prints `[FOLDED]` for an open stroke wider than its
  bends can carry (`checkFold`): its inside edge runs backwards and it draws as facets.

## Post-Processing
Settings in `PostProcessor`: `bloomThreshold`, `bloomStrength`, `vignetteStrength`, `toneMap`.

**The composite's distortion carries a drunk's view too** (design/mmo.md, *Taverns*; render/CLAUDE.md, *The MMO's
taverns*). The part it is a program for (`DISTORT`, a moment's: a blast's warp) is drawn while a blast shakes the
air or while the player is drunk (`PostProcessor.drunk` over nothing), and inside it, each under a uniform's branch
as the warp is, the drunk's: the picture wobbling (two slow sine waves across it), a second image of the scene a
little way off mixed in (`uDrunkGhost`, which `render/DrunkLook` drifts apart and back together), and after the
vignette a warmer grade and edges darkening on a beat. No program was added: a frame neither drunk nor shaken is
drawn by the programs it always was, and one shaken by a blast with nobody drunk has the drunk's branches untaken
(`uDrunk` is set to nothing whenever the program is drawn). The light map is still read where the scene wasn't
wobbled, which is a few pixels off at the most and soft anyway.

**The composite is a program per combination of its parts.** It was one shader that branched on
uniforms for the sharpen, the bloom and its wide half, the light map, the grain, the tone curve
(ACES, softClip, or a mix), and the moment's effects (an explosion's warp, a hit's colour split and
red edge, the fade in). Untaken, those branches still cost every pixel of the display: measured by
ablation (M4, 4480x2404), the shader's arithmetic was ~2.7 ms of a 7.9 ms frame at Low, where a
pass that only copies the scene costs 0.3. Now `ShaderProgram.compositeFrag` puts in only what is
on (`#if`), keyed by `PostProcessor`'s bits, each program made the first time it is wanted together
with its seven siblings for the moment's effects (8 programs in ~11 ms at the first frame, so a
first hit doesn't wait on a compile), **and each sibling is drawn once there and then**, into one
pixel of the display the frame's composite then covers (`PostProcessor.drawOnce`). Compiling and
linking a program is not all of making it: the driver finishes the job the first time something is
drawn with it (on macOS, where OpenGL runs on Metal, that is when it becomes a Metal program), and
keeps the result in a cache on disk that is small and shared by everything the JVM draws
(`$DARWIN_USER_CACHE_DIR/<the app>/com.apple.metal`, a megabyte or two, rolled over). Whenever
that cache had lost a sibling, the frame of the match's first hit taken (or first blast nearby)
stood 55 to 75 ms in the composite's draw, on an M4 (2026-11-26, the live bench: once each in a
session in the MMO's world and one in an arena, after a run of the golden frames had filled the
cache with other programs; with the cache warm the same first draw took 0.4 ms). Drawn once as
they are made, it is the match's first frame that waits, behind its fade from black. Back to back against the one-shader build (three pairs each):
Low 7.8 → 6.3 ms a frame, Medium 12.3 → 9.7, High 15.6 → 14.2. Each part's arithmetic is what it
was, but the compiler rounds the new programs a little differently: of the 102 golden frames, 33
have 1-3 pixels (43 in all, of 3.7 million each) one level of 255 off in one channel; nothing else
moved.
Bloom FBOs run at half resolution, plus a quarter-res pair for the wide glow. The blur is the
nine-tap Gaussian in five fetches (each pair of taps is one bilinear fetch between them). The
light map runs at quarter resolution: every light is a soft blob fading to nothing, which
bilinear upsampling reproduces exactly. Composite shader
uses screen blending for bloom and smoothstep vignette. The film grain is hashed from the pixel and a frame
index that wraps: it used `sin()` of a value that grew every frame, and a GPU's `sin()` loses
its precision on numbers that size within minutes, turning the grain into bands.

**What the composite costs is its texture fetches at High and its arithmetic at Low**, at every pixel
of the display: at High on the 4480x2404 iMac each fetch a pixel was about a tenth of a millisecond of the
frame (render/CLAUDE.md, *The ground's edges and the post chain*), and at Low, where it fetches the scene
alone, the grade's arithmetic was a third of it. So since 2026-12-08:
- **The sharpen reads two texels' worth where it read four**: the unsharp mask (High only) takes its
  blur from two bilinear fetches half a texel off the pixel on a diagonal, each the mean of a 2x2 block
  the pixel is in (the eight texels round it but two corners, itself twice), at 0.2 of the difference
  where it took the four beside it at 0.15: the pixel's own gain is the same 1.15 and a flat area is left
  alone. A pixel differs from the four-fetch sharpen by a twentieth of how its four neighbours differ from
  its two diagonal ones.
- **The wide glow is in the bloom's texture**: at High the wide pair is drawn first, and the half-size
  blur's pass down adds it in (`BLUR_WIDE_FRAG`, `BLUR_DENSE_WIDE_FRAG`), weighed as the composite weighed
  the two (0.6 and 0.4), so the composite reads one bloom texture where it read two. That pass is drawn
  with blending off and does what blending over the cleared target did in its shader, told the haze (the
  clear colour, as the dense extract is); the wide glow is filtered once more on its way, at the
  half-size target's texels, which against its spread (36 to 49 scene pixels of variance) is nothing.
- Measured (frames back to back, the old classes put ahead of the new, whole runs alternated, four pairs):
  the Citadel's town at High 3.29 → 3.10 ms of the GPU a frame (−5.6%, every pair); the Hive at High with
  150 shots 6.14 → 5.88 (−4.2%) in four pairs and 6.12 → 6.07 (−0.9%) in eight more, within that scene's
  noise (a hundred and fifty shots and a dozen blasts are most of its frame); Medium and Low draw what they
  drew, byte for byte. Of the 438 golden
  frames at High (2560x1440) 437 differ from the four-fetch build: a tenth of a frame's pixels on average,
  by a twentieth of a level of 255 on average (a fifth in the busiest), one pixel in 1,700 by more than two
  levels, at most 27 (along the hard edges of a thin projectile's ink); at High with the resolution at
  1080 lines, where the scene is stretched to the display, a fifth of the pixels, at most 21. Looked at
  old beside new at 1:1 and at 2x where they differ most (the Hive at rest and in a firefight, the Meadow,
  the Lagoon, the Snowglobe's woods, a tavern): no difference to be seen.
- **At Low the grade is read from a table** (`GradeLut`, `GRADE_LUT`). There the composite reads nothing
  but the scene, and its time is the grade's arithmetic at every pixel of the display (the warm-cool tint,
  the contrast's S-curve with its division, ACES's three or softClip's exponent, the saturation): a third of
  the composite. The grade is a function of the colour alone, so it is worked out once at the points of a
  48x48x48 grid over the colours that can reach it (0 to 1.25 a channel: the scene, the bloom screened over
  it, the light map's 1.2 at most), by the composite's own lines (`GRADE_STEPS`, drawn into the slices of a
  3D texture of half floats, 0.9 MB a tone curve, made the first time each is wanted), and read back in one
  filtered fetch. Within a level of 255 of the arithmetic everywhere (`GradeLutTest`, which fails at 32
  points a side: 2 levels). The Hive at Low, whole runs alternated: 2.23 → 1.98 ms of the GPU a frame with
  a 64-point grid (four pairs, every one), 2.13 → 2.02 with this one (six, every one). Not at Medium, where
  the bloom's and the light map's fetches are there too: no better within the noise (−1.4% and −3.6%, the
  pairs either way); nor at High, where a fetch more cost more than the arithmetic it saved (+4%). Nor
  while a grade eases between two maps (TONE 2's mix), which is the arithmetic as before.

The composite writes every pixel of the display whole (alpha 1), so it is drawn with blending
off: on, the blend read every pixel of the display back only to multiply it by zero, the same
pixels coming out. It is the largest target a frame touches, and at Low on a HiDPI screen,
where the scene is a third of the display's pixels, the composite is two fifths of the frame's
fragments (render bench, the Hive: 3.7 of 9.5 million).

**The bloom of a dense scene** (`PostProcessor.renderDenseBloom`, `DenseBloom`). What the bloom
chain costs is the bytes its targets move, not the pixels it shades: on an M4 at 4480x2404, High,
with the GPU kept flat out (render/CLAUDE.md, *What the GPU's time goes to*), the five passes were
2.1 to 2.4 ms of a frame of 4 to 6, the extract 1.0 of it (it reads the whole scene, 43 MB), the two
half-size blurs 0.6, the wide pair 0.5; four more passes of 64x64 cost 0.09 between them, a hit's
colour split and a blast's warp in the composite 0.2 and nothing. On a HiDPI display at its own
resolution the scene has two pixels to every unit of the window, and the "half-size" targets are as
big as a plain display's whole scene. So a scene that dense (`DenseBloom.applies`: twice the window's
units or more each way, which is High at the display's own lines and nothing else) has its bloom
made from targets half the size each way again, a quarter and an eighth of the scene:

- **The extract** writes each quarter-size texel as the mean of the four the half-size extract
  wrote there, each made as that one made it: the bright pass on a 2x2 mean of the scene, and what
  the blend left of it over the cleared target (a bright texel's colour by its alpha over the haze,
  its alpha blended the same way; a dark one the haze). It is drawn with blending off and told the
  clear colour (`glGetFloatv`, since the haze below is whatever was set last). Thresholding first
  and averaging after is what keeps a line two pixels wide glowing: a 4x4 mean of it is under any
  threshold.
- **The blur** is a five-tap Gaussian of variance 0.6 texels in three fetches, where the half-size
  chain's nine taps spread 2.85: a texel is twice the size, the extract's mean and the composite's
  wider stretch have already spread it some, and that much more makes the glow as wide on the
  screen as it was (12.3 scene pixels of variance against 12.2).
- **The wide glow** goes across from the extract into an eighth-size target with three taps a
  texel of its own apart, each taking the two extract texels under it (a tap between them would
  skip every other one: the half-size chain's pass across does, and its wide glow is a comb across
  and smooth down), then down with the blur above: 36 and 49 pixels of variance against 37 and 48.

Each pass is blended and cleared as it was, so the haze is the same. Against the half-size chain,
alternated run for run: 5.8 → 4.9 ms of the GPU's time in a busy fight (16 players, 150 shots, a
dozen blasts), 4.15 → 3.45 in a quiet one, 6.1 → 5.3 over a town's crowd of a hundred. Of the 146
golden frames (2560x1440, dense), 144 are within 2 of 255 in every channel of what the half-size
chain draws and one within 3 (the last is the one the wall clock draws differently every run); the
mean difference is 0.000 to 0.005. What differs is where the glow of an edge lies, by up to a pixel: its texels are four scene
pixels across, which is two units of the window, the grid every plain display's bloom already has.
`DenseBloomTest` holds the kernel to the half-size chain's spread and says which scenes are dense.

**The bloom carries a grey haze.** The bloom passes are drawn with blending on (every batch
leaves it on) over targets cleared with whatever `glClearColor` was set last, which is the light
map's ambient (`LightSystem.renderLightMap`). Where nothing is bright the extract writes nothing
over that grey, so every bloom target is the ambient level all over with the bright parts on top,
and the composite's screen blend (`bloom * strength * (1 - scene)`) lifts the whole frame about a
tenth of the way to white: 0.625 × 0.16 on the bright maps, 0.55 × 0.2 on space, about 0.5 × 0.22
on the dark ones. Read back after a frame (2026-10-15), the extract and both blurs were nowhere
darker than 0.549 on the Hive and 0.624 on the Meadow, and on average within a hundredth of that.
It is part of how every map looks now. Clearing the bloom targets to black, or drawing their
passes without blending, would take it away and make the bloom only what is bright: a change to
the look, to be judged by eye on every map, and not something to fix in passing. Until then the
clears and the blending of the bloom passes stay as they are.

## Graphics quality tiers (`RenderQuality`)

The renderer is fill-rate bound, so `RenderQuality` exists to keep it playable on a weak
GPU. Two choices, both the player's, in the menus' settings (the sliders in the top bar, and on
the login screen: `ui/screens/SettingsDialog`) and in a match in the menu Esc brings up
(render/CLAUDE.md, *The menu Esc brings up*), kept between runs in the user's preferences
(`choose`, `chooseResolution`; `loadSaved` as the app starts):
- **Quality**: High, Medium or Low, the tier below. **F7** in a match cycles it, and that is kept too.
- **Resolution**: the most lines the world is drawn at: the display's own, 1440, 1080 or 720 (only
  those below the display's own are offered: `resolutionsFor`). A tier that draws fewer still does. It is what lets a
  large screen keep High's effects and its frames: on the 4480x2404 iMac in a free-for-all against
  five bots, High at the display's own lines took the GPU 9.8-11.3ms a frame (13.8-16.6 at the 99th
  percentile) and missed 26 and 242 refreshes in 2,400 frames (the Hive, the Meadow); at 1080 lines,
  6.3-7.0 (8.9-9.0) and 9 and 17, most of them as the match opened.

Kept with them, and chosen in the same two places, the **camera's zoom** (`zoomPercent`,
`chooseZoom`): how much closer than the widest view a match is drawn, 100% (the widest, every
match's view before it, and the default) to 200% in steps of 10. It isn't a quality: it costs nothing
to draw, and the renderer reads it (render/CLAUDE.md, *The camera's zoom*). `RenderQuality` holds it
as the factor on the widest view (`zoom`, 1 to 2), knowing nothing of the game's own scale.

`--quality=low|medium|high`, `--resolution=native|1440|1080|720` and `--zoom=100..200` (or
`GRIDGAME_QUALITY`, `GRIDGAME_RESOLUTION`, `GRIDGAME_ZOOM`) set each for one run, over what was saved, without saving it; the dev tools
read only these, never the player's saved choices, so the golden frames and the benches draw the same
on every machine. Nothing changes either by itself: an `auto`, the default until 2026-11-12, began
at High and stepped down mid-match after ~2s of frames slower than 20ms (the swap's wait in them
included). It was taken out, the player deciding between more detail and more frames; `auto` is
read as High.

`sceneScale` is the main lever. It sizes the scene/bloom/light targets, while the composite
still upscales to the display's real framebuffer and the HUD — and the name plates, health bars
and damage numbers over the world — are drawn on top at full resolution, so lowering it costs
sharpness in the world only, never in text. It lowers the CPU's work too: ovals take their
segment counts from their size on screen, so a world drawn at a third of the pixels is built
from a fraction of the vertices. It is
expressed against both the framebuffer and the logical window because the worst case is a
cheap machine driving a HiDPI screen: there the framebuffer is 2x the window, so the world
is being drawn at 4x the pixels the art carries (tiles are 40x56 magnified 1.6x). Medium
gives up that free 2x first.

Tiers also gate: bloom, the quarter-res wide bloom, composite sharpen and grain, the
dynamic light map, water reflections, the animated tile-overlay budget, background cache
interval, and particle emission rate; and what makes a zone of the MMO's world live
(render/CLAUDE.md, *A world that lives*): **the wind** (`wind`: what grows leaning with its gusts, a
landmark that sways, the clouds' shadows), on at High and Medium, and **the wildlife** (`wildlife`: all of
it at High, every other plot's at Medium). **At Low there is neither**: the world stands still and a
frame of it is built and filled as it was before any of this, which is what Low is for. (`still` is a
dev tool's switch, the render bench's `--still`: neither at any tier, to measure them against.)

Starting at Low (chosen in the settings before, or `--quality=low` / `GRIDGAME_QUALITY=low`) also
sets `prism.allowhidpi=false`, so the JavaFX menus draw at 1x on a HiDPI screen and the OS scales
them up: softer text, a quarter of the pixels per repaint, and a quarter-size window surface
pool (see Client Memory & Performance). It must be set before JavaFX starts, so Low chosen in the
settings takes it from the next start. Not on Linux: nothing scales an X11 window up, and on a
desktop at 200% the menus came out half size.
