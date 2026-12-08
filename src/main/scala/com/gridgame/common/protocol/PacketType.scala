package com.gridgame.common.protocol

sealed abstract class PacketType(val id: Byte, val tcp: Boolean)

object PacketType {
  case object PLAYER_JOIN extends PacketType(0x01.toByte, true)
  case object PLAYER_UPDATE extends PacketType(0x02.toByte, false)
  case object PLAYER_LEAVE extends PacketType(0x03.toByte, true)
  case object WORLD_INFO extends PacketType(0x04.toByte, true)
  case object HEARTBEAT extends PacketType(0x05.toByte, false)
  case object PROJECTILE_UPDATE extends PacketType(0x06.toByte, false)
  case object ITEM_UPDATE extends PacketType(0x07.toByte, true)
  case object TILE_UPDATE extends PacketType(0x08.toByte, true)
  case object LOBBY_ACTION extends PacketType(0x09.toByte, true)
  case object GAME_EVENT extends PacketType(0x0A.toByte, true)
  case object AUTH_REQUEST extends PacketType(0x0B.toByte, true)
  case object AUTH_RESPONSE extends PacketType(0x0C.toByte, true)
  case object MATCH_HISTORY extends PacketType(0x0D.toByte, true)
  case object RANKED_QUEUE extends PacketType(0x0E.toByte, true)
  case object LEADERBOARD extends PacketType(0x0F.toByte, true)
  case object SESSION_TOKEN extends PacketType(0x10.toByte, true)
  case object CHAT_MESSAGE extends PacketType(0x11.toByte, true)
  case object TRAP_UPDATE extends PacketType(0x12.toByte, true)
  case object REFRESH_TOKEN extends PacketType(0x13.toByte, true)
  case object SESSION_END extends PacketType(0x14.toByte, true)
  case object COOLDOWN_RESET extends PacketType(0x15.toByte, true)
  case object PROBLEM_REPORT extends PacketType(0x16.toByte, true)
  case object MATCH_ASSIGN extends PacketType(0x17.toByte, true)
  case object PLAYER_STEP extends PacketType(0x18.toByte, false)
  case object QUEST extends PacketType(0x19.toByte, true)
  case object GOLD extends PacketType(0x1A.toByte, true)
  case object ARENA extends PacketType(0x1B.toByte, true)
  case object PARTY extends PacketType(0x1C.toByte, true)

  // O(1) lookup array indexed by packet type ID (IDs range 0x01-0x1C)
  private val lookupTable: Array[PacketType] = {
    val table = new Array[PacketType](0x1D) // 29 entries, index 0 unused
    val all = Array(PLAYER_JOIN, PLAYER_UPDATE, PLAYER_LEAVE, WORLD_INFO, HEARTBEAT, PROJECTILE_UPDATE, ITEM_UPDATE, TILE_UPDATE, LOBBY_ACTION, GAME_EVENT, AUTH_REQUEST, AUTH_RESPONSE, MATCH_HISTORY, RANKED_QUEUE, LEADERBOARD, SESSION_TOKEN, CHAT_MESSAGE, TRAP_UPDATE, REFRESH_TOKEN, SESSION_END, COOLDOWN_RESET, PROBLEM_REPORT, MATCH_ASSIGN, PLAYER_STEP, QUEST, GOLD, ARENA, PARTY)
    all.foreach(pt => table(pt.id & 0xFF) = pt)
    table
  }

  def fromId(id: Byte): PacketType = {
    val idx = id & 0xFF
    if (idx < lookupTable.length) {
      val pt = lookupTable(idx)
      if (pt != null) return pt
    }
    throw new IllegalArgumentException(s"Unknown packet type ID: $id")
  }
}
