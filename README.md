# iOS spaCy Wheels

Build CPython 3.14 wheels for physical iOS devices and iOS simulators from upstream source distributions.

This repository targets the native package stack used by spaCy 3.8.13 / Thinc 8.3.13, including BLIS and the compiled extension dependencies. It does not modify upstream source packages or replace their functionality.

## Targets

- CPython 3.14 (`cp314`)
- iOS ARM64 device (`arm64_iphoneos`)
- iOS x86_64 simulator (`x86_64_iphonesimulator`) for simulator import tests
- Minimum iOS deployment target: 13.0 unless upstream build requirements impose a higher minimum

## Build process

GitHub Actions uses a macOS 14 runner with Xcode and `cibuildwheel` to cross-build from upstream PyPI source distributions. x86_64 simulator wheels are import-tested in the iOS simulator; ARM64 device wheels are built separately because the simulator ABI is not compatible with the device ABI.

The workflow currently builds pinned versions of spaCy, Thinc, BLIS, cymem, murmurhash, preshed, and srsly. A package is considered successful only when both requested wheel artifacts are present and the simulator import smoke test passes. A successful wheel build is not, by itself, proof that a complete spaCy installation works; dependency-closure and Tess integration tests remain separate gates.

## Artifacts

Each workflow run publishes per-package wheel artifacts. These are CI artifacts initially, not yet stable release assets or a PyPI index. Use only wheels matching both the CPython ABI and the target iOS ABI.

## Upstream licensing

Builds use the upstream source distributions. Each resulting wheel remains subject to its upstream package's license and notices. This repository's build scripts are MIT-licensed.

## Current status

No iOS wheels have been published from this repository yet. The first workflow run is the initial cross-build experiment; failures will be reported per package rather than hidden by substituting another implementation.
