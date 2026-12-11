# Security Policy — Social Nexa (Stage 01)

## 1. Secret Management

- Never store API keys, access tokens, passwords, or private keys in `config/settings.json` or any tracked file.
- `ConfigManager` actively rejects and ignores keys containing secret markers (`token`, `password`, `secret`, `api_key`, `apikey`, `credential`, `private_key`).
- `.env` files, `*.pem`, `*.key`, `config/*`, `data/*`, `logs/*`, and `backups/*` are excluded in `.gitignore`.
- Use `.env.example` only as a template with non-sensitive placeholder values.

## 2. Logging Restrictions

- `app/logging/logger.py` attaches a `RedactingFilter` to both console and rotating file handlers to mask common secret patterns (`token=...`, `password=...`, `api_key:...`, `bearer ...`) with `[REDACTED]`.
- Never pass raw credentials, session cookies, or authorization headers into log statements.

## 3. Configuration & Path Safety

- Configuration parsing handles malformed JSON gracefully and falls back to safe defaults without crashing.
- Path resolution uses `pathlib.Path` anchored to the application root rather than trusting the current working directory.

## 4. Browser Profile & Automation Safety

- `BrowserConfig` rejects any `profile_dir` pointing to the user's personal Chrome `User Data` directory and forbids dangerous flags such as `--user-data-dir`, `--profile-directory`, and `--remote-debugging-pipe`.
- `ProfileLock` prevents concurrent browser processes from corrupting `data/browser_profile`.
- No CAPTCHA solving, anti-bot circumvention, or credential persistence is implemented.

## 5. Facebook Authentication & Session Security (Stage 05)

- Users log in interactively inside the managed Chrome window; Social Nexa never prompts for, reads, or stores Facebook passwords, session cookies, access tokens, or browser storage contents.
- `auth_detector.py` inspects only URLs and visible navigation/form elements, pausing for user completion whenever a checkpoint or 2FA prompt is detected.
- `AccountRepository` persists only non-secret Page metadata (`page_id`, `page_name`, `page_url`, `account_display_name`, `browser_profile_ref`, `last_verified_at`).
- Disconnecting updates DB state to `disconnected` and closes the managed browser while preserving `data/browser_profile/` without touching the user's personal Chrome profile.
