
"""
Release channel configuration.

Change this value when building a release.
"""

RELEASE_CHANNEL = "test"  # "test" or "production"

PYPI_URLS = {
    "test": "https://test.pypi.org/pypi/sonx-music-hub/json",
    "production": "https://pypi.org/pypi/sonx-music-hub/json",
}

INDEX_URLS = {
    "test": "https://test.pypi.org/simple/",
    "production": None,
}
