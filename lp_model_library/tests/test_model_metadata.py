import importlib
import pkgutil

import lp_model_library.data.model_inputs as model_inputs
from lp_model_library.data.model_inputs.common import REQUIRED_MODEL_KEYS, SOURCE_URL


def _model_modules():
    for module_info in pkgutil.iter_modules(model_inputs.__path__):
        if module_info.name.startswith("model_"):
            yield importlib.import_module(f"{model_inputs.__name__}.{module_info.name}")


def _model_and_variants(model):
    yield model
    for variant in model.get("variants", {}).values():
        yield variant


def test_every_model_file_exposes_build_model():
    modules = list(_model_modules())
    assert len(modules) == 29
    for module in modules:
        assert hasattr(module, "build_model")
        assert callable(module.build_model)


def test_model_metadata_required_keys_and_status():
    for module in _model_modules():
        model = module.build_model()
        for item in _model_and_variants(model):
            assert REQUIRED_MODEL_KEYS <= set(item)
            assert item["model_id"] not in (None, "")
            assert item["name"]
            assert item["source"]["url"] == SOURCE_URL
            assert item["data_status"] in {"complete", "partial"}
            if item["data_status"] == "partial":
                assert item["missing_data"]

