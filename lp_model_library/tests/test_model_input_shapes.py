import importlib
import numbers
import pkgutil

import lp_model_library.data.model_inputs as model_inputs
from lp_model_library.data.model_inputs.common import ALLOWED_SENSES


def _model_modules():
    for module_info in pkgutil.iter_modules(model_inputs.__path__):
        if module_info.name.startswith("model_"):
            yield importlib.import_module(f"{model_inputs.__name__}.{module_info.name}")


def _runnable_or_structural_models(model):
    if model.get("variants"):
        yield from model["variants"].values()
    else:
        yield model


def test_model_input_shapes_are_schema_valid():
    for module in _model_modules():
        model = module.build_model()
        for item in _runnable_or_structural_models(model):
            variables = set(item["variables"])
            objective = item["objective"]

            assert objective["sense"] in {"min", "max", None}
            assert isinstance(objective["coefficients"], dict)
            assert isinstance(objective["constant"], numbers.Real)

            for variable in objective["coefficients"]:
                assert variable in variables

            assert set(item["bounds"]) == variables
            for bound in item["bounds"].values():
                assert "lb" in bound
                assert "ub" in bound

            for constraint in item["constraints"]:
                assert {"name", "coefficients", "sense", "rhs"} <= set(constraint)
                assert constraint["name"]
                assert constraint["sense"] in ALLOWED_SENSES
                assert isinstance(constraint["coefficients"], dict)
                assert isinstance(constraint["rhs"], numbers.Real)
                for variable in constraint["coefficients"]:
                    assert variable in variables

            if item["data_status"] == "partial":
                assert item["missing_data"]
