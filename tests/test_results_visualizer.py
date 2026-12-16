# ============================================================
# GenForge - JSON Results Visualizer Unit Tests
#
# Purpose:
# Unit tests for the GenForge JSON results visualizer.
# ============================================================

import json
import tempfile
import unittest
from pathlib import Path

from genforge.results_exporter import export_results
from genforge.results_visualizer import generate_charts, load_generations


class TestResultsVisualizer(unittest.TestCase):
    """Verify JSON validation and generation of individual PNG charts."""

    # Creates temporary experiment data and isolated output directories.
    def setUp(self):
        """Create a temporary experiment and keep generated files isolated."""

        # unittest automatically cleans up the temporary folder after a test.
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.directory = Path(temporary_directory.name)
        self.json_path = self.directory / "experiment.json"
        self.charts_dir = self.directory / "charts"

        # Three small, deterministic records use the exporter's real schema.
        self.generations = [
            {
                "generation": generation,
                "best_fitness": best,
                "average_fitness": average,
                "unique_genotypes": unique,
                "population_size": 30,
                "best_genotype": genes,
            }
            for generation, best, average, unique, genes in [
                (0, 0.60, 0.30, 30, [100, 30, 30, 40]),
                (1, 0.70, 0.50, 28, [90, 40, 30, 40]),
                (2, 0.75, 0.55, 25, [80, 50, 30, 40]),
            ]
        ]
        export_results(self.generations, {"population_size": 30}, self.json_path)

    # Verifies that JSON generation data is loaded without modification.
    def test_load_generations_preserves_data(self):
        """Read the same generation records that were written to JSON."""

        # Deserialization must not alter generation order or metric values.
        self.assertEqual(load_generations(self.json_path), self.generations)

    # Ensures that three nonempty PNG charts are generated.
    def test_generate_charts_creates_three_png_files(self):
        """Create one nonempty PNG image for each requested metric."""

        created = generate_charts(self.json_path, self.charts_dir)

        # Verify the exact set of charts, not just the number of files.
        self.assertEqual(set(created), {"fitness", "diversity", "attributes"})
        for output_path in created.values():
            with self.subTest(path=str(output_path)):
                self.assertTrue(output_path.is_file())
                self.assertGreater(output_path.stat().st_size, 100)
                self.assertEqual(output_path.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")

    # Verifies that chart generation does not modify the source JSON.
    def test_generate_charts_does_not_change_json(self):
        """Keep experiment results unchanged after generating all charts."""

        # Plotting must be a read-only operation with respect to the input.
        original = self.json_path.read_bytes()
        generate_charts(self.json_path, self.charts_dir)
        self.assertEqual(self.json_path.read_bytes(), original)

    # Ensures that a missing JSON file raises FileNotFoundError.
    def test_missing_json_raises_file_not_found(self):
        """Report a missing experiment file instead of creating fake data."""

        with self.assertRaises(FileNotFoundError):
            generate_charts(self.directory / "missing.json", self.charts_dir)

    # Rejects experiments containing no generation data.
    def test_empty_generation_list_is_rejected(self):
        """Reject experiments with no points available for plotting."""

        export_results([], {}, self.json_path)
        with self.assertRaisesRegex(ValueError, "non-empty generations"):
            generate_charts(self.json_path, self.charts_dir)

    # Rejects generation records with missing required metrics.
    def test_missing_metric_is_rejected(self):
        """Explain why a generation record without required metrics is invalid."""

        # Remove one field to simulate an incomplete experiment export.
        incomplete = [dict(self.generations[0])]
        incomplete[0].pop("best_fitness")
        export_results(incomplete, {}, self.json_path)
        with self.assertRaisesRegex(ValueError, "best_fitness"):
            generate_charts(self.json_path, self.charts_dir)

    # Ensures that malformed JSON raises ValueError.
    def test_invalid_json_is_rejected(self):
        """Reject malformed JSON with a clear ValueError."""

        self.json_path.write_text("{broken json", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "valid JSON"):
            generate_charts(self.json_path, self.charts_dir)


if __name__ == "__main__":
    # Support both direct execution and unittest discovery.
    unittest.main()
