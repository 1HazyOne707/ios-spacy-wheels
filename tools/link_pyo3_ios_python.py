"""Expose the CPython iOS framework binary under PyO3's expected libpython name."""
from __future__ import annotations

import os
from pathlib import Path

configured = Path(os.environ["PYO3_CROSS_LIB_DIR"])
if not configured.is_dir():
    cache = Path.home() / "Library" / "Caches" / "cibuildwheel"
    suffix = (
        "Python.xcframework/ios-arm64/platform-config/arm64-iphoneos"
        if "arm64-iphoneos" in str(configured)
        else "Python.xcframework/ios-arm64_x86_64-simulator/platform-config/x86_64-iphonesimulator"
    )
    matches = sorted(cache.glob(f"Python-3.14-iOS-support.*/{suffix}"))
    if not matches:
        raise SystemExit(f"No Python 3.14 iOS cross-build library directory found under {cache}")
    configured = matches[-1]
    os.environ["PYO3_CROSS_LIB_DIR"] = str(configured)

platform_root = configured.parents[1]
frameworks = [platform_root / "Python.framework"]
frameworks.extend(platform_root.rglob("Python.framework"))
if len(configured.parents) > 2:
    xcframework_root = configured.parents[2]
    if xcframework_root.is_dir():
        frameworks.extend(xcframework_root.rglob("Python.framework"))
frameworks = list(dict.fromkeys(frameworks))

candidates = []
for framework in frameworks:
    candidates.extend([framework / "Python", *framework.glob("Versions/*/Python")])
    candidates.extend(
        path for path in framework.rglob("Python")
        if path.is_file()
    )

target = next(
    (path.resolve() for path in candidates if path.is_file() and path.stat().st_size > 0),
    None,
)
if target is None:
    print(f"Cross-build library directory: {configured}")
    print(f"Python framework search roots: {frameworks}")
    for framework in frameworks:
        for path in list(framework.rglob("*"))[:160]:
            print(path)
    raise SystemExit("Could not locate the Python.framework binary for PyO3")

link = configured / "libpython3.14.dylib"
link.unlink(missing_ok=True)
link.symlink_to(target)
if link.resolve() != target:
    raise SystemExit(f"PyO3 libpython link verification failed: {link} -> {link.resolve()}")
print(f"PYO3_CROSS_LIB_DIR={configured}")
print(f"libpython3.14.dylib -> {target}")
