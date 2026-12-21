# iOS spaCy Wheels

Build CPython 3.14 wheels for physical iOS devices and iOS simulators from upstream source distributions.

This repository targets the native package stack used by spaCy 3.8.13 / Thinc 8.3.13, including BLIS and the compiled extension dependencies. It does not modify upstream source packages or replace their functionality.

## Targets

- CPython 3.14 (`cp314`)
- iOS ARM64 device (`arm64_iphoneos`)
- iOS x86_64 simulator (`x86_64_iphonesimulator`) for simulator import tests
- Minimum iOS deployment target: 13.0 unless upstream build requirements impose a higher minimum

## Build process

GitHub Actions uses macOS 15 Intel runners with Xcode to cross-build pinned upstream source distributions. The workflows use `cibuildwheel` or `xbuild`, then verify the generated wheel tags and ABI coverage. Build isolation is constrained to NumPy 2.5.2.post1, for which matching CPython 3.14 iOS device and simulator wheels are available from the BeeWare package index; source fallback is disabled for NumPy.

The package workflows build pinned versions of spaCy, Thinc, BLIS, cymem, murmurhash, preshed, srsly, pydantic-core, MarkupSafe, and regex. A successful package build requires both requested wheel artifacts and valid iOS ABI tags. Compilation is not runtime verification: simulator import tests, dependency-closure tests, and Tess integration tests remain separate gates.

## Artifacts and provenance

The experimental prerelease [`v0.1.0-experimental`](https://github.com/1HazyOne707/ios-spacy-wheels/releases/tag/v0.1.0-experimental) currently contains 20 wheel assets: device and simulator variants for ten pinned packages. The release tag is the explicit input to the full-stack simulator workflow (default: `v0.1.0-experimental`). That workflow downloads the selected release's wheel assets, verifies package versions and both iOS ABI variants, then runs the integration test in an iOS simulator. It does not depend on historical GitHub Actions run IDs.

The integration harness includes a minimal native marker extension so `cibuildwheel` produces a real iOS-tagged test wheel and can launch its simulator testbed. The simulator CI entrypoint imports the marker and then runs `tests.full_stack`; the physical-device procedure runs `tests.full_stack` directly and does not require the marker. It does not replace or alter any dependency.

The physical-device procedure is documented in [docs/physical-device-validation.md](docs/physical-device-validation.md). The procedure is not a device-support claim: physical-device execution remains pending until a real iPhone run is recorded.

The full-stack test also uses two separately sourced dependencies:

- NumPy 2.5.2.post1 is resolved from the BeeWare package index, not from the experimental release.
- `en_core_web_sm` 3.8.0 is downloaded from the official spaCy model release.

GitHub release metadata exposes a SHA256 digest for each uploaded asset. The release tag and expected package versions identify the dependency set used by the simulator workflow; the release is experimental and is not a PyPI index.

## Current build status

The following packages have completed cross-builds for both targets. The experimental release contains both wheel variants for each listed package.

| Package | Version | Device wheel | Simulator wheel | Build notes |
|---|---:|---:|---:|---|
| spaCy | 3.8.13 | Built | Built | 46 Mach-O extension modules per wheel |
| Thinc | 8.3.13 | Built | Built | 6 Mach-O extension modules per wheel |
| BLIS | 1.3.3 | Built | Built | Generic kernels; iOS TLS compatibility patch; concurrent calls unverified |
| cymem | 2.0.13 | Built | Built | Compiled extension |
| murmurhash | 1.0.15 | Built | Built | Compiled extension |
| preshed | 3.0.13 | Built | Built | Compiled extensions |
| srsly | 2.5.3 | Built | Built | Compiled extensions |
| pydantic-core | 2.46.4 | Built | Built | Rust/PyO3 cross-build |
| MarkupSafe | 3.0.3 | Built | Built | Simulator import smoke test passed in package build |
| regex | 2025.11.3 | Built | Built | Simulator import smoke test passed in package build |

## Validation status and limitations

- Wheel filenames, CPython ABI tags, iOS deployment tags, and embedded Mach-O architectures have been checked for the published package builds.
- Per-package simulator import smoke tests have passed for the package workflows that configure them.
- The complete spaCy dependency-closure and model behavior test has not yet passed on an iOS simulator or physical iPhone. The full-stack workflow is a separate validation gate.
- BLIS uses generic kernels. Its generated generic header has `BLIS_THREAD_LOCAL` disabled for iOS compatibility. Concurrent BLIS calls have not been validated; treat this build as experimental and do not assume concurrent-call safety.
- NumPy 2.5.1 did not have the required iOS wheel. The build constraints use NumPy 2.5.2.post1 from the BeeWare package index; this version must be tested against the consuming application.
- Physical-device validation remains separate from simulator validation. No device-support claim should be made until the test has actually passed on a physical iPhone.

The repository does not modify the Tess engine or replace any upstream package implementation.
