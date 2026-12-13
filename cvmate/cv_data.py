import importlib


def load_cv():
    try:
        module = importlib.import_module("data.my_cv")
    except ModuleNotFoundError:
        module = importlib.import_module("data.sample_cv")
        print("Using the sample CV. Create data/my_cv.py to use your own CV.")
    return module.CHUNKS, module.MOTIVATION
