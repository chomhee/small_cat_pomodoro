import unittest
from pathlib import Path

import app


class PomodoroTests(unittest.TestCase):
    def test_remap_orange_routes_outline_and_highlight(self):
        palette = app.CatPalette()
        self.assertEqual(app.remap_orange("#3e2810", palette), palette.outline)
        self.assertEqual(app.remap_orange("#ffe8d0", palette), palette.vlight)

    def test_settings_round_trip(self):
        settings = app.AppSettings()
        settings.widgetPosition = {"x": 320, "y": 240}
        temp_dir = Path("test_runtime")
        temp_dir.mkdir(exist_ok=True)
        original = app.SETTINGS_PATH
        try:
            app.SETTINGS_PATH = temp_dir / "settings.json"
            app.save_settings(settings)
            loaded = app.load_settings()
        finally:
            app.SETTINGS_PATH = original
            settings_file = temp_dir / "settings.json"
            if settings_file.exists():
                settings_file.unlink()
            temp_dir.rmdir()
        self.assertEqual(loaded.widgetPosition["x"], 320)
        self.assertEqual(loaded.presets["25_5"].focusSec, 1500)

    def test_focus_transitions_to_break_and_done(self):
        settings = app.AppSettings(
            presets={
                "25_5": app.PresetConfig(focusSec=1, breakSec=1, bubbleText="Focus 25"),
                "50_10": app.PresetConfig(focusSec=1, breakSec=1, bubbleText="Focus 50"),
            }
        )
        engine = app.PomodoroEngine(settings)
        engine.start_focus(100.0)
        events = engine.tick(101.5)
        self.assertEqual(engine.mode, app.PomodoroMode.SHORT_BREAK)
        self.assertTrue(any(event["event"] == "break_started" for event in events))
        events = engine.tick(103.0)
        self.assertEqual(engine.mode, app.PomodoroMode.DONE)
        self.assertTrue(any(event["event"] == "break_ended" for event in events))


if __name__ == "__main__":
    unittest.main()
