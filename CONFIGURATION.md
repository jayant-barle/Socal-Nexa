# Configuration Reference — Social Nexa (Stage 03)

Configuration is stored locally in `config/settings.json` (git-ignored) and managed by `app/core/config_manager.py`, which optionally synchronizes non-secret primitive settings (`str`, `int`, `float`, `bool`) with the SQLite `settings` table via `SettingsRepository`. Missing or invalid values fall back to defaults defined in `app/config/defaults.py`.

## Supported Options

| Key | Type | Default | Valid Values / Constraints | Description |
|---|---|---|---|---|
| `app_name` | `string` | `"Social Nexa"` | Non-empty string | Application display name |
| `app_version` | `string` | `"0.1.0"` | Non-empty string | Application semantic version |
| `logging_level` | `string` | `"INFO"` | `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL` | Console and file logging level |
| `theme` | `string` | `"system"` | `system`, `light`, `dark` | UI theme preference |
| `media_dir` | `string` | `<root>/media` | Non-empty path string | Directory for media assets |
| `database_dir` | `string` | `<root>/data` | Non-empty path string | Directory for local database files |
| `automation_enabled` | `boolean` | `false` | `true` or `false` | Global automation state |

## Secret Protection

Keys matching `token`, `password`, `secret`, `api_key`, `apikey`, `credential`, or `private_key` are rejected on update and ignored on load.

## Browser Configuration

Browser runtime options (`BrowserConfig`: executable path, headless mode, window dimensions, timeouts, isolated `profile_dir`, and `extra_args`) are documented in [BROWSER_AUTOMATION.md](BROWSER_AUTOMATION.md). Facebook Page selection metadata is stored in `facebook_accounts` (never passwords, cookies, or tokens).
