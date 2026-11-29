package com.gridgame.common.model

/**
 * Something very big standing in a map (the MMO's wonders: design/mmo.md, *Wonders*): a colossus, a great
 * tree, the ribs of a leviathan. `kind` is the name its art goes by (`sprites/landmarks/`, which
 * scripts/generate_landmarks.py draws, with the cells it stands on), and (x, y) the cell it is anchored
 * to: the nearest corner of its footing.
 *
 * Nothing in it is a rule of the game. The cells it stands on are tiles of the map like any other
 * ([[Tile.Footing]]: nobody walks or shoots through them), so a server never asks where a landmark is;
 * a client draws its art over them (client/render, `LandmarkPainter`).
 */
final case class Landmark(kind: String, x: Int, y: Int)
