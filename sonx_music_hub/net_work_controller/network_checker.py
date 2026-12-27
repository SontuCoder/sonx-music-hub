
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


def check_internet_connection(timeout: float = 5.0) -> bool:
    """Return True if an HTTPS connection to PyPI succeeds."""

    request = Request(
        "https://pypi.org/simple/",
        headers={"User-Agent": "Sonx-Music-Hub"},
    )

    try:
        with urlopen(request, timeout=timeout) as response:
            response.read(1)
            return 200 <= response.status < 400

    except (URLError, HTTPError, TimeoutError, OSError):
        return False
