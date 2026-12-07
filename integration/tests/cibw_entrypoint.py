"""cibuildwheel entrypoint that verifies the native carrier before the stack test."""

from tess_ios_stack_smoke import _simulator_marker  # noqa: F401

from tests import full_stack  # noqa: F401
