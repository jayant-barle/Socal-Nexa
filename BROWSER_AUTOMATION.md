# Browser Automation Foundation — Social Nexa (v0.4.0)

## 1. Selected Automation Library

Social Nexa uses **Playwright (`playwright>=1.49,<2.0`)** via its synchronous API (`playwright.sync_api.sync_playwright`):

- **Why Playwright over Selenium:** Native `launch_persistent_context()` for isolated Chrome profiles, built-in startup/navigation/operation timeouts, event-based disconnect detection (`context.on("close", ...)`), and deterministic `stop()` cleanup without separate ChromeDriver binary management.
- **System Chrome:** Launches the user's installed Google Chrome executable directly (`executable_path`), so no separate Playwright browser download is required.

## 2. Dependency Setup

```powershell
pip install -e ".[dev]"
```

Or via `requirements.txt`:

```powershell
pip install -r requirements.txt
```

## 3. Chrome Detection (`app/browser/browser_detector.py`)

`detect_chrome_executable()` resolves Google Chrome in the following order:
1. Explicitly configured `executable_path` (verified to exist).
2. Standard Windows paths under `%PROGRAMFILES%`, `%PROGRAMFILES(X86)%`, and `%LOCALAPPDATA%` (`Google\Chrome\Application\chrome.exe`).
3. Windows Registry (`HKLM` and `HKCU` `SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe`).
4. `PATH` lookup via `shutil.which("chrome")` / `shutil.which("google-chrome")`.

If no executable is found, `BrowserNotFoundError` is raised.

## 4. Browser Configuration (`app/browser/browser_config.py`)

`BrowserConfig` supports:
- `executable_path`: Optional custom Chrome path.
- `headless`: `bool` (default `False`).
- `window_width`, `window_height`: Viewport dimensions (minimum `320x240`, default `1280x800`).
- `startup_timeout_ms`, `navigation_timeout_ms`, `operation_timeout_ms`: Positive timeouts in milliseconds.
- `profile_dir`: Optional isolated profile path (rejects `Google\Chrome\User Data`).
- `extra_args`: Optional `--` flags (rejects `--user-data-dir`, `--profile-directory`, `--remote-debugging-pipe`, and command-prefix flags).

## 5. Profile Directory & Locking (`app/browser/browser_manager.py`)

- Default profile directory: `data/browser_profile/` (git-ignored, application-owned).
- `ProfileLock` creates an exclusive `.social_nexa.lock` file using `os.O_CREAT | os.O_EXCL` to prevent concurrent browser processes from sharing the same profile.
- Clean shutdown removes the lock file while preserving the profile directory.

## 6. Lifecycle & Health Monitoring

- **States (`BrowserState`):** `STOPPED -> STARTING -> RUNNING -> STOPPING -> STOPPED`, with `ERROR` on launch failure or unexpected termination.
- Duplicate `start()` calls while `STARTING` or `RUNNING` raise `BrowserStateError`.
- `health_check()` reports `BrowserHealthStatus` on demand without continuous background polling.
- `SocialNexaApplication.initialize()` initializes `BrowserManager` in `STOPPED` state (Chrome is not launched at startup); `shutdown()` calls `browser_manager.stop()`.

## 7. Troubleshooting & Security

- **Chrome not found:** Install Google Chrome or configure `BrowserConfig.executable_path`.
- **Profile locked:** Ensure no stale Social Nexa process holds `data/browser_profile/.social_nexa.lock`.
- **Security:** Never accesses the user's personal Chrome profile, never stores secrets in browser config, and never implements anti-bot or CAPTCHA bypasses.

## 8. Facebook Interactive Authentication (Stage 05)

- `FacebookBrowserWorker` (`app/integrations/facebook/worker.py`) keeps all Playwright sync operations on a single dedicated `QThread` so the PySide6 UI remains responsive and Playwright thread-affinity is preserved.
- `FacebookAuthWorkflow` opens `https://www.facebook.com/login` in the isolated `data/browser_profile/` context and waits for positive authenticated UI signals before allowing Page discovery or manual Page URL verification.
