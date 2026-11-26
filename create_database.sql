CREATE SCHEMA IF NOT EXISTS brawl_stats;



CREATE TABLE brawl_stats.modes (
    mode_id INTEGER PRIMARY KEY,
    mode_name VARCHAR(50) NOT NULL UNIQUE
);



CREATE TABLE brawl_stats.players (
    player_tag VARCHAR(15) PRIMARY KEY,
    player_name VARCHAR(50) NOT NULL
);



CREATE TABLE brawl_stats.brawlers (
    brawler_id INTEGER PRIMARY KEY,
    brawler_name VARCHAR(50) NOT NULL UNIQUE
);



CREATE TABLE brawl_stats.battles (
    battle_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    battle_time TIMESTAMPTZ NOT NULL,
    mode_id INTEGER NOT NULL,
    map VARCHAR(100) NOT NULL,
    type VARCHAR(30) NOT NULL,
    result VARCHAR(20) NOT NULL,
    duration INTEGER NOT NULL,

    CONSTRAINT fk_battles_modes
        FOREIGN KEY (mode_id)
        REFERENCES brawl_stats.modes(mode_id),

    CONSTRAINT chk_battle_result
        CHECK (result IN ('victory', 'defeat', 'draw')),

    CONSTRAINT chk_battle_duration
        CHECK (duration >= 0)
);



CREATE TABLE brawl_stats.stats (
    stats_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    kills INTEGER NOT NULL DEFAULT 0,
    deaths INTEGER NOT NULL DEFAULT 0,
    healing INTEGER NOT NULL DEFAULT 0,
    damage_dealt INTEGER NOT NULL DEFAULT 0,
    damage_taken INTEGER NOT NULL DEFAULT 0,

    CONSTRAINT chk_stats_nonnegative
        CHECK (
            kills >= 0
            AND deaths >= 0
            AND healing >= 0
            AND damage_dealt >= 0
            AND damage_taken >= 0
        )
);



CREATE TABLE brawl_stats.battle_players (
    battle_id BIGINT NOT NULL,
    player_tag VARCHAR(15) NOT NULL,
    brawler_id INTEGER NOT NULL,
    stats_id BIGINT NOT NULL UNIQUE,
    trophies INTEGER NOT NULL,

    PRIMARY KEY (battle_id, player_tag),

    CONSTRAINT fk_bp_battles
        FOREIGN KEY (battle_id)
        REFERENCES brawl_stats.battles(battle_id)
        ON DELETE CASCADE,

    CONSTRAINT fk_bp_players
        FOREIGN KEY (player_tag)
        REFERENCES brawl_stats.players(player_tag),

    CONSTRAINT fk_bp_brawlers
        FOREIGN KEY (brawler_id)
        REFERENCES brawl_stats.brawlers(brawler_id),

    CONSTRAINT fk_bp_stats
        FOREIGN KEY (stats_id)
        REFERENCES brawl_stats.stats(stats_id),

    CONSTRAINT chk_trophies
        CHECK (trophies >= 0)
);



CREATE INDEX idx_battles_battle_time
    ON brawl_stats.battles(battle_time);

CREATE INDEX idx_battles_mode
    ON brawl_stats.battles(mode_id);

CREATE INDEX idx_battle_players_player
    ON brawl_stats.battle_players(player_tag);

CREATE INDEX idx_battle_players_brawler
    ON brawl_stats.battle_players(brawler_id);
