#!/usr/bin/env python3
"""Erzeugt die Startseite index.html neu (Wrapper um skill/bring-essensplan/scripts/build_index.py).

Aufruf:  python3 tools/build_index.py [repo-ordner]   (Standard: Repo-Stamm)
"""
import os
import runpy
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
repo = sys.argv[1] if len(sys.argv) > 1 else ROOT
sys.argv = ["build_index.py", repo]
runpy.run_path(os.path.join(ROOT, "skill", "bring-essensplan", "scripts", "build_index.py"), run_name="__main__")
