# ============================================================
# GenForge - JSON Results Exporter Unit Tests
#
# Purpose:
# Unit tests for exporting GenForge experiment results to JSON.
# ============================================================

import json
import tempfile
import unittest
from pathlib import Path

from genforge.results_exporter import export_results


class TestResultsExporter(unittest.TestCase):
    """Verify that exported JSON files preserve the supplied experiment data."""

    # Creates an isolated temporary directory for each test.
    def setUp(self):
        """Create an isolated temporary directory for each test."""

        # Keep test output away from the project's real results directory.
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.directory = Path(temporary_directory.name)

    # Verifies that exported results produce a valid JSON file.
    def test_export_creates_valid_json(self):
        """Export a generation record and read it back without data loss."""

        # Use a small, deterministic example rather than running a battle.
        parameters = {"population_size": 30, "generations": 50}
        generations = [
            {
                "generation": 0,
                "best_genotype": [75, 60, 40, 25],
                "best_fitness": 0.75,
                "average_fitness": 0.63,
                "unique_genotypes": 30,
            }
        ]
        output_path = self.directory / "experiment.json"

        saved_path = export_results(generations, parameters, output_path)

        # Check the returned path and compare the parsed JSON to the inputs.
        self.assertEqual(saved_path, output_path)
        self.assertTrue(output_path.is_file())
        with output_path.open("r", encoding="utf-8") as file:
            data = json.load(file)
        self.assertEqual(data["project"], "GenForge")
        self.assertEqual(data["parameters"], parameters)
        self.assertEqual(data["generations"], generations)

    # Ensures that missing output directories are created automatically.
    def test_export_creates_missing_directories(self):
        """Create nested output directories automatically when needed."""

        output_path = self.directory / "nested" / "results" / "run.json"
        export_results([], {}, output_path)

        self.assertTrue(output_path.is_file())

    # Verifies that Unicode characters are preserved in exported JSON.
    def test_export_preserves_unicode(self):
        """Preserve accented characters when writing UTF-8 JSON files."""

        output_path = self.directory / "unicode.json"
        generations = [{"generation": 0, "best_hero": "Herói Épico"}]

        export_results(generations, {}, output_path)
        with output_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        self.assertEqual(data["generations"][0]["best_hero"], "Herói Épico")

    # Ensures that empty experiment results can be exported correctly.
    def test_export_supports_empty_results(self):
        """Store an empty generation list without producing invalid JSON."""

        output_path = self.directory / "empty.json"
        export_results([], {"population_size": 30}, output_path)

        with output_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        self.assertEqual(data["generations"], [])


if __name__ == "__main__":
    # Allow this file to be executed directly as well as by test discovery.
    unittest.main()
