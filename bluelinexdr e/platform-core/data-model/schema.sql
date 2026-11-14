-- BlueLineXDR PostgreSQL Database Schema
-- Based on Section 3.6 of Technical Architecture

CREATE TABLE IF NOT EXISTS users (
    user_id BIGSERIAL PRIMARY KEY,
    full_name TEXT NOT NULL,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'Analyst', -- 'Analyst', 'Manager', 'Admin', 'Observer'
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS cases (
    case_id BIGSERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    severity SMALLINT NOT NULL DEFAULT 1, -- 1: Low, 2: Medium, 3: High, 4: Critical
    status TEXT NOT NULL DEFAULT 'Open', -- 'Open', 'Investigating', 'Contained', 'Closed'
    owner_id BIGINT REFERENCES users(user_id),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    closed_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS artifacts (
    artifact_id BIGSERIAL PRIMARY KEY,
    case_id BIGINT REFERENCES cases(case_id) ON DELETE CASCADE,
    parent_id BIGINT REFERENCES artifacts(artifact_id), -- Sub-artifact relationship
    kind TEXT NOT NULL, -- 'file', 'process', 'connection', 'registry', 'event_log'
    extension TEXT,
    sha256 CHAR(64) NOT NULL, -- Strict evidence integrity
    source_host TEXT NOT NULL,
    collected_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    collected_by BIGINT REFERENCES users(user_id),
    custody_state TEXT DEFAULT 'Acquired'
);

CREATE TABLE IF NOT EXISTS results (
    result_id BIGSERIAL PRIMARY KEY,
    artifact_id BIGINT REFERENCES artifacts(artifact_id) ON DELETE CASCADE,
    tool TEXT NOT NULL,
    verdict TEXT NOT NULL,
    confidence NUMERIC(4,3) DEFAULT 0.0,
    technique_id TEXT, -- MITRE ATT&CK technique e.g., T1059.001
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS audit_events (
    event_id BIGSERIAL PRIMARY KEY,
    actor_id BIGINT REFERENCES users(user_id),
    action TEXT NOT NULL,
    target TEXT NOT NULL,
    outcome TEXT NOT NULL, -- 'Success', 'Failed', 'Denied'
    occurred_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS routing_rules (
    rule_id TEXT PRIMARY KEY,
    priority INT NOT NULL,
    enabled BOOLEAN DEFAULT TRUE,
    match_kind TEXT,
    match_extension TEXT,
    match_source TEXT,
    match_severity TEXT,
    target_tool TEXT NOT NULL,
    technique_id TEXT,
    description TEXT
);

CREATE TABLE IF NOT EXISTS custody_chain (
    custody_id BIGSERIAL PRIMARY KEY,
    artifact_id BIGINT REFERENCES artifacts(artifact_id) ON DELETE CASCADE,
    step INT NOT NULL,
    action TEXT NOT NULL,
    occurred_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    actor_id BIGINT REFERENCES users(user_id),
    location TEXT NOT NULL,
    hash_before CHAR(64) NOT NULL,
    hash_after CHAR(64) NOT NULL,
    note TEXT
);

CREATE TABLE IF NOT EXISTS consents (
    consent_id BIGSERIAL PRIMARY KEY,
    case_id BIGINT REFERENCES cases(case_id) ON DELETE CASCADE,
    state TEXT NOT NULL DEFAULT 'active', -- 'active', 'revoked', 'expired'
    purpose TEXT NOT NULL,
    scope_hosts TEXT[] NOT NULL,
    valid_from TIMESTAMPTZ NOT NULL,
    valid_to TIMESTAMPTZ NOT NULL,
    authorized_by BIGINT REFERENCES users(user_id),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
