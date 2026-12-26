import json
import py_compile
import tempfile
import unittest
import zipfile
from pathlib import Path

import invariants as inv
import ep_formulas as ep


ROOT = Path(__file__).resolve().parents[1]


class EngineeringInvariantsTests(unittest.TestCase):
    def test_invariant_1_source_files_compile_cleanly(self):
        for fname in ("serve.py", "taskbridge.py", "invariants.py"):
            py_compile.compile(str(ROOT / fname), doraise=True)

    def test_invariant_2_datum_alignment_catches_hallucinated_z(self):
        ok, msg = inv.check_datum_alignment([102.8, 153.2], expected_z_min=0.0, expected_z_max=4.5)
        self.assertFalse(ok)
        self.assertIn("Z-datum out of bounds", msg)

        ok_good, _ = inv.check_datum_alignment([2.7, 2.9, 3.1], expected_z_min=0.0, expected_z_max=4.5)
        self.assertTrue(ok_good)

    def test_invariant_3_aabb_clearance_and_clash(self):
        tray = (0.0, 0.0, 2900.0, 5000.0, 600.0, 3000.0)
        busway_ok = (0.0, 0.0, 3300.0, 5000.0, 600.0, 3450.0)
        busway_clash = (0.0, 0.0, 2950.0, 5000.0, 600.0, 3100.0)
        self.assertAlmostEqual(inv.aabb_clearance_mm(tray, busway_ok), 300.0, places=5)
        self.assertLess(inv.aabb_clearance_mm(tray, busway_clash), 0.0)

    def test_invariant_4_unit_conversions_and_voltage_drop(self):
        self.assertAlmostEqual(inv.convert_unit(27000.0, "mm", "m"), 27.0, places=6)
        self.assertAlmostEqual(inv.convert_unit(10.0, "kip", "kN"), 44.482216, places=4)
        self.assertAlmostEqual(inv.single_phase_voltage_drop_pct(100.0, 50.0, 0.641, 240.0), 2.670833, places=4)

    def test_invariant_5_zip_deliverable_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            zpath = Path(tmp) / "sub.zip"
            with zipfile.ZipFile(zpath, "w") as zf:
                zf.writestr("calc.json", json.dumps({"ok": True}))
            ok, _ = inv.validate_zip_deliverable(str(zpath))
            self.assertTrue(ok)

            empty_z = Path(tmp) / "empty.zip"
            with zipfile.ZipFile(empty_z, "w"):
                pass
            ok_empty, _ = inv.validate_zip_deliverable(str(empty_z))
            self.assertFalse(ok_empty)

    def test_invariant_6_mcp_naming_and_compaction_ceiling(self):
        taken: set[str] = set()
        n1 = inv.sanitize_mcp_tool_name("cad.server", "inspect/bounding:box" * 5, taken)
        taken.add(n1)
        n2 = inv.sanitize_mcp_tool_name("cad.server", "inspect/bounding:box" * 5, taken)
        self.assertLessEqual(len(n1), 64)
        self.assertLessEqual(len(n2), 64)
        self.assertNotEqual(n1, n2)

        msgs = [{"role": "user", "content": "task"}] + [
            {"role": "tool", "tool_call_id": f"id_{i}", "content": "X" * 3000} for i in range(10)
        ]
        comp = inv.compact_tool_messages(msgs, keep_recent=4, keep_chars=500)
        self.assertLess(len(comp[1]["content"]), 600)
        self.assertEqual(len(comp[-1]["content"]), 3000)

    def test_invariant_7_discipline_engineering_formulas(self):
        # Structural/Civil: Terzaghi + 1D OC clay consolidation
        q_ult, q_all = ep.terzaghi_bearing_capacity(c=20.0, gamma=18.0, depth_df=1.5, width_b=2.0, nc=17.69, nq=7.44, ngamma=3.64, shape="square")
        self.assertGreater(q_ult, 600.0)
        self.assertAlmostEqual(q_all, q_ult / 3.0)
        sc_m, sc_mm = ep.consolidation_settlement(h_m=4.0, e0=0.8, cc=0.30, cr=0.06, sigma0=80.0, d_sigma=60.0, sigma_p=100.0)
        self.assertGreater(sc_mm, 100.0)
        ok_eq, _, _ = ep.equilibrium_residual([[0, 0, -100], [0, 0, 100]])
        self.assertTrue(ok_eq)
        # Mechanical: Darcy-Weisbach & NPV
        hf, dp = ep.darcy_weisbach_loss(f=0.02, length_m=100.0, diam_m=0.2, vel_ms=2.0)
        self.assertGreater(dp, 15.0)
        self.assertGreater(ep.npv_lifecycle_cost(100000.0, 5000.0, 10, 0.05), 130000.0)
        # Electrical: 3-phase current & voltage drop
        amps = ep.three_phase_current_a(100.0, 480.0, pf=0.85)
        self.assertAlmostEqual(amps, 141.49, places=1)
        dv = ep.three_phase_voltage_drop_pct(amps, 100.0, 0.3, 0.1, 480.0, pf=0.85)
        self.assertLess(dv, 3.0)


if __name__ == "__main__":
    unittest.main()
