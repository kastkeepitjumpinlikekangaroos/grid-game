package com.gridgame.client.gl

import org.lwjgl.opengl.GL20._
import org.lwjgl.opengl.GL11._
import java.nio.FloatBuffer

/** Compiles and links a vertex + fragment shader pair. Provides uniform setters. */
class ShaderProgram(vertexSrc: String, fragmentSrc: String) {
  val programId: Int = glCreateProgram()
  private val vertexId = compileShader(vertexSrc, GL_VERTEX_SHADER)
  private val fragmentId = compileShader(fragmentSrc, GL_FRAGMENT_SHADER)

  glAttachShader(programId, vertexId)
  glAttachShader(programId, fragmentId)
  glLinkProgram(programId)

  if (glGetProgrami(programId, GL_LINK_STATUS) == GL_FALSE) {
    val log = glGetProgramInfoLog(programId)
    throw new RuntimeException(s"Shader link error: $log")
  }

  // Shaders can be detached after linking
  glDetachShader(programId, vertexId)
  glDetachShader(programId, fragmentId)
  glDeleteShader(vertexId)
  glDeleteShader(fragmentId)

  // Uniform location cache — Java HashMap avoids Scala Option wrapping on getOrElseUpdate
  private val uniformCache = new java.util.HashMap[String, java.lang.Integer]()

  @inline private def getLocation(name: String): Int = {
    val cached = uniformCache.get(name)
    if (cached != null) cached.intValue()
    else {
      val loc = glGetUniformLocation(programId, name)
      uniformCache.put(name, loc)
      loc
    }
  }

  def use(): Unit = glUseProgram(programId)

  def setUniformMat4(name: String, mat: FloatBuffer): Unit = {
    val loc = getLocation(name)
    if (loc >= 0) glUniformMatrix4fv(loc, false, mat)
  }

  def setUniform1i(name: String, value: Int): Unit = {
    val loc = getLocation(name)
    if (loc >= 0) glUniform1i(loc, value)
  }

  def setUniform1f(name: String, value: Float): Unit = {
    val loc = getLocation(name)
    if (loc >= 0) glUniform1f(loc, value)
  }

  def setUniform2f(name: String, x: Float, y: Float): Unit = {
    val loc = getLocation(name)
    if (loc >= 0) glUniform2f(loc, x, y)
  }

  def setUniform3f(name: String, x: Float, y: Float, z: Float): Unit = {
    val loc = getLocation(name)
    if (loc >= 0) glUniform3f(loc, x, y, z)
  }

  def setUniform4f(name: String, x: Float, y: Float, z: Float, w: Float): Unit = {
    val loc = getLocation(name)
    if (loc >= 0) glUniform4f(loc, x, y, z, w)
  }

  def dispose(): Unit = glDeleteProgram(programId)

  private def compileShader(src: String, shaderType: Int): Int = {
    val id = glCreateShader(shaderType)
    glShaderSource(id, src)
    glCompileShader(id)
    if (glGetShaderi(id, GL_COMPILE_STATUS) == GL_FALSE) {
      val log = glGetShaderInfoLog(id)
      val typeName = if (shaderType == GL_VERTEX_SHADER) "vertex" else "fragment"
      throw new RuntimeException(s"$typeName shader compile error: $log")
    }
    id
  }
}

object ShaderProgram {
  // The batches' shader is DrawStream's (shapes and sprites in one stream)

  // ── Bloom extract: threshold bright pixels ──
  val BLOOM_EXTRACT_FRAG: String =
    """#version 330 core
      |in vec2 vTexCoord;
      |uniform sampler2D uTexture;
      |uniform float uThreshold;
      |out vec4 FragColor;
      |void main() {
      |  vec4 color = texture(uTexture, vTexCoord);
      |  float brightness = dot(color.rgb, vec3(0.2126, 0.7152, 0.0722));
      |  if (brightness > uThreshold) {
      |    FragColor = color;
      |  } else {
      |    FragColor = vec4(0.0);
      |  }
      |}""".stripMargin

  // ── Gaussian blur (single-pass, direction via uniform) ──
  // The same nine-tap kernel as before in five fetches: each pair of neighbouring taps is one
  // bilinear fetch placed between them in proportion to their weights (the targets are
  // GL_LINEAR), which the hardware blends for free. Four fewer fetches a pixel, in two passes.
  val BLUR_FRAG: String =
    """#version 330 core
      |in vec2 vTexCoord;
      |uniform sampler2D uTexture;
      |uniform vec2 uDirection; // (1/w, 0) or (0, 1/h)
      |out vec4 FragColor;
      |void main() {
      |  vec2 o1 = uDirection * 1.3846154;
      |  vec2 o2 = uDirection * 3.2307692;
      |  FragColor = texture(uTexture, vTexCoord) * 0.2270270
      |    + (texture(uTexture, vTexCoord + o1) + texture(uTexture, vTexCoord - o1)) * 0.3162162
      |    + (texture(uTexture, vTexCoord + o2) + texture(uTexture, vTexCoord - o2)) * 0.0702703;
      |}""".stripMargin

  // The blur's pass down with the wide glow added in (PostProcessor.renderBloom, at High): the blur
  // above, then what blending it over the target cleared to uHaze would have left (it is drawn with
  // blending off), weighed as the composite weighed the two, and the wide glow under it weighed in too.
  // The composite reads one texture of bloom where it read two.
  val BLUR_WIDE_FRAG: String =
    """#version 330 core
      |in vec2 vTexCoord;
      |uniform sampler2D uTexture;
      |uniform sampler2D uWide;
      |uniform vec2 uDirection;
      |uniform vec3 uHaze;
      |uniform vec2 uMix; // the bloom's weight and the wide glow's
      |out vec4 FragColor;
      |void main() {
      |  vec2 o1 = uDirection * 1.3846154;
      |  vec2 o2 = uDirection * 3.2307692;
      |  vec4 b = texture(uTexture, vTexCoord) * 0.2270270
      |    + (texture(uTexture, vTexCoord + o1) + texture(uTexture, vTexCoord - o1)) * 0.3162162
      |    + (texture(uTexture, vTexCoord + o2) + texture(uTexture, vTexCoord - o2)) * 0.0702703;
      |  vec3 c = b.rgb * b.a + uHaze * (1.0 - b.a);
      |  FragColor = vec4(c * uMix.x + texture(uWide, vTexCoord).rgb * uMix.y, 1.0);
      |}""".stripMargin

  // ── The bloom of a dense scene (PostProcessor.renderDenseBloom) ──
  // The extract at a quarter of the scene: the mean of the four texels the half-size extract writes
  // where this one is, each as it leaves it. That one is the bright pass on a 2x2 mean of the scene
  // (one bilinear fetch on the corner the four share), drawn with blending on over a target cleared
  // to uHaze: a bright one comes out its colour by its alpha over the haze, and its alpha blended the
  // same way over the clear's 1; a dark one the haze. Drawn with blending off, each texel whole.
  val BLOOM_EXTRACT_DENSE_FRAG: String =
    """#version 330 core
      |in vec2 vTexCoord;
      |uniform sampler2D uTexture;
      |uniform float uThreshold;
      |uniform vec2 uTexel; // one texel of the scene
      |uniform vec3 uHaze;
      |out vec4 FragColor;
      |vec4 bright(vec2 uv) {
      |  vec4 color = texture(uTexture, uv);
      |  float brightness = dot(color.rgb, vec3(0.2126, 0.7152, 0.0722));
      |  if (brightness > uThreshold) {
      |    return vec4(color.rgb * color.a + uHaze * (1.0 - color.a), color.a * color.a + 1.0 - color.a);
      |  }
      |  return vec4(uHaze, 1.0);
      |}
      |void main() {
      |  FragColor = 0.25 * (bright(vTexCoord + vec2(-uTexel.x, -uTexel.y)) + bright(vTexCoord + vec2(uTexel.x, -uTexel.y))
      |    + bright(vTexCoord + vec2(-uTexel.x, uTexel.y)) + bright(vTexCoord + uTexel));
      |}""".stripMargin

  // Its blur: the centre and a tap on each side, uDirection away, weighed by uWeights (the centre's,
  // a side's)
  val BLUR_DENSE_FRAG: String =
    """#version 330 core
      |in vec2 vTexCoord;
      |uniform sampler2D uTexture;
      |uniform vec2 uDirection;
      |uniform vec2 uWeights;
      |out vec4 FragColor;
      |void main() {
      |  FragColor = texture(uTexture, vTexCoord) * uWeights.x
      |    + (texture(uTexture, vTexCoord + uDirection) + texture(uTexture, vTexCoord - uDirection)) * uWeights.y;
      |}""".stripMargin

  // Its pass down with the wide glow added in, as BLUR_WIDE_FRAG's
  val BLUR_DENSE_WIDE_FRAG: String =
    """#version 330 core
      |in vec2 vTexCoord;
      |uniform sampler2D uTexture;
      |uniform sampler2D uWide;
      |uniform vec2 uDirection;
      |uniform vec2 uWeights;
      |uniform vec3 uHaze;
      |uniform vec2 uMix;
      |out vec4 FragColor;
      |void main() {
      |  vec4 b = texture(uTexture, vTexCoord) * uWeights.x
      |    + (texture(uTexture, vTexCoord + uDirection) + texture(uTexture, vTexCoord - uDirection)) * uWeights.y;
      |  vec3 c = b.rgb * b.a + uHaze * (1.0 - b.a);
      |  FragColor = vec4(c * uMix.x + texture(uWide, vTexCoord).rgb * uMix.y, 1.0);
      |}""".stripMargin

  // One source, compiled into a program per combination of what is switched on (PostProcessor's
  // composite variants): each `#if` below was a branch on a uniform, and the dead ones still cost
  // every pixel of the display — about 1.8 ms a frame at Low on a 4480x2404 screen, a fifth of the
  // GPU's frame (gl/CLAUDE.md, *The composite is a program per combination*). Every flag is defined
  // to 0 or 1 by `compositeFrag`; the arithmetic of each part is what it was, so the frame is too.
  //   BLOOM, WIDE_BLOOM, SHARPEN, GRAIN, LIGHT_MAP  the quality tier's parts
  //   TONE  0 = softClip (the bright maps, space), 1 = ACES (the dark maps), 2 = a mix of the two
  //   DISTORT, HURT, OVERLAY  the moment's: an explosion's warp, a hit's colour split and red edge,
  //                           the match's fade in
  //   GRADE_LUT  the grade read from its table (GradeLut) rather than worked out (Low)
  private val COMPOSITE_BODY: String =
    """in vec2 vTexCoord;
      |uniform sampler2D uScene;
      |uniform sampler2D uBloom;
      |uniform sampler2D uLightMap;
      |uniform float uBloomStrength;
      |uniform float uVignetteStrength;
      |uniform vec4 uOverlayColor;
      |uniform float uTime;
      |uniform float uChromaticAberration;
      |uniform vec2 uDistortionCenter;
      |uniform float uDistortionStrength;
      |uniform float uDrunk;        // how drunk the player is, 0 to 1 (DISTORT: render/DrunkLook)
      |uniform vec2 uDrunkWave;     // the wobble's two phases, in radians
      |uniform vec2 uDrunkGhost;    // where the second image is, in the scene's texture's units
      |uniform float uDrunkPulse;   // 0 to 1: the edges of sight closing in and out
      |uniform float uDamageVignette;
      |uniform vec2 uResolution;
      |uniform float uToneMap;    // TONE 2's mix: 1 = ACES, 0 = softClip
      |#if GRADE_LUT
      |uniform sampler3D uGrade;  // the grade as a table (GradeLut)
      |#endif
""".stripMargin + TONE_FNS + """      |out vec4 FragColor;
      |void main() {
      |  vec2 uv = vTexCoord;
      |#if DISTORT
      |  // Screen distortion (radial sine warp for explosion shockwave)
      |  if (uDistortionStrength > 0.0) {
      |    vec2 toCenter = uv - uDistortionCenter;
      |    float d = length(toCenter);
      |    float warp = sin(d * 30.0 - uTime * 0.5) * uDistortionStrength * exp(-d * 5.0);
      |    uv += normalize(toCenter + vec2(0.001)) * warp;
      |  }
      |  // Drunk: the room wobbles, as if seen through the bottom of a glass
      |  if (uDrunk > 0.0) {
      |    uv += vec2(sin(uv.y * 9.0 + uDrunkWave.x), sin(uv.x * 7.0 + uDrunkWave.y)) * (0.0032 * uDrunk);
      |  }
      |#endif
      |#if HURT
      |  // Chromatic aberration (radial RGB offset on damage)
      |  vec4 scene;
      |  if (uChromaticAberration > 0.0) {
      |    vec2 dir = uv - vec2(0.5);
      |    float rOff = uChromaticAberration;
      |    float bOff = -uChromaticAberration;
      |    float sr = texture(uScene, uv + dir * rOff).r;
      |    float sg = texture(uScene, uv).g;
      |    float sb = texture(uScene, uv + dir * bOff).b;
      |    scene = vec4(sr, sg, sb, 1.0);
      |  } else {
      |    scene = texture(uScene, uv);
      |  }
      |#else
      |  vec4 scene = texture(uScene, uv);
      |#endif
      |#if DISTORT
      |  // Drunk: seeing double, the scene again a little way off, drifting apart and back together
      |  if (uDrunk > 0.0) {
      |    scene = mix(scene, texture(uScene, uv + uDrunkGhost), 0.42 * uDrunk);
      |  }
      |#endif
      |#if SHARPEN
      |  // Unsharp mask sharpening, against the pixel's neighbourhood in two bilinear fetches half a texel
      |  // off it on a diagonal, each the mean of a 2x2 block with the pixel in it: the eight texels round
      |  // the pixel but two of its corners, itself twice. It was the four beside it in four fetches, and the
      |  // composite is bound by its fetches: two fewer are 0.2 ms of the frame at High on a 4K display
      |  // (gl/CLAUDE.md, *Post-Processing*). 0.2 of the difference keeps the pixel's own gain (1.15), and a
      |  // flat area is left as it is.
      |  vec2 halfTexel = 0.5 / uResolution;
      |  vec3 blurSample = (texture(uScene, uv + halfTexel).rgb + texture(uScene, uv - halfTexel).rgb) * 0.5;
      |  scene.rgb += (scene.rgb - blurSample) * 0.2;
      |#endif
      |  vec3 color = scene.rgb;
      |#if BLOOM
      |#if WIDE_BLOOM
      |  // (the wide glow is in it, weighed: the bloom's last pass adds it, PostProcessor.renderBloom)
      |  vec4 bloom = texture(uBloom, uv);
      |#else
      |  vec4 bloom = texture(uBloom, uv) * 0.6;
      |#endif
      |  // Screen blend for bloom — brightens without blowing out whites
      |  color += bloom.rgb * uBloomStrength * (1.0 - scene.rgb);
      |#endif
      |#if LIGHT_MAP
      |  // Dynamic lighting: multiply scene by light map
      |  vec3 light = texture(uLightMap, vTexCoord).rgb;
      |  color *= min(light * 1.6, vec3(1.2));
      |#endif
      |#if GRADE_LUT
      |  // The grade read from its table (GradeLut): one filtered fetch for the arithmetic below
      |  color = texture(uGrade, color * GRADE_LUT_SCALE + GRADE_LUT_BIAS).rgb;
      |#else
""".stripMargin + GRADE_STEPS + """      |#endif
      |#if GRAIN
      |  // Film grain: per-pixel noise. Hashed from the pixel and a frame index that wraps, without
      |  // sin(): uTime counts frames, and sin() of a number that large loses its precision on a GPU
      |  // within minutes, so the grain turned into bands and blocks the longer a match ran.
      |  vec3 p3 = fract(vec3(gl_FragCoord.xyx + mod(uTime, 97.0) * vec3(13.1, 7.7, 13.1)) * 0.1031);
      |  p3 += dot(p3, p3.yzx + 33.33);
      |  float grain = fract((p3.x + p3.y) * p3.z);
      |  color += (grain - 0.5) * 0.015;
      |#endif
      |  // Soft vignette using smoothstep for gradual falloff
      |  vec2 vigUV = vTexCoord * 2.0 - 1.0;
      |  float dist = dot(vigUV, vigUV);
      |  float vignette = 1.0 - smoothstep(0.4, 1.8, dist) * uVignetteStrength;
      |  color *= vignette;
      |#if DISTORT
      |  // Drunk: beer goggles, the world warmer and rosier, the edges of sight closing in on a slow beat
      |  if (uDrunk > 0.0) {
      |    color = mix(color, color * vec3(1.10, 0.97, 0.78) + vec3(0.03, 0.012, 0.0), 0.55 * uDrunk);
      |    color *= 1.0 - smoothstep(0.30, 1.6, dist) * uDrunk * (0.30 + 0.22 * uDrunkPulse);
      |  }
      |#endif
      |#if OVERLAY
      |  // Overlay (generic color overlay: the match's fade in from black)
      |  color = mix(color, uOverlayColor.rgb, uOverlayColor.a);
      |#endif
      |#if HURT
      |  // Damage vignette: red glow at screen edges only
      |  if (uDamageVignette > 0.0) {
      |    float edgeDist = length(vigUV * vec2(1.0, 0.8));
      |    float edgeMask = smoothstep(0.5, 1.2, edgeDist);
      |    vec3 dmgColor = vec3(0.8, 0.05, 0.02);
      |    color = mix(color, dmgColor, edgeMask * uDamageVignette * 0.45);
      |  }
      |#endif
      |  FragColor = vec4(color, 1.0);
      |}""".stripMargin

  // The grade (a warm-cool tint, the contrast's S-curve, a tone curve, the saturation): a function of the
  // colour alone, but for TONE 2's mix. The composite does it at every pixel, or reads it from a table made
  // of these very lines (GRADE_LUT, at Low: GradeLut, gradeLutFrag)
  private lazy val TONE_FNS: String =
    """// ACES filmic tone mapping
      |vec3 acesToneMap(vec3 x) {
      |  return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0);
      |}
      |// Colours as authored up to 0.8, then rolled off toward 1 instead of clipping. ACES lifts
      |// mid-tones and pulls highlights down, which a dark map wants and a bright one doesn't:
      |// it turns a meadow's grass to pastel.
      |vec3 softClip(vec3 x) {
      |  vec3 over = max(x - 0.8, 0.0);
      |  return min(x, vec3(0.8)) + 0.2 * (1.0 - exp(-over * 5.0));
      |}
""".stripMargin

  private lazy val GRADE_STEPS: String =
    """  // Warm-cool color grading: teal shadows, warm highlights
      |  float luma = dot(color, vec3(0.299, 0.587, 0.114));
      |  vec3 shadows = vec3(0.01, 0.02, 0.05);
      |  vec3 highlights = vec3(1.03, 1.01, 0.96);
      |  color = mix(color + shadows * (1.0 - luma), color * highlights, luma);
      |  // Subtle contrast boost — S-curve in luminance
      |  float contrastLuma = dot(color, vec3(0.299, 0.587, 0.114));
      |  float boosted = smoothstep(0.0, 1.0, contrastLuma);
      |  color *= (boosted / max(contrastLuma, 0.001)) * 0.15 + 0.85;
      |  // ACES filmic tone mapping — cinematic highlight rolloff (a bright map rolls off with softClip)
      |#if TONE == 1
      |  color = acesToneMap(color);
      |#elif TONE == 0
      |  color = softClip(color);
      |#else
      |  color = mix(softClip(color), acesToneMap(color), uToneMap);
      |#endif
      |  // Slight saturation boost for vibrancy
      |  float postLuma = dot(color, vec3(0.299, 0.587, 0.114));
      |  color = mix(vec3(postLuma), color, 0.96);
""".stripMargin

  /** The program that writes one slice of the grade's table for tone curve `tone` (0 or 1: GradeLut): each
    * pixel a point of the grid, its red and green from where it is, its blue the slice's. */
  def gradeLutFrag(tone: Int): String =
    s"""#version 330 core
       |#define TONE $tone
       |uniform float uBlue;
       |out vec4 FragColor;
       |""".stripMargin + TONE_FNS +
    s"""void main() {
       |  vec2 i = gl_FragCoord.xy - 0.5;
       |  vec3 color = vec3(${GradeLut.Lo}f + i.x * ${GradeLut.Step}f, ${GradeLut.Lo}f + i.y * ${GradeLut.Step}f, uBlue);
       |""".stripMargin + GRADE_STEPS +
    """  FragColor = vec4(color, 1.0);
       |}""".stripMargin

  /** The composite's source for one combination of its parts (see COMPOSITE_BODY). */
  def compositeFrag(bloom: Boolean, wideBloom: Boolean, sharpen: Boolean, grain: Boolean, lightMap: Boolean,
                    tone: Int, distort: Boolean, hurt: Boolean, overlay: Boolean, gradeLut: Boolean = false): String = {
    def b(on: Boolean) = if (on) 1 else 0
    s"""#version 330 core
       |#define BLOOM ${b(bloom)}
       |#define WIDE_BLOOM ${b(wideBloom)}
       |#define SHARPEN ${b(sharpen)}
       |#define GRAIN ${b(grain)}
       |#define LIGHT_MAP ${b(lightMap)}
       |#define TONE $tone
       |#define DISTORT ${b(distort)}
       |#define HURT ${b(hurt)}
       |#define OVERLAY ${b(overlay)}
       |#define GRADE_LUT ${b(gradeLut)}
       |#define GRADE_LUT_SCALE ${GradeLut.Scale}
       |#define GRADE_LUT_BIAS ${GradeLut.Bias}
       |""".stripMargin + COMPOSITE_BODY
  }

  // Fullscreen quad vertex shader (shared by post-processing passes)
  val FULLSCREEN_VERT: String =
    """#version 330 core
      |layout(location = 0) in vec2 aPos;
      |layout(location = 1) in vec2 aTexCoord;
      |out vec2 vTexCoord;
      |void main() {
      |  gl_Position = vec4(aPos, 0.0, 1.0);
      |  vTexCoord = aTexCoord;
      |}""".stripMargin
}
