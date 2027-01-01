"""Run a job by name."""

import json
import pathlib
from importlib import import_module


def run(name):
    jobs = json.loads(pathlib.Path(__file__).with_name("jobs.json").read_text(encoding="utf-8"))
    module, function = jobs[name].split(".")
    return getattr(import_module(module), function)()
