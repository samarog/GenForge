"""Generate GenForge evolution charts from previously exported JSON results.

This module reads experiment data; it does not run battles or change the
existing genetic algorithm. Each figure is saved as a separate PNG file.
"""

import json
from pathlib import Path

# Use a non-interactive backend so charts can be generated without opening
# windows, including in automated tests and headless environments.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# Required keys correspond to the generation records exported by GenForge.
REQUIRED_FIELDS = (
    "generation",
    "best_fitness",
    "average_fitness",
    "unique_genotypes",
    "population_size",
    "best_genotype",
)
ATTRIBUTE_NAMES = ("HP", "Attack", "Defense", "Speed")


def load_generations(json_path: str | Path) -> list[dict]:
    """Read and validate the generation records from a GenForge JSON file.

    Args:
        json_path: Path to a file produced by results_exporter.py.

    Returns:
        Generation records in their original order.

    Raises:
        FileNotFoundError: If the input file does not exist.
        ValueError: If the JSON is malformed or its structure is incomplete.
    """

    # pathlib.Path supports both absolute and relative paths on Windows.
    source = Path(json_path)

    # Opening the input once avoids unnecessary repeated disk reads.
    with source.open("r", encoding="utf-8") as file:
        try:
            document = json.load(file)
        except json.JSONDecodeError as error:
            raise ValueError("The experiment file does not contain valid JSON.") from error

    # Validate the minimum structure expected by the visualizer.
    if not isinstance(document, dict):
        raise ValueError("The experiment must be a JSON object.")

    generations = document.get("generations")
    if not isinstance(generations, list) or not generations:
        raise ValueError("The experiment must contain a non-empty generations list.")

    for index, record in enumerate(generations):
        if not isinstance(record, dict):
            raise ValueError(f"Generation record {index} must be an object.")

        missing = [field for field in REQUIRED_FIELDS if field not in record]
        if missing:
            raise ValueError(
                f"Generation record {index} is missing: {', '.join(missing)}"
            )

        # Attribute graphs require exactly four values, in the order used
        # throughout the genetic algorithm: HP, attack, defense, speed.
        genes = record["best_genotype"]
        if not isinstance(genes, list) or len(genes) != 4:
            raise ValueError(f"Generation record {index} needs four genes.")

    return generations


def plot_fitness(generations: list[dict], output_path: str | Path) -> Path:
    """Plot the best and average fitness of every evaluated generation."""

    # Keep one data point per generation rather than using aggregates.
    generation_numbers = [item["generation"] for item in generations]
    best = [item["best_fitness"] for item in generations]
    average = [item["average_fitness"] for item in generations]

    figure, axis = plt.subplots(figsize=(10, 5.5))
    try:
        axis.plot(generation_numbers, best, label="Best fitness", linewidth=2)
        axis.plot(generation_numbers, average, label="Average fitness", linewidth=2)
        axis.set(
            title="GenForge - Fitness evolution",
            xlabel="Generation",
            ylabel="Fitness",
            ylim=(0, 1.05),
        )
        axis.grid(True, alpha=0.25)
        axis.legend()
        figure.tight_layout()
        destination = Path(output_path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(destination, dpi=160)
        return destination
    finally:
        # Release figure resources even if saving the image fails.
        plt.close(figure)


def plot_diversity(generations: list[dict], output_path: str | Path) -> Path:
    """Plot the count of distinct genotypes in each generation."""

    generation_numbers = [item["generation"] for item in generations]
    distinct = [item["unique_genotypes"] for item in generations]
    population_max = max(item["population_size"] for item in generations)

    figure, axis = plt.subplots(figsize=(10, 5.5))
    try:
        axis.plot(generation_numbers, distinct, marker=".", linewidth=1.6)
        axis.set(
            title="GenForge - Genetic diversity",
            xlabel="Generation",
            ylabel="Distinct genotypes",
            ylim=(0, population_max + 1),
        )
        axis.grid(True, alpha=0.25)
        figure.tight_layout()
        destination = Path(output_path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(destination, dpi=160)
        return destination
    finally:
        plt.close(figure)


def plot_attributes(generations: list[dict], output_path: str | Path) -> Path:
    """Plot how the four attributes of each generation's best hero evolve."""

    generation_numbers = [item["generation"] for item in generations]

    figure, axis = plt.subplots(figsize=(10, 5.5))
    try:
        # Each genotype contains HP, attack, defense and speed, in that order.
        for attribute_index, name in enumerate(ATTRIBUTE_NAMES):
            values = [item["best_genotype"][attribute_index] for item in generations]
            axis.plot(generation_numbers, values, label=name, linewidth=1.8)

        axis.set(
            title="GenForge - Best genotype attributes",
            xlabel="Generation",
            ylabel="Attribute points",
        )
        axis.grid(True, alpha=0.25)
        axis.legend()
        figure.tight_layout()
        destination = Path(output_path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(destination, dpi=160)
        return destination
    finally:
        plt.close(figure)


def generate_charts(
    json_path: str | Path = "results/genforge_experiment.json",
    output_dir: str | Path = "results/charts",
) -> dict[str, Path]:
    """Generate three separate PNG charts without modifying the source JSON.

    Args:
        json_path: Existing GenForge experiment JSON file.
        output_dir: Directory where the PNG charts should be saved.

    Returns:
        A dictionary mapping each chart type to its output path.
    """

    generations = load_generations(json_path)
    directory = Path(output_dir)

    # Create all requested charts from the same validated dataset.
    return {
        "fitness": plot_fitness(generations, directory / "fitness_evolution.png"),
        "diversity": plot_diversity(generations, directory / "genetic_diversity.png"),
        "attributes": plot_attributes(generations, directory / "best_attributes.png"),
    }


if __name__ == "__main__":
    # Running this file directly generates charts from the default JSON path.
    # It does not execute genetic_algorithm.py or overwrite the JSON file.
    created = generate_charts()
    for name, path in created.items():
        print(f"{name.title()} chart saved to: {path}")
