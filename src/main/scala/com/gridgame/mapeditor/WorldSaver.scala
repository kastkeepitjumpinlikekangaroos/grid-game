package com.gridgame.mapeditor

import com.google.gson.{GsonBuilder, JsonArray, JsonObject}
import java.io.{File, FileWriter}

object WorldSaver {

  def save(state: EditorState, filePath: String): Unit = {
    val root = new JsonObject()
    root.addProperty("name", state.world.name)
    root.addProperty("background", state.world.background)
    root.addProperty("width", state.mapWidth)
    root.addProperty("height", state.mapHeight)

    // Layers: single "grid" layer with all tile data
    val layers = new JsonArray()
    val gridLayer = new JsonObject()
    gridLayer.addProperty("type", "grid")

    val data = new JsonArray()
    for (y <- 0 until state.mapHeight) {
      val row = (0 until state.mapWidth).map(x => state.world.tiles(y)(x).id.toString).mkString(" ")
      data.add(row)
    }
    gridLayer.add("data", data)
    layers.add(gridLayer)
    root.add("layers", layers)

    // Spawn points
    val spawns = new JsonArray()
    state.spawnPoints.foreach { case (x, y) =>
      val sp = new JsonObject()
      sp.addProperty("x", x)
      sp.addProperty("y", y)
      spawns.add(sp)
    }
    root.add("spawnPoints", spawns)

    // A world made of regions (the MMO's) keeps them: the editor doesn't edit them, but a save
    // that dropped them would leave the world one region of wilderness
    if (state.world.regions.nonEmpty) {
      val regions = new JsonArray()
      state.world.regions.foreach { r =>
        val o = new JsonObject()
        o.addProperty("name", r.name)
        o.addProperty("background", r.background)
        o.addProperty("x", r.x)
        o.addProperty("y", r.y)
        o.addProperty("radius", r.radius)
        if (r.hub) o.addProperty("hub", true)
        regions.add(o)
      }
      root.add("regions", regions)
    }

    // A zone of the MMO's world keeps its gates the same way: the editor doesn't edit them, but a
    // zone saved without them would be one nobody could leave
    if (state.world.gates.nonEmpty) {
      val gates = new JsonArray()
      state.world.gates.foreach { g =>
        val o = new JsonObject()
        o.addProperty("name", g.name)
        o.addProperty("to", g.to)
        o.addProperty("toGate", g.toGate)
        val pad = new JsonObject()
        pad.addProperty("x", g.padX)
        pad.addProperty("y", g.padY)
        pad.addProperty("width", g.padWidth)
        pad.addProperty("height", g.padHeight)
        o.add("pad", pad)
        val arrive = new JsonObject()
        arrive.addProperty("x", g.arriveX)
        arrive.addProperty("y", g.arriveY)
        o.add("arrive", arrive)
        if (g.sky != null) o.addProperty("sky", g.sky)
        if (g.door) o.addProperty("door", true)
        gates.add(o)
      }
      root.add("gates", gates)
    }

    // ...and the part of its map that is its own ground, the rest being its apron: saved without it,
    // the strip of the next zone its map shows past each border would be ground to walk on
    if (state.world.play != null) {
      val b = new JsonObject()
      b.addProperty("x", state.world.play.x)
      b.addProperty("y", state.world.play.y)
      b.addProperty("width", state.world.play.width)
      b.addProperty("height", state.world.play.height)
      root.add("bounds", b)
    }

    // ...and where its map lies in the world (`origin`): what lines it up with the zones beside it
    if (state.world.originX != 0 || state.world.originY != 0) {
      val o = new JsonObject()
      o.addProperty("x", state.world.originX)
      o.addProperty("y", state.world.originY)
      root.add("origin", o)
    }

    // ...and its mobs' camps: saved without them, a zone would have nothing living in its wilds
    if (state.world.camps.nonEmpty) {
      val camps = new JsonArray()
      state.world.camps.foreach { c =>
        val o = new JsonObject()
        o.addProperty("x", c.x)
        o.addProperty("y", c.y)
        o.addProperty("radius", c.radius)
        o.addProperty("mob", c.mob)
        o.addProperty("count", c.count)
        if (c.area != null) o.addProperty("area", c.area)
        camps.add(o)
      }
      root.add("camps", camps)
    }

    // ...and where its people stand: saved without them, a zone would have nobody to give its quests
    if (state.world.npcs.nonEmpty) {
      val npcs = new JsonArray()
      state.world.npcs.foreach { n =>
        val o = new JsonObject()
        o.addProperty("npc", n.npc)
        o.addProperty("x", n.x)
        o.addProperty("y", n.y)
        if (n.area != null) o.addProperty("area", n.area)
        npcs.add(o)
      }
      root.add("npcs", npcs)
    }

    // ...and where its chest of gold may stand: saved without them, a zone would never have one
    if (state.world.chestSpots.nonEmpty) {
      val chests = new JsonArray()
      state.world.chestSpots.foreach { c =>
        val o = new JsonObject()
        o.addProperty("x", c.x)
        o.addProperty("y", c.y)
        chests.add(o)
      }
      root.add("chests", chests)
    }

    // ...and its wonders and the landmarks standing in them: saved without them, their footing would be
    // bare ground nobody can walk on, with no name
    if (state.world.wonders.nonEmpty) {
      val wonders = new JsonArray()
      state.world.wonders.foreach { w =>
        val o = new JsonObject()
        o.addProperty("name", w.name)
        o.addProperty("x", w.x)
        o.addProperty("y", w.y)
        o.addProperty("radius", w.radius)
        wonders.add(o)
      }
      root.add("wonders", wonders)
    }
    if (state.world.landmarks.nonEmpty) {
      val landmarks = new JsonArray()
      state.world.landmarks.foreach { l =>
        val o = new JsonObject()
        o.addProperty("kind", l.kind)
        o.addProperty("x", l.x)
        o.addProperty("y", l.y)
        landmarks.add(o)
      }
      root.add("landmarks", landmarks)
    }
    // ...and an adventure's hall's waves (design/mmo.md, *Adventures*): saved without them, it would be a room nobody
    // comes down
    val waves = state.world.waves
    if (waves != null) {
      val o = new JsonObject()
      val mobs = new JsonArray()
      waves.mobs.foreach(m => mobs.add(m))
      o.add("mobs", mobs)
      o.addProperty("x", waves.x)
      o.addProperty("y", waves.y)
      o.addProperty("width", waves.width)
      o.addProperty("height", waves.height)
      root.add("waves", o)
    }

    val gson = new GsonBuilder().setPrettyPrinting().create()
    val writer = new FileWriter(filePath)
    try {
      gson.toJson(root, writer)
    } finally {
      writer.close()
    }

    state.dirty = false
    state.currentFile = Some(filePath)
  }
}
