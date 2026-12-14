"""Export GenForge experiment data to a structured JSON file."""

import json
from pathlib import Path

DEFAULT_JSON_PATH = Path("runs/genforge_experiment.json")


def export_results(
    generations: list[dict],
    parameters: dict,
    output_path: str | Path = DEFAULT_JSON_PATH,
) -> Path:
    """Save experiment settings and per-generation statistics as JSON.

    Args:
        generations: One dictionary of recorded statistics per generation.
        parameters: Configuration used in the experiment.
        output_path: Location of the JSON file to create or overwrite.

    Returns:
        The path of the saved JSON file.

    The exporter only writes the supplied data; it does not calculate
    fitness or modify the genetic algorithm's results.
    """

    # Accept both string paths and pathlib.Path objects.
    destination = Path(output_path)

    # Create the output directory if it does not exist yet.
    destination.parent.mkdir(parents=True, exist_ok=True)

    # Keep configuration and results together for later analysis.
    document = {
        "project": "GenForge",
        "parameters": parameters,
        "generations": generations,
    }

    # Use UTF-8 to preserve character names and indentation for readability.
    with destination.open("w", encoding="utf-8") as file:
        json.dump(document, file, ensure_ascii=False, indent=2)
        file.write("\n")

    # Return the output path so callers can display or reuse it.
    return destination
