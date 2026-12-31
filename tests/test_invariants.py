import json
import math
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

    def test_invariant_8_physical_sanity_and_orthogonal_3d_router(self):
        ok, errs = ep.check_physical_sanity(
            values={"load": 120.0},
            efficiencies={"pump": 0.85},
            positive_dims={"diam": 0.15},
            safety_factors={"bearing": 3.0},
            voltage_drop_pct=2.1,
        )
        self.assertTrue(ok, errs)
        bad, bad_errs = ep.check_physical_sanity(
            values={"x": float("nan")},
            efficiencies={"eta": 1.2},
            positive_dims={"w": -1.0},
            safety_factors={"fs": 0.8},
            voltage_drop_pct=4.5,
        )
        self.assertFalse(bad)
        self.assertEqual(len(bad_errs), 5)

        # Route around a solid column dead-center on Y axis
        col = (2000.0, -500.0, 2500.0, 3000.0, 500.0, 4000.0)
        segs = ep.route_orthogonal_3d(
            start=(0.0, 0.0, 3200.0),
            goal=(5000.0, 0.0, 3200.0),
            obstacles=[col],
            half_width_mm=100.0,
            clearance_mm=50.0,
        )
        self.assertGreaterEqual(len(segs), 3)
        self.assertEqual(segs[0][0], [0.0, 0.0, 3200.0])
        self.assertEqual(segs[-1][1], [5000.0, 0.0, 3200.0])
        for p0, p1 in segs:
            # Verify every routed segment is strictly axis-aligned & clash-free
            diffs = sum(1 for i in range(3) if abs(p0[i] - p1[i]) > 1e-6)
            self.assertEqual(diffs, 1)
            seg_box = (
                min(p0[0], p1[0]) - 100.0, min(p0[1], p1[1]) - 100.0, min(p0[2], p1[2]) - 100.0,
                max(p0[0], p1[0]) + 100.0, max(p0[1], p1[1]) + 100.0, max(p0[2], p1[2]) + 100.0,
            )
            self.assertGreaterEqual(inv.aabb_clearance_mm(seg_box, col), 50.0 - 1e-6)

    def test_invariant_9_output_snipping_and_memo_citation_audit(self):
        long_out = "A" * 2000 + "MIDDLE" + "Z" * 2000
        snipped = inv.snip_tool_output(long_out, head=1500, tail=1500)
        self.assertLess(len(snipped), 3100)
        self.assertIn("SNIPPED", snipped)
        self.assertTrue(snipped.startswith("AAA"))
        self.assertTrue(snipped.endswith("ZZZ"))

        ok_bad, _ = inv.audit_memo_citations("Everything looks acceptable overall.")
        self.assertFalse(ok_bad)
        ok_good, _ = inv.audit_memo_citations("Per Sheet A-101 and ASCE 7, beam deflection is 12.5 mm (< 18 mm).")
        self.assertTrue(ok_good)
        ok_land, _ = inv.audit_memo_citations("Per TM-22-500041 Condition 14 and L-1 Note 6, 4,160 linear feet needs 208 trees.")
        self.assertTrue(ok_land)

        hits = inv.extract_expected_deliverables("Write output to `/filesystem/task/output/submission.zip` and `solution.py`.")
        self.assertIn("output/submission.zip", hits)
        self.assertIn("solution.py", hits)

        with tempfile.TemporaryDirectory() as tmp:
            p_dir = Path(tmp) / "project"
            p_dir.mkdir()
            (p_dir / "criteria.md").write_text("Max voltage drop is 3.0%.", encoding="utf-8")
            (p_dir / "rates.csv").write_text("item,cost\nwire,12.5\n", encoding="utf-8")
            digest = ep.batch_read_project(tmp)
            self.assertIn("criteria.md", digest)
            self.assertIn("Max voltage drop is 3.0%.", digest)
            self.assertIn("rates.csv", digest)

    def test_invariant_10_general_thermo_fluid_truss_and_nodal_solvers(self):
        self.assertAlmostEqual(ep.lmtd_heat_exchanger(20.0, 10.0), 14.42695, places=4)
        ct = ep.cooling_tower_effectiveness(t_hot_in=35.0, t_cold_out=29.0, t_wet_bulb=25.0)
        self.assertAlmostEqual(ct["effectiveness"], 0.6, places=6)
        self.assertGreater(ep.pump_power_kw(0.05, 25.0), 15.0)
        ch = ep.manning_open_channel(area_m2=4.0, wetted_perim_m=6.0, slope=0.001, n=0.013)
        self.assertGreater(ch["flow_m3s"], 5.0)
        self.assertAlmostEqual(ep.broad_crested_weir_flow(1.7, 10.0, 2.0), 17.0 * (2.0 ** 1.5), places=5)
        beam = ep.simply_supported_beam(w_kn_m=12.0, span_m=6.0, e_gpa=200.0, i_mm4=80e6)
        self.assertAlmostEqual(beam["moment_knm"], 54.0, places=5)
        # 2D two-bar symmetric truss: nodes (0,0), (2,0), (1,1); downward load 10 kN at node 2 (DOF 5)
        tr = ep.solve_2d_truss(
            nodes=[(0.0, 0.0), (2.0, 0.0), (1.0, 1.0)],
            elements=[(0, 2, 1e5), (1, 2, 1e5)],
            loads={"5": -10.0},
            fixed_dofs=[0, 1, 2, 3],
        )
        # Exact axial force in each 45-deg member = -10 / (2 * sin(45)) = -7.07107 kN (compression)
        self.assertAlmostEqual(tr["axial_forces"][0], -10.0 / math.sqrt(2.0), places=4)
        self.assertAlmostEqual(tr["axial_forces"][1], -10.0 / math.sqrt(2.0), places=4)
        # DC nodal voltage divider: node 0=GND, node 1 has 1 A source, R(1,2)=10, R(2,0)=10 -> V1=20V, V2=10V
        vs = ep.solve_dc_nodal(3, [(1, 2, 10.0), (2, 0, 10.0)], {"1": 1.0}, ground_node=0)
        self.assertAlmostEqual(vs["1"], 20.0, places=5)
        self.assertAlmostEqual(vs["2"], 10.0, places=5)

    def test_invariant_11_deliverable_extraction_zip_safety_and_json_stubs(self):
        reqs = inv.extract_expected_deliverables(
            "Deliver the final disposition memo to /filesystem/CFDME-2025-041_transient_solve_disposition_revA.pdf "
            "and archive package in `output/submission.zip`."
        )
        self.assertIn("/filesystem/CFDME-2025-041_transient_solve_disposition_revA.pdf", reqs)
        self.assertIn("output/submission.zip", reqs)

        ok_zip, _ = inv.audit_zip_entries_safety(["calc.xlsx", "specs/26_05_73.docx"])
        self.assertTrue(ok_zip)
        bad_zip, _ = inv.audit_zip_entries_safety(["CT_CALC.xlsx", "../constraint_register.csv"])
        self.assertFalse(bad_zip)

        self.assertTrue(inv.is_stub_json_payload({"rigs_mobilised": 0, "pads": {}, "pads_improved": []}))
        self.assertFalse(inv.is_stub_json_payload({"rigs_mobilised": 2, "pads": {"P1": "SPREAD"}}))

    def test_invariant_12_serve_prompt_templates_and_embedded_scripts(self):
        import ast, pathlib, re
        src = (pathlib.Path(__file__).resolve().parents[1] / "serve.py").read_text(encoding="utf-8")
        ast.parse(src)
        for nm in ("PLANNER", "WORKER", "VERIFIER"):
            m = re.search(rf'{nm} = """(.*?)"""', src, re.S)
            self.assertIsNotNone(m, f"Missing {nm}")
            rendered = m.group(1).format(workdir="/app", mcp="")
            self.assertTrue(len(rendered) > 100)
        for sc, rep in (("PREFLIGHT_PY", None), ("POSTFLIGHT_PY", "[]")):
            m = re.search(rf'{sc} = r"""(.*?)"""', src, re.S)
            self.assertIsNotNone(m, f"Missing {sc}")
            code = m.group(1).replace("__EXPECTED_DELIVERABLES__", rep).replace("__TASK_ROOT__", "'/app'") if rep else m.group(1)
            ast.parse(code)

    def test_invariant_13_step_guid_and_placeholder_guards(self):
        pad = "\n" + "\n".join(f"#{i}=IFCDIRECTION((0.,0.,1.));" for i in range(50, 260))
        bad_ifc = (
            "ISO-10303-21;\nDATA;\n"
            "#1=IFCPROJECT('1lXF4C$jXBsAD$f8IpBH0l',$,'C',$,$,$,$,(#10),#5);\n"
            "#12=IFCSITE('id_SITE_BAD',$,'Site',$,$,$,$,$,$,$,$,$,$,$);\n"
            "#100=IFCBUILDING('pset_DH_P1',$,'DH',$,$,$,#999,$,$,$,$,$);\n"
            + pad + "\nENDSEC;\nEND-ISO-10303-21;\n"
        )
        errs = inv.validate_ifc_step_text(bad_ifc)
        self.assertTrue(any("IfcGloballyUniqueId" in e for e in errs))
        self.assertTrue(any("Dangling STEP reference #999" in e for e in errs))

        good_gid = "1lXF4C$jXBsAD$f8IpBH0l"
        good_ifc = (
            "ISO-10303-21;\nDATA;\n"
            f"#1=IFCPROJECT('{good_gid}',$,'C',$,$,$,$,(#10),#5);\n"
            "#5=IFCUNITASSIGNMENT((#2));\n#2=IFCSIUNIT(*,.LENGTHUNIT.,$,.METRE.);\n"
            "#10=IFCGEOMETRICREPRESENTATIONCONTEXT($,'Model',3,1E-5,#9,$);\n"
            "#9=IFCAXIS2PLACEMENT3D(#6,#7,#8);\n#6=IFCCARTESIANPOINT((0.,0.,0.));\n#7=IFCDIRECTION((0.,0.,1.));\n#8=IFCDIRECTION((1.,0.,0.));\n"
            f"#12=IFCSITE('00gV76XNn5wxa7Ft1prHlq',$,'Site',$,$,$,$,$,$,$,$,$,$,$);\n"
            f"#100=IFCBUILDING('20gV76XNn5wxa7Ft1prHlq',$,'DH',$,$,$,#9,$,$,$,$,$);\n"
            + pad + "\nENDSEC;\nEND-ISO-10303-21;\n"
        )
        self.assertEqual(inv.validate_ifc_step_text(good_ifc), [])

        comma_bad_ifc = (
            "ISO-10303-21;\nDATA;\n"
            "#1=IFCSIUNIT,*,.LENGTHUNIT.,$,.METRE.;\n"
            "#11=IFCSITE,jKy6YbGQTfuGAnHYq4kxig,$,'SITE',$,$,$,$,$,$,$,$,$,$;\n"
            "#26=IFCBUILDING,85MhP3B1To2Vrw3pQFNX3w,$,'DH_P1',$,$,$,#25,$,$,$;\n"
            + pad + "\nENDSEC;\nEND-ISO-10303-21;\n"
        )
        comma_errs = inv.validate_ifc_step_text(comma_bad_ifc)
        self.assertTrue(any("Malformed STEP entity" in e for e in comma_errs))

        ph_bad = inv.detect_placeholder_tokens("BP-2,EOR-2-001,R. Ostrander,HIGH,VALID,,Incorporated,TBD,INCORPORATED")
        self.assertEqual(len(ph_bad), 1)
        ph_ok = inv.detect_placeholder_tokens("BP-2,EOR-2-001,R. Ostrander,HIGH,VALID,,Incorporated,S-101; S-102,INCORPORATED")
        self.assertEqual(ph_ok, [])

    def test_invariant_14_bucket_b_triage_reads_late_pdf_notes_and_json(self):
        pages = [f"Intro overview page {i} filler text " * 6 for i in range(1, 9)]
        pages.append("GENERAL NOTES & REVISION REV 2: Emergency spillway crest = 2858.50 ft, Factor of Safety = 3.0.")
        pages.append("Closing cover sheet")
        digest = ep.summarize_pdf_pages(pages, max_chars=1400)
        self.assertIn("[P1]", digest)
        self.assertIn("[P9]", digest)
        self.assertIn("2858.50 ft", digest)

        with tempfile.TemporaryDirectory() as tmp:
            p_dir = Path(tmp) / "specs"
            p_dir.mkdir()
            (p_dir / "design_limits.json").write_text('{"max_drift_mm": 12.5, "seismic_cat": "III"}', encoding="utf-8")
            out = ep.batch_read_project(tmp)
            self.assertIn("design_limits.json", out)
            self.assertIn("12.5", out)

    def test_invariant_15_serve_pareto_bounds_and_postflight_doc_audit(self):
        import pathlib, re
        src = (pathlib.Path(__file__).resolve().parents[1] / "serve.py").read_text(encoding="utf-8")
        self.assertIn("MAX_WORK_TURNS = 140", src)
        self.assertIn("max_turn_tokens=16384", src)
        self.assertIn("max_turn_tokens=6144", src)
        self.assertIn("def _audit_doc_text(", src)
        self.assertIn("Removed stray scratch helper from deliverables dir", src)
        m = re.search(r'POSTFLIGHT_PY = r"""(.*?)"""', src, re.S)
        self.assertIsNotNone(m)
        self.assertIn("_audit_doc_text(ptxt", m.group(1))
        self.assertIn("_audit_doc_text(txt_body", m.group(1))
        self.assertIn("HARD STOP (Turn >= 22", src)
        self.assertIn("mcp_calls_count == 0", src)
        self.assertIn("NO H/2 EXTRUSION OR SYNTAX BUGS", src)

    def test_invariant_16_postflight_ifc_z_excel_and_guide_spec_guards(self):
        import ast, pathlib, re
        src = (pathlib.Path(__file__).resolve().parents[1] / "serve.py").read_text(encoding="utf-8")
        m = re.search(r'POSTFLIGHT_PY = r"""(.*?)"""', src, re.S)
        self.assertIsNotNone(m)
        pf = m.group(1)
        ast.parse(pf.replace("__EXPECTED_DELIVERABLES__", "[]").replace("__TASK_ROOT__", "'/app'"))
        self.assertIn("IFC H/2 extrusion Z-offset bug", pf)
        self.assertIn("Empty Excel sheet(s)", pf)
        self.assertIn("Empty required list", pf)
        self.assertIn("TASK_ROOT = __TASK_ROOT__", pf)
        src = (pathlib.Path(__file__).resolve().parents[1] / "serve.py").read_text(encoding="utf-8")
        self.assertIn("_NIM_FALLBACKS", src)
        self.assertIn("openai.NotFoundError", src)
        self.assertIn('"multimodal"', src)
        self.assertIn("WaterBalance unit bug", pf)
        self.assertIn("Excel column-shift mismatch", pf)
        self.assertIn("Missing template JSON key", pf)
        self.assertIn("Spec DOCX written from scratch", pf)
        self.assertIn("have total_pier_lf == 0", pf)
        self.assertIn('kwargs["reasoning_effort"] = "low"', src)
        self.assertIn("sc in (500, 502, 503, 504)", src)
        self.assertIn("_RetryableResponseError", src)
        self.assertIn("openai.APIError", src)

    def test_invariant_17_postflight_zip_member_deliverables_and_deep_verifier(self):
        import pathlib, re
        src = (pathlib.Path(__file__).resolve().parents[1] / "serve.py").read_text(encoding="utf-8")
        self.assertIn("MAX_VERIFY_TURNS = 6", src)
        self.assertIn("READ THE ACTUAL DELIVERABLE FIRST", src)
        m = re.search(r'POSTFLIGHT_PY = r"""(.*?)"""', src, re.S)
        self.assertIsNotNone(m)
        pf = m.group(1)
        self.assertIn("Deliverable present in ZIP", pf)
        # Official UFGS English phrase "to be determined" must not false-positive trigger placeholder blocker
        self.assertEqual(inv.detect_placeholder_tokens("Coordinate training requirements to be determined by owner."), [])
        self.assertEqual(len(inv.detect_placeholder_tokens("Value: TBD")), 1)
        # Prefix-cache preservation: no unconditional per-turn compact_history(messages, keep_recent=6)
        self.assertNotIn("compact_history(messages, keep_recent=6)", src)
        self.assertIn('"110000"', src)

    def test_invariant_18_unevaluated_xlsx_formulas_and_edit_rerun_unblocked(self):
        import io, pathlib
        # Build minimal in-memory XLSX with 1 un-evaluated formula and 1 evaluated formula
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr(
                "xl/worksheets/sheet1.xml",
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'
                '<row r="1">'
                '<c r="A1"><f>SUM(B1:B5)</f></c>'
                '<c r="A2"><f>SUM(C1:C5)</f><v>42.5</v></c>'
                '</row></sheetData></worksheet>',
            )
        miss_n, samples = inv.count_unevaluated_xlsx_formulas(buf.getvalue())
        self.assertEqual(miss_n, 1)
        self.assertIn("sheet1.xml:A1=SUM(B1:B5)", samples[0])

        src = (pathlib.Path(__file__).resolve().parents[1] / "serve.py").read_text(encoding="utf-8")
        self.assertIn("count_unevaluated_xlsx_formulas", src)
        self.assertIn("is_mutating_bash", src)
        self.assertIn("SCALED:/tmp/_scaled_img.png", src)


if __name__ == "__main__":
    unittest.main()
