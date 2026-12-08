"""Installed-package entrypoint for the iOS simulator integration test."""

# Importing the native marker proves that the extension built for this simulator
# architecture is installed and importable before the dependency-stack checks run.
from tess_ios_stack_smoke import _simulator_marker  # noqa: F401

# The test implementation ships inside the harness wheel, so the simulator does
# not depend on cibuildwheel copying a top-level ``tests`` package into its app.
from tess_ios_stack_smoke import full_stack  # noqa: F401
