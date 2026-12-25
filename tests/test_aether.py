"""Headless tests for aether.zyngui.lv2."""

import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "aether.zyngui.lv2"
ZYNTHIAN_UI_DIR = Path(os.environ.get("ZYNTHIAN_UI_DIR", str(ROOT.parent / "zynthian-ui")))
WIDGET_CHECK_PATH = Path("/home/demetry/.gemini/config/skills/zynthian-lv2-plugin/scripts/widget_check.py")
SAMPLE_SYMS = ['mix', 'dry_level', 'predelay_level', 'early_level', 'late_level', 'interpolate', 'width', 'predelay', 'early_low_cut_enabled', 'early_low_cut_cutoff', 'early_high_cut_enabled', 'early_high_cut_cutoff', 'early_taps', 'early_tap_length', 'early_tap_mix', 'early_tap_decay', 'early_diffusion_stages', 'early_diffusion_delay', 'early_diffusion_mod_depth', 'early_diffusion_mod_rate', 'early_diffusion_feedback', 'late_order', 'late_delay_lines', 'late_Delay']


def _load():
    spec_t = importlib.util.spec_from_file_location("zynthian_ui_test_touch", ZYNTHIAN_UI_DIR / "tests" / "test_widget_touch.py")
    tmod = importlib.util.module_from_spec(spec_t)
    spec_t.loader.exec_module(tmod)
    touch_mod = tmod._install_fake_tk_and_base()
    spec_w = importlib.util.spec_from_file_location("zynthian_widget_aether", BUNDLE / "zynthian_widget_aether.py")
    wmod = importlib.util.module_from_spec(spec_w)
    spec_w.loader.exec_module(wmod)
    return tmod, touch_mod, wmod


class WidgetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmod, cls.touch_mod, cls.wmod = _load()

    def test_lifecycle_navigation_and_idle_redraw(self):
        cls = self.wmod.zynthian_widget_aether
        self.assertTrue(issubclass(cls, self.touch_mod.ZynthianTouchWidget))
        self.assertEqual(cls.short_bold_cuias, ("arrow_up", "arrow_down"))
        cdict = {s: self.tmod.FakeZCtrl(s, value=0.5) for s in SAMPLE_SYMS}
        raw = {f"Raw {i//4+1}": list(cdict.values())[i:i+4] for i in range(0, len(cdict), 4)}
        proc = self.tmod.FakeProcessor(cdict, raw)
        ctrl = self.tmod.FakeControlView(proc)
        w = cls(ctrl)
        w.width, w.height = 640, 400
        w.set_processor(proc)
        w.show()
        w.redraw()
        before = len(w.widget_canvas.items)
        w.redraw()
        self.assertEqual(len(w.widget_canvas.items), before)
        self.assertFalse(w.cuia_arrow_left())
        self.assertFalse(w.cuia_arrow_right())
        w.hide()
        self.assertTrue(proc.ctrl_screens_dict)

    def test_widget_check(self):
        if not WIDGET_CHECK_PATH.is_file():
            self.skipTest("widget_check.py not found")
        res = subprocess.run(
            [sys.executable, str(WIDGET_CHECK_PATH), str(BUNDLE / "zynthian_widget_aether.py"),
             "--fixture", str(ROOT / "tests" / "widget_check_touch_fixture.py")],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(res.returncode, 0, msg=res.stdout + "\n" + res.stderr)


if __name__ == "__main__":
    unittest.main()
