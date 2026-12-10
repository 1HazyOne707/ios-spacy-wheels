"""Verify the pinned experimental release contains the complete iOS wheel set."""
from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

from packaging.utils import canonicalize_name, parse_wheel_filename

EXPECTED_VERSIONS = {
    "spacy": "3.8.13",
    "thinc": "8.3.13",
    "blis": "1.3.3",
    "cymem": "2.0.13",
    "murmurhash": "1.0.15",
    "preshed": "3.0.13",
    "srsly": "2.5.3",
    "pydantic-core": "2.46.4",
    "markupsafe": "3.0.3",
    "regex": "2025.11.3",
}


def verify_wheelhouse(wheel_dir: Path) -> None:
    wheels = sorted(wheel_dir.glob("*.whl"))
    if not wheels:
        raise ValueError(f"No wheel files found in {wheel_dir}")

    found: dict[str, dict[str, Path]] = defaultdict(dict)
    for wheel in wheels:
        try:
            raw_name, version, _build, tags = parse_wheel_filename(wheel.name)
        except Exception as exc:
            raise ValueError(f"Invalid wheel filename: {wheel.name}: {exc}") from exc

        name = canonicalize_name(raw_name)
        if name not in EXPECTED_VERSIONS:
            print(f"INFO ignoring additional release wheel: {wheel.name}")
            continue
        expected_version = EXPECTED_VERSIONS[name]
        if str(version) != expected_version:
            raise ValueError(
                f"{name}: expected {expected_version}, found {version} in {wheel.name}"
            )

        device = any(
            tag.interpreter == "cp314"
            and tag.abi == "cp314"
            and tag.platform.endswith("arm64_iphoneos")
            for tag in tags
        )
        simulator = any(
            tag.interpreter == "cp314"
            and tag.abi == "cp314"
            and tag.platform.endswith("x86_64_iphonesimulator")
            for tag in tags
        )
        targets = [
            target
            for target, matched in (("device", device), ("simulator", simulator))
            if matched
        ]
        if len(targets) != 1:
            raise ValueError(
                f"{wheel.name}: expected one CPython 3.14 iOS device or simulator ABI"
            )
        target = targets[0]
        if target in found[name]:
            raise ValueError(f"Duplicate {target} wheel for {name}: {wheel.name}")
        found[name][target] = wheel

    for name, version in EXPECTED_VERSIONS.items():
        targets = found.get(name, {})
        missing = {"device", "simulator"} - targets.keys()
        if missing:
            raise ValueError(
                f"{name}=={version}: missing {', '.join(sorted(missing))} wheel"
            )
        print(
            f"VERIFIED {name}=={version}: "
            f"device={targets['device'].name}, simulator={targets['simulator'].name}"
        )

    print(
        f"PASS release wheelhouse: {len(EXPECTED_VERSIONS)} package pairs "
        f"verified from {len(wheels)} downloaded wheel files"
    )


def main() -> int:
    if len(sys.argv) != 2:
        print(
            "Usage: python scripts/verify_release_wheelhouse.py WHEELHOUSE",
            file=sys.stderr,
        )
        return 2
    try:
        verify_wheelhouse(Path(sys.argv[1]))
    except (OSError, ValueError) as exc:
        print(f"FAIL release wheelhouse: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
