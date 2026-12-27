import json
from dataclasses import dataclass
from importlib.metadata import PackageNotFoundError, version
from typing import Optional
from urllib.error import URLError
from urllib.request import Request, urlopen
from packaging.version import InvalidVersion, Version
from .release_config import RELEASE_CHANNEL, PYPI_URLS


__version__ = "0.1.8"
PACKAGE_NAME = "sonx-music-hub"

@dataclass
class UpdateCheckResult:
    current_version: str
    latest_version: Optional[str]
    update_available: bool
    error: Optional[str] = None


def get_installed_version() -> str:
    """Get the installed package version, with a development fallback."""
    try:
        return version(PACKAGE_NAME)
    except PackageNotFoundError:
        return __version__


def check_for_update(
    current_version: Optional[str] = None,
    timeout: float = 5.0,
) -> UpdateCheckResult:
    """Check whether PyPI has a newer version of Sonx Music Hub."""

    if current_version is None:
        current_version = get_installed_version()
    try:
        pypi_url = PYPI_URLS[RELEASE_CHANNEL]
        request = Request(
            pypi_url,
            headers={"User-Agent": "Sonx-Music-Hub"},
        )

        with urlopen(request, timeout=timeout) as response:
            data = json.load(response)

        latest_version = data["info"]["version"]
        # latest_version = "99.0.0"
        installed = Version(current_version)
        latest = Version(latest_version)
        
        return UpdateCheckResult(
            current_version=current_version,
            latest_version=latest_version,
            update_available=latest > installed,
        )

    except (
        URLError,
        TimeoutError,
        OSError,
        json.JSONDecodeError,
        KeyError,
        TypeError,
        InvalidVersion,
        ValueError
    ) as error:
        return UpdateCheckResult(
            current_version=current_version,
            latest_version=None,
            update_available=False,
            error=str(error),
        )
