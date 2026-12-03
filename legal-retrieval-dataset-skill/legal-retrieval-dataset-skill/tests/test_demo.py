import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]


class DatasetDemo(unittest.TestCase):
    def test_verified_repair_and_quarantine(self):
        with TemporaryDirectory() as tmp:
            prefix = Path(tmp) / "demo"
            result = subprocess.run([
                sys.executable,
                ".agents/skills/legal-retrieval-dataset/scripts/build_dataset.py",
                "--input", "examples/documents.jsonl",
                "--library", "examples/source_library.json",
                "--mock-responses", "examples/mock_responses.json",
                "--out", str(prefix), "--emit-rules",
            ], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)

            def rows(kind):
                return [json.loads(line) for line in
                        Path(f"{prefix}.{kind}.jsonl").read_text(encoding="utf-8").splitlines()]

            train, audit, rules = rows("train"), rows("audit"), rows("rules")
            self.assertEqual([row["source_id"] for row in train],
                             ["[SIM-NOTICE-v1]", "[SIM-RECEIPT-v1]"])
            self.assertEqual({row["document_id"] for row in train}, {"fictional-001"})
            self.assertIn("source_not_verified", audit[2]["errors"])
            self.assertTrue(any(row["stage"] == "repair" and row["accepted"] for row in audit))
            self.assertIn("citation_not_in_reasoning", audit[-1]["errors"])
            self.assertEqual(len(rules), 1)
            self.assertEqual(rules[0]["status"], "needs_human_review")


if __name__ == "__main__":
    unittest.main()
