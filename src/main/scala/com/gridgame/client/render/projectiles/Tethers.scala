package com.gridgame.client.render.projectiles

import com.gridgame.common.model.{Projectile, ProjectileDef, ProjectileType}
import com.gridgame.client.gl.ShapeBatch
import GLProjectileRenderers.Renderer
import ProjectileKit._
import Silhouettes._
import Glyphs._

/**
 * A pull is tied to whoever is pulling (tether): the Kraken's and the Spaceman's tentacles, a vine, the
 * Treant's root, the Bear's and the Gorilla's arms reaching out, the Griffin's leash of golden feathers to
 * its talons, a spectral chain to a sickle hook, the Chameleon's tongue, the Mummy's bandage, the Shark
 * lunging on a surge of water. The tether runs from the hitbox back to the thrower where the renderer says
 * they stand (setAnchor), or to where the projectile started, bowed and swaying, cut off at the
 * projectile's range. It is as solid at the end of its reach as anywhere: what a pull does there is be
 * reeled back in (ProjectilePainter.drawReeled, which says where its head has got to, setHead). Slack
 * while it flies out and comes back empty, it is drawn taut once it has hold of someone.
 *
 * Every limb is inked (a wider stroke of its ink under it) and lit across in one band
 * (`ShapeBatch.strokePolylineVarShaded`): its side toward the light lit, its far side in shade, where a body
 * with a stripe of light and one of shade over it was three strokes its whole length.
 */
private[render] object Tethers {
  private var _anchorOn = false
  private var _anchorWX = 0f
  private var _anchorWY = 0f
  // Where the head is, in world units, when it isn't where the projectile is: reeled back in, and
  // whether it has hold of someone
  private var _headOn = false
  private var _headWX = 0f
  private var _headWY = 0f
  private[projectiles] var _holding = false

  /** Where the thrower of the next projectile drawn is standing, in world units. */
  def setAnchor(wx: Float, wy: Float): Unit = { _anchorOn = true; _anchorWX = wx; _anchorWY = wy }

  def clearAnchor(): Unit = { _anchorOn = false }

  /** Is a thrower's position set for the next projectile drawn? Then it is at (anchorX, anchorY). */
  def hasAnchor: Boolean = _anchorOn
  def anchorX: Float = _anchorWX
  def anchorY: Float = _anchorWY

  /** The head of the next tether drawn is at world (wx, wy), not where its projectile is: it is
    * being reeled back in, empty or `holding` what it caught, its grip shut on them. */
  def setHead(wx: Float, wy: Float, holding: Boolean): Unit = {
    _headOn = true; _headWX = wx; _headWY = wy; _holding = holding
  }

  def clearHead(): Unit = { _headOn = false; _holding = false }

  /** Whether a type is drawn tied back to its thrower. The caller looks the thrower up only then. */
  def wantsAnchor(pType: Byte): Boolean = _tethered(pType & 0xFF)

  private val _tethered: Array[Boolean] = {
    val a = new Array[Boolean](256)
    for (t <- Seq(ProjectileType.TENTACLE, ProjectileType.VINE_WHIP, ProjectileType.GRAB, ProjectileType.TALON_GRAB,
      ProjectileType.DEATH_GRIP, ProjectileType.ROPE, ProjectileType.LASSO, ProjectileType.MEAT_HOOK, ProjectileType.TONGUE,
      ProjectileType.BANDAGE_WHIP, ProjectileType.JAW)) a(t & 0xFF) = true
    a
  }

  final val TETH_TENTACLE = 0  // the Spaceman's alien tentacle
  final val TETH_VINE = 1      // the Druid's thorned vine
  final val TETH_PAW = 2       // the Bear's arm reaching out, its paw open
  final val TETH_TALON = 3     // the Griffin's leash of golden feathers, and its talons
  final val TETH_DEATH = 4     // a sickle hook on a spectral chain (death grip)
  final val TETH_TONGUE = 5    // the Chameleon's tongue, its sticky tip on what it caught
  final val TETH_BANDAGE = 6   // the Mummy's bandage, twisting, lashing out with a crack
  final val TETH_HAND = 7      // the Gorilla's arm reaching out, its hand open
  final val TETH_KRAKEN = 8    // the Kraken's own tentacle, navy and spotted white
  final val TETH_SHARK = 9     // the Shark lunging on a surge of water
  final val TETH_BLOSSOM = 10  // the Thornweaver's vine, in flower
  final val TETH_ROOT = 11     // the Treant's root, gnarled bark clawing out of the ground
  private val TETHER_MAX = 40
  private[projectiles] val _tX = new Array[Float](TETHER_MAX)   // points from the head (0) back to the thrower
  private[projectiles] val _tY = new Array[Float](TETHER_MAX)
  private[projectiles] val _tNX = new Array[Float](TETHER_MAX)  // unit normal at each
  private[projectiles] val _tNY = new Array[Float](TETHER_MAX)
  private[projectiles] val _tT = new Array[Float](TETHER_MAX)   // 0 at the head, 1 at the thrower
  private[projectiles] val _tW = new Array[Float](TETHER_MAX)   // the limb's own width at each
  private[projectiles] val _tA = new Array[Float](TETHER_MAX)   // and its alpha
  private[projectiles] var _tN = 0
  private var _tLen = 0f
  /** Which side of the laid tether faces the light: 1 its normals' (_tNX, _tNY) side, -1 the other. */
  private[projectiles] var _lit = 1f

  /** How high a thrower holds what they throw: about their hands, not their feet. */
  private val TETHER_HAND = 15f

  /**
   * Lay a tether out from the head back to the thrower as `_tN` points about `spacing` apart:
   * bowed to one side by up to `bow` (and an S by a little less), swaying slowly, hanging `sag`
   * lower in the middle, and rippling `ripple` either side in a wave running out along it to the
   * head, as a limb reaching does. It starts at (startX, startY) on screen when one is given — where a
   * head that is longer than the hitbox ties on — and at the hitbox otherwise. Returns false when the
   * head is on its thrower. A thrower who has blinked away doesn't drag a tether across the screen
   * after them: it stops at the range the projectile could have flown and fades out there.
   *
   * Slack while it flies out and comes back empty; taut once it has hold of someone (`_holding`): the
   * pull draws it straight, and a twang runs along it.
   */
  private[projectiles] def layTether(proj: Projectile, sx: Float, sy: Float, phase: Double, spacing: Float, bow: Float,
                                     sag: Float, ripple: Float = 0f, startX: Float = Float.NaN,
                                     startY: Float = Float.NaN): Boolean = {
    val live = _anchorOn
    val hx = if (_headOn) _headWX else proj.getX
    val hy = if (_headOn) _headWY else proj.getY
    var dxw = (if (live) _anchorWX else proj.originX) - hx
    var dyw = (if (live) _anchorWY else proj.originY) - hy
    val maxW = ProjectileDef.get(proj.projectileType).maxRange * 1.25f + 2f
    val dw = Math.sqrt(dxw * dxw + dyw * dyw).toFloat
    if (dw > maxW) { dxw *= maxW / dw; dyw *= maxW / dw }
    // The thrower's hand on screen, and the line to it from where the tether ties on
    val rootX = sx + (dxw - dyw) * 20f
    val rootY = sy + (dxw + dyw) * 10f - (if (live) TETHER_HAND else 0f)
    val x0 = if (startX.isNaN) sx else startX
    val y0 = if (startY.isNaN) sy else startY
    val vx = rootX - x0; val vy = rootY - y0
    val len = Math.sqrt(vx * vx + vy * vy).toFloat
    if (len < 4f) { _tN = 0; return false }
    val qx = -vy / len; val qy = vx / len
    val n = Math.max(3, Math.min(TETHER_MAX, (len / spacing).toInt + 1))
    val slack = if (_holding) 0f else 1f
    // A short one is laid straight: a bow across three or four points as wide as a limb folds it
    val bend = clampF((len - 2f * spacing) / (3f * spacing), 0f, 1f)
    val b1 = bend * slack * Math.min(bow, len * 0.12f) * Math.sin(phase * 0.5 + proj.id * 1.3).toFloat
    val b2 = bend * slack * Math.min(bow, len * 0.12f) * 0.45f * Math.cos(phase * 0.37 + proj.id * 2.1).toFloat
    // A ripple of a wave or two along it, whatever its length, its crests running slowly out toward
    // the head: one every few units at full stretch was an eel swimming
    val rip = bend * slack * Math.min(ripple, len * 0.06f)
    val waves = clampF(len / 170f, 0.6f, 2.2f)
    // Taut, a quick twang across it, a few units at its middle
    val twang = bend * (1f - slack) * Math.min(2.2f, len * 0.012f) * Math.sin(phase * 4.2).toFloat
    var i = 0
    while (i < n) {
      val t = i.toFloat / (n - 1)
      val hump = 4f * t * (1f - t)
      var off = b1 * hump + b2 * Math.sin(t * 2.0 * Math.PI).toFloat
      if (rip > 0f) off += rip * hump * Math.sin(t * waves * 2.0 * Math.PI + phase * 0.45).toFloat
      if (twang != 0f) off += twang * Math.sin(t * Math.PI).toFloat
      _tX(i) = x0 + vx * t + qx * off
      _tY(i) = y0 + vy * t + qy * off + bend * slack * sag * hump
      _tT(i) = t
      i += 1
    }
    i = 0
    while (i < n) {
      val a = Math.max(0, i - 1); val c = Math.min(n - 1, i + 1)
      val ex = _tX(c) - _tX(a); val ey = _tY(c) - _tY(a)
      val el = Math.max(1e-4f, Math.sqrt(ex * ex + ey * ey).toFloat)
      _tNX(i) = -ey / el; _tNY(i) = ex / el
      i += 1
    }
    _tN = n; _tLen = len
    val m = n / 2
    _lit = if (_tNX(m) * KEY_LIGHT_X + _tNY(m) * KEY_LIGHT_Y > 0f) 1f else -1f
    true
  }

  /** Fill `_tW`/`_tA` for the laid tether: `w0` wide at the head swelling to `w1` at the thrower
   *  (`swell` < 1 swells early, as a limb does), full alpha fading out over its last `fadeLen`
   *  units into whoever is holding it — the same length whatever the tether's, so a long one isn't a
   *  long smear into its thrower. */
  private[projectiles] def shapeTether(w0: Float, w1: Float, swell: Float, a: Float, fadeLen: Float): Unit = {
    val fade = Math.max(1e-3f, Math.min(0.5f, fadeLen / Math.max(1f, _tLen)))
    var i = 0
    while (i < _tN) {
      val t = _tT(i)
      _tW(i) = w0 + (w1 - w0) * (if (swell == 1f) t else Math.pow(t, swell).toFloat)
      _tA(i) = a * (if (t > 1f - fade) Math.max(0f, (1f - t) / fade) else 1f)
      i += 1
    }
  }

  /** Stroke the laid tether: each point's width times `wk` plus `wAdd`, alpha times `ak`, pushed
   *  `shift` of its width along its normal. */
  private[projectiles] def strokeTether(sb: ShapeBatch, wk: Float, wAdd: Float, ak: Float, r: Float, g: Float, b: Float,
                                        shift: Float): Unit = {
    layPv(wk, wAdd, ak, shift)
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, _tN, r, g, b)
  }

  /** As [[strokeTether]], lit across: its edge toward the light in (lr, lg, lb), its far edge in (sr, sg, sbl),
   *  blending between them, one band where a body, its light and its shade were three. */
  private[projectiles] def shadeTether(sb: ShapeBatch, wk: Float, wAdd: Float, ak: Float, lr: Float, lg: Float, lb: Float,
                                       sr: Float, sg: Float, sbl: Float, shift: Float): Unit = {
    layPv(wk, wAdd, ak, shift)
    if (_lit > 0f) sb.strokePolylineVarShaded(_pvX, _pvY, _pvW, _pvA, _tN, sr, sg, sbl, lr, lg, lb)
    else sb.strokePolylineVarShaded(_pvX, _pvY, _pvW, _pvA, _tN, lr, lg, lb, sr, sg, sbl)
  }

  @inline private def layPv(wk: Float, wAdd: Float, ak: Float, shift: Float): Unit = {
    var i = 0
    while (i < _tN) {
      _pvW(i) = _tW(i) * wk + wAdd
      _pvA(i) = _tA(i) * ak
      _pvX(i) = _tX(i) + _tNX(i) * shift * _tW(i)
      _pvY(i) = _tY(i) + _tNY(i) * shift * _tW(i)
      i += 1
    }
  }

  /** A point `t` of the way along the laid tether (0 the head, 1 the thrower), into (_ptX, _ptY). */
  private[projectiles] def tetherAt(t: Float): Unit = {
    val f = clampF(t, 0f, 1f) * (_tN - 1)
    val i = Math.min(_tN - 2, f.toInt); val u = f - i
    _ptX = _tX(i) + (_tX(i + 1) - _tX(i)) * u
    _ptY = _tY(i) + (_tY(i + 1) - _tY(i)) * u
  }

  /**
   * The tip of a limb curling round what it has caught: from the head on along (fx, fy), turning
   * by `sweep` on a circle of radius `rad` to the `side` it turns, tapering from `w0`. Ink and body,
   * like the limb it ends, and a stripe of its light along the side toward the light.
   */
  private def curlTip(sb: ShapeBatch, sx: Float, sy: Float, fx: Float, fy: Float, side: Float, sweep: Float,
                      rad: Float, w0: Float, ir: Float, ig: Float, ib: Float, r: Float, g: Float, b: Float,
                      lr: Float, lg: Float, lb: Float, a: Float, light: Boolean = true): Unit = {
    // A spiral, tightening as it turns: a circle of one radius swept three quarters round came back
    // across its own start, and in seven points it was a hexagon
    val n = 12
    var dx = fx; var dy = fy
    var x = sx; var y = sy
    val turn = sweep / (n - 1) * side
    val c = Math.cos(turn).toFloat; val s = Math.sin(turn).toFloat
    var i = 0
    while (i < n) {
      _pvX(i) = x; _pvY(i) = y
      val ndx = dx * c - dy * s; val ndy = dx * s + dy * c
      dx = ndx; dy = ndy
      val step = rad * (1f - 0.62f * i / (n - 1)) * Math.abs(turn)
      x += dx * step; y += dy * step * 0.85f
      i += 1
    }
    sb.strokePolylineTapered(_pvX, _pvY, n, w0 + 3.4f, 2.8f, ir, ig, ib, 0.95f * a, 0.95f * a)
    sb.strokePolylineTapered(_pvX, _pvY, n, w0, 0.9f, r, g, b, a, a)
    if (!light) return
    // its light, shifted toward the key light
    var k = 0
    while (k < n) { _pvX(k) += KEY_LIGHT_X * w0 * 0.22f; _pvY(k) += KEY_LIGHT_Y * w0 * 0.22f; k += 1 }
    sb.strokePolylineTapered(_pvX, _pvY, n - 3, w0 * 0.34f, 0.5f, lr, lg, lb, 0.85f * a, 0.4f * a)
  }

  /** A tethered grab (see the object's doc). (r, g, b) is the limb's own colour where its kind has
    * one to be given (the tentacles, the death grip). */
  private[projectiles] def tether(kind: Int, r: Float, g: Float, b: Float): Renderer =
    (proj, sx, sy, sb, tick) => {
      val phase = (tick + proj.id * 23) * 0.35
      computeAllDynamics(proj, r, g, b, phase)
      // As solid at the end of its reach as anywhere, and as big: a shot's burn-out there (dynAlpha,
      // dynScale) turned a pull at full stretch into a swollen ghost of itself
      screenDir(proj)
      val ndx = _sdx; val ndy = _sdy
      // Opening and shutting as it reaches; shut on whatever it has hold of
      val grip = if (_holding) 1f else 0.5f + 0.5f * Math.sin(phase * 1.5).toFloat
      kind match {
        case TETH_TENTACLE => tentacleLimb(sb, proj, sx, sy, ndx, ndy, r, g, b, phase, grip, spots = false)
        case TETH_KRAKEN => tentacleLimb(sb, proj, sx, sy, ndx, ndy, r, g, b, phase, grip, spots = true)
        case TETH_VINE => vineLimb(sb, proj, sx, sy, ndx, ndy, phase, grip, blossom = false)
        case TETH_BLOSSOM => vineLimb(sb, proj, sx, sy, ndx, ndy, phase, grip, blossom = true)
        case TETH_ROOT => rootLimb(sb, proj, sx, sy, ndx, ndy, phase, grip)
        case TETH_DEATH =>
          deathChain(sb, proj, sx, sy, ndx, ndy, r, g, b, phase, tick)
          deathHook(sb, sx, sy, ndx, ndy, r, g, b, phase)
        case TETH_TONGUE => chameleonTongue(sb, proj, sx, sy, ndx, ndy, phase, tick)
        case TETH_BANDAGE => mummyBandage(sb, proj, sx, sy, ndx, ndy, phase, tick)
        case TETH_PAW =>
          furArm(sb, proj, sx, sy, ndx, ndy, phase, 0.5f, 0.31f, 0.15f, 0.76f, 0.55f, 0.3f, 9f, 13.5f, 9.5f, paint = true)
          bearPaw(sb, sx, sy, ndx, ndy, grip)
        case TETH_HAND =>
          furArm(sb, proj, sx, sy, ndx, ndy, phase, 0.25f, 0.25f, 0.29f, 0.5f, 0.5f, 0.56f, 9.5f, 15f, 13.5f, paint = false)
          gorillaHand(sb, sx, sy, ndx, ndy, grip)
        case TETH_TALON => griffinLeash(sb, proj, sx, sy, ndx, ndy, phase, grip)
        case TETH_SHARK => sharkSurge(sb, proj, sx, sy, ndx, ndy, phase, tick, grip)
        case _ =>
      }
      drawChargeCrackle(sx, sy, 16f, r, g, b, 1f, sb, phase, proj.chargeLevel)
    }

  // ═══════════════════════════════════════════════════════════════
  //  Tentacles
  // ═══════════════════════════════════════════════════════════════

  /**
   * A tentacle: thick where it leaves its thrower, tapering to a tip that curls round what it has
   * caught, rippling as it reaches; its own colour (r, g, b) lit along the side toward the light and in
   * shade along the other, its pale underside on the far side with a sucker every other point down it, each
   * a pale ring round a dark hollow, bigger toward the root. The Kraken's (`spots`) is its own navy, spotted
   * white along its back as its arms are.
   */
  private def tentacleLimb(sb: ShapeBatch, proj: Projectile, sx: Float, sy: Float, ndx: Float, ndy: Float,
                           r: Float, g: Float, b: Float, phase: Double, grip: Float, spots: Boolean): Unit = {
    val ir = r * 0.16f + 0.02f; val ig = g * 0.16f + 0.02f; val ib = b * 0.2f + 0.06f
    val lr = mix(r, 1f, 0.16f); val lg = mix(g, 1f, 0.16f); val lb = mix(b, 1f, 0.16f)
    val dr = r * 0.5f; val dg = g * 0.5f; val db = b * 0.58f
    val belR = mix(r, 1f, 0.66f); val belG = mix(g, 1f, 0.62f); val belB = mix(b, 1f, 0.55f)
    var belly = 1f
    if (layTether(proj, sx, sy, phase, 10f, 15f, 0f, ripple = 6f)) {
      shapeTether(6.6f, 18f, 0.75f, 1f, 16f)
      belly = -_lit
      strokeTether(sb, 1f, 3.6f, 0.95f, ir, ig, ib, 0f)
      shadeTether(sb, 1f, 0f, 1f, lr, lg, lb, dr, dg, db, 0f)
      // a stripe of light along its back
      strokeTether(sb, 0.12f, 0f, 0.8f, mix(r, 1f, 0.6f), mix(g, 1f, 0.6f), mix(b, 1f, 0.6f), -0.3f * belly)
      strokeTether(sb, 0.34f, 0f, 1f, belR, belG, belB, 0.3f * belly)
      // Suckers down its underside, a ring round a dark hollow, bigger toward the root
      var i = 1
      while (i < _tN - 1) {
        val t = _tT(i)
        val w = _tW(i); val a = _tA(i)
        if (t < 0.88f) {
          val off = belly * w * 0.3f
          val cx = _tX(i) + _tNX(i) * off; val cy = _tY(i) + _tNY(i) * off
          val rr = w * 0.13f + 0.9f
          sb.fillOval(cx, cy, rr + 0.9f, rr * 0.84f + 0.9f, dr, dg, db, a, 7)
          sb.fillOval(cx, cy, rr, rr * 0.84f, mix(belR, 1f, 0.45f), mix(belG, 1f, 0.45f), mix(belB, 1f, 0.45f), a, 7)
          sb.fillOval(cx, cy + rr * 0.12f, rr * 0.44f, rr * 0.36f, ir, ig, ib, 0.9f * a, 5)
        }
        if (spots && t < 0.92f && (i % 3) == 1) {
          // White spots along its back, as the Kraken's arms have
          val off = -belly * w * (0.12f + 0.14f * hash01(proj.id, i))
          sb.fillOval(_tX(i) + _tNX(i) * off, _tY(i) + _tNY(i) * off, w * 0.12f + 0.7f, w * 0.1f + 0.6f,
            0.95f, 0.97f, 1f, 0.95f * a, 6)
        }
        i += 1
      }
    }
    curlTip(sb, sx, sy, ndx, ndy, belly, 2.8f + 1.9f * grip, 10.5f, 7.4f, ir, ig, ib, r, g, b, lr, lg, lb, 1f)
  }

  // ═══════════════════════════════════════════════════════════════
  //  Vines and the Treant's root
  // ═══════════════════════════════════════════════════════════════
  // the vine: ink, lit, shade, the strand wound round it, a thorn's ink and its wood
  private final val VN_IR = 0.05f; private final val VN_IG = 0.13f; private final val VN_IB = 0.04f
  private final val VN_LR = 0.52f; private final val VN_LG = 0.82f; private final val VN_LB = 0.3f
  private final val VN_DR = 0.17f; private final val VN_DG = 0.4f; private final val VN_DB = 0.11f
  // a leaf: lit half, shaded half
  private final val LF_LR = 0.56f; private final val LF_LG = 0.88f; private final val LF_LB = 0.32f
  private final val LF_DR = 0.24f; private final val LF_DG = 0.56f; private final val LF_DB = 0.16f

  /**
   * A thorned vine: a stem lit along its near side and dark along its far side, a paler strand wound round
   * it, thorns raked back toward the root, and every few points a leaf, its two halves lit and in shade
   * either side of its midrib — or, the Thornweaver's (`blossom`), a rose among its leaves — and at its
   * head a tendril curling shut round what it has caught, two leaves splayed behind it (her rose there).
   */
  private def vineLimb(sb: ShapeBatch, proj: Projectile, sx: Float, sy: Float, ndx: Float, ndy: Float,
                       phase: Double, grip: Float, blossom: Boolean): Unit = {
    if (layTether(proj, sx, sy, phase, 10f, 13f, 0f, ripple = 3.5f)) {
      shapeTether(5.6f, 11.5f, 0.6f, 1f, 14f)
      strokeTether(sb, 1f, 3.4f, 0.95f, VN_IR, VN_IG, VN_IB, 0f)
      shadeTether(sb, 1f, 0f, 1f, VN_LR, VN_LG, VN_LB, VN_DR, VN_DG, VN_DB, 0f)
      // A paler strand winding round it, laid on every other point
      var i = 0
      var j = 0
      while (i < _tN) {
        val w = _tW(i)
        val wind = Math.sin(_tT(i) * _tLen / 15f + phase * 1.6).toFloat * 0.3f
        _pvX(j) = _tX(i) + _tNX(i) * w * wind; _pvY(j) = _tY(i) + _tNY(i) * w * wind
        _pvW(j) = w * 0.26f; _pvA(j) = _tA(i) * 0.9f
        i += 2; j += 1
      }
      if (j >= 2) sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, j, 0.7f, 0.92f, 0.44f)
      // Thorns raked back toward the root, by turns either side, and a leaf (or a rose) every so often on
      // the other side
      i = 1
      var k = 0
      while (i < _tN - 1) {
        val side = if ((k & 1) == 0) 1f else -1f
        val w = _tW(i); val a = _tA(i)
        val tx = _tNY(i); val ty = -_tNX(i)
        val nx = _tNX(i) * side; val ny = _tNY(i) * side
        if (_tT(i) < 0.92f) {
          val bx = _tX(i) + nx * w * 0.4f; val by = _tY(i) + ny * w * 0.4f
          val tl = w * 0.75f + 2.2f
          // its ink a little bigger behind it, then the thorn
          _polyXs3(0) = bx - tx * (w * 0.44f + 1.4f); _polyYs3(0) = by - ty * (w * 0.44f + 1.4f)
          _polyXs3(1) = bx + tx * (w * 0.44f + 1.4f); _polyYs3(1) = by + ty * (w * 0.44f + 1.4f)
          _polyXs3(2) = bx + nx * (tl + 1.8f) + tx * (tl * 0.7f + 1f); _polyYs3(2) = by + ny * (tl + 1.8f) + ty * (tl * 0.7f + 1f)
          sb.fillPolygon(_polyXs3, _polyYs3, 3, VN_IR, VN_IG, VN_IB, 0.95f * a)
          _polyXs3(0) = bx - tx * w * 0.36f; _polyYs3(0) = by - ty * w * 0.36f
          _polyXs3(1) = bx + tx * w * 0.36f; _polyYs3(1) = by + ty * w * 0.36f
          _polyXs3(2) = bx + nx * tl + tx * tl * 0.7f; _polyYs3(2) = by + ny * tl + ty * tl * 0.7f
          sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.74f, 0.52f, 0.28f, a)
        }
        if (k % 3 == 1 && _tT(i) < 0.84f) {
          val ox = _tX(i) - nx * w * 0.36f; val oy = _tY(i) - ny * w * 0.36f
          if (blossom && (k % 6) == 1) rose(sb, ox - nx * 4.5f, oy - ny * 4.5f, 5.2f, phase + k, a)
          else {
            // A leaf, swept back along the stem
            val lx = -nx * 0.72f + tx * 0.7f; val ly = -ny * 0.72f + ty * 0.7f
            val lb = Math.sqrt(lx * lx + ly * ly).toFloat
            leaf(sb, ox, oy, lx / lb, ly / lb, 13f, 4.6f, Math.sin(phase * 0.9 + k * 1.7).toFloat * 0.18f, a)
          }
        }
        i += 3; k += 1
      }
    }
    // Two leaves splayed back off its head, and the tendril at its tip curling shut
    var s = -1f
    while (s <= 1f) {
      val ax = -ndx * 0.62f - ndy * s * 0.78f; val ay = -ndy * 0.62f + ndx * s * 0.78f
      leaf(sb, sx - ndx * 3f, sy - ndy * 3f, ax, ay, 14f, 5f, s * 0.1f * Math.sin(phase * 1.1).toFloat, 1f)
      s += 2f
    }
    curlTip(sb, sx, sy, ndx, ndy, 1f, 3.2f + 1.6f * grip, 8.5f, 5.6f, VN_IR, VN_IG, VN_IB, 0.36f, 0.64f, 0.22f,
      VN_LR, VN_LG, VN_LB, 1f, light = false)
    if (blossom) rose(sb, sx, sy, 7.6f, phase, 1f)
    else {
      // A bud where the tendril starts
      sb.fillOval(sx, sy, 5f + 1.8f, 4.3f + 1.8f, VN_IR, VN_IG, VN_IB, 0.95f, 10)
      sb.fillOval(sx, sy, 5f, 4.3f, 0.5f, 0.8f, 0.28f, 1f, 10)
      sb.fillOval(sx + KEY_LIGHT_X * 1.8f, sy + KEY_LIGHT_Y * 1.6f, 2f, 1.4f, 0.84f, 0.98f, 0.62f, 0.95f, 7)
    }
  }

  /**
   * A leaf off (ox, oy) along the unit (dx, dy), `len` long and `w` across at its widest, bent `bend` off
   * that: inked as one (filled fattened behind it), its half toward the light lit and the other in shade
   * either side of its midrib. Six points, convex.
   */
  private def leaf(sb: ShapeBatch, ox: Float, oy: Float, dx0: Float, dy0: Float, len: Float, w: Float,
                   bend: Float, a: Float): Unit = {
    if (a <= 0.02f) return
    val dx = dx0 - dy0 * bend; val dy = dy0 + dx0 * bend
    val qx = -dy; val qy = dx
    // _gx/_gy: base, its near side, the tip, its far side
    _gx(0) = ox; _gy(0) = oy
    _gx(1) = ox + dx * len * 0.3f + qx * w * 0.86f; _gy(1) = oy + dy * len * 0.3f + qy * w * 0.86f
    _gx(2) = ox + dx * len * 0.68f + qx * w * 0.7f; _gy(2) = oy + dy * len * 0.68f + qy * w * 0.7f
    _gx(3) = ox + dx * len; _gy(3) = oy + dy * len
    _gx(4) = ox + dx * len * 0.68f - qx * w * 0.7f; _gy(4) = oy + dy * len * 0.68f - qy * w * 0.7f
    _gx(5) = ox + dx * len * 0.3f - qx * w * 0.86f; _gy(5) = oy + dy * len * 0.3f - qy * w * 0.86f
    Shafts.fillFat(sb, _gx, _gy, 6, 1.5f, VN_IR, VN_IG, VN_IB, 0.95f * a)
    val litQ = qx * KEY_LIGHT_X + qy * KEY_LIGHT_Y > 0f
    // the +q half: base, its two points and the tip; then the -q half
    _polyXs4(0) = _gx(0); _polyYs4(0) = _gy(0); _polyXs4(1) = _gx(1); _polyYs4(1) = _gy(1)
    _polyXs4(2) = _gx(2); _polyYs4(2) = _gy(2); _polyXs4(3) = _gx(3); _polyYs4(3) = _gy(3)
    if (litQ) sb.fillPolygon(_polyXs4, _polyYs4, 4, LF_LR, LF_LG, LF_LB, a)
    else sb.fillPolygon(_polyXs4, _polyYs4, 4, LF_DR, LF_DG, LF_DB, a)
    _polyXs4(1) = _gx(3); _polyYs4(1) = _gy(3); _polyXs4(2) = _gx(4); _polyYs4(2) = _gy(4)
    _polyXs4(3) = _gx(5); _polyYs4(3) = _gy(5)
    if (litQ) sb.fillPolygon(_polyXs4, _polyYs4, 4, LF_DR, LF_DG, LF_DB, a)
    else sb.fillPolygon(_polyXs4, _polyYs4, 4, LF_LR, LF_LG, LF_LB, a)
  }

  /** The Thornweaver's rose, `r` across: inked, its petals her pink, lit toward the light, a darker swirl of
   *  petals turning slowly in its heart (her rose: pink 0.86/0.30/0.54, lit 1/0.66/0.82). */
  private def rose(sb: ShapeBatch, cx: Float, cy: Float, r: Float, phase: Double, a: Float): Unit = {
    if (a <= 0.02f) return
    sb.fillOval(cx, cy, r + 1.8f, r * 0.86f + 1.8f, 0.3f, 0.04f, 0.13f, 0.95f * a, 10)
    sb.fillOval(cx, cy, r, r * 0.86f, 0.86f, 0.3f, 0.54f, a, 10)
    sb.fillOval(cx + KEY_LIGHT_X * r * 0.2f, cy + KEY_LIGHT_Y * r * 0.2f, r * 0.68f, r * 0.56f, 1f, 0.66f, 0.82f, a, 9)
    if (r > 5f) sb.strokeArc(cx, cy + r * 0.05f, r * 0.46f, r * 0.4f, (phase * 0.2).toFloat, 4.6f, 1.5f,
      0.66f, 0.12f, 0.34f, a, 8)
    sb.fillOval(cx, cy + r * 0.05f, r * 0.2f, r * 0.17f, 0.62f, 0.1f, 0.3f, a, 6)
  }

  // the Treant's root: ink, bark lit, bark in shade, a knot, moss and its light
  private final val RT_IR = 0.12f; private final val RT_IG = 0.06f; private final val RT_IB = 0.02f
  private final val RT_LR = 0.62f; private final val RT_LG = 0.43f; private final val RT_LB = 0.24f
  private final val RT_DR = 0.27f; private final val RT_DG = 0.15f; private final val RT_DB = 0.06f
  private final val RT_KR = 0.21f; private final val RT_KG = 0.12f; private final val RT_KB = 0.05f
  private final val RT_ML = 0.6f

  /**
   * The Treant's root (Root Pull): a gnarled root of its own bark, knobbly, lit along its near side and dark
   * along its far side, its bark split by a groove twisting down it, knots, hair-roots kinked off it by turns
   * and moss on its back; at its head three rootlets clawing open as it reaches and clenching on what it has
   * caught. It was the Druid's green vine.
   */
  private def rootLimb(sb: ShapeBatch, proj: Projectile, sx: Float, sy: Float, ndx: Float, ndy: Float,
                       phase: Double, grip: Float): Unit = {
    if (layTether(proj, sx, sy, phase, 10f, 9f, 0f, ripple = 2f, sx - ndx * 6f, sy - ndy * 6f)) {
      shapeTether(6.6f, 13.5f, 0.7f, 1f, 14f)
      // knobbly: each point a little thicker or thinner by a hash of it
      var i = 1
      while (i < _tN) { _tW(i) *= 0.86f + 0.26f * hash01(proj.id * 3, i); i += 1 }
      strokeTether(sb, 1f, 3.8f, 0.95f, RT_IR, RT_IG, RT_IB, 0f)
      shadeTether(sb, 1f, 0f, 1f, RT_LR, RT_LG, RT_LB, RT_DR, RT_DG, RT_DB, 0f)
      // a groove twisting down it, dark, and the bark's light along its near edge
      i = 0
      while (i < _tN) {
        val w = _tW(i)
        val tw = Math.sin(_tT(i) * _tLen / 16f + proj.id).toFloat * 0.3f
        _pvX(i) = _tX(i) + _tNX(i) * w * tw; _pvY(i) = _tY(i) + _tNY(i) * w * tw
        _pvW(i) = 1.5f; _pvA(i) = 0.9f * _tA(i)
        i += 1
      }
      sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, _tN, RT_KR, RT_KG, RT_KB)
      i = 1
      var k = 0
      while (i < _tN - 1) {
        val w = _tW(i); val a = _tA(i); val t = _tT(i)
        val tx = _tNY(i); val ty = -_tNX(i)
        if (t < 0.9f) {
          // a hair-root by turns either side, raked back, dark
          val side = if ((k & 1) == 0) 1f else -1f
          val nx = _tNX(i) * side; val ny = _tNY(i) * side
          val bx = _tX(i) + nx * w * 0.4f; val by = _tY(i) + ny * w * 0.4f
          val l = w * 0.45f + 5.5f
          _pvX(0) = bx; _pvY(0) = by
          _pvX(1) = bx + nx * l * 0.8f + tx * l * 0.75f; _pvY(1) = by + ny * l * 0.8f + ty * l * 0.75f
          sb.strokePolylineTapered(_pvX, _pvY, 2, 3.2f, 0.9f, RT_IR, RT_IG, RT_IB, a, 0.9f * a)
          if ((k % 3) == 1 && t > 0.2f) {
            // a knot: an eye in the bark, dark in its middle, lit round its near rim
            val kx = _tX(i) + _tNX(i) * _lit * w * 0.1f; val ky = _tY(i) + _tNY(i) * _lit * w * 0.1f
            var n = rotEllipsePts(kx, ky, tx, ty, w * 0.34f + 0.8f, w * 0.2f + 0.8f, 8)
            sb.fillFan(kx, ky, _gx, _gy, n, RT_LR, RT_LG, RT_LB, a)
            n = rotEllipsePts(kx - KEY_LIGHT_X * 0.6f, ky - KEY_LIGHT_Y * 0.6f, tx, ty, w * 0.28f, w * 0.13f, 8)
            sb.fillFan(kx - KEY_LIGHT_X * 0.6f, ky - KEY_LIGHT_Y * 0.6f, _gx, _gy, n, RT_KR, RT_KG, RT_KB, a)
          } else if ((k % 3) == 2 && t > 0.1f) {
            // moss on its back
            val mx = _tX(i) + _tNX(i) * _lit * w * 0.36f; val my = _tY(i) + _tNY(i) * _lit * w * 0.36f
            sb.fillOval(mx, my, w * 0.38f + 1.6f, w * 0.22f + 1.6f, RT_IR, RT_IG, RT_IB, 0.9f * a, 8)
            sb.fillOval(mx + KEY_LIGHT_X * w * 0.04f, my + KEY_LIGHT_Y * w * 0.03f, w * 0.36f, w * 0.2f, RT_ML, 0.82f, 0.34f, a, 8)
          }
        }
        i += 2; k += 1
      }
    }
    // Three rootlets clawing open at its head, closing on what it has caught
    val open = 1f - grip
    val qx = -ndy; val qy = ndx
    val bx = sx - ndx * 9f; val by = sy - ndy * 9f
    var pass = 0
    while (pass < 2) {
      var f = -1
      while (f <= 1) {
        val spread = f * (0.5f + 0.5f * open)
        val ux = ndx + qx * spread; val uy = ndy + qy * spread
        val curl = (0.4f + 0.8f * grip) * (if (f == 0) 0.4f else -f)
        _pvX(0) = bx; _pvY(0) = by
        _pvX(1) = bx + ux * 11f; _pvY(1) = by + uy * 11f
        _pvX(2) = bx + ux * 18f + qx * curl * 7f; _pvY(2) = by + uy * 18f + qy * curl * 7f
        if (pass == 0) sb.strokePolylineTapered(_pvX, _pvY, 3, 7.4f + 3.4f, 1.4f + 2.8f, RT_IR, RT_IG, RT_IB, 0.95f, 0.95f)
        else sb.strokePolylineTapered(_pvX, _pvY, 3, 7.4f, 1.4f, 0.56f, 0.38f, 0.2f, 1f, 1f)
        f += 1
      }
      pass += 1
    }
    sb.fillOval(bx, by, 6.8f, 6f, 0.56f, 0.38f, 0.2f, 1f, 9)
  }

  // ═══════════════════════════════════════════════════════════════
  //  Arms: the Bear's and the Gorilla's
  // ═══════════════════════════════════════════════════════════════

  /**
   * An arm reaching out, furred: the Bear's brown one and the Gorilla's black one, thick at the shoulder
   * and as thick as a wrist at the hand, lit along its near side and in shade along its far side, with tufts
   * of fur along both edges raked back toward the shoulder, and on the Bear's (`paint`) its blue war paint.
   * (fr, fg, fb) its fur, (lr, lg, lb) its lighter tufts and its light. It replaced a band of glowing "spirit" between the thrower and a paw print, which
   * reached across the screen like a laser.
   */
  private def furArm(sb: ShapeBatch, proj: Projectile, sx: Float, sy: Float, ndx: Float, ndy: Float,
                     phase: Double, fr: Float, fg: Float, fb: Float, lr: Float, lg: Float, lb: Float,
                     wrist: Float, shoulder: Float, tie: Float, paint: Boolean): Unit = {
    // It ties on at the wrist, behind the hand
    if (!layTether(proj, sx, sy, phase, 9f, 10f, 0f, ripple = 2f, sx - ndx * tie, sy - ndy * tie)) return
    shapeTether(wrist, shoulder, 1f, 1f, 16f)
    val ink = 0.2f
    // Tufts of fur along its edges: the ink of them, then of the arm, then their fur, then the arm's,
    // so the arm cuts them off at their roots
    var pass = 0
    while (pass < 2) {
      if (pass == 1) strokeTether(sb, 1f, 3.4f, 0.95f, fr * ink, fg * ink, fb * ink, 0f)
      var i = 1
      while (i < _tN - 1) {
        if (_tT(i) < 0.9f) {
          val side = if ((i & 1) == 0) 1f else -1f
          val w = _tW(i); val a = _tA(i)
          val tx = _tNY(i); val ty = -_tNX(i)
          val nx = _tNX(i) * side; val ny = _tNY(i) * side
          val bx = _tX(i) + nx * w * 0.38f; val by = _tY(i) + ny * w * 0.38f
          val e = if (pass == 0) 1.6f else 0f
          _polyXs3(0) = bx - tx * (w * 0.36f + e); _polyYs3(0) = by - ty * (w * 0.36f + e)
          _polyXs3(1) = bx + tx * (w * 0.3f + e); _polyYs3(1) = by + ty * (w * 0.3f + e)
          _polyXs3(2) = bx + nx * (w * 0.36f + e * 1.4f) + tx * (w * 0.5f + e)
          _polyYs3(2) = by + ny * (w * 0.36f + e * 1.4f) + ty * (w * 0.5f + e)
          if (pass == 0) sb.fillPolygon(_polyXs3, _polyYs3, 3, fr * ink, fg * ink, fb * ink, 0.92f * a)
          else {
            val lit = side == _lit
            if (lit) sb.fillPolygon(_polyXs3, _polyYs3, 3, lr, lg, lb, a)
            else sb.fillPolygon(_polyXs3, _polyYs3, 3, fr * 0.78f, fg * 0.78f, fb * 0.78f, a)
          }
        }
        i += 1
      }
      pass += 1
    }
    shadeTether(sb, 1f, 0f, 1f, mix(fr, lr, 0.62f), mix(fg, lg, 0.62f), mix(fb, lb, 0.62f), fr * 0.66f, fg * 0.66f,
      fb * 0.66f, 0f)
    if (paint && _tN > 4) {
      // the Bear's blue war paint, three slashes across its forearm as on its brow and shoulders
      val m = Math.max(1, Math.round(0.2f * (_tN - 1)))
      val w = _tW(m); val a = _tA(m)
      val tx = _tNY(m); val ty = -_tNX(m)
      val nx = _tNX(m) * _lit; val ny = _tNY(m) * _lit
      var k = -1
      while (k <= 1) {
        val cx = _tX(m) + tx * k * 4.6f; val cy = _tY(m) + ty * k * 4.6f
        sb.strokeLine(cx + nx * w * 0.42f - tx * 2f, cy + ny * w * 0.42f - ty * 2f, cx - nx * w * 0.2f + tx * 2f,
          cy - ny * w * 0.2f + ty * 2f, 2.4f, 0.23f, 0.52f, 0.93f, a)
        k += 1
      }
    }
  }

  // The Bear's paw, open, in its local frame (+x the way it reaches): the paw, its four toes in an arc
  // ahead of it, a black claw off each, and its pads
  private val BEAR_TOE_ANGLE = Array(-1.05f, -0.36f, 0.36f, 1.05f)

  /**
   * The Bear's paw at the end of its arm, reaching: brown, its four toes splayed (drawn in as it closes
   * on what it has caught), a long black claw hooking off each, its dark pads showing — the paw print
   * every player knows, on a paw rather than floating free. Its fur lit from the upper left.
   */
  private def bearPaw(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, grip: Float): Unit = {
    val k = 14.5f
    headingFrame(sx - ndx * 0.55f * k, sy - ndy * 0.55f * k, ndx, ndy, k)
    val spread = 1.05f - 0.3f * grip
    val reach = 0.78f - 0.12f * grip
    // Claws, under the toes
    var t = 0
    while (t < 4) {
      val an = BEAR_TOE_ANGLE(t) * spread
      val cx = Math.cos(an).toFloat * reach; val cy = Math.sin(an).toFloat * reach
      val dx = Math.cos(an * 0.55f).toFloat; val dy = Math.sin(an * 0.55f).toFloat
      val hook = -Math.signum(cy) * (0.08f + 0.22f * grip)
      _pvX(0) = fx(cx + dx * 0.12f, cy + dy * 0.12f); _pvY(0) = fy(cx + dx * 0.12f, cy + dy * 0.12f)
      _pvX(1) = fx(cx + dx * 0.4f, cy + dy * 0.4f); _pvY(1) = fy(cx + dx * 0.4f, cy + dy * 0.4f)
      _pvX(2) = fx(cx + dx * 0.62f - dy * hook, cy + dy * 0.62f + dx * hook)
      _pvY(2) = fy(cx + dx * 0.62f - dy * hook, cy + dy * 0.62f + dx * hook)
      sb.strokePolylineTapered(_pvX, _pvY, 3, 0.2f * k + 2.4f, 1.8f, 0.05f, 0.03f, 0.02f, 0.95f, 0.95f)
      sb.strokePolylineTapered(_pvX, _pvY, 3, 0.2f * k, 0.5f, 0.2f, 0.16f, 0.14f, 1f, 1f)
      t += 1
    }
    // The paw and its toes, inked as one (filled fattened behind), then filled, lit toward the light
    var pass = 0
    while (pass < 2) {
      var n = ovalPts(0f, 0f, 0.62f, 0.66f, 0f, 14)
      if (pass == 0) Shafts.fillFat(sb, _gx, _gy, n, 2.6f, 0.2f, 0.1f, 0.04f, 0.95f)
      else Venoms.gloss(sb, fx(0f, 0f), fy(0f, 0f), n, 0.62f * k, 0.66f * k, 0.45f, 0.82f, 0.6f, 0.34f,
        0.58f, 0.37f, 0.18f, 0.42f, 0.25f, 0.11f, 1f)
      t = 0
      while (t < 4) {
        val an = BEAR_TOE_ANGLE(t) * spread
        n = ovalPts(Math.cos(an).toFloat * reach, Math.sin(an).toFloat * reach, 0.25f, 0.22f, an, 10)
        if (pass == 0) Shafts.fillFat(sb, _gx, _gy, n, 2.6f, 0.2f, 0.1f, 0.04f, 0.95f)
        else sb.fillPolygon(_gx, _gy, n, 0.64f, 0.43f, 0.22f, 1f)
        t += 1
      }
      pass += 1
    }
    // Its pads: the heel, three lobes, and a bean on each toe
    var n = ovalPts(-0.04f, 0f, 0.3f, 0.36f, 0f, 12)
    sb.fillPolygon(_gx, _gy, n, 0.22f, 0.12f, 0.09f, 1f)
    n = ovalPts(0.17f, 0f, 0.18f, 0.4f, 0f, 10)
    sb.fillPolygon(_gx, _gy, n, 0.22f, 0.12f, 0.09f, 1f)
    t = 0
    while (t < 4) {
      val an = BEAR_TOE_ANGLE(t) * spread
      n = ovalPts(Math.cos(an).toFloat * (reach + 0.02f), Math.sin(an).toFloat * (reach + 0.02f), 0.13f, 0.11f, an, 8)
      sb.fillPolygon(_gx, _gy, n, 0.22f, 0.12f, 0.09f, 1f)
      t += 1
    }
    // A shine on the heel pad
    sb.fillOval(fx(-0.14f, -0.12f), fy(-0.14f, -0.12f), 0.08f * k, 0.05f * k, 0.62f, 0.5f, 0.46f, 0.9f, 6)
  }

  // The Gorilla's hand: where each finger's knuckle is and where its tip reaches, open and shut (+x the
  // way it reaches), the thumb last
  private val GH_BX = Array(0.3f, 0.34f, 0.34f, 0.3f, -0.14f)
  private val GH_BY = Array(-0.36f, -0.12f, 0.12f, 0.36f, -0.42f)
  private val GH_OX = Array(0.96f, 1.08f, 1.08f, 0.96f, 0.42f)
  private val GH_OY = Array(-0.58f, -0.2f, 0.2f, 0.58f, -0.94f)
  private val GH_CX = Array(0.52f, 0.58f, 0.58f, 0.52f, 0.2f)
  private val GH_CY = Array(-0.3f, -0.1f, 0.1f, 0.3f, -0.6f)

  /**
   * The Gorilla's hand at the end of its arm, reaching: a broad black-leather palm, four thick fingers
   * spread wide (drawn in as it closes on what it has caught) and a thumb out to one side, pale nails. Each
   * finger is one straight stroke: bent at its knuckle in one, a finger this thick folded (`[FOLDED]`).
   */
  private def gorillaHand(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, grip: Float): Unit = {
    val k = 16.5f
    headingFrame(sx - ndx * 0.72f * k, sy - ndy * 0.72f * k, ndx, ndy, k)
    val open = 1f - grip
    var pass = 0
    while (pass < 2) {
      val ink = pass == 0
      val n = ovalPts(-0.05f, 0f, 0.52f, 0.54f, 0f, 14)
      if (ink) Shafts.fillFat(sb, _gx, _gy, n, 2.8f, 0.03f, 0.03f, 0.04f, 0.95f)
      else Venoms.gloss(sb, fx(-0.05f, 0f), fy(-0.05f, 0f), n, 0.52f * k, 0.54f * k, 0.5f, 0.42f, 0.41f, 0.46f,
        0.25f, 0.24f, 0.28f, 0.14f, 0.13f, 0.16f, 1f)
      var f = 0
      while (f < 5) {
        val bx = GH_BX(f); val by = GH_BY(f)
        val ex = mix(GH_CX(f), GH_OX(f), open); val ey = mix(GH_CY(f), GH_OY(f), open)
        _pvX(0) = fx(bx, by); _pvY(0) = fy(bx, by)
        _pvX(1) = fx(ex, ey); _pvY(1) = fy(ex, ey)
        val w = (if (f == 4) 0.27f else 0.25f) * k
        if (ink) sb.strokePolylineTapered(_pvX, _pvY, 2, w + 2.8f, w * 0.86f + 2.8f, 0.03f, 0.03f, 0.04f, 0.95f, 0.95f)
        else {
          sb.strokePolylineTapered(_pvX, _pvY, 2, w, w * 0.86f, 0.3f, 0.29f, 0.34f, 1f, 1f)
          // its light along it, and the nail
          sb.strokeLine(_pvX(0) + KEY_LIGHT_X * w * 0.22f, _pvY(0) + KEY_LIGHT_Y * w * 0.22f,
            _pvX(1) + KEY_LIGHT_X * w * 0.2f, _pvY(1) + KEY_LIGHT_Y * w * 0.2f, w * 0.22f, 0.48f, 0.47f, 0.52f, 0.9f)
          sb.fillOval(_pvX(1), _pvY(1), w * 0.3f, w * 0.26f, 0.72f, 0.68f, 0.7f, 1f, 7)
        }
        f += 1
      }
      pass += 1
    }
    // The palm's leather, paler, with its creases
    val n = ovalPts(0.0f, 0.02f, 0.3f, 0.34f, 0f, 12)
    sb.fillPolygon(_gx, _gy, n, 0.44f, 0.4f, 0.42f, 1f)
    gLine(sb, -0.22f, -0.12f, 0.16f, -0.18f, 0.05f, 0.2f, 0.18f, 0.2f, 0.85f)
    gLine(sb, -0.22f, 0.1f, 0.14f, 0.05f, 0.05f, 0.2f, 0.18f, 0.2f, 0.85f)
  }

  // ═══════════════════════════════════════════════════════════════
  //  The Griffin's leash
  // ═══════════════════════════════════════════════════════════════
  // its cord: ink, lit gold, shaded gold; a feather: lit, shade, quill, its dark tip
  private final val GL_IR = 0.3f; private final val GL_IG = 0.17f; private final val GL_IB = 0.03f
  private final val GL_LR = 1f; private final val GL_LG = 0.9f; private final val GL_LB = 0.56f
  private final val GL_DR = 0.74f; private final val GL_DG = 0.48f; private final val GL_DB = 0.12f

  /**
   * The Griffin's talon grab: a braided golden cord, lit along its near side, bound with a feather every few
   * points, each a real feather (a vane either side of its quill, the one toward the light lit, its tip dark)
   * pointing back toward the Griffin and fluttering, tied to the thigh of an eagle's foot — the same foot
   * as the Griffin's kick (Bites.birdFoot), its talons opening and closing as it reaches and clenched
   * on what it has caught. Its feathers were diamonds strung on a thread.
   */
  private def griffinLeash(sb: ShapeBatch, proj: Projectile, sx: Float, sy: Float, ndx: Float, ndy: Float,
                           phase: Double, grip: Float): Unit = {
    val s = 10.5f
    Bites.birdFootThigh(sx, sy, ndx, ndy, s)
    if (layTether(proj, sx, sy, phase, 10f, 9f, 0f, ripple = 2f, _ptX, _ptY)) {
      shapeTether(3.2f, 4.2f, 1f, 1f, 18f)
      strokeTether(sb, 1f, 2.8f, 0.95f, GL_IR, GL_IG, GL_IB, 0f)
      shadeTether(sb, 1f, 0f, 1f, GL_LR, GL_LG, GL_LB, GL_DR, GL_DG, GL_DB, 0f)
      // Its braid: a slant across it every other point
      var i = 1
      while (i < _tN - 1) {
        val w = _tW(i); val tx = _tNY(i); val ty = -_tNX(i)
        sb.strokeLine(_tX(i) + _tNX(i) * w * 0.45f - tx * w * 0.35f, _tY(i) + _tNY(i) * w * 0.45f - ty * w * 0.35f,
          _tX(i) - _tNX(i) * w * 0.45f + tx * w * 0.35f, _tY(i) - _tNY(i) * w * 0.45f + ty * w * 0.35f, 1f,
          GL_IR, GL_IG, GL_IB, 0.7f * _tA(i))
        i += 2
      }
      // Feathers along it, every third point, by turns either side, fluttering, pointing back to the Griffin
      i = 2
      var k = 0
      while (i < _tN - 1) {
        val t = _tT(i)
        if (t < 0.86f) {
          val a = _tA(i)
          val side = if ((k & 1) == 0) 1f else -1f
          val tx = _tNY(i); val ty = -_tNX(i)
          val flutter = 0.7f + 0.22f * Math.sin(phase * 1.7 + i * 0.9).toFloat
          val ux0 = tx + _tNX(i) * side * flutter; val uy0 = ty + _tNY(i) * side * flutter
          val ul = Math.sqrt(ux0 * ux0 + uy0 * uy0).toFloat
          feather(sb, _tX(i), _tY(i), ux0 / ul, uy0 / ul, 17f, 5f, a)
        }
        i += 3; k += 1
      }
    }
    Bites.birdFoot(sb, sx, sy, ndx, ndy, s, 1f - grip, 0.92f, 0.7f, 0.26f, 1f, 0.9f, 0.6f, 1f)
  }

  /** A feather off (ox, oy) along the unit (dx, dy), `len` long and `w` across: a bare quill at its root, its
   *  vanes widening to a rounded tip, inked as one, the vane toward the light lit and the other in shade, its tip
   *  dark, the quill down its middle. Eight points, convex. */
  private def feather(sb: ShapeBatch, ox: Float, oy: Float, dx: Float, dy: Float, len: Float, w: Float, a: Float): Unit = {
    if (a <= 0.02f) return
    val qx = -dy; val qy = dx
    var i = 0
    while (i < 8) {
      val al = FE_AL(i) * len; val ac = FE_AC(i) * w
      _gx(i) = ox + dx * al + qx * ac; _gy(i) = oy + dy * al + qy * ac
      i += 1
    }
    Shafts.fillFat(sb, _gx, _gy, 8, 1.4f, GL_IR, GL_IG, GL_IB, 0.95f * a)
    val litQ = qx * KEY_LIGHT_X + qy * KEY_LIGHT_Y > 0f
    // the +q vane (points 0-4), then the -q vane (4-7 and back to 0)
    i = 0
    while (i < 5) { _shpXs(i) = _gx(i); _shpYs(i) = _gy(i); i += 1 }
    if (litQ) sb.fillPolygon(_shpXs, _shpYs, 5, 1f, 0.9f, 0.6f, a) else sb.fillPolygon(_shpXs, _shpYs, 5, 0.82f, 0.56f, 0.2f, a)
    _shpXs(0) = _gx(4); _shpYs(0) = _gy(4); _shpXs(1) = _gx(5); _shpYs(1) = _gy(5)
    _shpXs(2) = _gx(6); _shpYs(2) = _gy(6); _shpXs(3) = _gx(7); _shpYs(3) = _gy(7)
    _shpXs(4) = _gx(0); _shpYs(4) = _gy(0)
    if (litQ) sb.fillPolygon(_shpXs, _shpYs, 5, 0.82f, 0.56f, 0.2f, a) else sb.fillPolygon(_shpXs, _shpYs, 5, 1f, 0.9f, 0.6f, a)
    // its dark tip, and the quill
    _polyXs4(0) = _gx(2); _polyYs4(0) = _gy(2); _polyXs4(1) = _gx(3); _polyYs4(1) = _gy(3)
    _polyXs4(2) = _gx(5); _polyYs4(2) = _gy(5); _polyXs4(3) = _gx(6); _polyYs4(3) = _gy(6)
    sb.fillPolygon(_polyXs4, _polyYs4, 4, 0.5f, 0.28f, 0.08f, a)
    sb.strokeLine(ox - dx * 2f, oy - dy * 2f, ox + dx * len * 0.84f, oy + dy * len * 0.84f, 1.2f, 0.46f, 0.27f, 0.06f, 0.95f * a)
  }
  // a feather's outline: along it (of its length) and across it (of its half width), round from its root
  private val FE_AL = Array(0f, 0.42f, 0.8f, 0.97f, 1f, 0.96f, 0.78f, 0.4f)
  private val FE_AC = Array(0f, 0.78f, 1f, 0.6f, 0f, -0.56f, -0.92f, -0.7f)

  // ═══════════════════════════════════════════════════════════════
  //  The Shark on its surge
  // ═══════════════════════════════════════════════════════════════

  /**
   * The Shark's jaw drag: the shark itself lunging out of a surge of water that runs back to the Shark —
   * its snout and its jaws gaping (snapping shut on what it caught), rows of teeth, its black eye, its
   * fin cutting up through the foam (Bites.sharkHead) — and the water lit along its near side and deep blue
   * along its far one, a crest of foam along its top curling over, spray thrown up round the shark.
   */
  private def sharkSurge(sb: ShapeBatch, proj: Projectile, sx: Float, sy: Float, ndx: Float, ndy: Float,
                         phase: Double, tick: Int, grip: Float): Unit = {
    val s = 11.5f
    // Where its body sinks into the water: the surge ties on there
    Bites.sharkTail(sx, sy, ndx, ndy, s)
    if (layTether(proj, sx, sy, phase, 10f, 10f, 0f, ripple = 3.5f, _ptX, _ptY)) {
      shapeTether(12f, 6.5f, 1f, 1f, 18f)
      strokeTether(sb, 1f, 3.4f, 0.95f, 0.03f, 0.12f, 0.3f, 0f)
      shadeTether(sb, 1f, 0f, 1f, 0.5f, 0.82f, 1f, 0.1f, 0.34f, 0.76f, 0f)
      // its crest of foam, along its side toward the light
      strokeTether(sb, 0.2f, 0.6f, 0.95f, 0.94f, 0.98f, 1f, 0.3f * _lit)
      // Foam curling over along its crest, every third point
      var i = 1
      while (i < _tN - 1) {
        val a = _tA(i); val w = _tW(i)
        val tx0 = _tX(i + 1) - _tX(i - 1); val ty0 = _tY(i + 1) - _tY(i - 1)
        val tl = Math.max(1e-3f, Math.sqrt(tx0 * tx0 + ty0 * ty0).toFloat)
        // Toward the head: the way the surge runs
        val ux = -tx0 / tl; val uy = -ty0 / tl
        val nx = _tNX(i) * _lit; val ny = _tNY(i) * _lit
        val curl = 0.6f + 0.4f * Math.sin(phase * 1.4 - i * 0.8).toFloat
        val bx = _tX(i) + nx * w * 0.32f; val by = _tY(i) + ny * w * 0.32f
        _pvX(0) = bx - ux * w * 0.5f; _pvY(0) = by - uy * w * 0.5f
        _pvX(1) = bx + nx * w * 0.36f * curl; _pvY(1) = by + ny * w * 0.36f * curl
        _pvX(2) = bx + ux * w * 0.5f + nx * w * 0.14f * curl; _pvY(2) = by + uy * w * 0.5f + ny * w * 0.14f * curl
        sb.strokePolylineTapered(_pvX, _pvY, 3, 3.6f + 2.2f, 1.6f + 1.6f, 0.03f, 0.12f, 0.3f, 0.8f * a, 0.6f * a)
        sb.strokePolylineTapered(_pvX, _pvY, 3, 3.6f, 1.6f, 0.96f, 0.99f, 1f, a, 0.9f * a)
        i += 3
      }
    }
    // Spray thrown up round the shark
    var d = 0
    while (d < 5) {
      val t = loop(tick, 0.05, d / 5.0 + proj.id * 0.21)
      val an = -Math.PI * 0.5 + (d - 2) * 0.55
      val dx = Math.cos(an).toFloat; val dy = Math.sin(an).toFloat
      val ex = sx - ndx * 6f + dx * (6f + t * 17f)
      val ey = sy - ndy * 6f + dy * (6f + t * 17f) + t * t * 10f
      val rr = 1.3f + (1f - t) * 1.4f
      sb.fillOval(ex, ey, rr + 0.8f, rr * 1.2f + 0.8f, 0.03f, 0.12f, 0.3f, 0.7f * (1f - t), 6)
      sb.fillOval(ex, ey, rr, rr * 1.2f, 0.9f, 0.97f, 1f, 1f - t, 6)
      d += 1
    }
    Bites.sharkHead(sb, sx, sy, ndx, ndy, s, 1f - grip, 1f, phase)
  }

  // ═══════════════════════════════════════════════════════════════
  //  The Death Knight's death grip
  // ═══════════════════════════════════════════════════════════════
  // the chain's spectral steel: ink, body (toward the curse's colour), its light, the dark through a link
  private final val DK_IR = 0.05f; private final val DK_IG = 0.01f; private final val DK_IB = 0.09f

  /**
   * Death Grip's chain: links of spectral steel tinged with the Death Knight's violet, lying flat and standing
   * on edge by turns, each inked, lit and with the dark through it, and two souls drifting back along it to
   * him — the pull. It was a thin violet band with a dash of a link on it.
   */
  private def deathChain(sb: ShapeBatch, proj: Projectile, sx: Float, sy: Float, ndx: Float, ndy: Float,
                         r: Float, g: Float, b: Float, phase: Double, tick: Int): Unit = {
    val s = 23f
    // the chain is made fast to the skull at the hook's back
    dirPoint(-1.12f, 0f, sx, sy, ndx, ndy, s)
    if (!layTether(proj, sx, sy, phase, 11f, 8f, 5f, startX = _ptX, startY = _ptY)) return
    shapeTether(1f, 1f, 1f, 1f, 16f)
    chainLinks(sb, 0, 3.8f, 3.2f, DK_IR, DK_IG, DK_IB, mix(r, 0.82f, 0.5f), mix(g, 0.8f, 0.5f), mix(b, 0.95f, 0.5f),
      mix(r, 1f, 0.72f), mix(g, 1f, 0.7f), mix(b, 1f, 0.6f), r * 0.3f, g * 0.2f, b * 0.36f)
    var m = 0
    while (m < 2) {
      val t = ((tick * 0.03 + m * 0.5 + proj.id * 0.21) % 1.0).toFloat
      val fade = Math.sin(t * Math.PI).toFloat
      // drifting back toward the Death Knight, a little above the chain
      tetherAt(t)
      val x0 = _ptX; val y0 = _ptY
      tetherAt(t + 0.05f)
      val dx = _ptX - x0; val dy = _ptY - y0
      val dl = Math.max(1e-3f, Math.sqrt(dx * dx + dy * dy).toFloat)
      Spirits.soul(sb, x0, y0 - 7f, 3.4f, -dx / dl, -dy / dl, 0.9f * fade, DK_IR, DK_IG, DK_IB, 0.88f, 0.82f, 1f)
      m += 1
    }
  }

  /**
   * A chain along the laid tether: a link between each two of its points, lying flat (a ring: its ink, its
   * steel lit toward the light, the dark through it, each a fan) and standing on edge (a bar: its ink and its
   * steel) by turns, `half` across a flat one; each link's own alpha. `first` 0 starts with a flat one.
   */
  private[projectiles] def chainLinks(sb: ShapeBatch, first: Int, half: Float, bar: Float,
                                      ir: Float, ig: Float, ib: Float, r: Float, g: Float, b: Float,
                                      lr: Float, lg: Float, lb: Float, hr: Float, hg: Float, hb: Float): Unit = {
    // the bars first, so the rings lie over their ends
    var pass = 0
    while (pass < 2) {
      var i = 0
      while (i < _tN - 1) {
        val flat = ((i + first) & 1) == 0
        val x0 = _tX(i); val y0 = _tY(i); val x1 = _tX(i + 1); val y1 = _tY(i + 1)
        val mx = (x0 + x1) * 0.5f; val my = (y0 + y1) * 0.5f
        val dx = x1 - x0; val dy = y1 - y0
        val dl = Math.max(1e-3f, Math.sqrt(dx * dx + dy * dy).toFloat)
        val ux = dx / dl; val uy = dy / dl
        val a = _tA(i)
        val along = dl * 0.74f
        if (pass == 0 && !flat) {
          sb.strokeLine(mx - ux * along, my - uy * along, mx + ux * along, my + uy * along, bar + 2.6f, ir, ig, ib, 0.95f * a)
          sb.strokeLine(mx - ux * along, my - uy * along, mx + ux * along, my + uy * along, bar, r, g, b, a)
        } else if (pass == 1 && flat) {
          var n = rotEllipsePts(mx, my, ux, uy, along + 1.6f, half + 1.6f, 7)
          sb.fillFan(mx, my, _gx, _gy, n, ir, ig, ib, 0.95f * a)
          n = rotEllipsePts(mx, my, ux, uy, along, half, 7)
          sb.fillFan(mx, my, _gx, _gy, n, mix(r, lr, 0.35f), mix(g, lg, 0.35f), mix(b, lb, 0.35f), a)
          // the dark through it, a little off toward its shade so its rim is broader toward the light
          val hx = mx - KEY_LIGHT_X * 0.5f; val hy = my - KEY_LIGHT_Y * 0.5f
          n = rotEllipsePts(hx, hy, ux, uy, Math.max(0.6f, along - bar * 0.7f - 0.6f), Math.max(0.5f, half - bar * 0.5f - 0.4f), 6)
          sb.fillFan(hx, hy, _gx, _gy, n, hr, hg, hb, a)
        }
        i += 1
      }
      pass += 1
    }
  }

  // The death hook in its local frame (+x the way it flies): a shank and a blade curving round
  // from its front and back to a point that faces the thrower, so it catches whoever it reaches
  // as it is pulled back. Five convex spans between two circles, the inner one closing on the
  // outer at the point.
  private[projectiles] val DEATH_HOOK_PARTS: Array[Part] = {
    val cx = 0.2f; val cy = -0.42f; val ro = 0.56f
    val spans = Array(1.57f, 0.8f, 0.0f, -0.8f, -1.6f, -2.45f)
    val inner = Array(0.3f, 0.3f, 0.31f, 0.33f, 0.4f, 0.55f)
    val blade = (0 until 5).map { k =>
      val a0 = spans(k); val a1 = spans(k + 1)
      part(Array(
        cx + Math.cos(a0).toFloat * ro, cy + Math.sin(a0).toFloat * ro,
        cx + Math.cos(a1).toFloat * ro, cy + Math.sin(a1).toFloat * ro,
        cx + Math.cos(a1).toFloat * inner(k + 1), cy + Math.sin(a1).toFloat * inner(k + 1),
        cx + Math.cos(a0).toFloat * inner(k), cy + Math.sin(a0).toFloat * inner(k)),
        DKSTEEL_R, DKSTEEL_G, DKSTEEL_B, 0.4f)
    }
    (part(Array(-0.9f,-0.1f, 0.28f,-0.1f, 0.28f,0.1f, -0.9f,0.1f), 0.24f, 0.22f, 0.28f, 0.25f) +: blade).toArray
  }

  /** Death Grip's head: the sickle hook, its edge burning in the curse's colour, made fast to a little skull
   *  whose sockets glow with it. */
  private def deathHook(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float,
                        r: Float, g: Float, b: Float, phase: Double): Unit = {
    val s = 23f
    // every part's ink filled fattened behind it, then every part (a stroke round each is twice the vertices)
    var i = 0
    while (i < DEATH_HOOK_PARTS.length) {
      val pt = DEATH_HOOK_PARTS(i)
      blitPartDir(pt, sx, sy, ndx, ndy, s, 1f)
      Shafts.fillFat(sb, _shpXs, _shpYs, pt.n, 1.6f, DK_IR, DK_IG, DK_IB, 0.95f)
      i += 1
    }
    i = 0
    while (i < DEATH_HOOK_PARTS.length) {
      val pt = DEATH_HOOK_PARTS(i)
      blitPartDir(pt, sx, sy, ndx, ndy, s, 1f)
      sb.fillPolygon(_shpXs, _shpYs, pt.n, mix(pt.r, r, pt.tint), mix(pt.g, g, pt.tint), mix(pt.b, b, pt.tint), 1f)
      i += 1
    }
    // The edge, burning in the curse's colour
    var k = 0
    while (k < 5) {
      val a = 1.3f - k * 0.72f
      dirPoint(0.2f + Math.cos(a).toFloat * 0.52f, -0.42f + Math.sin(a).toFloat * 0.52f, sx, sy, ndx, ndy, s)
      _pvX(k) = _ptX; _pvY(k) = _ptY
      k += 1
    }
    val glow = 0.75f + 0.25f * Math.sin(phase * 2.2).toFloat
    sb.strokePolylineTapered(_pvX, _pvY, 5, 3.4f, 1f, mix(r, 1f, 0.45f), mix(g, 1f, 0.4f), mix(b, 1f, 0.3f), glow, 0.5f)
    // The skull the chain is made fast to: bone, its dark sockets burning
    dirPoint(-1.12f, 0f, sx, sy, ndx, ndy, s)
    val kx = _ptX; val ky = _ptY
    sb.fillOval(kx, ky, 6.4f, 5.8f, DK_IR, DK_IG, DK_IB, 0.95f, 10)
    sb.fillOval(kx, ky - 0.4f, 4.8f, 4.3f, 0.9f, 0.88f, 0.82f, 1f, 10)
    sb.fillOval(kx + 0.2f, ky + 3.2f, 2.8f, 1.6f, 0.78f, 0.75f, 0.7f, 1f, 7)
    sb.fillOval(kx - 1.9f, ky - 0.2f, 1.5f, 1.6f, r * 0.3f, g * 0.2f, b * 0.4f, 1f, 6)
    sb.fillOval(kx + 1.9f, ky - 0.2f, 1.5f, 1.6f, r * 0.3f, g * 0.2f, b * 0.4f, 1f, 6)
    sb.fillOval(kx - 1.9f, ky - 0.2f, 0.7f, 0.7f, mix(r, 1f, 0.5f), mix(g, 1f, 0.4f), mix(b, 1f, 0.3f), glow, 5)
    sb.fillOval(kx + 1.9f, ky - 0.2f, 0.7f, 0.7f, mix(r, 1f, 0.5f), mix(g, 1f, 0.4f), mix(b, 1f, 0.3f), glow, 5)
  }

  // ═══════════════════════════════════════════════════════════════
  //  The Chameleon's tongue
  // ═══════════════════════════════════════════════════════════════

  /**
   * The Chameleon's tongue lash: its tongue, shot out of its mouth and still attached — pink, glossy, lit
   * along its near side and deep along its far side, a groove down it and a wet shine, thick where it leaves
   * the Chameleon and thinning toward its tip — with the sticky club of its tip on what it has caught, cupped,
   * glossy, strands of spit hanging off it. It was a pink ball flying free, then a pink line with a ball on it.
   */
  private def chameleonTongue(sb: ShapeBatch, proj: Projectile, sx: Float, sy: Float, ndx: Float, ndy: Float,
                              phase: Double, tick: Int): Unit = {
    val R = 10.5f
    if (layTether(proj, sx, sy, phase, 10f, 5f, 0f, ripple = 3f, sx - ndx * R * 0.7f, sy - ndy * R * 0.7f)) {
      shapeTether(4.6f, 10.5f, 1.6f, 1f, 12f)
      strokeTether(sb, 1f, 3f, 0.95f, 0.34f, 0.04f, 0.12f, 0f)
      shadeTether(sb, 1f, 0f, 1f, 1f, 0.7f, 0.8f, 0.78f, 0.24f, 0.42f, 0f)
      strokeTether(sb, 0.14f, 0f, 0.8f, 0.62f, 0.14f, 0.3f, -0.04f * _lit)
      strokeTether(sb, 0.16f, 0f, 0.75f, 1f, 0.94f, 0.96f, 0.28f * _lit)
    }
    // The sticky pad of its tip, broader across than along, its cupped face to what it struck, glossy
    val px = -ndy; val py = ndx
    val cx = sx - ndx * R * 0.2f; val cy = sy - ndy * R * 0.2f
    var n = rotEllipsePts(cx, cy, px, py, R * 1.05f + 1.6f, R * 0.8f + 1.6f, 16)
    sb.fillFan(cx, cy, _gx, _gy, n, 0.34f, 0.04f, 0.12f, 0.95f)
    n = rotEllipsePts(cx, cy, px, py, R * 1.05f, R * 0.8f, 16)
    sb.fillFanShaded(cx + KEY_LIGHT_X * R * 0.4f, cy + KEY_LIGHT_Y * R * 0.36f, _gx, _gy, n, 0.42f,
      1f, 0.84f, 0.9f, 1f, 0.96f, 0.46f, 0.6f, 1f, 0.76f, 0.22f, 0.4f, 1f)
    // The cup: a darker hollow toward the front
    n = rotEllipsePts(sx + ndx * R * 0.14f, sy + ndy * R * 0.14f, px, py, R * 0.7f, R * 0.4f, 12)
    sb.fillPolygon(_gx, _gy, n, 0.66f, 0.12f, 0.28f, 1f)
    Venoms.shine(sb, cx, cy, R, R * 0.8f, 1f)
    var d = 0
    while (d < 2) {
      val t = ((tick * 0.04 + d * 0.5 + proj.id * 0.27) % 1.0).toFloat
      val dx0 = sx + (d * 2 - 1) * R * 0.45f - ndx * t * 6f; val dy0 = sy + R * 0.7f + t * 8f
      sb.strokeLine(sx + (d * 2 - 1) * R * 0.45f, sy + R * 0.6f, dx0, dy0, 1.2f, 1f, 0.78f, 0.88f, 0.8f * (1f - t))
      sb.fillOval(dx0, dy0, 1.6f, 2f, 1f, 0.78f, 0.88f, 0.9f * (1f - t), 6)
      d += 1
    }
  }

  // ═══════════════════════════════════════════════════════════════
  //  The Mummy's bandage
  // ═══════════════════════════════════════════════════════════════
  private final val BD_IR = 0.13f; private final val BD_IG = 0.08f; private final val BD_IB = 0.03f

  /**
   * The Mummy's bandage whip: a strip of its own grave linen lashed out from the Mummy, twisting as it goes
   * so it shows its face and its darker back by turns, wound across with its wrappings, stained and fraying,
   * jade glints of its curse running out along it; its end lashing like a whip's, cracking (a star) as it
   * leaves, and wrapped round what it has caught in a loop with the loose end flapping. It was a ball of
   * bandage flying free.
   */
  private def mummyBandage(sb: ShapeBatch, proj: Projectile, sx: Float, sy: Float, ndx: Float, ndy: Float,
                           phase: Double, tick: Int): Unit = {
    if (layTether(proj, sx, sy, phase, 9f, 16f, 6f)) {
      shapeTether(12f, 12.5f, 1f, 1f, 14f)
      // Twisting: as wide as it is where it faces us, edge-on where it turns
      var i = 0
      while (i < _tN) {
        val c = Math.cos(_tT(i) * _tLen / 15f + phase * 0.8).toFloat
        _tW(i) = _tW(i) * (0.26f + 0.74f * Math.abs(c))
        _pvX(i) = _tX(i); _pvY(i) = _tY(i)
        _pvW(i) = _tW(i) + 3.6f; _pvA(i) = 0.95f * _tA(i)
        i += 1
      }
      sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, _tN, BD_IR, BD_IG, BD_IB)
      // Its face and its back, each where it shows
      var face = 0
      while (face < 2) {
        i = 0
        while (i < _tN) {
          val c = Math.cos(_tT(i) * _tLen / 15f + phase * 0.8).toFloat
          _pvW(i) = _tW(i); _pvA(i) = if ((c >= 0f) == (face == 0)) _tA(i) else 0f
          i += 1
        }
        if (face == 1) sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, _tN, 0.56f, 0.47f, 0.31f)
        else if (_lit > 0f) sb.strokePolylineVarShaded(_pvX, _pvY, _pvW, _pvA, _tN, 0.82f, 0.75f, 0.58f, 0.99f, 0.96f, 0.86f)
        else sb.strokePolylineVarShaded(_pvX, _pvY, _pvW, _pvA, _tN, 0.99f, 0.96f, 0.86f, 0.82f, 0.75f, 0.58f)
        face += 1
      }
      // Its wrappings across it where its face shows, stains, threads fraying off its edges
      i = 1
      while (i < _tN - 1) {
        val w = _tW(i); val a = _tA(i)
        val c = Math.cos(_tT(i) * _tLen / 15f + phase * 0.8).toFloat
        val tx = _tNY(i); val ty = -_tNX(i)
        if (c > 0.35f && (i & 1) == 1)
          sb.strokeLine(_tX(i) + _tNX(i) * w * 0.48f - tx * 2f, _tY(i) + _tNY(i) * w * 0.48f - ty * 2f,
            _tX(i) - _tNX(i) * w * 0.48f + tx * 2f, _tY(i) - _tNY(i) * w * 0.48f + ty * 2f, 1.5f, 0.5f, 0.4f, 0.26f, 0.9f * a)
        val h = (proj.id * 7 + i * 13) & 7
        if (h < 2 && i > 1) sb.fillOval(_tX(i), _tY(i), w * 0.28f + 0.6f, w * 0.2f + 0.5f, 0.55f, 0.42f, 0.22f, 0.75f * a, 7)
        else if (h == 5) sb.strokeLine(_tX(i) + _tNX(i) * w * 0.45f, _tY(i) + _tNY(i) * w * 0.45f,
          _tX(i) + _tNX(i) * (w * 0.45f + 4.5f) - tx * 2f, _tY(i) + _tNY(i) * (w * 0.45f + 4.5f) + 1.5f - ty * 2f,
          1f, 0.94f, 0.9f, 0.76f, 0.9f * a)
        i += 1
      }
      // Two jade glints of its curse running out along it
      var m = 0
      while (m < 2) {
        val t = 1f - loop(tick, 0.035, m * 0.5 + proj.id * 0.31)
        tetherAt(t)
        Shafts.glint(sb, _ptX, _ptY - 1f, 4.6f * Math.sin(t * Math.PI).toFloat, 0.6f, 1f, 0.78f, 0.95f)
        m += 1
      }
    }
    if (_holding) {
      // Its end, wrapped round what it caught, the loose end flapping
      val lr = 9.5f
      sb.strokeOval(sx, sy, lr, lr * 0.62f, 5.5f + 3f, BD_IR, BD_IG, BD_IB, 0.95f, 16)
      sb.strokeOval(sx, sy, lr, lr * 0.62f, 5.5f, 0.95f, 0.91f, 0.78f, 1f, 16)
      sb.strokeArc(sx, sy, lr, lr * 0.62f, 0.3f, 2.4f, 1.6f, 0.62f, 0.54f, 0.38f, 1f, 8)
      val flap = Math.sin(phase * 2.6).toFloat
      _pvX(0) = sx + lr; _pvY(0) = sy
      _pvX(1) = sx + lr + 6f; _pvY(1) = sy + 3.5f + flap * 2f
      _pvX(2) = sx + lr + 11f; _pvY(2) = sy + 4.5f + flap * 4.5f
      sb.strokePolylineTapered(_pvX, _pvY, 3, 4.6f + 3f, 2f + 2.6f, BD_IR, BD_IG, BD_IB, 0.95f, 0.95f)
      sb.strokePolylineTapered(_pvX, _pvY, 3, 4.6f, 2f, 0.95f, 0.91f, 0.78f, 1f, 1f)
    } else {
      // Its end lashing as a whip's does, torn into three frayed tails, and cracking as it leaves
      val qx = -ndy; val qy = ndx
      val flick = Math.sin(phase * 2.4).toFloat
      var pass = 0
      while (pass < 2) {
        var f = -1
        while (f <= 1) {
          // from the strip's end out to either side and back, flicking
          val sp = f * 0.75f + flick * 0.25f
          val ux = -ndx + qx * sp; val uy = -ndy + qy * sp
          _pvX(0) = sx - ndx * 5f + qx * f * 2f; _pvY(0) = sy - ndy * 5f + qy * f * 2f
          _pvX(1) = sx + ux * 6f + qx * (f * 7f - flick * 2f); _pvY(1) = sy + uy * 6f + qy * (f * 7f - flick * 2f)
          if (pass == 0) sb.strokePolylineTapered(_pvX, _pvY, 2, 4.4f + 3f, 0.8f + 2.6f, BD_IR, BD_IG, BD_IB, 0.95f, 0.95f)
          else sb.strokePolylineTapered(_pvX, _pvY, 2, 4.4f, 0.8f, 0.97f, 0.93f, 0.8f, 1f, 1f)
          f += 1
        }
        pass += 1
      }
      val d = proj.getDistanceTraveled
      if (!_headOn && d < 3.4f) {
        val u = d / 3.4f
        Bites.burst(sb, sx + ndx * 9f, sy + ndy * 9f, 17f * Math.sin(Math.min(1f, u * 1.5f) * Math.PI).toFloat, 7,
          (phase * 0.3).toFloat, proj.id, BD_IR, BD_IG, BD_IB, 0.98f, 0.94f, 0.8f, 1f)
      }
    }
  }
}
