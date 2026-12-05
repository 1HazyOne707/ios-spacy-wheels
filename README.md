# iOS spaCy Wheels

Build CPython 3.14 wheels for physical iOS devices and iOS simulators from upstream source distributions.

This repository targets the native package stack used by spaCy 3.8.13 / Thinc 8.3.13, including BLIS and the compiled extension dependencies. It does not modify upstream source packages or replace their functionality.

## Targets

- CPython 3.14 (`cp314`)
- iOS ARM64 device (`arm64_iphoneos`)
- iOS x86_64 simulator (`x86_64_iphonesimulator`) for simulator import tests
- Minimum iOS deployment target: 13.0 unless upstream build requirements impose a higher minimum

## Build process

GitHub Actions uses a macOS 15 Intel runner with Xcode and `cibuildwheel` to cross-build from upstream PyPI source distributions. The initial build pipeline verifies device and simulator wheel tags. Build isolation is constrained to NumPy 2.5.2.post1, for which matching CPython 3.14 iOS device and simulator wheels were verified on the BeeWare index; source fallback is disabled for NumPy. iOS simulator import testing is configured for the cibuildwheel-built dependency packages; the xbuild-built BLIS, spaCy, and Thinc wheels still require a separate simulator integration test.

The workflows currently build pinned versions of spaCy, Thinc, BLIS, cymem, murmurhash, preshed, srsly, and pydantic-core. A package build is considered successful only when both requested wheel artifacts are present and their iOS ABI tags are verified. Compilation is not runtime verification: simulator import tests, dependency-closure tests, and Tess integration tests remain separate gates.

## Artifacts

Each workflow run publishes per-package wheel artifacts. These are CI artifacts initially, not yet stable release assets or a PyPI index. Use only wheels matching both the CPython ABI and the target iOS ABI.

## Upstream licensing

Builds use the upstream source distributions. Each resulting wheel remains subject to its upstream package's license and notices. This repository's build scripts are MIT-licensed.

## Current build status

The following packages have completed cross-builds for both targets. The artifacts are experimental CI outputs; they have not yet passed an iOS simulator import test or a physical-device test.

| Package | Version | Device wheel | Simulator wheel | Build notes |
|---|---:|---:|---:|---|
| spaCy | 3.8.13 | Built | Built | 46 Mach-O extension modules per wheel |
| Thinc | 8.3.13 | Built | Built | 6 Mach-O extension modules per wheel |
| BLIS | 1.3.3 | Built | Built | Generic kernels; iOS TLS compatibility patch; concurrent calls unverified |
| cymem | 2.0.13 | Built | Built | 1 Mach-O extension module per wheel |
| murmurhash | 1.0.15 | Built | Built | 1 Mach-O extension module per wheel |
| preshed | 3.0.13 | Built | Built | 3 Mach-O extension modules per wheel |
| srsly | 2.5.3 | Built | Built | 4 Mach-O extension modules per wheel |
| pydantic-core | 2.46.4 | Built | Built | Rust/PyO3 cross-build; CI artifact not yet added to the experimental release |

Wheel filenames, iOS ABI tags, and embedded Mach-O architectures have been checked for all eight completed packages. Each has a CPython 3.14 iOS ARM64 device wheel and an x86_64 iOS simulator wheel, with an iOS 13.0 deployment tag.

### Important limitations

- Build success and correct wheel tags do not prove that the modules import or execute correctly on iOS.
- No full spaCy dependency-closure import test has passed on an iOS simulator or physical iPhone yet.
- BLIS uses generic kernels. Its generated generic header has `BLIS_THREAD_LOCAL` disabled for iOS compatibility. Concurrent BLIS calls have not been validated; treat this build as experimental and do not assume concurrent-call safety.
- NumPy 2.5.1 did not have the required iOS wheel. The build constraints use NumPy 2.5.2.post1 from the BeeWare package index; this is a version change and must be tested against the consuming application.
- Seven completed package pairs are published as the experimental prerelease [`v0.1.0-experimental`](https://github.com/1HazyOne707/ios-spacy-wheels/releases/tag/v0.1.0-experimental). It includes 14 wheel files and `SHA256SUMS.txt`.
- pydantic-core 2.46.4 has now built for both targets and its CI artifact has been inspected. It is not included in the existing experimental release yet.

The repository does not modify the Tess engine or replace any upstream package implementation.
