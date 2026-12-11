"""Browser configuration model and validation."""

from dataclasses import dataclass
from pathlib import Path

from app.browser.exceptions import BrowserConfigError

_FORBIDDEN_ARGS = (
    "--user-data-dir",
    "--profile-directory",
    "--remote-debugging-pipe",
    "--utility-cmd-prefix",
    "--gpu-launcher",
    "--renderer-cmd-prefix",
)


@dataclass(frozen=True)
class BrowserConfig:
    """Validated settings for launching Chrome via Playwright."""

    executable_path: Path | None = None
    headless: bool = False
    window_width: int = 1280
    window_height: int = 800
    startup_timeout_ms: int = 30000
    navigation_timeout_ms: int = 30000
    operation_timeout_ms: int = 15000
    profile_dir: Path | None = None
    extra_args: tuple[str, ...] = ()

    def validate(self) -> None:
        """Validate dimensions, timeouts, profile isolation, and arguments."""
        if self.window_width < 320 or self.window_height < 240:
            raise BrowserConfigError("Browser window size must be at least 320x240.")
        if (
            self.startup_timeout_ms <= 0
            or self.navigation_timeout_ms <= 0
            or self.operation_timeout_ms <= 0
        ):
            raise BrowserConfigError("Browser timeouts must be positive integers (ms).")

        if self.executable_path is not None:
            exe = Path(self.executable_path)
            if not exe.is_file():
                raise BrowserConfigError(f"Configured Chrome executable does not exist: {exe}")

        if self.profile_dir is not None:
            normalized = str(Path(self.profile_dir)).replace("/", "\\").lower()
            if "google\\chrome\\user data" in normalized:
                raise BrowserConfigError(
                    "Refusing to use personal Chrome User Data directory as profile_dir."
                )

        for arg in self.extra_args:
            if not isinstance(arg, str) or not arg.startswith("--"):
                raise BrowserConfigError(f"Invalid browser argument '{arg}'; must start with '--'.")
            flag_name = arg.split("=", 1)[0].strip().lower()
            if flag_name in _FORBIDDEN_ARGS:
                raise BrowserConfigError(f"Browser argument '{flag_name}' is not permitted.")
