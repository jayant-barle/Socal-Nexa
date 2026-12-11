# Database Schema — Social Nexa (v0.3.1)

## 1. Location & Connection Configuration

- **Engine:** Python standard-library `sqlite3`
- **Default Path:** `<database_dir>/social_nexa.db` (defaults to `data/social_nexa.db`, git-ignored)
- **PRAGMAs applied on connect (`app/database/connection.py`):**
  - `PRAGMA foreign_keys = ON;`
  - `PRAGMA journal_mode = WAL;`
  - `PRAGMA busy_timeout = 5000;`
- **Row Factory:** `sqlite3.Row`

## 2. Migration Mechanism & Version Tracking

Migrations live in `app/database/migrations/` and are executed sequentially by `DatabaseManager.initialize()` (`app/database/manager.py`). Applied versions are recorded in `schema_migrations`:

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `version` | `TEXT` | `PRIMARY KEY` | e.g. `'0001'`, `'0002'` |
| `name` | `TEXT` | `NOT NULL` | Migration name |
| `applied_at` | `TEXT` | `NOT NULL` | UTC ISO-8601 timestamp |

Currently registered migrations:
1. `0001_initial_schema` — Core tables and indexes.
2. `0002_publishing_history` — `publishing_history` table and indexes.
3. `0003_facebook_account_metadata` — Adds `account_id`, `account_display_name`, `page_url`, `browser_profile_ref`, and `last_verified_at` to `facebook_accounts`.

## 3. Tables & Columns

### `settings`
Stores persistent non-secret application settings (`SettingsRepository`).

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Row ID |
| `key` | `TEXT` | `NOT NULL UNIQUE` | Setting key |
| `value` | `TEXT` | `NOT NULL` | Serialized value |
| `value_type` | `TEXT` | `NOT NULL CHECK (value_type IN ('str','int','float','bool'))` | Deserialization type |
| `created_at` | `TEXT` | `NOT NULL` | UTC ISO-8601 |
| `updated_at` | `TEXT` | `NOT NULL` | UTC ISO-8601 |

### `facebook_accounts`
Stores Facebook Page metadata and credential references (`AccountRepository`).

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Row ID |
| `page_id` | `TEXT` | `NOT NULL UNIQUE` | Facebook Page ID |
| `page_name` | `TEXT` | `NOT NULL` | Display name |
| `connection_status` | `TEXT` | `NOT NULL DEFAULT 'disconnected'` | Connection state |
| `encrypted_credentials_reference` | `TEXT` | Nullable | Reference only; never plaintext tokens |
| `created_at` | `TEXT` | `NOT NULL` | UTC ISO-8601 |
| `updated_at` | `TEXT` | `NOT NULL` | UTC ISO-8601 |

### `trend_topics`
Stores discovered Global and Indian trend topics (`TrendRepository`).

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Row ID |
| `topic` | `TEXT` | `NOT NULL` | Topic title |
| `region` | `TEXT` | `NOT NULL CHECK (region IN ('global','india'))` | Region identifier |
| `category` | `TEXT` | `NOT NULL DEFAULT 'general'` | Category |
| `source` | `TEXT` | `NOT NULL` | Discovery source |
| `source_url` | `TEXT` | Nullable | Optional URL |
| `relevance_score` | `REAL` | `NOT NULL DEFAULT 0.0` | Score |
| `discovered_at` | `TEXT` | `NOT NULL` | UTC ISO-8601 |
| `status` | `TEXT` | `NOT NULL DEFAULT 'new'` | Workflow status |
| `created_at` | `TEXT` | `NOT NULL` | UTC ISO-8601 |

- **Unique Constraint:** `UNIQUE (topic, region)`
- **Index:** `idx_trend_topics_region_status (region, status)`

### `media_files`
Stores indexed image and video metadata (`MediaRepository`). Deleting DB rows never deletes files on disk.

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Row ID |
| `file_path` | `TEXT` | `NOT NULL UNIQUE` | File path |
| `file_name` | `TEXT` | `NOT NULL` | Base file name |
| `media_type` | `TEXT` | `NOT NULL CHECK (media_type IN ('image','video'))` | Media kind |
| `file_size` | `INTEGER` | Nullable | Size in bytes |
| `file_hash` | `TEXT` | `UNIQUE` (nullable) | Content hash |
| `mime_type` | `TEXT` | Nullable | MIME type |
| `width` | `INTEGER` | Nullable | Pixel width |
| `height` | `INTEGER` | Nullable | Pixel height |
| `duration` | `REAL` | Nullable | Video duration (seconds) |
| `processing_status` | `TEXT` | `NOT NULL DEFAULT 'pending'` | Processing state |
| `created_at` | `TEXT` | `NOT NULL` | UTC ISO-8601 |
| `updated_at` | `TEXT` | `NOT NULL` | UTC ISO-8601 |

- **Index:** `idx_media_files_type_status (media_type, processing_status)`

### `content_posts`
Stores draft and generated post content (`ContentRepository`).

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Row ID |
| `source_type` | `TEXT` | `NOT NULL CHECK (source_type IN ('trend','folder','manual'))` | Origin type |
| `source_reference_id` | `INTEGER` | Nullable | Optional source record ID |
| `caption` | `TEXT` | `NOT NULL DEFAULT ''` | Post text |
| `hashtags` | `TEXT` | `NOT NULL DEFAULT ''` | Hashtags |
| `media_reference_id` | `INTEGER` | `REFERENCES media_files(id) ON DELETE SET NULL` | Optional media FK |
| `content_status` | `TEXT` | `NOT NULL DEFAULT 'draft'` | Post status |
| `created_at` | `TEXT` | `NOT NULL` | UTC ISO-8601 |
| `updated_at` | `TEXT` | `NOT NULL` | UTC ISO-8601 |

- **Index:** `idx_content_posts_status_source (content_status, source_type)`

### `publishing_queue`
Tracks queued and scheduled posts (`PublishingRepository`).

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Row ID |
| `content_post_id` | `INTEGER` | `NOT NULL REFERENCES content_posts(id) ON DELETE CASCADE` | Target post FK |
| `facebook_account_id` | `INTEGER` | `REFERENCES facebook_accounts(id) ON DELETE SET NULL` | Target Page FK |
| `status` | `TEXT` | `NOT NULL DEFAULT 'pending'` | Queue status |
| `scheduled_for` | `TEXT` | Nullable | Scheduled UTC timestamp |
| `published_at` | `TEXT` | Nullable | Completion UTC timestamp |
| `error_message` | `TEXT` | Nullable | Last error summary |
| `attempt_count` | `INTEGER` | `NOT NULL DEFAULT 0` | Attempt counter |
| `created_at` | `TEXT` | `NOT NULL` | UTC ISO-8601 |
| `updated_at` | `TEXT` | `NOT NULL` | UTC ISO-8601 |

- **Index:** `idx_publishing_queue_status_scheduled (status, scheduled_for)`

### `publishing_history`
Records individual publishing attempt outcomes (`PublishingRepository`, added in migration `0002`).

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Row ID |
| `content_post_id` | `INTEGER` | `NOT NULL REFERENCES content_posts(id) ON DELETE CASCADE` | Target post FK |
| `publishing_queue_id` | `INTEGER` | `REFERENCES publishing_queue(id) ON DELETE SET NULL` | Optional queue item FK |
| `attempt_number` | `INTEGER` | `NOT NULL CHECK (attempt_number >= 1)` | 1-based attempt number |
| `attempt_status` | `TEXT` | `NOT NULL` | Attempt outcome |
| `external_post_id` | `TEXT` | Nullable | External Facebook post ID |
| `error_details` | `TEXT` | Nullable | Failure details |
| `started_at` | `TEXT` | `NOT NULL` | Attempt start timestamp |
| `completed_at` | `TEXT` | Nullable | Attempt completion timestamp |
| `created_at` | `TEXT` | `NOT NULL` | UTC ISO-8601 |

- **Indexes:** `idx_publishing_history_post_attempt (content_post_id, attempt_number)`, `idx_publishing_history_queue_status (publishing_queue_id, attempt_status)`

### `schedules`
Stores publishing schedule definitions (`ScheduleRepository`).

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Row ID |
| `name` | `TEXT` | `NOT NULL UNIQUE` | Schedule name |
| `daily_limit` | `INTEGER` | `NOT NULL DEFAULT 3` | Max posts per day |
| `preferred_times` | `TEXT` | `NOT NULL DEFAULT '[]'` | JSON time slots |
| `is_active` | `INTEGER` | `NOT NULL DEFAULT 0 CHECK (is_active IN (0,1))` | Boolean flag |
| `created_at` | `TEXT` | `NOT NULL` | UTC ISO-8601 |
| `updated_at` | `TEXT` | `NOT NULL` | UTC ISO-8601 |

### `ai_providers`
Stores local and cloud AI provider metadata (`AIProviderRepository`).

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Row ID |
| `provider_name` | `TEXT` | `NOT NULL UNIQUE` | Provider identifier |
| `provider_type` | `TEXT` | `NOT NULL CHECK (provider_type IN ('local','cloud'))` | Provider kind |
| `model_name` | `TEXT` | `NOT NULL` | Model name |
| `endpoint_url` | `TEXT` | Nullable | Local/API endpoint |
| `is_enabled` | `INTEGER` | `NOT NULL DEFAULT 0 CHECK (is_enabled IN (0,1))` | Enabled flag |
| `is_default` | `INTEGER` | `NOT NULL DEFAULT 0 CHECK (is_default IN (0,1))` | Default flag |
| `credentials_reference` | `TEXT` | Nullable | Reference only; never plaintext keys |
| `created_at` | `TEXT` | `NOT NULL` | UTC ISO-8601 |
| `updated_at` | `TEXT` | `NOT NULL` | UTC ISO-8601 |

### `activity_logs`
Stores structured application activity events (`ActivityRepository`).

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Row ID |
| `level` | `TEXT` | `NOT NULL` | Log level |
| `module` | `TEXT` | `NOT NULL` | Module name |
| `message` | `TEXT` | `NOT NULL` | Event message |
| `created_at` | `TEXT` | `NOT NULL` | UTC ISO-8601 |

- **Index:** `idx_activity_logs_level_created (level, created_at)`

## 4. Transaction & Lifecycle Behavior

- `DatabaseConnection.transaction()` commits on success and rolls back automatically on any exception, wrapping `sqlite3.Error` into `DatabaseError`.
- `SocialNexaApplication.initialize()` opens the database and applies pending migrations; `SocialNexaApplication.shutdown()` closes the connection cleanly.

## 5. Security, Credentials & Integrity

- Plaintext passwords, access tokens, and API keys are never stored in `settings`, `facebook_accounts`, or `ai_providers`; `SettingsRepository` actively rejects secret-like keys.
- All repository queries use parameterized SQL (`?` placeholders).
- WAL mode (`PRAGMA journal_mode = WAL`) protects against corruption on unexpected exits; `PRAGMA integrity_check;` can be used to verify database health, and `backups/` is reserved for future snapshot automation.
