"""Paths shared by the editable benchmark checkout."""

from pathlib import Path

SOURCE_ROOT = Path(__file__).resolve().parents[1]
BENCHMARK_ROOT = SOURCE_ROOT.parent
REPOSITORY_ROOT = BENCHMARK_ROOT
