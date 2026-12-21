# Physical iPhone validation: spaCy 3.8.13 wheel stack

**Status:** Procedure documented; physical-device execution pending.

This procedure runs the same dependency and model smoke test used by the simulator workflow on a **physical arm64 iPhone**. It is separate from simulator validation. No physical-device support claim is made until a contributor completes the run and records a passing Xcode result bundle.

## Pinned inputs

| Input | Version / source |
|---|---|
| Python runtime support | [BeeWare Python-Apple-support `3.14-b11`](https://github.com/beeware/Python-Apple-support/releases/tag/3.14-b11) |
| Wheel release | [`v0.1.0-experimental`](https://github.com/1HazyOne707/ios-spacy-wheels/releases/tag/v0.1.0-experimental) |
| Target ABI | `cp314-cp314-ios_13_0_arm64_iphoneos` |
| Minimum iOS deployment target | iOS 13.0 |
| spaCy model | `en_core_web_sm==3.8.0` |
| NumPy | `2.5.2.post1` from the BeeWare package index |

The wheel release contains device and simulator variants for spaCy, Thinc, BLIS, cymem, murmurhash, preshed, srsly, pydantic-core, MarkupSafe, and regex. NumPy and the spaCy model are separate inputs; neither is part of that release's wheel assets.

## Prerequisites

- A Mac with Xcode installed and command-line tools available
- CPython 3.14 on the Mac for preparing the cross-install environment
- `gh`, `curl`, and `tar`
- An arm64 iPhone running iOS 13.0 or later
- An Apple development team available in Xcode for signing the testbed app
- The iPhone connected to the Mac, unlocked, and trusted by the Mac

## 1. Download the pinned runtime and wheels

Run from the `ios-spacy-wheels` repository root:

```bash
set -euo pipefail

WORK_DIR="$PWD/.physical-device-test"
SUPPORT_DIR="$WORK_DIR/python-support"
WHEELHOUSE="$WORK_DIR/wheelhouse"
TESTBED="$WORK_DIR/iOS-device-testbed"
VENV="$WORK_DIR/venv-device"

mkdir -p "$SUPPORT_DIR" "$WHEELHOUSE"

gh release download 3.14-b11 \
  -R beeware/Python-Apple-support \
  --pattern 'Python-3.14-iOS-support.b11.tar.gz' \
  --dir "$SUPPORT_DIR"

tar -xzf "$SUPPORT_DIR/Python-3.14-iOS-support.b11.tar.gz" -C "$SUPPORT_DIR"

gh release download v0.1.0-experimental \
  -R 1HazyOne707/ios-spacy-wheels \
  --pattern '*.whl' \
  --dir "$WHEELHOUSE"

curl --fail --location --retry 3 \
  'https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl' \
  --output "$WHEELHOUSE/en_core_web_sm-3.8.0-py3-none-any.whl"
```

## 2. Create the device cross-install environment

Create a normal host venv with CPython 3.14, then convert it using the **device** platform configuration from the support archive:

```bash
python3 --version  # Must report CPython 3.14.x
python3 -m venv "$VENV"
python3 "$SUPPORT_DIR/Python.xcframework/ios-arm64/platform-config/arm64-iphoneos/make_cross_venv.py" "$VENV"
```

Confirm that the converted interpreter reports `sys.platform == "ios"` and a `sysconfig` platform containing `arm64-iphoneos`:

```bash
"$VENV/bin/python" -c 'import sys, sysconfig; print(sys.platform, sysconfig.get_platform())'
```

The cross environment is important: it makes pip select the **device** wheels, rather than the simulator or host-Mac variants. The repository's release wheelhouse was also resolved in this environment with pip's dry-run report; it selected the `arm64_iphoneos` variants for the compiled dependencies.

## 3. Prepare the testbed project

The Python-Apple-support archive includes the iOS testbed project. Clone it and copy the repository's test module into the app bundle:

```bash
python3 "$SUPPORT_DIR/testbed" clone \
  --app "$PWD/integration/tests" \
  "$TESTBED"
```

The cloned project contains:

- `iOSTestbed.xcodeproj` — the Xcode project to sign and run
- `Testbed/app/tests` — the copied `tests.full_stack` module
- `iOSTestbed/app_packages` — the destination for the Python packages

## 4. Install the device wheels and model into app_packages

Use the converted device venv and install into the testbed's `app_packages` directory:

```bash
APP_PACKAGES="$TESTBED/iOSTestbed/app_packages"

PIP_FIND_LINKS="$WHEELHOUSE" \
PIP_EXTRA_INDEX_URL='https://pypi.anaconda.org/beeware/simple' \
PIP_ONLY_BINARY=:all: \
PIP_CONSTRAINT="$PWD/build-constraints-ios.txt" \
"$VENV/bin/python" -m pip install \
  --target "$APP_PACKAGES" \
  spacy==3.8.13 \
  thinc==8.3.13 \
  blis==1.3.3 \
  cymem==2.0.13 \
  murmurhash==1.0.15 \
  preshed==3.0.13 \
  srsly==2.5.3 \
  pydantic-core==2.46.4 \
  MarkupSafe==3.0.3 \
  regex==2025.11.3 \
  numpy==2.5.2.post1 \
  en-core-web-sm==3.8.0
```

This installs the pinned native packages from the release wheelhouse, NumPy from the BeeWare index, and the model from the downloaded model wheel. `PIP_ONLY_BINARY=:all:` prevents an accidental source build on the host Mac.

The testbed Xcode project includes a build phase that processes `app_packages` and prepares binary extension modules for the embedded iOS Python framework. Do not copy simulator wheels into this directory; the cross-install environment selects the device ABI.

## 5. Configure and run on the physical iPhone

1. Open `"$TESTBED/iOSTestbed.xcodeproj"` in Xcode.
2. Select the `iOSTestbed` target and open **Signing & Capabilities**. Select your Apple development Team.
3. Connect and unlock the iPhone. Trust the Mac if prompted and enable Developer Mode on the iPhone if Xcode requests it.
4. Set the test plan's launch argument to the Python module name. This can be done in Xcode's **Arguments Passed On Launch** field, or reproducibly with:

   ```bash
   python3 - "$TESTBED/iOSTestbed.xctestplan" <<'PY'
   import json, sys
   from pathlib import Path

   path = Path(sys.argv[1])
   plan = json.loads(path.read_text())
   plan["defaultOptions"]["commandLineArgumentEntries"] = [
       {"argument": "tests.full_stack"}
   ]
   path.write_text(json.dumps(plan, indent=2) + "\n")
   PY
   ```

5. Select the connected physical iPhone as the run destination. Do not select an iOS simulator.
6. Run **Product → Test** for the `iOSTestbed` scheme.

The test plan argument is the Python module name; the testbed launches it as `python -m tests.full_stack`. The `testbed run` command is for simulator execution. For this procedure, use Xcode's physical-device destination.

## 6. Expected output

A passing run must include all of the following in the test output:

- `sys_platform=ios`
- `machine=arm64`
- `sysconfig_platform` identifying the `arm64-iphoneos` target
- `VERSION` lines for every pinned distribution in `integration/tests/full_stack.py`
- `MODEL en_core_web_sm loaded`
- Tokens beginning `Apple | is | looking`
- Entities containing `Apple:ORG` and `UK:GPE`
- `PASS full spaCy iOS stack`

The test prints the Python version, iOS version, machine architecture, sysconfig platform, and installed distribution versions. Preserve those lines with the result so failures can be tied to an exact device/runtime/package set.

## 7. Record the result

For each physical-device run, record:

- iPhone model and iOS version
- Python version and Python-Apple-support tag (`3.14-b11`)
- Wheel release tag (`v0.1.0-experimental`)
- Output from the runtime and `VERSION` lines
- Pass/fail result and any failing assertion or import
- Xcode `.xcresult` bundle, including the device destination and test logs

Keep this record separate from the GitHub Actions simulator run. A simulator pass does not establish physical-device compatibility.

**Current status:** the procedure and device wheel-selection path are documented. The physical iPhone run has not yet been performed or recorded; device support remains unverified until a real-device run passes.
