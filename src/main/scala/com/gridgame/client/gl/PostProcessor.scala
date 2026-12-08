package com.gridgame.client.gl

import org.lwjgl.opengl.GL11._
import org.lwjgl.opengl.GL15._
import org.lwjgl.opengl.GL20._
import org.lwjgl.opengl.GL30._
import org.lwjgl.BufferUtils

/**
 * Post-processing pipeline: renders game to FBO, then applies bloom + vignette + overlay.
 *
 * Pipeline: Scene FBO → Bloom extract → (the wide glow's pair) → Blur H → Blur V → Composite (scene + bloom +
 * vignette + overlay)
 */
object PostProcessor {
  /**
   * Dev check: `GRIDGAME_HOLECHECK=1` clears the scene to magenta instead of black, so any pixel
   * the terrain leaves uncovered shows. The ground is drawn as exact diamonds with no blending and
   * the background is skipped whenever the world fills the screen, both of which rely on the
   * terrain covering every pixel inside the world.
   */
  private[gl] val HoleCheck: Boolean = System.getenv("GRIDGAME_HOLECHECK") != null

  // The composite's parts, as the bits of its program's key: the quality tier's, the moment's (an
  // explosion's warp, a hit, the match's fade in), and the grade's tone curve in the top two bits
  private final val BloomBit = 1
  private final val WideBit = 2
  private final val SharpenBit = 4
  private final val GrainBit = 8
  private final val LightBit = 16
  private final val DistortBit = 32
  private final val HurtBit = 64
  private final val OverlayBit = 128
  private final val MomentBits = DistortBit | HurtBit | OverlayBit
  private final val ToneShift = 8
  // The grade read from its table (GradeLut) rather than worked out: where the composite reads nothing but
  // the scene (Low), with the tone curve one or the other (not TONE 2's mix, while a grade eases between maps)
  private final val LutBit = 1024
  private val CompositeVariants = 2048

  /** How much of the bloom, and of its wide glow, the composite adds (the wide glow's only at High): the
    * bloom's last pass weighs them in (renderBloom), and the composite reads the one texture. */
  private final val BloomWeight = 0.6f
  private final val WideBloom = 0.4f

}

class PostProcessor(var width: Int, var height: Int) {
  import PostProcessor._
  // FBOs (bloom at half resolution for efficiency). They stay allocated even when a
  // quality tier turns bloom off — together they are under a fifth of a screen, and the
  // composite samples them unconditionally (weighted to zero) rather than needing a
  // second shader.
  private var sceneFBO: GLTexture = GLTexture.createFBO(width, height)
  // Whether the scene has two pixels or more to a unit of the window each way (a HiDPI display's
  // own resolution): the bloom is then made at half its size each way again (setDense)
  private var dense = false
  // The bloom's targets are the scene's size over this, and the wide glow's over twice it
  private def bloomDiv: Int = if (dense) 4 else 2
  private var bloomExtractFBO: GLTexture = GLTexture.createFBO(width / 2, height / 2)
  private var blurPingFBO: GLTexture = GLTexture.createFBO(width / 2, height / 2)
  private var blurPongFBO: GLTexture = GLTexture.createFBO(width / 2, height / 2)
  // Quarter-res bloom for wider, softer glow
  private var bloomQPingFBO: GLTexture = GLTexture.createFBO(width / 4, height / 4)
  private var bloomQPongFBO: GLTexture = GLTexture.createFBO(width / 4, height / 4)

  // Shaders
  private val bloomExtractShader = new ShaderProgram(ShaderProgram.FULLSCREEN_VERT, ShaderProgram.BLOOM_EXTRACT_FRAG)
  private val blurShader = new ShaderProgram(ShaderProgram.FULLSCREEN_VERT, ShaderProgram.BLUR_FRAG)
  // The blur's pass down with the wide glow added in (renderBloom, at High)
  private val blurWideShader = new ShaderProgram(ShaderProgram.FULLSCREEN_VERT, ShaderProgram.BLUR_WIDE_FRAG)
  // The dense bloom's (renderDenseBloom): made the first time it is wanted
  private var extractDenseShader: ShaderProgram = _
  private var blurDenseShader: ShaderProgram = _
  private var blurDenseWideShader: ShaderProgram = _
  private val clearColor = BufferUtils.createFloatBuffer(16)
  // The composite, a program per combination of its parts, made the first time it is wanted
  // (`composite`): indexed by its key (endScene)
  private val composites = new Array[ShaderProgram](PostProcessor.CompositeVariants)
  // The grade as a table, a tone curve each, made the first time each is wanted (GradeLut)
  private val gradeLut = new GradeLut

  // Fullscreen quad VAO
  private val quadVao = glGenVertexArrays()
  private val quadVbo = glGenBuffers()
  setupQuad()

  // Set sampler uniforms once at creation (they never change)
  bloomExtractShader.use()
  bloomExtractShader.setUniform1i("uTexture", 0)
  blurShader.use()
  blurShader.setUniform1i("uTexture", 0)
  blurWideShader.use()
  blurWideShader.setUniform1i("uTexture", 0)
  blurWideShader.setUniform1i("uWide", 1)

  // Post-process parameters (tuned for subtle enhancement, not high contrast)
  var bloomThreshold: Float = 0.80f
  var bloomStrength: Float = 0.22f
  var vignetteStrength: Float = 0.25f
  /** How much of the ACES curve the composite applies: 1 (the default) for the dark maps, low
    * for a bright one, whose colours it would wash out. Set per background (GLGameRenderer). */
  var toneMap: Float = 1f
  var animationTime: Float = 0f
  var overlayR: Float = 0f
  var overlayG: Float = 0f
  var overlayB: Float = 0f
  var overlayA: Float = 0f

  // Dynamic lighting
  var lightMapTexture: GLTexture = _
  var useLightMap: Boolean = false

  // Chromatic aberration (set on damage)
  var chromaticAberration: Float = 0f

  // Damage vignette (red edge flash, 0=off, 1=max)
  var damageVignette: Float = 0f

  // Screen distortion (set on nearby explosions)
  var distortionCenterX: Float = 0.5f
  var distortionCenterY: Float = 0.5f
  var distortionStrength: Float = 0f

  // Drunk (the MMO's taverns: render/DrunkLook): how drunk, 0 to 1, the wobble's phases, where the second image
  // is (in the scene's texture's units) and the beat the edges close in on. The composite's distortion carries it,
  // so a frame neither drunk nor shaken by a blast is drawn by the programs it always was
  var drunk: Float = 0f
  var drunkWaveX: Float = 0f
  var drunkWaveY: Float = 0f
  var drunkGhostX: Float = 0f
  var drunkGhostY: Float = 0f
  var drunkPulse: Float = 0f

  /** The composite program for `key`, made now if it hasn't been, with every sibling that differs
    * from it only in the moment's parts: so the first hit or explosion of a match doesn't wait for
    * a shader to compile. */
  private def composite(key: Int): ShaderProgram = {
    if (composites(key) == null) {
      val base = key & ~MomentBits
      var m = 0
      while (m <= MomentBits) {
        if ((m & ~MomentBits) == 0 && composites(base | m) == null) makeComposite(base | m)
        m += DistortBit
      }
      undrawn = base
    }
    composites(key)
  }

  // The base of the siblings made and not yet drawn with (-1: none)
  private var undrawn = -1

  /**
   * Each of `base`'s siblings but `drawing` drawn once, into one pixel of the display the frame's
   * composite is about to cover. Compiling and linking a program is not all of making it: the driver
   * finishes the job the first time something is drawn with it (on macOS, where OpenGL runs on Metal,
   * that is when the program becomes a Metal one), which for the composite took 55 to 75 ms on an M4
   * whenever the system's cache of them had lost it, and it is small and shared with everything else
   * the JVM draws. So the frame a first hit landed in, or a first blast went off in, stood that long.
   * Drawn here, with the state the composite is drawn with, it is the frame they were made in that
   * waits: the first of the match, behind its fade from black.
   */
  private def drawOnce(base: Int, drawing: Int, light: Boolean, screenWidth: Int, screenHeight: Int): Unit = {
    glDisable(GL_BLEND)
    glViewport(0, 0, 1, 1)
    sceneFBO.bind(0)
    blurPongFBO.bind(1)
    if (light) lightMapTexture.bind(2)
    if ((base & LutBit) != 0) gradeLut.bind((base >>> ToneShift) & 3, 3)
    var m = 0
    while (m <= MomentBits) {
      val k = base | m
      if ((m & ~MomentBits) == 0 && k != drawing && composites(k) != null) {
        composites(k).use()
        drawQuad()
      }
      m += DistortBit
    }
    glViewport(0, 0, screenWidth, screenHeight)
    glEnable(GL_BLEND)
    DrawStream.texturesBoundElsewhere()
  }

  private def makeComposite(key: Int): ShaderProgram = {
    val p = new ShaderProgram(ShaderProgram.FULLSCREEN_VERT, ShaderProgram.compositeFrag(
      bloom = (key & BloomBit) != 0, wideBloom = (key & WideBit) != 0, sharpen = (key & SharpenBit) != 0,
      grain = (key & GrainBit) != 0, lightMap = (key & LightBit) != 0, tone = (key >>> ToneShift) & 3,
      distort = (key & DistortBit) != 0, hurt = (key & HurtBit) != 0, overlay = (key & OverlayBit) != 0,
      gradeLut = (key & LutBit) != 0))
    p.use()
    p.setUniform1i("uScene", 0)
    p.setUniform1i("uBloom", 1)
    p.setUniform1i("uLightMap", 2)
    p.setUniform1i("uGrade", 3)
    composites(key) = p
    p
  }

  private def setupQuad(): Unit = {
    // Fullscreen triangle strip: positions + texcoords
    val data = Array[Float](
      -1f, -1f, 0f, 0f,
       1f, -1f, 1f, 0f,
      -1f,  1f, 0f, 1f,
       1f,  1f, 1f, 1f
    )
    val buf = BufferUtils.createFloatBuffer(data.length)
    buf.put(data).flip()

    glBindVertexArray(quadVao)
    glBindBuffer(GL_ARRAY_BUFFER, quadVbo)
    glBufferData(GL_ARRAY_BUFFER, buf, GL_STATIC_DRAW)
    glVertexAttribPointer(0, 2, GL_FLOAT, false, 4 * 4, 0)
    glEnableVertexAttribArray(0)
    glVertexAttribPointer(1, 2, GL_FLOAT, false, 4 * 4, 2 * 4L)
    glEnableVertexAttribArray(1)
    glBindVertexArray(0)
  }

  /** Begin rendering the scene. All draw calls after this go to the scene FBO. */
  def beginScene(): Unit = {
    sceneFBO.bindAsTarget()
    glViewport(0, 0, width, height)
    if (PostProcessor.HoleCheck) glClearColor(1f, 0f, 1f, 1f) else glClearColor(0f, 0f, 0f, 1f)
    glClear(GL_COLOR_BUFFER_BIT)
  }

  /**
   * Bloom chain: extract bright pixels, then blur them at half resolution and (for the
   * wide glow) again at quarter resolution. Five off-screen passes, so the quality tiers
   * drop the quarter-res pair first and the whole chain at the lowest tier.
   *
   * With the wide glow, its pair is drawn first, and the half-size blur's pass down adds it in, weighed
   * as the composite weighed the two (0.6 and `WideBloom`), so the composite reads one texture of bloom
   * where it read two: at High on a 4K display that fetch, at every pixel of it, was 0.2 ms of the frame
   * (gl/CLAUDE.md, *Post-Processing*). That pass is drawn with blending off and does in its shader what
   * blending its blur over the target, cleared to the haze, did (*The bloom carries a grey haze*).
   */
  private def renderBloom(wide: Boolean): Unit = {
    if (dense) { renderDenseBloom(wide); return }
    // All bloom passes use half-resolution — set viewport once
    val halfW = width / 2; val halfH = height / 2
    glViewport(0, 0, halfW, halfH)

    // 1. Extract bright pixels
    bloomExtractFBO.bindAsTarget()
    glClear(GL_COLOR_BUFFER_BIT)
    bloomExtractShader.use()
    bloomExtractShader.setUniform1f("uThreshold", bloomThreshold)
    sceneFBO.bind(0)
    drawQuad()
    bloomExtractFBO.unbindTarget()

    blurShader.use()
    if (wide) {
      // 2. The wide glow at quarter resolution, from the extract: across, then down
      val quartW = width / 4; val quartH = height / 4
      glViewport(0, 0, quartW, quartH)
      bloomQPingFBO.bindAsTarget()
      glClear(GL_COLOR_BUFFER_BIT)
      blurShader.setUniform2f("uDirection", 1f / quartW, 0f)
      bloomExtractFBO.bind(0)
      drawQuad()
      bloomQPingFBO.unbindTarget()

      bloomQPongFBO.bindAsTarget()
      glClear(GL_COLOR_BUFFER_BIT)
      blurShader.setUniform2f("uDirection", 0f, 1f / quartH)
      bloomQPingFBO.bind(0)
      drawQuad()
      bloomQPongFBO.unbindTarget()
      glViewport(0, 0, halfW, halfH)
    }

    // 3. Horizontal blur
    blurPingFBO.bindAsTarget()
    glClear(GL_COLOR_BUFFER_BIT)
    blurShader.setUniform2f("uDirection", 1f / halfW, 0f)
    bloomExtractFBO.bind(0)
    drawQuad()
    blurPingFBO.unbindTarget()

    // 4. Vertical blur, and the wide glow added in
    blurPongFBO.bindAsTarget()
    if (wide) {
      readHaze()
      blurWideShader.use()
      blurWideShader.setUniform2f("uDirection", 0f, 1f / halfH)
      blurWideShader.setUniform3f("uHaze", clearColor.get(0), clearColor.get(1), clearColor.get(2))
      blurWideShader.setUniform2f("uMix", BloomWeight, WideBloom)
      bloomQPongFBO.bind(1)
      blurPingFBO.bind(0)
      glDisable(GL_BLEND)
      drawQuad()
      glEnable(GL_BLEND)
    } else {
      glClear(GL_COLOR_BUFFER_BIT)
      // blurShader already in use from horizontal pass
      blurShader.setUniform2f("uDirection", 0f, 1f / halfH)
      blurPingFBO.bind(0)
      drawQuad()
    }
    blurPongFBO.unbindTarget()
  }

  /** What the bloom's targets are cleared to, whatever glClearColor was set last (*The bloom carries a grey
    * haze*): a pass drawn with blending off is told it. */
  private def readHaze(): Unit = {
    clearColor.clear()
    glGetFloatv(GL_COLOR_CLEAR_VALUE, clearColor)
  }

  /**
   * The same glow from targets half the size each way again, for a scene with two pixels or more to
   * a unit of the window (gl/CLAUDE.md, *The bloom of a dense scene*): what the chain above costs is
   * the bytes its targets move, and on a HiDPI display at its own resolution they were as big as a
   * whole plain display's scene.
   *
   *  1. The extract, at a quarter of the scene: each texel the mean of the four the half-size extract
   *     wrote there, each made as it made them (the bright pass on a 2x2 mean of the scene, blended
   *     over whatever the target was cleared to), so nothing thin goes dark for being averaged first.
   *  2. The two blurs there, with a kernel as much narrower in texels as the texels are bigger: the
   *     glow is as wide on the screen as it was.
   *  3. The wide glow at an eighth, across from the extract and then down.
   */
  private def renderDenseBloom(wide: Boolean): Unit = {
    if (extractDenseShader == null) {
      extractDenseShader = new ShaderProgram(ShaderProgram.FULLSCREEN_VERT, ShaderProgram.BLOOM_EXTRACT_DENSE_FRAG)
      extractDenseShader.use()
      extractDenseShader.setUniform1i("uTexture", 0)
      blurDenseShader = new ShaderProgram(ShaderProgram.FULLSCREEN_VERT, ShaderProgram.BLUR_DENSE_FRAG)
      blurDenseShader.use()
      blurDenseShader.setUniform1i("uTexture", 0)
      blurDenseWideShader = new ShaderProgram(ShaderProgram.FULLSCREEN_VERT, ShaderProgram.BLUR_DENSE_WIDE_FRAG)
      blurDenseWideShader.use()
      blurDenseWideShader.setUniform1i("uTexture", 0)
      blurDenseWideShader.setUniform1i("uWide", 1)
    }
    // What the bloom's targets are cleared to: whatever glClearColor was set last (gl/CLAUDE.md, *The
    // bloom carries a grey haze*). The extract writes its texels whole, so it is told
    readHaze()

    // 1. The extract: not blended, every texel written as the blend left the four it stands for
    bloomExtractFBO.bindAsTarget()
    glClear(GL_COLOR_BUFFER_BIT)
    extractDenseShader.use()
    extractDenseShader.setUniform1f("uThreshold", bloomThreshold)
    extractDenseShader.setUniform2f("uTexel", 1f / width, 1f / height)
    extractDenseShader.setUniform3f("uHaze", clearColor.get(0), clearColor.get(1), clearColor.get(2))
    sceneFBO.bind(0)
    glDisable(GL_BLEND)
    drawQuad()
    glEnable(GL_BLEND)
    bloomExtractFBO.unbindTarget()

    blurDenseShader.use()
    if (wide) {
      // 2. The wide glow: across from the extract, whose texels are half the size of this target's, so
      // each tap sits on a texel of the target and takes the two of the extract under it; then down
      bloomQPingFBO.bindAsTarget()
      glClear(GL_COLOR_BUFFER_BIT)
      blurDenseShader.setUniform2f("uWeights", 1f - 2f * DenseBloom.WideSide, DenseBloom.WideSide)
      blurDenseShader.setUniform2f("uDirection", 1f / bloomQPingFBO.width, 0f)
      bloomExtractFBO.bind(0)
      drawQuad()
      bloomQPingFBO.unbindTarget()

      bloomQPongFBO.bindAsTarget()
      glClear(GL_COLOR_BUFFER_BIT)
      blurDenseShader.setUniform2f("uWeights", DenseBloom.Centre, DenseBloom.Side)
      blurDenseShader.setUniform2f("uDirection", 0f, DenseBloom.Offset / bloomQPongFBO.height)
      bloomQPingFBO.bind(0)
      drawQuad()
      bloomQPongFBO.unbindTarget()
    }

    // 3. Across, then down (with the wide glow added in, as renderBloom's)
    blurDenseShader.setUniform2f("uWeights", DenseBloom.Centre, DenseBloom.Side)
    blurPingFBO.bindAsTarget()
    glClear(GL_COLOR_BUFFER_BIT)
    blurDenseShader.setUniform2f("uDirection", DenseBloom.Offset / blurPingFBO.width, 0f)
    bloomExtractFBO.bind(0)
    drawQuad()
    blurPingFBO.unbindTarget()

    blurPongFBO.bindAsTarget()
    if (wide) {
      blurDenseWideShader.use()
      blurDenseWideShader.setUniform2f("uWeights", DenseBloom.Centre, DenseBloom.Side)
      blurDenseWideShader.setUniform2f("uDirection", 0f, DenseBloom.Offset / blurPongFBO.height)
      blurDenseWideShader.setUniform3f("uHaze", clearColor.get(0), clearColor.get(1), clearColor.get(2))
      blurDenseWideShader.setUniform2f("uMix", BloomWeight, WideBloom)
      bloomQPongFBO.bind(1)
      blurPingFBO.bind(0)
      glDisable(GL_BLEND)
      drawQuad()
      glEnable(GL_BLEND)
    } else {
      glClear(GL_COLOR_BUFFER_BIT)
      blurDenseShader.setUniform2f("uDirection", 0f, DenseBloom.Offset / blurPongFBO.height)
      blurPingFBO.bind(0)
      drawQuad()
    }
    blurPongFBO.unbindTarget()
  }

  /** End scene rendering and apply post-processing to the default framebuffer. */
  def endScene(screenWidth: Int, screenHeight: Int): Unit = {
    sceneFBO.unbindTarget()

    val doBloom = RenderQuality.bloom
    val doWideBloom = doBloom && RenderQuality.wideBloom
    if (doBloom) renderBloom(doWideBloom)

    // 4. Composite: scene + bloom + vignette + lighting + effects → default framebuffer
    glBindFramebuffer(GL_FRAMEBUFFER, 0)
    glViewport(0, 0, screenWidth, screenHeight)
    glClear(GL_COLOR_BUFFER_BIT)
    // Only the parts that show are in the program: each was a branch on a uniform, which every
    // pixel of the display paid for whether it was taken or not
    val light = useLightMap && lightMapTexture != null && RenderQuality.lighting
    val sharpen = RenderQuality.sharpen
    val grain = RenderQuality.grain
    val distort = distortionStrength > 0f || drunk > 0f
    val hurt = chromaticAberration > 0f || damageVignette > 0f
    val overlay = overlayA > 0f
    val tone = if (toneMap >= 1f) 1 else if (toneMap <= 0f) 0 else 2
    var key = tone << ToneShift
    if (doBloom) key |= BloomBit
    if (doWideBloom) key |= WideBit
    if (sharpen) key |= SharpenBit
    if (grain) key |= GrainBit
    if (light) key |= LightBit
    if (distort) key |= DistortBit
    if (hurt) key |= HurtBit
    if (overlay) key |= OverlayBit
    // The grade from its table where the composite's time is its arithmetic, not its fetches: where it reads
    // nothing but the scene (Low), a table's one fetch is quicker than the arithmetic; with the bloom's and
    // the light map's fetches (Medium) it measured no better, and with the sharpen's too (High) worse
    // (gl/CLAUDE.md, *Post-Processing*)
    if (!doBloom && !light && !sharpen && tone != 2) key |= LutBit
    val compositeShader = composite(key)
    if (undrawn >= 0) {
      drawOnce(undrawn, key, light, screenWidth, screenHeight)
      undrawn = -1
    }
    compositeShader.use()
    // (a uniform the program doesn't have is skipped by setUniform)
    compositeShader.setUniform1f("uBloomStrength", bloomStrength)
    compositeShader.setUniform1f("uVignetteStrength", vignetteStrength)
    compositeShader.setUniform1f("uToneMap", toneMap)
    compositeShader.setUniform1f("uTime", animationTime)
    compositeShader.setUniform2f("uResolution", width.toFloat, height.toFloat)
    if (light) lightMapTexture.bind(2)
    if (overlay) compositeShader.setUniform4f("uOverlayColor", overlayR, overlayG, overlayB, overlayA)
    if (hurt) {
      compositeShader.setUniform1f("uChromaticAberration", chromaticAberration)
      compositeShader.setUniform1f("uDamageVignette", damageVignette)
    }
    if (distort) {
      compositeShader.setUniform2f("uDistortionCenter", distortionCenterX, distortionCenterY)
      compositeShader.setUniform1f("uDistortionStrength", distortionStrength)
      // Both, every time: a blast's warp with nobody drunk, or drunk with no blast, leaves the other's at nothing
      compositeShader.setUniform1f("uDrunk", drunk)
      if (drunk > 0f) {
        compositeShader.setUniform2f("uDrunkWave", drunkWaveX, drunkWaveY)
        compositeShader.setUniform2f("uDrunkGhost", drunkGhostX, drunkGhostY)
        compositeShader.setUniform1f("uDrunkPulse", drunkPulse)
      }
    }
    if ((key & LutBit) != 0) gradeLut.bind(tone, 3)
    sceneFBO.bind(0)
    blurPongFBO.bind(1)
    // Every pixel is written whole (alpha 1), so blending would only read the display's pixels
    // back to multiply them by zero: a read of the full-resolution framebuffer every frame, the
    // largest single target the frame touches (at Low on a HiDPI screen this pass is two fifths
    // of all the fragments). Off, the same pixels come out. The batches drawn after it turn it on.
    glDisable(GL_BLEND)
    drawQuad()
    glEnable(GL_BLEND)
    // The scene, the bloom, the light map and the grade's table on units 0 to 3: the next draw that names those units
    // unbinds any it doesn't sample, before the light map (or anything) is drawn into again
    DrawStream.texturesBoundElsewhere()
  }

  /** Resize all FBOs when window size changes. */
  def resize(newWidth: Int, newHeight: Int): Unit = {
    if (newWidth == width && newHeight == height) return
    width = newWidth
    height = newHeight
    sceneFBO = GLTexture.resizeFBO(sceneFBO, width, height)
    resizeBloom()
  }

  /** Whether the scene has two pixels or more to a unit of the window each way (DenseBloom.applies),
    * as on a HiDPI display at its own resolution: its bloom is then made from targets half the size
    * each way again (renderDenseBloom). Told every frame by whoever knows the window; the targets
    * are made again only when it changes. */
  def setDense(isDense: Boolean): Unit = if (isDense != dense) { dense = isDense; resizeBloom() }

  private def resizeBloom(): Unit = {
    val w = Math.max(1, width / bloomDiv); val h = Math.max(1, height / bloomDiv)
    bloomExtractFBO = GLTexture.resizeFBO(bloomExtractFBO, w, h)
    blurPingFBO = GLTexture.resizeFBO(blurPingFBO, w, h)
    blurPongFBO = GLTexture.resizeFBO(blurPongFBO, w, h)
    bloomQPingFBO = GLTexture.resizeFBO(bloomQPingFBO, Math.max(1, w / 2), Math.max(1, h / 2))
    bloomQPongFBO = GLTexture.resizeFBO(bloomQPongFBO, Math.max(1, w / 2), Math.max(1, h / 2))
  }

  private def drawQuad(): Unit = {
    glBindVertexArray(quadVao)
    glDrawArrays(GL_TRIANGLE_STRIP, 0, 4)
    glBindVertexArray(0)
  }

  def dispose(): Unit = {
    sceneFBO.dispose()
    bloomExtractFBO.dispose()
    blurPingFBO.dispose()
    blurPongFBO.dispose()
    bloomQPingFBO.dispose()
    bloomQPongFBO.dispose()
    bloomExtractShader.dispose()
    gradeLut.dispose()
    blurShader.dispose()
    if (extractDenseShader != null) { extractDenseShader.dispose(); blurDenseShader.dispose() }
    var k = 0
    while (k < composites.length) { if (composites(k) != null) composites(k).dispose(); composites(k) = null; k += 1 }
    glDeleteVertexArrays(quadVao)
    glDeleteBuffers(quadVbo)
  }
}
