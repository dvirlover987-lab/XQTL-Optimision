"""Non-destructive smoke tests for XQTL Optimision; safe to run off Windows."""
import ast
import os
import unittest
from pathlib import Path
import main

ROOT = Path(__file__).resolve().parent

class XQTLSmokeTests(unittest.TestCase):
    def test_main_module_parses(self):
        ast.parse((ROOT / "main.py").read_text(encoding="utf-8"))

    def test_app_identity(self):
        self.assertEqual(main.APP_NAME, "XQTL OPTIMISION")

    def test_mascot_assets_exist(self):
        self.assertTrue((ROOT / "assets" / "xqtl_bear.png").is_file())
        self.assertTrue((ROOT / "assets" / "xqtl.ico").is_file())

    def test_windows_commands_are_blocked_off_windows(self):
        if os.name != "nt":
            self.assertIn("Windows 10/11 only", main.run_ps("Get-ComputerInfo"))

    def test_registry_change_refuses_non_windows(self):
        if os.name != "nt":
            class Dummy: pass
            with self.assertRaisesRegex(RuntimeError, "Windows only"):
                main.UtilityApp.set_reg_dword_reversible(Dummy(), r"Software\\Test", "Value", 1)

    def test_recovery_logic_retains_failed_items_in_source(self):
        source = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertIn("Failed recovery items remain backed up", source)
        self.assertIn('"registry":failed', source)

    def test_no_destructive_cleanup_or_security_disabling(self):
        source = (ROOT / "main.py").read_text(encoding="utf-8").lower()
        self.assertIn("deletion is disabled", source)
        self.assertNotIn("shutil.rmtree(", source)
        self.assertNotIn("os.remove(", source)
        self.assertNotIn("disable-mppreference", source)
        self.assertNotIn("set-netfirewallprofile", source)
        self.assertNotIn("disable-netfirewallrule", source)

    def test_build_script_bundles_mascot_and_runs_tests(self):
        script = (ROOT / "BUILD-WINDOWS.ps1").read_text(encoding="utf-8")
        self.assertIn("unittest", script)
        self.assertIn("xqtl_bear.png;assets", script)
        self.assertIn("--onefile", script)

if __name__ == "__main__":
    unittest.main(verbosity=2)
