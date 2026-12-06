import contextlib
import io
import json
from pathlib import Path
import runpy
import tempfile
import unittest

import install

TOOLS = Path(__file__).resolve().parents[1] / "bin"


class WallpaperTests(unittest.TestCase):
    def test_install_preserves_configuration_and_backs_up_scripts(self):
        with tempfile.TemporaryDirectory() as directory, contextlib.redirect_stdout(io.StringIO()):
            home = Path(directory)
            install.install(home)
            self.assertEqual(list(home.iterdir()), [])
            install.install(home, apply=True)
            config = home / ".config/monet-wallpaper/settings.json"
            script = home / ".local/bin/monet-wallpaper"
            self.assertEqual(len(list((home / ".config/systemd/user").iterdir())), 9)
            config.write_text('{"keep": true}')
            script.write_text("previous script")
            install.install(home, apply=True)
            self.assertEqual(json.loads(config.read_text()), {"keep": True})
            self.assertEqual(script.read_bytes(), (TOOLS / "monet-wallpaper").read_bytes())
            backups = list((home / ".local/state/kde-wallpaper/backups").glob("*/.local/bin/monet-wallpaper"))
            self.assertEqual(len(backups), 1)
            self.assertEqual(backups[0].read_text(), "previous script")

    def test_playlist_sync_is_selective_and_repeatable(self):
        sync = runpy.run_path(str(TOOLS / "wallpaper-workshop-sync"))["sync_playlist"]
        with tempfile.TemporaryDirectory() as directory, contextlib.redirect_stdout(io.StringIO()):
            playlist = Path(directory) / "playlists.json"
            playlist.write_text(json.dumps({"version": 1, "playlists": [
                {"id": "target", "items": [{"workshop_id": "10"}, {"workshop_id": "20"}]},
                {"id": "other", "items": [{"workshop_id": "77"}]},
            ]}))
            self.assertTrue(sync(playlist, {"20", "30"}, "target"))
            data = json.loads(playlist.read_text())
            self.assertEqual([item["workshop_id"] for item in data["playlists"][0]["items"]], ["20", "30"])
            self.assertEqual(data["playlists"][1]["items"], [{"workshop_id": "77"}])
            self.assertFalse(sync(playlist, {"20", "30"}, "target"))
            with self.assertRaises(RuntimeError):
                sync(playlist, {"20"}, "absent")


if __name__ == "__main__":
    unittest.main()
