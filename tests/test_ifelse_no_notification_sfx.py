import importlib.util
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "kieu-ifelse-video"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class NotificationSfxTests(unittest.TestCase):
    def setUp(self):
        self.sfx = load("check_sfx", SKILL / "scripts" / "check_sfx.py")

    def shot(self, *names):
        return {"id": "a01", "start": 1.0, "sfx": [{"at": 0.5, "name": n, "gain": -12} for n in names]}

    def test_notification_like_effects_are_rejected(self):
        for name in ("pop", "blip", "counter", "ding", "shimmer", "fly"):
            errors, _ = self.sfx.check([self.shot(name)], 60)
            self.assertEqual(len(errors), 1, name)

    def test_scene_effects_pass(self):
        self.assertEqual(self.sfx.check([self.shot("thud", "whoosh"), {"id": "a02", "start": 3.0}], 60), ([], []))

    def test_dense_effects_only_warn(self):
        errors, warnings = self.sfx.check([self.shot(*["thud"] * 11)], 60)
        self.assertEqual((errors, len(warnings)), ([], 1))

    def test_starter_project_has_no_banned_effect(self):
        shotlist = load("shotlist", SKILL / "assets" / "starter-project" / "story" / "shotlist.py")
        used = {name for _, _, opts in shotlist.L for _, name, _ in opts.get("sfx", [])}
        self.assertFalse(used & set(self.sfx.BANNED))


if __name__ == "__main__":
    unittest.main()
