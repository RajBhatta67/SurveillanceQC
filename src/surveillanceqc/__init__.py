"""Transparent checks; no imputation, correction, or epidemiological inference."""

from ._version import __version__
from .checks import Config, check_csv

__all__ = ["Config", "__version__", "check_csv"]
