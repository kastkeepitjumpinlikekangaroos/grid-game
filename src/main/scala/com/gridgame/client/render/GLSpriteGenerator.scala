package com.gridgame.client.render

import com.gridgame.common.Constants
import com.gridgame.common.model.CharacterDef
import com.gridgame.common.model.Direction
import com.gridgame.common.model.SpriteSheet
import com.gridgame.client.gl.{GLTexture, TextureRegion}

import java.nio.ByteBuffer
import java.util.concurrent.{ConcurrentLinkedQueue, ExecutorService, Executors}

/**
 * OpenGL character sprite loader. Packs the character sprite sheets in play into a
 * single texture atlas to eliminate per-character texture bind flushes in SpriteBatch.
 *
 * Atlas layout: 4 sprite sheets per row (each 1024×512: eight columns of poses for each of four
 * facings, common/model SpriteSheet), rows added as characters appear, each sheet with two
 * halvings of its own under it.
 *
 * The atlas grows rather than reserving every slot up front. Sized for sixty-four characters
 * it is 4096x8192 RGBA = 128MB of texture memory, which held for the whole session no
 * matter how few characters a match actually uses would be a real cost on an integrated GPU
 * sharing system RAM. A typical match touches a handful of characters and never grows
 * past the first 32MB; growth only happens while characters are first coming into view.
 *
 * **It grows behind the frames.** A texture can't be made bigger, so a bigger one is made and what
 * the smaller held has to get into it. Copied across on the GPU (glCopyTexSubImage2D, or a blit from
 * one framebuffer to another) it was 60 to 75 ms of one frame on macOS; decoded again from its files
 * in that frame, as it was at first, longer still. So the smaller atlas goes on being drawn from
 * while its sheets are decoded again on the loader's thread and uploaded into the bigger one, two a
 * frame as any sheet is, each character's picture changing over as its own arrives, and the smaller
 * one is let go when the last has ([[growAtlas]]): a third of a second for sixteen sheets, during
 * which a draw may switch between the two textures. A renderer of single frames does it all where
 * it stands.
 *
 * **A sheet costs the render thread an upload and nothing else.** Reading a sheet's file, decoding
 * it, padding its clear texels and halving it twice is 5 to 20 ms, and was done on the render thread
 * the moment a character was first asked for, followed by the driver rebuilding the whole atlas's
 * halvings: a frame that long each time someone new walked into sight in the MMO's world, where they
 * never stop. Now a match's window has it done on a thread of its own ([[inBackground]]): asked for
 * ([[preload]], as someone comes into sight, well off the screen), a sheet is read, decoded, padded
 * and halved there, and the render thread uploads the three pictures into its slot at the top of a
 * frame ([[beginFrame]]). Until then the character has no picture, and whoever draws them draws
 * nothing ([[getSpriteRegion]] is null). A dev tool's renderer, which draws one frame and keeps it,
 * loads a sheet where it is first asked for, as before, by the same steps.
 *
 * **A full atlas gives up the sheet drawn longest ago.** Sixty-four slots are twice the biggest
 * lobby, and fewer than the characters a walk through the MMO's world meets (the roster's 112, a
 * mob a zone, each town's people): the sixty-fifth character used to be refused, and was never
 * drawn. Its slot is now the one whose character was drawn longest ago, if that is a second or more;
 * with sixty-four different characters all on the screen, the next still waits.
 */
object GLSpriteGenerator {
  private val frameSize = Constants.SPRITE_SIZE_PX // 128
  private val columns = SpriteSheet.Columns        // the poses across a sheet
  private val sheetW = SpriteSheet.WidthPx         // 1024
  private val sheetH = SpriteSheet.HeightPx        // 512

  private val ATLAS_COLS = 4
  private val INITIAL_ROWS = 4  // 16 slots, 32MB
  private val MAX_ROWS = 16     // 64 slots, 128MB — twice the biggest lobby
  private val ATLAS_W = ATLAS_COLS * sheetW // 4096 (128px frames)

  // Direction.id → row index within a spritesheet (identity mapping — Down=0, Up=1, Left=2, Right=3)
  // Direction.id already matches spritesheet row order, so we use it directly

  // Atlas texture (created lazily), and which character's sheet sits where in it
  private var atlas: GLTexture = _
  // Every id a character can have: a byte (the MMO's mobs go past 127: CharacterId)
  private val MAX_CHARACTERS = 256
  private val slots = new SheetSlots(ATLAS_COLS, INITIAL_ROWS, MAX_ROWS, MAX_CHARACTERS)

  // Per-character: flat array of 32 TextureRegions (4 facings × 8 poses), indexed by characterId
  // Null entry means not yet loaded
  private val regionsByChar = new Array[Array[TextureRegion]](MAX_CHARACTERS)
  // Where each character's sheet is on its way into the atlas
  private final val NotAsked = 0
  private final val Decoding = 1  // on the loader's thread, or waiting for the next frame's top
  private final val Loaded = 2
  private final val Failed = 3    // its file is missing or can't be read: not asked for again
  private val state = new Array[Byte](MAX_CHARACTERS)

  // While the atlas grows: the smaller one it grows from, which the characters whose sheets aren't
  // in the bigger one yet are still drawn from (SheetSlots.awaitsMove)
  private var growingFrom: GLTexture = _
  // The frame this is: each character's picture is noted as asked for on it (SheetSlots.touch)
  private var frameNo = 0L
  // A character refused a slot (the atlas full of characters all in use) asks again no sooner
  private val askAgainFrom = new Array[Long](MAX_CHARACTERS)
  // (a renderer of single frames, whose every frame is another scene: any not in this one)
  private def evictAfterFrames: Int = if (inBackground) 60 else 1
  private val AskAgainAfterFrames = 120
  private val AskAgainGrowingFrames = 20
  // Sheets decoded and uploaded since the client started: for the live bench
  private var uploads = 0

  /** How many sheets have been uploaded so far. */
  def sheetsUploaded: Int = uploads

  /**
   * Whether a sheet is read, decoded and padded on a thread of its own, and uploaded at the top of
   * the next frame: what a match's window sets. Unset, a sheet is loaded where it is first asked
   * for, on the render thread, so a renderer that draws a single frame (the golden frames, the
   * galleries, a test) has every character in it.
   */
  @volatile var inBackground = false

  // A sheet ready for the atlas: its picture and its two halvings, in memory of their own (freed
  // once uploaded), and where its art begins; `move` for one that is in the atlas already, decoded
  // again for the bigger atlas it is growing into
  private final class Decoded(val id: Int, val generation: Int, val levels: Array[ByteBuffer], val artTop: Float,
                              val move: Boolean) {
    def free(): Unit = { var i = 0; while (i < levels.length) { GLTexture.freePixels(levels(i)); i += 1 } }
  }
  private val ready = new ConcurrentLinkedQueue[Decoded]()
  // Bumped when everything is let go (clearCache): a sheet decoded for the atlas before it is dropped
  @volatile private var generation = 0
  private lazy val loader: ExecutorService = Executors.newSingleThreadExecutor((r: Runnable) => {
    val t = new Thread(r, "SpriteSheets")
    t.setDaemon(true)
    t.setPriority(Thread.NORM_PRIORITY - 1)
    t
  })

  // Atlases replaced by a grow are retired, not deleted on the spot: a batch mid-frame may
  // still hold queued vertices that name the old texture. [[beginFrame]] frees them at
  // the top of the next frame, when nothing is queued.
  private val retired = scala.collection.mutable.ArrayBuffer.empty[GLTexture]

  /** Free atlases replaced by a grow. Call between frames, never mid-frame. */
  def disposeRetired(): Unit = {
    if (retired.isEmpty) return
    retired.foreach(_.dispose())
    retired.clear()
  }

  /**
   * The top of a frame, when no batch has queued work: atlases a grow replaced are freed, and the
   * sheets decoded since the last frame go into theirs, two at most (an upload is a millisecond
   * or so on a weak machine, and a crowd met all at once is spread over a few frames).
   */
  def beginFrame(): Unit = {
    frameNo += 1
    disposeRetired()
    // (a sheet the loader couldn't read isn't asked for again; one it couldn't read a second time,
    // for a bigger atlas, gives up its slot)
    var failed = failedIds.poll()
    while (failed != null) {
      val id = failed.intValue
      drop(id)
      state(id) = Failed.toByte
      failed = failedIds.poll()
    }
    var taken = 0
    while (taken < 2) {
      val d = ready.poll()
      if (d == null) return
      if (d.generation != generation) d.free()
      else { place(d); taken += 1 }
    }
  }

  private def atlasHeight: Int = slots.rows * sheetH

  // Mip levels below the sheets as drawn: 128px frames down to 32px. A frame is drawn at 77px at
  // High on an ordinary screen and 42px at Low; minified that far with no mip chain, bilinear
  // filtering skips texels, and the one-texel contour that keeps a character readable breaks up
  // and shimmers as it moves. Two levels keep each frame's margin between it and the next.
  private val MIP_LEVELS = 2

  /**
   * The atlas has twice the rows it had (SheetSlots.take): a bigger one is made, and what the smaller
   * one holds is decoded again and uploaded into it. In the background, behind the frames (the header
   * has why), each character drawn from the smaller one until its sheet is in the bigger; or all of
   * it here and now, for a renderer of single frames.
   */
  private def growAtlas(): Unit = {
    val old = atlas
    atlas = newAtlas()
    var slot = 0
    if (inBackground) {
      growingFrom = old
      while (slot < ATLAS_COLS * MAX_ROWS) {
        val owner = slots.ownerOf(slot)
        if (owner >= 0 && slots.awaitsMove(owner)) ask(owner, move = true)
        slot += 1
      }
    } else {
      // Atlases replaced by a grow are retired, not deleted on the spot (`retired`)
      retired += old
      while (slot < ATLAS_COLS * MAX_ROWS) {
        val owner = slots.ownerOf(slot)
        if (owner >= 0 && slots.awaitsMove(owner)) {
          val d = decode(owner, generation, move = true)
          if (d == null) { drop(owner); state(owner) = Failed.toByte }
          else try { upload(d, slot); slots.moved(owner) } finally d.free()
        }
        slot += 1
      }
    }
  }

  /** A character's sheet out of the atlas, its slot free for another; with it the last the smaller
    * atlas was kept for, perhaps. */
  private def drop(id: Int): Unit = {
    slots.drop(id)
    regionsByChar(id) = null
    state(id) = NotAsked.toByte
    if (growingFrom != null && !slots.isMoving) grown()
  }

  /** The last sheet of the smaller atlas is in the bigger: the smaller one is let go. */
  private def grown(): Unit = {
    retired += growingFrom
    growingFrom = null
  }

  /** A slot for one more sheet (SheetSlots.take): a free one, one of a bigger atlas's (made here), or
    * the one whose character was drawn longest ago if that is a second or more. -1 with none to be had. */
  private def slotFor(id: Int): Int = {
    val rowsWere = slots.rows
    val slot = slots.take(id, frameNo, evictAfterFrames)
    val gone = slots.lastEvicted
    if (gone >= 0) { regionsByChar(gone) = null; state(gone) = NotAsked.toByte }
    if (atlas == null) atlas = newAtlas()
    else if (slots.rows != rowsWere) growAtlas()
    slot
  }

  /** An atlas of the rows it has now with every level of it there, and clear: filtering reads half a
    * texel past a frame's edge, into a slot nothing has been put in yet. Its halvings are each
    * sheet's own (decode), not the driver's of the whole atlas at every sheet. */
  private def newAtlas(): GLTexture = {
    val made = GLTexture.allocate(ATLAS_W, atlasHeight, MIP_LEVELS)
    GLTexture.clearLevels(made, MIP_LEVELS)
    made
  }

  private def regionsOf(slot: Int): Array[TextureRegion] = {
    val atlasX = (slot % ATLAS_COLS) * sheetW
    val atlasY = (slot / ATLAS_COLS) * sheetH
    // 32 TextureRegions (4 facings × 8 poses)
    val regions = new Array[TextureRegion](SpriteSheet.Rows * columns)
    val invW = 1f / ATLAS_W
    val invH = 1f / atlasHeight
    var dir = 0
    while (dir < SpriteSheet.Rows) {
      var col = 0
      while (col < columns) {
        val px = atlasX + col * frameSize
        val py = atlasY + dir * frameSize
        regions(dir * columns + col) = TextureRegion(atlas, px * invW, py * invH, (px + frameSize) * invW, (py + frameSize) * invH)
        col += 1
      }
      dir += 1
    }
    regions
  }

  /** A decoded sheet into the atlas, and its memory freed: into a slot found for it, or, decoded
    * again for a bigger atlas, into the slot it has. On the render thread. */
  private def place(d: Decoded): Unit = {
    try {
      if (d.move) {
        // (unless it gave its slot up while its sheet was being decoded)
        if (slots.awaitsMove(d.id)) {
          upload(d, slots.slotOf(d.id))
          slots.moved(d.id)
          if (growingFrom != null && !slots.isMoving) grown()
        }
        return
      }
      val slot = slotFor(d.id)
      if (slot < 0) {
        // Every slot's character is in use, or the atlas is still growing: asked for again in a while
        state(d.id) = NotAsked.toByte
        val full = growingFrom == null
        askAgainFrom(d.id) = frameNo + (if (full) AskAgainAfterFrames else AskAgainGrowingFrames)
        if (full && !fullSaid) {
          fullSaid = true
          System.err.println(s"GLSpriteGenerator: atlas full (${MAX_ROWS * ATLAS_COLS} characters on screen at once), some will not be drawn")
        }
        return
      }
      upload(d, slot)
      artTops(d.id) = d.artTop
      state(d.id) = Loaded.toByte
    } finally d.free()
  }
  private var fullSaid = false

  /** A sheet's picture and its halvings into `slot` of the atlas, and its character drawn from there. */
  private def upload(d: Decoded, slot: Int): Unit = {
    val atlasX = (slot % ATLAS_COLS) * sheetW
    val atlasY = (slot / ATLAS_COLS) * sheetH
    var level = 0
    while (level <= MIP_LEVELS) {
      GLTexture.upload(atlas, level, atlasX >> level, atlasY >> level, sheetW >> level, sheetH >> level, d.levels(level))
      level += 1
    }
    regionsByChar(d.id) = regionsOf(slot)
    uploads += 1
  }

  /** A character's sheet read, decoded, its clear texels given the colour of the art beside them
    * (so the halvings and filtering average a sprite's edge with its own colours rather than with the
    * black of its transparent texels) and halved twice. Null if it can't be had. On any thread. */
  private def decode(id: Int, generation: Int, move: Boolean = false): Decoded = {
    val sheet = CharacterDef.get(id.toByte).spriteSheet
    try {
      GLTexture.decode(sheet) { (px, w, h) =>
        if (w != sheetW || h != sheetH) throw new RuntimeException(s"is ${w}x$h, not ${sheetW}x$sheetH")
        val top = topOfFirstFrame(px, w)
        GLTexture.padTransparent(px, w, h, frameSize, frameSize, 2)
        val levels = new Array[ByteBuffer](MIP_LEVELS + 1)
        levels(0) = GLTexture.copyPixels(px)
        var level = 1
        while (level <= MIP_LEVELS) {
          val lw = sheetW >> level
          val lh = sheetH >> level
          levels(level) = GLTexture.allocPixels(lw * lh * 4)
          GLTexture.halve(levels(level - 1), lw * 2, lh * 2, levels(level))
          level += 1
        }
        new Decoded(id, generation, levels, top, move)
      }
    } catch {
      case e: Exception =>
        System.err.println(s"GLSpriteGenerator: Failed to load $sheet: ${e.getMessage}")
        null
    }
  }

  /** Load a character's sheet where we are, on the render thread: a renderer of single frames. */
  private def loadNow(id: Int): Unit = {
    val d = decode(id, generation)
    if (d == null) state(id) = Failed.toByte else place(d)
  }

  /** Have a character's sheet loaded on the loader's thread, for a frame soon; `move` for one in the
    * atlas already, wanted again for the bigger atlas it is growing into. */
  private def ask(id: Int, move: Boolean = false): Unit = {
    if (!move) {
      if (frameNo < askAgainFrom(id)) return
      state(id) = Decoding.toByte
    }
    val gen = generation
    loader.execute(() => {
      val d = decode(id, gen, move)
      if (d != null) ready.add(d)
      else failedIds.add(Integer.valueOf(id))
    })
  }
  // Sheets the loader couldn't read, for the render thread to mark at the top of a frame (it owns `state`)
  private val failedIds = new ConcurrentLinkedQueue[Integer]()

  private def ensureLoaded(characterId: Byte): Unit = {
    val id = characterId & 0xFF
    if (id >= MAX_CHARACTERS) return
    if (state(id) != NotAsked) return
    if (inBackground) ask(id) else loadNow(id)
  }

  // How far down its first frame facing us each character's art begins, as a fraction of the frame:
  // where the HUD cuts its bust from (hud/HudStyle.bust), so a squat character's head is in it too
  private val artTops = Array.fill[Float](MAX_CHARACTERS)(-1f)

  /** The first row of the sheet's first frame (facing us) with anything solid in it, over the frame. */
  private def topOfFirstFrame(px: java.nio.ByteBuffer, sheetW: Int): Float = {
    var y = 0
    while (y < frameSize) {
      var x = 0
      while (x < frameSize) {
        if ((px.get((y * sheetW + x) * 4 + 3) & 0xFF) > 40) return y.toFloat / frameSize
        x += 1
      }
      y += 1
    }
    -1f
  }

  /** Where a character's art begins down its first frame facing us, over the frame; -1 before its
    * sheet is loaded, or for one with nothing in that frame. */
  def artTop(characterId: Byte): Float = {
    val id = characterId & 0xFF
    if (id < MAX_CHARACTERS) artTops(id) else -1f
  }

  /** A character's picture facing `direction` in the pose of `column` of its sheet (SpriteSheet:
    * 0 standing; SpritePose picks it for a player), or null while its sheet isn't in the atlas: on
    * its way there (asked for now, if nobody had), or not to be had. */
  def getSpriteRegion(direction: Direction, column: Int, characterId: Byte): TextureRegion = {
    val id = characterId & 0xFF
    if (id >= MAX_CHARACTERS) return null
    var regions = regionsByChar(id)
    if (regions == null) {
      ensureLoaded(characterId)
      regions = regionsByChar(id)
      if (regions == null) return null
    }
    slots.touch(id, frameNo)
    val dir = direction.id
    regions(dir * columns + Math.floorMod(column, columns))
  }

  /** Have a character's sheet in the atlas before they are drawn: asked for as soon as they are in
    * the match (or in sight, in the MMO's world), rather than the first time each walks into view. */
  def preload(characterId: Byte): Unit = ensureLoaded(characterId)

  def clearCache(): Unit = {
    generation += 1
    var waiting = ready.poll()
    while (waiting != null) { waiting.free(); waiting = ready.poll() }
    failedIds.clear()
    disposeRetired()
    if (atlas != null) {
      atlas.dispose()
      atlas = null
    }
    if (growingFrom != null) {
      growingFrom.dispose()
      growingFrom = null
    }
    slots.clear()
    var i = 0
    while (i < MAX_CHARACTERS) {
      regionsByChar(i) = null
      state(i) = NotAsked.toByte
      askAgainFrom(i) = 0L
      i += 1
    }
    frameNo = 0L
    fullSaid = false
  }
}
