#!/usr/bin/env python3
"""Thin wrapper: the run check itself lives in checks/check_run.py.
This shim lets `python3 tools/check_run.py <run-folder>` work identically — same arguments, same exit code."""
import os
import runpy

_checks = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "checks", "check_run.py")
runpy.run_path(_checks, run_name="__main__")
