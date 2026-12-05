import unittest
from core.forge_settings_logic import APP_VERSION


class ReleaseVersionTest(unittest.TestCase):
    def test_release_version(self):
        self.assertEqual(APP_VERSION, '1.4.9')
