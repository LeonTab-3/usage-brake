import json, os, pathlib, shutil, subprocess, sys, tempfile, unittest

SCRIPT = pathlib.Path(__file__).resolve().parent.parent / "scripts" / "guard.py"


def run(payload, env=None):
    return subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(payload), text=True,
                          capture_output=True, env={**os.environ, **(env or {})})


class GuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)

    def call(self, tool="Agent", event="PreToolUse", **args):
        return run({"hook_event_name": event, "tool_name": tool, "session_id": "s", "tool_input": args},
                   env={"CLAUDE_PLUGIN_DATA": self.tmp}).stdout

    def test_agent_cap_and_reset(self):
        for _ in range(3):
            self.assertEqual(self.call(), "")
        self.assertIn('"deny"', self.call())
        self.call(event="UserPromptSubmit")
        self.assertEqual(self.call(), "")

    def test_generated_file(self):
        f = pathlib.Path(self.tmp, "package-lock.json"); f.write_text("{}")
        self.assertIn('"deny"', self.call("Read", file_path=str(f)))
        self.assertEqual(self.call("Read", file_path=str(f), limit=20), "")


if __name__ == "__main__":
    unittest.main()
