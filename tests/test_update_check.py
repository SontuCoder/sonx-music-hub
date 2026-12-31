
import json
import unittest
from io import BytesIO
from unittest.mock import patch
from urllib.error import URLError

import sonx_music_hub.version_controller.update_checker as update_checker


class FakeResponse(BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


def fake_pypi_response(latest_version):
    data = {
        "info": {
            "version": latest_version,
        }
    }
    return FakeResponse(json.dumps(data).encode("utf-8"))


class TestUpdateChecker(unittest.TestCase):

    @patch.object(update_checker, "urlopen")
    def test_newer_version_available(self, mock_urlopen):
        mock_urlopen.return_value = fake_pypi_response("0.2.0")

        result = update_checker.check_for_update(current_version="0.1.0")

        self.assertTrue(result.update_available)
        self.assertEqual(result.latest_version, "0.2.0")
        self.assertIsNone(result.error)

    @patch.object(update_checker, "urlopen")
    def test_same_version(self, mock_urlopen):
        mock_urlopen.return_value = fake_pypi_response("0.1.0")

        result = update_checker.check_for_update(current_version="0.1.0")

        self.assertFalse(result.update_available)

    @patch.object(update_checker, "urlopen")
    def test_installed_version_is_newer(self, mock_urlopen):
        mock_urlopen.return_value = fake_pypi_response("0.1.0")

        result = update_checker.check_for_update(current_version="0.2.0")

        self.assertFalse(result.update_available)

    @patch.object(update_checker, "urlopen")
    def test_network_error(self, mock_urlopen):
        mock_urlopen.side_effect = URLError("Network unavailable")

        result = update_checker.check_for_update(current_version="0.1.0")

        self.assertFalse(result.update_available)
        self.assertIsNotNone(result.error)


if __name__ == "__main__":
    unittest.main()
