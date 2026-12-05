import importlib
import importlib.metadata
import os
import sys

if len(sys.argv) == 3:
    package_name, module_name = sys.argv[1:3]
else:
    package_name = os.environ.get("TESS_PACKAGE_DIST")
    module_name = os.environ.get("TESS_PACKAGE_IMPORT")
    if not package_name or not module_name:
        raise SystemExit(
            "Usage: python -m tests.import_smoke DIST_NAME IMPORT_NAME"
        )

module = importlib.import_module(module_name)
version = importlib.metadata.version(package_name)
print(f"IMPORTED {module_name} {version} from {module.__file__}")
