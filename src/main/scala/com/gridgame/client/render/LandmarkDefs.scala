package com.gridgame.client.render

import com.google.gson.{JsonArray, JsonObject, JsonParser}
import com.gridgame.common.Constants

import java.io.{File, FileInputStream, InputStream, InputStreamReader, Reader}
import java.nio.charset.StandardCharsets

/**
 * One kind of landmark (common/model `Landmark`: the very big things of the MMO's wonders, design/mmo.md,
 * *Wonders*): its art and how it stands on the map, as `sprites/landmarks/landmarks.json` says, which
 * scripts/generate_landmarks.py writes beside the art it draws. Everything is in the world's units, in which a
 * cell's diamond is 40 across and 20 down, counted from the art's top left corner.
 *
 * **A landmark is drawn in upright strips, each at its own depth** ([[runCount]], [[runDepth]]). Its art is
 * many cells wide and stands on many cells (`cells`, its footing), and drawn as one picture at one depth it
 * would cover whoever stands in front of the far end of it, or be covered by whoever stands behind its near
 * end. So it is cut into strips half a diamond wide, one for each column of cells down the screen (`u = x - y`),
 * and each strip is drawn after the blocks of the diagonal its nearest cell of footing is on (`v = x + y`), as a
 * block standing on that cell would be: whoever stands on a nearer diagonal is drawn over it, whoever stands
 * further back under it. A strip with no cell of footing in its own column takes the column's beside it, then
 * the nearest strip's that has one (art that overhangs its footing). `under` are cells it passes over without
 * standing on them (the ground under an arch): they give their columns a depth and block nobody.
 */
final class LandmarkDef(
  val kind: String,
  /** Its art's file under `sprites/landmarks/`: the landmark, and beside it on the right its glow if it has one. */
  val file: String,
  /** How big its art is drawn. */
  val w: Int, val h: Int,
  /** Where in its art the middle of its anchor cell's diamond is. */
  val ax: Int, val ay: Int,
  /** The cells it stands on, each `dx, dy` from its anchor: [[com.gridgame.common.model.Tile.Footing]] in the map. */
  val cells: Array[Int],
  /** The cells it passes over without standing on them, the same way. */
  val under: Array[Int],
  /** The part of its art that hides whoever stands behind it, `x0, y0, x1, y1`: while we stand there, it fades. */
  val body: Array[Int],
  val glow: LandmarkDef.Glow,
  val lights: Array[LandmarkDef.Light],
  val emitters: Array[LandmarkDef.Emitter],
  /** One that moves (a mill's sails, a pump nodding, a boat bobbing): how many pictures of it its file has, one
    * under the other, shown in turn `fps` a second, round and round. One for a landmark that stands still. */
  val frames: Int = 1,
  val fps: Float = 8f,
  /** How far the top of its picture leans with the wind, in units, its foot (its anchor's line) staying put:
    * a balloon on its tether, a banner, a kite. Nought for one the wind doesn't move. */
  val sway: Float = 0f
) {
  import LandmarkDef._

  // The strips its art is cut into: strip k is the half diamond's width about the screen column `ax + k * HW`
  private val firstStrip = Math.floor(-ax.toDouble / Strip + 0.5).toInt
  private val lastStrip = Math.max(firstStrip, Math.ceil((w - ax).toDouble / Strip - 0.5).toInt)
  private val stripDepths: Array[Int] = {
    val n = lastStrip - firstStrip + 1
    val own = Array.fill(n)(Int.MinValue)      // the nearest cell in the strip's own column
    def note(into: Array[Int], cs: Array[Int]): Unit = {
      var i = 0
      while (i + 1 < cs.length) {
        val k = cs(i) - cs(i + 1) - firstStrip
        if (k >= 0 && k < n) into(k) = Math.max(into(k), cs(i) + cs(i + 1))
        i += 2
      }
    }
    note(own, cells); note(own, under)
    // ...or in the column beside it, half of whose cells' diamonds are in this strip
    val beside = Array.tabulate(n) { k =>
      if (own(k) != Int.MinValue) own(k)
      else Math.max(if (k > 0) own(k - 1) else Int.MinValue, if (k < n - 1) own(k + 1) else Int.MinValue)
    }
    // ...or the nearest strip's that has one: what overhangs the footing is as near as the footing's end
    Array.tabulate(n) { k =>
      if (beside(k) != Int.MinValue) beside(k)
      else {
        var d = 1
        var found = 0
        while (d < n && found == 0) {
          if (k - d >= 0 && beside(k - d) != Int.MinValue) found = 1
          else if (k + d < n && beside(k + d) != Int.MinValue) found = 2
          else d += 1
        }
        if (found == 1) beside(k - d) else if (found == 2) beside(k + d) else 0
      }
    }
  }

  // Strips side by side at one depth are one run: a quad each to draw
  private val runs: Array[Int] = {
    val out = scala.collection.mutable.ArrayBuffer[Int]()
    var k = 0
    while (k < stripDepths.length) {
      var e = k
      while (e + 1 < stripDepths.length && stripDepths(e + 1) == stripDepths(k)) e += 1
      val x0 = Math.max(0, Math.round(ax + (firstStrip + k - 0.5f) * Strip))
      val x1 = Math.min(w, Math.round(ax + (firstStrip + e + 0.5f) * Strip))
      if (x1 > x0) { out += x0; out += x1; out += stripDepths(k) }
      k = e + 1
    }
    out.toArray
  }

  /** How many runs of strips its art is drawn in, left to right. */
  def runCount: Int = runs.length / 3
  /** Where run `i` begins and ends across its art. */
  def runX0(i: Int): Int = runs(i * 3)
  def runX1(i: Int): Int = runs(i * 3 + 1)
  /** The diagonal run `i` is drawn on, from its anchor's (`x + y` of the anchor cell): nought or less for
    * footing that lies behind the anchor. */
  def runDepth(i: Int): Int = runs(i * 3 + 2)

  /** The diagonal the strip at `x` across its art is drawn on, from its anchor's. */
  def depthAt(x: Float): Int = {
    val k = Math.floor((x - ax) / Strip + 0.5).toInt - firstStrip
    stripDepths(Math.max(0, Math.min(stripDepths.length - 1, k)))
  }

  /** Which of its pictures is shown `ms` into the clock's time by a landmark whose own time is `own` ms off
    * it (each in its own time, by where it stands): they turn round and round, `fps` a second. */
  def frameAt(ms: Long, own: Long): Int =
    if (frames <= 1) 0 else (Math.floorMod(ms + own, LandmarkDef.Turn) * fps / 1000f).toInt % frames

  /** The nearest and the furthest diagonal anything of it is drawn on, from its anchor's. */
  val nearest: Int = stripDepths.max
  val furthest: Int = stripDepths.min
}

object LandmarkDef {
  /** The clock's time is taken round this many ms before it is turned into a frame: an hour, which every
    * whole number of frames a second divides, so a turn never skips where it comes round. */
  final val Turn = 3600000L

  /** How wide a strip is: half a cell's diamond, the step from one column of cells to the next. */
  val Strip: Int = Constants.ISO_HALF_W

  /** Its glow: a second picture the size of the first, drawn over it, as light (`additive`) or as paint, its
    * strength rising and falling between `lo` and `hi` every `periodMs`. */
  final class Glow(val periodMs: Int, val lo: Float, val hi: Float, val additive: Boolean)

  /** A light it sheds, (x, y) from its anchor on the screen (up is less): how wide, its colour and strength, and
    * how it moves ([[Steady]], [[Pulse]], [[Flicker]], [[Spark]]). */
  final class Light(val x: Float, val y: Float, val width: Float, val r: Float, val g: Float, val b: Float,
                    val strength: Float, val mode: Int)
  final val Steady = 0
  /** Swelling and sinking slowly. */
  final val Pulse = 1
  /** A fire's: two flickers over one another. */
  final val Flicker = 2
  /** Steady, with a flash now and then: lightning's. */
  final val Spark = 3

  /** Something it throws into the air, from a box about (x, y) from its anchor: what ([[Sparks]] …), how many a
    * second, in what colour. */
  final class Emitter(val x: Float, val y: Float, val spreadX: Float, val spreadY: Float, val what: Int,
                      val rate: Float, val r: Float, val g: Float, val b: Float)
  /** Sparks rising and going out. */
  final val Sparks = 0
  /** Embers drifting up on the heat. */
  final val Embers = 1
  /** Mist: pale puffs that swell and thin. */
  final val Mist = 2
  /** Motes of light floating, slowly. */
  final val Motes = 3
  /** Water falling: streaks going down. */
  final val Falls = 4
  /** Petals or leaves coming down. */
  final val Petals = 5
  /** Bubbles of light rising straight up. */
  final val Wisps = 6

  private val modes = Map("steady" -> Steady, "pulse" -> Pulse, "flicker" -> Flicker, "spark" -> Spark)
  private val whats = Map("sparks" -> Sparks, "embers" -> Embers, "mist" -> Mist, "motes" -> Motes, "falls" -> Falls,
    "petals" -> Petals, "wisps" -> Wisps)

  private def ints(a: JsonArray): Array[Int] = {
    val out = new Array[Int](a.size() * 2)
    var i = 0
    while (i < a.size()) {
      val p = a.get(i).getAsJsonArray
      out(i * 2) = p.get(0).getAsInt; out(i * 2 + 1) = p.get(1).getAsInt
      i += 1
    }
    out
  }

  /** A landmark as the file says it (`o`, under its `kind`). */
  def parse(kind: String, o: JsonObject): LandmarkDef = {
    val w = o.get("w").getAsInt; val h = o.get("h").getAsInt
    val ax = o.get("ax").getAsInt; val ay = o.get("ay").getAsInt
    val cells = ints(o.getAsJsonArray("cells"))
    val under = if (o.has("under")) ints(o.getAsJsonArray("under")) else Array.empty[Int]
    val body =
      if (o.has("body")) { val b = o.getAsJsonArray("body"); Array.tabulate(4)(i => b.get(i).getAsInt) }
      else Array(0, 0, w, ay)
    val glow =
      if (!o.has("glow")) null
      else {
        val g = o.getAsJsonObject("glow")
        new Glow(g.get("period").getAsInt, g.get("lo").getAsFloat, g.get("hi").getAsFloat,
          !g.has("blend") || g.get("blend").getAsString == "add")
      }
    val lights =
      if (!o.has("lights")) Array.empty[Light]
      else {
        val a = o.getAsJsonArray("lights")
        Array.tabulate(a.size()) { i =>
          val l = a.get(i).getAsJsonObject
          val c = l.getAsJsonArray("rgb")
          new Light(l.get("x").getAsFloat, l.get("y").getAsFloat, l.get("w").getAsFloat, c.get(0).getAsFloat,
            c.get(1).getAsFloat, c.get(2).getAsFloat, l.get("a").getAsFloat,
            if (l.has("mode")) modes.getOrElse(l.get("mode").getAsString, Steady) else Steady)
        }
      }
    val emitters =
      if (!o.has("emit")) Array.empty[Emitter]
      else {
        val a = o.getAsJsonArray("emit")
        Array.tabulate(a.size()) { i =>
          val e = a.get(i).getAsJsonObject
          val c = e.getAsJsonArray("rgb")
          new Emitter(e.get("x").getAsFloat, e.get("y").getAsFloat, e.get("sx").getAsFloat, e.get("sy").getAsFloat,
            whats.getOrElse(e.get("kind").getAsString, Motes), e.get("rate").getAsFloat, c.get(0).getAsFloat,
            c.get(1).getAsFloat, c.get(2).getAsFloat)
        }
      }
    val frames = if (o.has("frames")) Math.max(1, o.get("frames").getAsInt) else 1
    val fps = if (o.has("fps")) o.get("fps").getAsFloat else 8f
    val sway = if (o.has("sway")) o.get("sway").getAsFloat else 0f
    new LandmarkDef(kind, o.get("file").getAsString, w, h, ax, ay, cells, under, body, glow, lights, emitters, frames, fps, sway)
  }
}

/** Every kind of landmark there is, by the name a map calls it by: read once, when first asked. */
object LandmarkDefs {
  /** Where the landmarks' art and the file that describes it are. */
  val Dir = "sprites/landmarks/"
  val Index = Dir + "landmarks.json"

  /** How many texels of the art there are to a unit of the world (the tiles' art has two). */
  def scale: Int = { all; _scale }
  private var _scale = 2

  /** Every landmark the file has, by kind. Empty (and said so once) if the file can't be read. */
  lazy val all: Map[String, LandmarkDef] = {
    val in = open(Index)
    if (in == null) { System.err.println(s"LandmarkDefs: no $Index"); Map.empty }
    else try read(new InputStreamReader(in, StandardCharsets.UTF_8)) catch {
      case e: Exception => System.err.println(s"LandmarkDefs: $Index: ${e.getMessage}"); Map.empty
    } finally in.close()
  }

  /** The landmark of this kind, or null. */
  def of(kind: String): LandmarkDef = all.getOrElse(kind, null)

  /** The file's landmarks, from its text. */
  def read(text: Reader): Map[String, LandmarkDef] = {
    val root = JsonParser.parseReader(text).getAsJsonObject
    if (root.has("scale")) _scale = root.get("scale").getAsInt
    val marks = root.getAsJsonObject("landmarks")
    val out = Map.newBuilder[String, LandmarkDef]
    val it = marks.entrySet().iterator()
    while (it.hasNext) {
      val e = it.next()
      out += e.getKey -> LandmarkDef.parse(e.getKey, e.getValue.getAsJsonObject)
    }
    out.result()
  }

  /** A file of the game's, where the textures are looked for: beside us, where the build was run from, or
    * among the game's own resources. Null if it is nowhere. */
  def open(path: String): InputStream = {
    val direct = new File(path)
    if (direct.exists()) return new FileInputStream(direct)
    val dir = System.getenv("BUILD_WORKING_DIRECTORY")
    if (dir != null) {
      val there = new File(dir, path)
      if (there.exists()) return new FileInputStream(there)
    }
    getClass.getClassLoader.getResourceAsStream(path)
  }
}
