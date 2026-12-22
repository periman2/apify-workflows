import json
import io
import unittest
from contextlib import redirect_stdout, redirect_stderr
from unittest.mock import patch
import preview


class Examples(unittest.TestCase):
    def exercise(self, name, live):
        opts = ["preview.py", name] + (["--live"] if live else [])
        output = io.StringIO()
        with patch("sys.argv", opts), patch.dict("os.environ", APIFY_TOKEN="mock"), \
                patch("urllib.request.urlopen", return_value=io.BytesIO(b'[{"ok":true}]')) as send, \
                redirect_stdout(output), redirect_stderr(io.StringIO()):
            preview.main()
        payload = json.loads((preview.ROOT / "examples" / (name+".json")).read_text())
        if live:
            send.assert_called_once()
            req = send.call_args.args[0]
            self.assertEqual(req.get_header("Authorization"), "Bearer mock")
            self.assertIn("mr_script~"+preview.ACTORS[name]+"/", req.full_url)
            self.assertIn("maxTotalChargeUsd=0.05", req.full_url)
            self.assertNotIn("mock", req.full_url)
            self.assertEqual(json.loads(req.data), payload)
            self.assertEqual(json.loads(output.getvalue()), [{"ok": True}])
        else:
            send.assert_not_called()
            self.assertEqual(json.loads(output.getvalue()), payload)

    def test_examples(self):
        for name in preview.ACTORS:
            for live in (False, True):
                with self.subTest(name=name, live=live):
                    self.exercise(name, live)


if __name__ == "__main__":
    unittest.main()
