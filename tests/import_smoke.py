import importlib
import importlib.metadata
import os

package_name = os.environ["TESS_PACKAGE_DIST"]
module_name = os.environ["TESS_PACKAGE_IMPORT"]
module = importlib.import_module(module_name)
version = importlib.metadata.version(package_name)
print(f"IMPORTED {module_name} {version} from {module.__file__}")
