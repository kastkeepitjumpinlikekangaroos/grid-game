package com.gridgame.common

object Constants {
  // Grid configuration: the empty world a client stands in until it is told its map
  val GRID_SIZE: Int = 1000
  // The most a map may be across, either way: a Position runs from 0 to one less. The lobbies' maps are
  // 240 at most and a zone of the MMO's world 800 with its aprons (2,960 once its block is four times as
  // wide: plans/mmo-bigger-world-0-overview.md); the world is played a zone at a time and no map is all of
  // it (its whole file, the_realm.json, 3,660 by 2,220, was what this was 3,700 for; it went 2026-12-11).
  // Nothing is sized by it: a Position is checked against it. Where a place goes on the wire in less than
  // an int it still has room to spare: a world's step and a pile of gold two bytes each way read unsigned
  // (65,535: PlayerStepPacket.MaxPlace, GoldPacket), a respawn's a signed short (32,767: GameEventPacket);
  // an update's, a join's, an item's and a trap's are ints
  val MAX_WORLD_SIZE: Int = 4096
  val CELL_SIZE_PX: Int = 20
  val VIEWPORT_CELLS: Int = 50
  val VIEWPORT_SIZE_PX: Int = VIEWPORT_CELLS * CELL_SIZE_PX // 500px

  // Sprite size for isometric view
  val SPRITE_SIZE_PX: Int = 128        // Source frame size in spritesheet (high-res)
  val PLAYER_DISPLAY_SIZE_PX: Int = 48 // Rendered display size (scaled up)

  // Where a character is in a frame of its sheet, which the renderer and the menus place it by.
  // A frame is 64 of the units its art is drawn in and shows y = -6 to 58 of them: the soles, on
  // 54, are SPRITE_FOOT_LINE of the way down it (60 of 64), the middle of a figure is on 32, and
  // 0 is as high as the hats went before there was room over them (scripts/sprite_base.py,
  // HEADROOM: these change with it). A frame is stood with its foot line on the ground, not its
  // bottom edge: stood on that, every character hung over its own shadow.
  val SPRITE_FOOT_LINE: Double = 60.0 / 64
  // In the units a sprite is drawn at, above the soles: the middle of a figure, where what is
  // drawn on it is centred, and where its health bar and name hang from, six units clear of a
  // bare crown and over the tallest hat a frame has room for.
  val PLAYER_MIDDLE_ABOVE_FEET: Double = (54 - 32) / 64.0 * PLAYER_DISPLAY_SIZE_PX // 16.5
  val PLAYER_PLATE_ABOVE_FEET: Double = 54 / 64.0 * PLAYER_DISPLAY_SIZE_PX         // 40.5

  // Camera zoom level (1.0 = default, 2.0 = 2x zoom)
  val CAMERA_ZOOM: Double = 1.6

  // Screen-X offset (in cells, on the isometric (wx - wy) axis) at which a
  // sound is panned fully to one side.
  val AUDIO_PAN_RANGE_CELLS: Float = 22f

  // Isometric tile dimensions (2:1 ratio)
  val ISO_TILE_WIDTH: Int = 40
  val ISO_TILE_HEIGHT: Int = 20
  val ISO_HALF_W: Int = ISO_TILE_WIDTH / 2
  val ISO_HALF_H: Int = ISO_TILE_HEIGHT / 2

  // Tile sprite cell dimensions (display size)
  val TILE_CELL_WIDTH: Int = ISO_TILE_WIDTH   // 40
  val TILE_CELL_HEIGHT: Int = 56

  // Tile atlas cell dimensions (2x resolution source)
  val TILE_ATLAS_CELL_W: Int = 80
  val TILE_ATLAS_CELL_H: Int = 112

  // Network configuration
  val PACKET_SIZE: Int = 80
  val PACKET_PAYLOAD_SIZE: Int = 64
  val HMAC_SIZE: Int = 16
  val SERVER_PORT: Int = 25565
  // A heartbeat a second, so a connection is given up on (CLIENT_TIMEOUT_MS) only when ten in a row
  // have gone unanswered. It is a datagram, and its echo (TCP) is all a quiet client hears: at one
  // every 3s, three lost in a row timed both ends out, which on a link losing one datagram in ten
  // happened about once an hour.
  val HEARTBEAT_INTERVAL_MS: Int = 1000
  val CLIENT_TIMEOUT_MS: Int = 10000 // 10 seconds

  // Input configuration
  val MOVE_RATE_LIMIT_MS: Int = 50 // Max 10 moves per second

  // Health configuration
  val MAX_HEALTH: Int = 100
  // Health regenerates at this share of the character's own max health a second, so everyone
  // takes the same 50s to come back from nothing (GameInstance.tickPlayers)
  val REGEN_SHARE_PER_SEC: Double = 0.02
  // How often a match ticks its players: a burn's and a poison's bites land on these ticks, and
  // regeneration is counted by them (GameInstance.tickPlayers)
  val PLAYER_TICK_MS: Int = 200
  val HEALTH_BAR_WIDTH_PX: Int = 44
  val HEALTH_BAR_HEIGHT_PX: Int = 6
  val HEALTH_BAR_OFFSET_Y: Int = 5

  // Projectile configuration
  val PROJECTILE_SPEED_MS: Int = 30       // Move every 30ms
  val SHOOT_COOLDOWN_MS: Int = 500        // 2 shots per second max
  val PROJECTILE_DAMAGE: Int = 15         // Default damage per hit
  val PROJECTILE_MAX_RANGE: Int = 20      // Max travel distance in tiles

  // Burst shot configuration (Shift+Space)
  val BURST_SHOT_MOVEMENT_BLOCK_MS: Int = 500  // Immobilized for 500ms after burst
  val BURST_SHOT_COOLDOWN_MS: Int = 1000       // Can burst once per second

  // R: both abilities ready again at once, once a minute. Its first minute counts from the match's
  // start, so nobody has it before the fighting has gone on a while (design/characters.md, *R*)
  val COOLDOWN_RESET_MS: Int = 60000

  // Collision configuration
  val ITEM_PICKUP_RADIUS: Int = 2              // Pick up items within 2 cells

  // Item configuration
  val ITEM_SPAWN_INTERVAL_MS: Int = 60000     // 1 minute
  val ITEM_SIZE_PX: Int = 30

  // Item effect configuration
  val SHIELD_DURATION_MS: Int = 5000           // Shield lasts 5s
  val GEM_DURATION_MS: Int = 5000             // Fast projectiles last 5s
  val GEM_PROJECTILE_SPEED_MULTIPLIER: Float = 2.0f
  // The blood drop: every point of damage dealt heals its user, for this long
  val LIFESTEAL_DURATION_MS: Int = 5000
  // The cross: how far round its user it heals, in cells, and how much of each one's own health
  val CROSS_HEAL_RADIUS: Float = 6.0f
  val CROSS_HEAL_SHARE: Float = 0.5f

  // Charge shot configuration
  val CHARGE_MAX_MS: Int = 4000                // Time to reach full charge
  val CHARGE_MOVEMENT_SLOW: Int = 2            // Movement rate multiplier while charging

  // Lobby configuration
  val RESPAWN_DELAY_MS: Int = 3000
  val DEFAULT_GAME_DURATION_MIN: Int = 5
  val MAX_LOBBY_NAME_LEN: Int = 24
  val TIME_SYNC_INTERVAL_S: Int = 10
  val MAX_LOBBY_PLAYERS: Int = 32
  val RANKED_FFA_MAX_PLAYERS: Int = 8

  // CC immunity — guaranteed free window after a freeze expires
  val CC_IMMUNITY_MS: Int = 1500

  // Duel configuration
  val DUEL_GAME_DURATION_MIN: Int = 3
  val DUEL_MAX_PLAYERS: Int = 2

  // How long a match's opening lasts, when it is not played quite the way the rest of it is:
  // Teams spends it with a wall down the middle of the map (common/model/TeamDivider.scala) and
  // a free-for-all with everyone's abilities holstered (common/model/MatchOpening.scala)
  val MATCH_OPENING_MS: Int = 30000

  // Ranked Teams configuration
  val TEAMS_GAME_DURATION_MIN: Int = 5
  val TEAMS_TEAM_SIZE: Int = 3  // 3v3
  val TEAMS_MAX_PLAYERS: Int = TEAMS_TEAM_SIZE * 2 // 6

  // Item system
  val MAX_INVENTORY_SIZE: Int = 10                      // Max items per player

  // Security configuration
  val SESSION_TOKEN_LIFETIME_MS: Long = 3600000L       // 1 hour, then the session is given a new token
  // How long past its lifetime a token is still taken, for its client to switch to the new one;
  // a session that hasn't by then is closed
  val SESSION_RENEWAL_WINDOW_MS: Long = 60000L
  // How long the server still takes a token after its client switched to the new one: packets the
  // client signed just before may still be on the way
  val RETIRED_TOKEN_GRACE_MS: Long = 10000L
  val LOGIN_DEADLINE_MS: Long = 15000L                  // A connection that hasn't logged in by then is closed
  val REFRESH_TOKEN_SIZE: Int = 32                      // Bytes in a refresh token (design/networking.md, *Staying logged in*)
  val SEQUENCE_WINDOW_SIZE: Int = 1024                   // UDP out-of-order tolerance
  val INCOMING_QUEUE_CAPACITY: Int = 8192               // Client packet queue bound
  val MAX_AUTH_FAILURES_PER_CHANNEL: Int = 5            // Close connection after N failures
  val FENCE_MAX_DISTANCE: Int = 5                       // Max Manhattan distance for fence placement
  val STAR_MAX_DISTANCE: Int = 30                       // Max Manhattan distance for star teleport
  // Cells the server's teleport/dash range checks allow past the nominal range: the client rounds
  // its landing cell (+0.7) and the server's copy of the position can trail it by a step (+1.4)
  val TELEPORT_RANGE_TOLERANCE: Int = 3
  // How far the network may bunch, hold up or reorder what an honest client sends before the server
  // holds it against them: every check of pace, fire rate, charge and reach allows for this much.
  // Cheating is left to player reports; the checks only keep a match sane (design/networking.md)
  val NETWORK_TOLERANCE_MS: Int = 500
  // How often a client says where it is while it says nothing else, so a position lost on the way
  // (the last step of a walk, a dash's landing) is mended on the server and on every other screen
  val POSITION_RESEND_MS: Int = 500
  val MAX_LOBBIES: Int = 100                            // Max concurrent active lobbies
  val MAX_CHAT_MESSAGE_LEN: Int = 42                    // Max UTF-8 bytes per chat message
}
