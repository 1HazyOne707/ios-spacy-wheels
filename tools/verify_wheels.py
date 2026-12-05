from pathlib import Path
import sys
from packaging.utils import parse_wheel_filename

wheel_dir = Path(sys.argv[1])
wheels = sorted(wheel_dir.glob("*.whl"))
if not wheels:
    raise SystemExit("FAIL: no wheel files found")

seen = set()
for wheel in wheels:
    name, version, build, tags = parse_wheel_filename(wheel.name)
    platforms = {tag.platform for tag in tags}
    device = any(p.endswith("arm64_iphoneos") for p in platforms)
    simulator = any(p.endswith("arm64_iphonesimulator") for p in platforms)
    if not (device or simulator):
        raise SystemExit(f"FAIL: non-iOS wheel tag: {wheel.name} ({sorted(platforms)})")
    seen.add("device" if device else "simulator")
    print(f"VERIFIED {wheel.name}: {', '.join(sorted(platforms))}")
if seen != {"device", "simulator"}:
    raise SystemExit(f"FAIL: expected device and simulator wheels; found {sorted(seen)}")
print("VERIFIED: both iOS ARM64 ABI wheel variants exist")
