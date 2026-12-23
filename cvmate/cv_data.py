import importlib

from cvmate.chunks import from_strings


def load_cv():
    try:
        module = importlib.import_module("data.my_cv")
    except ModuleNotFoundError:
        module = importlib.import_module("data.sample_cv")
        print("Using the sample CV. Create data/my_cv.py to use your own CV.")
    return from_strings(module.CHUNKS), module.MOTIVATION
