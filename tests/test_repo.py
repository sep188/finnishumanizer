import importlib.util
import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def run(*args):
    return subprocess.run([sys.executable, "-I", "scripts/tarkista.py", *args],
                          cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout


class Repo(unittest.TestCase):
    def test_selftest(self):
        self.assertIn("selftest ok", run("--selftest"))

    def test_windows_code_page(self):
        env = dict(os.environ, PYTHONIOENCODING="cp1252", PYTHONDONTWRITEBYTECODE="1")
        for args in (["tarkista.py", "-"], ["analyysi.py", "-", "--ilman"], ["analyysi.py", "--ohje", "27"], ["runko.py", "170"], ["profiili.py", "yleinen"]):
            r = subprocess.run([sys.executable, f"scripts/{args[0]}", *args[1:]], cwd=ROOT, env=env, input=read("examples/before.md"),
                               capture_output=True, encoding="utf-8")
            self.assertEqual(r.returncode, 0, (args, r.stderr))
        self.assertIn("ä", run("examples/before.md"))

    def test_version_matches_everywhere(self):
        version = json.loads(read(".claude-plugin/plugin.json"))["version"]
        self.assertIn(f"  version: {version}\n", read("SKILL.md"))
        self.assertEqual(version, re.search(r"^## \[(\d+\.\d+\.\d+)\]", read("CHANGELOG.md"), re.M)[1])
        self.assertIn(f"version-{version}-", read("README.md"))
        self.assertEqual(json.loads(read(".claude-plugin/marketplace.json"))["plugins"][0]["name"], "finnishumanizer")

    def test_pattern_count(self):
        care = re.findall(r"^### (\d+)\. ", read("references/kielenhuolto.md"), re.M)
        numbers = sorted(int(n) for n in re.findall(r"^### (\d+)\. ", read("references/patterns.md") + "\n" + read("references/rakenne.md"), re.M) + care)
        self.assertIn("KIELENHUOLTO = {" + ", ".join(f'"{n}"' for n in care) + "}", read("scripts/tarkista.py"))
        self.assertEqual(numbers, list(range(1, len(numbers) + 1)))
        self.assertIn(f"{len(numbers)} kaavaa", read("SKILL.md"))
        self.assertIn(f"{len(numbers)} patterns", read("README.md"))

    def test_local_links(self):
        for md in ROOT.rglob("*.md"):
            for target in re.findall(r"\]\((?!https?:|#|mailto:)([^)#\s]+)|(?:src|href)=\"(?!https?:|#)([^\"#]+)\"", md.read_text(encoding="utf-8")):
                target = "".join(target)
                if not target.startswith("../../"):
                    self.assertTrue((md.parent / target).exists(), f"{md.name}: {target}")

    def test_readme_output_is_real(self):
        readme = read("README.md")
        self.assertIn(run("examples/before.md").strip(), readme)
        self.assertIn(run("--vertaa", "examples/after.md", "examples/error.md").strip(), readme)

    def test_results_are_up_to_date(self):
        spec = importlib.util.spec_from_file_location("report", ROOT / "benchmark/report.py")
        report = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(report)
        results = read("benchmark/RESULTS.md")
        self.assertEqual(report.report(), results)
        section = read("README.md").split("### Blind test of human-likeness\n")[1].split("## How it works\n")[0]
        rows = [r for r in re.findall(r"^\|.*\|$", section, re.M) if "---" not in r]
        self.assertGreater(len(rows), 5)
        for figure in rows + re.findall(r"\*\*\d+/\d+ \(\d+%\)\*\*", section):
            self.assertIn(figure, results)
        self.assertIn(report.blind_headline(report.verdicts()), section)
        for line in report.detectors(report.data()):
            self.assertIn(line, section)

    def test_example_texts_are_quoted_exactly(self):
        for source, target in (("examples/after.md", "references/patterns.md"), ("examples/remote-work-ai.txt", "README.md"),
                               ("benchmark/rewrite/remote-work_edited.txt", "README.md")):
            for paragraph in read(source).split("\n"):
                self.assertIn(f"> {paragraph}".strip(), read(target), source)


if __name__ == "__main__":
    unittest.main()
