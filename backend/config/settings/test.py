"""Settings for fast tests; sandbox execution runs only trusted test fixtures."""

from .dev import *  # noqa: F403

TESTING = True
CODE_RUNNER_MODE = "subprocess"
