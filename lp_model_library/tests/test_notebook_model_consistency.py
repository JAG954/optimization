import ast
import importlib
from pathlib import Path

import nbformat


REPO_ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK_DIR = REPO_ROOT / "lp_model_library" / "notebooks"
MODEL_URLS = {
    15: "https://sites.math.washington.edu/~burke/crs/407/models/m15r.html",
}


def _extract_notebook_metadata(path):
    notebook = nbformat.read(path, as_version=4)
    assert len(notebook.cells) == 9
    assert notebook.cells[0].cell_type == "markdown"
    assert notebook.cells[0].source.startswith("# Model ")
    assert notebook.cells[1].cell_type == "markdown"
    assert notebook.cells[1].source.startswith("## Source")
    assert notebook.cells[2].cell_type == "markdown"
    assert notebook.cells[2].source.startswith("## Original Problem Statement")
    assert notebook.cells[3].cell_type == "markdown"
    assert notebook.cells[3].source.startswith("## Algebraic Formulation")
    assert notebook.cells[4].cell_type == "markdown"
    assert notebook.cells[4].source.startswith("## Model Classification")

    metadata_cell = notebook.cells[6]
    tree = ast.parse(metadata_cell.source)
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "notebook_model_metadata":
                    return ast.literal_eval(node.value)
    raise AssertionError(f"notebook_model_metadata not found in {path}")


def _row_names(model):
    return [row["name"] for row in model["constraints"]]


def test_notebook_metadata_matches_python_builders():
    notebook_paths = sorted(NOTEBOOK_DIR.glob("model_*.ipynb"))
    assert len(notebook_paths) == 29

    for path in notebook_paths:
        metadata = _extract_notebook_metadata(path)
        expected_url = MODEL_URLS.get(
            metadata["model_number"],
            f"https://sites.math.washington.edu/~burke/crs/407/models/m{metadata['model_number']}.html",
        )
        assert metadata["source_tag"] == "UW-M407"
        assert metadata["source_url"] == expected_url

        module = importlib.import_module(metadata["builder_module"])
        model = module.build_model()

        assert metadata["builder_module"].endswith(path.stem)
        assert metadata["model_id"] == model["model_id"]
        assert metadata["model_title"] == model["name"]
        assert metadata["variable_names"] == model["variables"]
        assert metadata["constraint_names"] == _row_names(model)
        assert metadata["objective_sense"] == model["objective"]["sense"]
        assert metadata["data_status"] == model["data_status"]

        if model.get("variants"):
            assert set(metadata["variants"]) == set(model["variants"])
            for variant_name, variant in model["variants"].items():
                variant_metadata = metadata["variants"][variant_name]
                assert variant_metadata["model_id"] == variant["model_id"]
                assert variant_metadata["model_title"] == variant["name"]
                assert variant_metadata["variable_names"] == variant["variables"]
                assert variant_metadata["constraint_names"] == _row_names(variant)
                assert variant_metadata["objective_sense"] == variant["objective"]["sense"]
                assert variant_metadata["data_status"] == variant["data_status"]
