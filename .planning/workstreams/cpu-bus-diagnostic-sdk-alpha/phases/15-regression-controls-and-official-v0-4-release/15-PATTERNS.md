# Phase 15: Regression controls and official v0.4 release - Pattern Map

**Mapped:** 2026-12-15
**Files analyzed:** 20 tracked files/classes + 4 ignored private artifacts
**Analogs found:** 17 / 20 tracked (3 are git operations / no-file work)

> Read with `15-CONTEXT.md`, `15-RESEARCH.md`, and `15-VALIDATION.md`. This file names the
> existing code each new or modified file should copy. All tracked analogs below are
> `git ls-files`-verified source. Ignored private artifacts are labeled explicitly and must
> never be committed.

---

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|---|---|---|---|---|
| `.release-please-manifest.json` | config (version source) | transform | `origin/main:.release-please-manifest.json` | exact (resolve to main's `0.2.3`) |
| `.github/workflows/release.yml` | config (CI workflow) | event-driven | branch's own schema-v2 file | exact (keep branch) |
| `CMakeLists.txt` | config (build/version parse) | transform | branch's own file | exact (keep branch) |
| `src/**`, `include/**`, `tests/**`, `tools/**`, `experiments/**`, `third_party/**` | mixed (runtime/tests/tools) | mixed | branch's own files | exact (keep branch) |
| `README.md` | docs | transform | current README + `tests/consumers/check_package.py` contract | exact |
| `docs/first-play.md` | docs | transform | current guide + `tools/verify_playable.py` contract | exact |
| `docs/install-macos.md` | docs | transform | current guide + `tools/release_manifest.py` player layout | role-match |
| `docs/releasing.md` | docs | transform | current release contract + `release.yml` | exact |
| `docs/rights-inventory.md` | config (rights inventory) | transform | its own JSON block (line 122 row) | exact |
| `tests/fixture/rights-manifest.json` | config (fixture rights) | transform | its own `frontend_continuation.source_files` rows | exact |
| `docs/history-allowlist.json` | config (history allowlist) | transform | its own regenerated form | exact |
| `docs/native-save.md` | docs (identity row) | transform | line 312 measured row | exact (only if save bytes change) |
| `tests/consumers/check_package.py` | test tool | transform | `check_readme_links_and_contracts` | exact |
| `tools/verify_playable.py` | tool (docs gate) | transform | `_player_contract_errors` | exact |
| `tests/workflow/test_release_identity.py` | test | request-response | itself (extend assertions if needed) | exact |
| `tests/workflow/test_release_recovery.py` | test | request-response | itself | exact |
| `tests/workflow/test_build_identity.py` | test | transform | itself | exact |
| `tests/libretro/test_lb2_frontend.py` | test | file-I/O | itself | exact |
| `tests/libretro/test_retroarch_smoke.py` | test | file-I/O | itself | exact |
| `Release-As: 0.4.0` release-prep commit | git operation | batch | none (empty commit) | no file |
| `local/qualification/phase15/allocate_fresh_manifests.py` | private tool (IGNORED) | file-I/O | `build/phase09/allocate_fresh_manifests.py` (IGNORED) | exact, private |
| `local/qualification/phase15/run-controls.zsh` | private wrapper (IGNORED) | file-I/O | `local/qualification/phase08-zip-terminal-run.zsh` (IGNORED) | role-match, private |
| `build/phase15/host-readiness.json` | private record (IGNORED) | transform | `build/phase12/host-readiness.json` (IGNORED) | exact, private |
| `build/phase15/**` receipts | private evidence (IGNORED) | file-I/O | `build/phase09/**`, `build/phase12/**` (IGNORED) | exact, private |

---

## Merge Conflict Strategy (do this first)

Measured topology at mapping time: merge base `4b2120d57f486ef7561409ff80db109b7494ae5d`;
`origin/main` is 16 commits ahead / the branch is 3361 ahead; `git merge-tree` reports
450 conflicted paths. The only non-`.planning` main-only file is `CHANGELOG.md`; 322
main-only `.planning` files are additions, not conflicts. Key conflicts:

| File class | Resolution | Why | Verification |
|---|---|---|---|
| `.release-please-manifest.json` | **theirs (main) = `0.2.3`** | Release Please computes from the last released manifest; the tip value is only a bootstrap fallback. `0.1.0` would make the milestone-merge push query a non-existent `v0.1.0` instead of the published `v0.2.3` no-op. | `git show HEAD:.release-please-manifest.json` is `{".": "0.2.3"}`; `release_identity.py` on the merge commit computes `v0.2.3` and finds it published → `should_build=false` |
| `.github/workflows/release.yml` | **ours (branch)** | The branch file is a strict superset of main's: same jobs plus player archives/sidecars and the `build/release-assets/*` upload glob. Diffing main→branch yields only additions plus the glob change. | `python3 tests/workflow/test_release_identity.py` (asserts schema-v2 player inventory and `path: build/release-assets/*`) |
| `CMakeLists.txt`, `src/**`, `include/**`, `tests/**`, `tools/**`, `experiments/**`, `third_party/**` | **ours (branch)** | The branch is the newer, tested state. Taking main's older bytes would drop the version/manifest parse, schema-v2 tooling and the accepted runtime. | `git diff --stat HEAD^1 -- src include CMakeLists.txt .github/workflows/release.yml`; release-contract tests; `python3 tools/verify_sdk.py --suite save` |
| `README.md`, `docs/**` | **ours (branch), then edit** | The branch docs describe the current source; main's docs are the v0.2 lineage. | `python3 tools/verify_playable.py --check-docs` |
| `tests/fixture/rights-manifest.json`, `docs/rights-inventory.md`, `docs/history-allowlist.json` | **ours (branch), then rebind/regenerate** | Rights rows bind branch history; regenerating against main would erase branch rows. | rights gates below |
| `.planning/**` conflicts | **ours (branch)** | Current workstream state; main-only `.planning` files are accepted as additions. | `git status` shows no conflict markers; `git merge-base --is-ancestor origin/main HEAD` |
| `CHANGELOG.md` | **accept (main-only)** | Release Please owns changelog updates. | `git ls-files CHANGELOG.md` |

Anti-patterns (from research): never `git checkout --theirs .` globally; never resolve the
release workflow to main's schema-v1 variant; never run controls before the merge; never
pre-set the manifest to `0.4.0`.

Command shape (run only after the worktree is clean — see hazards):

```bash
git merge origin/main
# For each branch-owned conflicted path:
git checkout --ours -- <path>
# The single exception:
git checkout --theirs -- .release-please-manifest.json
git add -A
git commit
git merge-base --is-ancestor origin/main HEAD
python3 tests/workflow/test_release_identity.py
python3 tests/workflow/test_release_recovery.py
python3 tests/workflow/test_release_build_reuse.py
```

**Save identity consequence (verified, not assumed):** every `SAVE_SOURCE_PATHS` file
(`tools/verify_sdk.py:144-156`) is either conflicted (→ ours, bytes unchanged from branch
HEAD) or auto-merges to bytes identical to branch HEAD. Therefore the merge alone does not
change `save_source_identity_sha256`. Refresh `docs/native-save.md:312` only if a later
edit touches one of those paths (especially `CMakeLists.txt`, `src/instance.c`,
`src/sdk_private.h`, `include/glueyneo/glueyneo.h`, `tools/verify_sdk.py`).

**History allowlist consequence (measured):** before the merge,
`python3 tools/verify_playable.py --history-allowlist ci --base origin/main` already reports
the allowlist stale (23 stale `rights` rows). After the merge the merge-base becomes the
main tip, so the allowlist's `base_revision` and row set change. Regenerate it once with:

```bash
python3 tools/verify_playable.py --history-allowlist write --base origin/main
python3 tools/verify_playable.py --history-allowlist ci --base origin/main
```

Commit the regenerated `docs/history-allowlist.json`; do not hand-edit rows.

---

## Pattern Assignments

### `.release-please-manifest.json` (config, version source)

**Analog:** `origin/main:.release-please-manifest.json` (main is `0.2.3`; branch is `0.1.0`;
merge-base has no file, so this is an add/add conflict).

**Resolution pattern:**

```json
{
  ".": "0.2.3"
}
```

Do **not** write `0.4.0` here. Release Please writes it in its release PR. The version
authority chain is:

`release-please-config.json` (draft + force tag) → release PR writes manifest `0.4.0` →
`release.yml` reads the manifest at the release-PR merge commit → `release_identity.py`
requires tag/source/version agreement.

**Contract excerpt** — `tools/workflow/release_identity.py:16-29,44-48`:

```python
workflow_commit, version = read_commit(repo, workflow_commit)
tag = f"v{version}"
created = env.get("RELEASE_CREATED", "false") == "true"
if created and (env.get("RELEASE_VERSION") != version or env.get("RELEASE_TAG") != tag
                or env.get("RELEASE_SHA") != workflow_commit):
    raise ReleaseStateError("release-please identity differs from the tested workflow revision")
...
if created and source != workflow_commit:
    raise ReleaseStateError("new release tag differs from the tested workflow revision")
source, source_version = read_commit(repo, source)
if source_version != version:
    raise ReleaseStateError("tagged source version differs from root version manifest")
```

`read_commit` reads the manifest from the commit's Git object, not the working tree —
`tools/release_manifest.py:262-274`:

```python
raw = subprocess.run(
    ["git", "show", f"{resolved}:.release-please-manifest.json"], cwd=repo, ...)
if raw.returncode:
    raise ReleaseError("release commit has no root release-please manifest")
return resolved, manifest_version(raw.stdout)
```

---

### `.github/workflows/release.yml` (config, event-driven)

**Analog:** the branch's own file (schema-v2). Main's file is the older schema-v1 variant
and must lose the merge.

**Keep this exact schema-v2 staging block** — `.github/workflows/release.yml:275-293`:

```yaml
cp "build/release-matrix/release-matrix-linux-x86_64/glueyneo-player-${RELEASE_VERSION}-linux-x86_64.tar.gz" build/release-assets/
cp "build/release-matrix/release-matrix-linux-x86_64/glueyneo-player-${RELEASE_VERSION}-linux-x86_64.tar.gz.sha256" build/release-assets/
cp "build/release-matrix/release-matrix-macos-arm64/glueyneo-player-${RELEASE_VERSION}-macos-arm64.tar.gz" build/release-assets/
cp "build/release-matrix/release-matrix-macos-arm64/glueyneo-player-${RELEASE_VERSION}-macos-arm64.tar.gz.sha256" build/release-assets/
cp "build/release-matrix/release-matrix-windows-x86_64/glueyneo-player-${RELEASE_VERSION}-windows-x86_64.tar.gz" build/release-assets/
cp "build/release-matrix/release-matrix-windows-x86_64/glueyneo-player-${RELEASE_VERSION}-windows-x86_64.tar.gz.sha256" build/release-assets/
python3 tools/release_manifest.py release-manifest --repo . --commit "$RELEASE_COMMIT" --version "$RELEASE_VERSION" --output-dir build/release-assets
cp build/release-assets/release-manifest.json build/expected-release-manifest.json
if [[ "$REUSING_BUILDS" == "true" ]]; then
  cmp -s build/prior/expected-release-manifest.json build/expected-release-manifest.json || { echo 'Reused archives differ from the original trusted source identity manifest' >&2; exit 1; }
fi
```

**Keep the release-control identity step** — lines 75-99:

```yaml
- id: release
  uses: googleapis/release-please-action@5c625bfb5d1ff62eadeeb3772007f7f66fdcf071 # v4.4.1
  with:
    token: ${{ steps.app-token.outputs.token }}
    config-file: release-please-config.json
    manifest-file: .release-please-manifest.json
- id: identity
  name: Resolve versioned commit and always inspect its existing draft
  ...
  run: |
    set -euo pipefail
    version=$(python3 -c 'import json; print(json.load(open(".release-please-manifest.json"))["."])')
    tag="v${version}"
    GH_API_URL="$GITHUB_API_URL" python3 tools/release_state.py query-api \
      --repository "$GITHUB_REPOSITORY" --tag "$tag" \
      --output build/release-control/release.json
    python3 tools/workflow/release_identity.py build/release-control/release.json
```

**Keep the publication gate** — lines 460-462:

```yaml
publish-release:
  needs: [release-control, stage-release, verify-downloaded-release]
  if: ${{ !cancelled() && needs.release-control.result == 'success' && needs.release-control.outputs.should_build == 'true' && needs.release-control.outputs.commit == needs.release-control.outputs.workflow_commit && needs.stage-release.result == 'success' && needs.verify-downloaded-release.result == 'success' && (github.event_name == 'push' || inputs.publish) }}
```

**Contract tests that bind this file (do not edit the workflow without them):**

- `tests/workflow/test_release_identity.py:129-178` — schema-v2 manifest has exactly the
  ten archives (source + 3 SDK + 3 player + 3 sidecars) and reuse rejects a different
  source manifest.
- `tests/workflow/test_release_identity.py:223-273` — trusted helper checkouts, tagged-source
  checkout for build/consumer jobs, `gh release download` only in staging, no secrets in
  verification, player archives/sidecars in staging, `player-core-system-info`, CI wiring.
- `tests/workflow/test_release_identity.py:180-221` — release-policy rejects skipped
  consumers and a missing publication.
- `tests/workflow/test_release_recovery.py:319-338` — pinned action SHAs, `draft: true`,
  three platforms, `validate-draft`/`verify-download`.
- `tests/workflow/test_release_recovery.py:340-399` — exact matrix runners/lanes/compilers.
- `tests/workflow/test_release_build_reuse.py` — recovery reuse and packaging-helper blob.
- `tests/workflow/test_ci_policy.py:913-940` — required release-policy phrases in
  `docs/releasing.md`, App ID as a variable, evidence upload.

---

### `README.md` (docs, release boundary)

**Analog:** current README lines 1-22 plus the executable contract in
`tests/consumers/check_package.py:1357-1368` and `tools/verify_playable.py:1105-1116`.

**Current boundary that must change** (README lines 3-9):

```markdown
Glueyneo is a C17 Neo Geo MVS/AES core and SDK project. The source tree contains
a Libretro adapter and a bounded MVS ZIP loader, but no released Libretro
core/info package. The labeled `v0.4.1-player.1` prerelease is interim, separate
from the SDK and not a stable release.
```

After the official v0.4.0 release, the player archive *is* a released core/info
package, so `no released Libretro core/info package.` becomes false.

**Blocking contract** — `tests/consumers/check_package.py:1357-1368`:

```python
required_readme_claims = (
    "Glueyneo is a C17 Neo Geo MVS/AES core and SDK project.",
    "no released Libretro core/info package.",
    "published SDK packages are native C libraries; they cannot be installed as RetroArch cores.",
    "loader routes, not general game compatibility.",
    "complete Europe MVS BIOS, SM1 audio BIOS, and zoom data.",
    "Private media acceptance and package publication remain pending",
    "No game or BIOS files are included.",
)
for phrase in required_readme_claims:
    if phrase not in readme_normalized:
        raise CheckError(f"README is missing a current scope or publication claim: {phrase}")
```

and `tools/verify_playable.py:1105-1108`:

```python
if ("[first-play guide](docs/first-play.md)" not in readme or
        "private media acceptance" not in readme_flat.lower() or
        "no released Libretro core/info package" not in readme_flat):
    errors.append("README does not lead to the guide or state the release boundary")
```

**Required coordinated edit:** update the README release boundary **and**
`check_package.py`/`verify_playable.py` in the same commit. The replacement claim must
still state the honest boundary: the official v0.4.0 player archive delivers a core/info
pair, while private media acceptance and general compatibility remain unqualified. Keep
the exact phrases the contracts still require where they remain true (SDK packages are
native C libraries; loader routes not general compatibility; no game/BIOS files).

Also preserve `tests/workflow/test_phase01_docs.py` constraints if that test is run:
README must keep local links resolving and must not contain `$gsd-execute-phase 01`.
(`test_phase01_docs.py` is already failing on this branch for unrelated stale Phase 01
links; it is not in the CI-selected suites. Do not make it worse.)

---

### `docs/first-play.md` (docs, install route)

**Analog:** current guide lines 1-26 plus `tools/verify_playable.py:1026-1116`.

**Current stale section** (lines 16-26) instructs the interim
`v0.4.1-player.1` prerelease and `shasum -a 256 -c SHA256SUMS`. The official schema-v2
release has no `SHA256SUMS`; it has a per-player `.sha256` sidecar and
`release-manifest.json`.

**Required structure that the gate checks** (do not remove):
- `| Suffix | Route |` table must list exactly the runtime extensions `bin`, `gnmv`, `zip`.
- `| Required role | Member in \`neogeo.zip\` |` table must list
  `Europe MVS main BIOS` → `sp-s2.sp1`, `SM1 audio BIOS` → `sm1.sm1`,
  `Zoom lookup data` → `000-lo.lo`.
- `| RetroPad input | Emulated line |` table must match the 10 P1 input descriptors.
- `| Platform | Core file |` table must list the three core filenames.
- Must retain the BIOS search-order sentences (`system directory first`,
  `only when there is no \`neogeo.zip\` there`, `does not silently fall back`).
- Must retain `block_sram_overwrite = false`, `block_sram_overwrite = true`, `hybrid`,
  `renaming a ZIP`, `no machine remains`.
- Must retain `private media acceptance` and `remain pending`.

**Replacement install route pattern** (adapt the prose, keep the gate phrases):

```sh
# Official schema-v2 player archive (no SHA256SUMS asset)
shasum -a 256 -c glueyneo-player-0.4.0-macos-arm64.tar.gz.sha256
tar -xzf glueyneo-player-0.4.0-macos-arm64.tar.gz
# archive contains core/, info/, docs/first-play.md, LICENSE, licenses/, artifact-manifest.json
cp core/glueyneo_libretro.dylib "$HOME/Library/Application Support/RetroArch/cores/"
cp info/glueyneo_libretro.info "$HOME/Library/Application Support/RetroArch/info/"
```

The sidecar format is exact — `tools/release_manifest.py:232-235`:

```python
def write_digest(archive: Path) -> None:
    archive.with_suffix(archive.suffix + ".sha256").write_text(
        f"{sha256_file(archive)}  {archive.name}\n", encoding="ascii"
    )
```

Player archive member layout — `tools/release_manifest.py:378-387`:

```python
members = {"core/" + core.name: core,
           "info/glueyneo_libretro.info": info,
           "docs/first-play.md": guide,
           "LICENSE": license_file}
for destination, source_relative in PLAYER_NOTICE_PATHS.items():
    ...
```

---

### `docs/install-macos.md` (docs, platform install)

**Analog:** current guide (129 lines) + `tools/release_manifest.py` player layout +
`tests/consumers/test_verify_delivered_player.py:322-329` (private-path scan).

**Current stale claims to replace:** title/body say "interim `v0.4.1-player.1` player
prerelease" (lines 1-6), "The published prerelease assets and `SHA256SUMS`" (line 16), and
`shasum -a 256 -c SHA256SUMS` (line 29). Replace with the official `v0.4.0` schema-v2
player archive: download the player `.tar.gz` and its `.sha256` sidecar, verify the
sidecar, optionally cross-check `release-manifest.json`, extract, then copy `core/` and
`info/`.

**Keep these sections unchanged in substance:** RetroArch user paths
(`~/Library/Application Support/RetroArch/`), the `neogeo.zip` three-role table
(`sp-s2.sp1`, `sm1.sm1`, `000-lo.lo`), the Load Core → Glueyneo → Load Content route, the
P1 controls table, the `glueyneo: MVS first fault:` line, and the unsigned/not-notarized
statement.

**Constraint:** no private absolute paths. `tests/consumers/test_verify_delivered_player.py`
scans this file with `private_paths.scan_public`; `tools/public_content.py` scans `docs/`.

---

### `docs/releasing.md` (docs, release contract)

**Analog:** current file lines 1-40 (schema-v2 description), 164-259 (interim
prerelease), 302-336 (protected merge policy), 354-419 (recovery).

**Keep the schema-v2 contract paragraphs** (lines 19-40): ten distributable files plus
the manifest, three downloaded consumers, Linux history/archive scan, publication gate,
no signing. These are asserted by `tests/workflow/test_ci_policy.py:913-940`.

**Add the version-override section** next to the version-source statement (lines 3-6):

```markdown
The root `.release-please-manifest.json` is the release version source. The tip
value is the last released version (`0.2.3`); it is not the override. Force the
next official version with an empty commit whose body carries `Release-As: 0.4.0`.
Do not add the deprecated `release-as` config key and do not hand-edit the
manifest to `0.4.0`. Release Please writes `0.4.0` in its release PR; the release
workflow then requires the tag, source commit and manifest version to agree.
```

**Update stale status lines** (lines 89-94, 175, 251-259, 268-274): replace "Player
delivery and anonymous-download qualification remain pending" and the interim
`v0.4.1-player.1` runbook with the official v0.4.0 schema-v2 outcome. Do not delete the
interim runbook outright; mark it historical if it is kept. Preserve the exact protected-merge
phrases (`strict up-to-date branches`, `independent GSD code review`, `Any head change`,
`native auto-merge`, `measured merge contention`, `security-review threat dispositions`,
`This local validator does not fetch GitHub receipts or grant merge`).

---

### `docs/rights-inventory.md` (config, rights inventory)

**Analog:** the document's own single JSON block (lines 85-…; the fixture-manifest row is
line 122).

**Cascade step 2 (after the fixture manifest is committed):** update the one outer row for
the fixture manifest:

```json
{"path":"tests/fixture/rights-manifest.json","sha256":"<new fixture sha256>","bytes":<new bytes>,"kind":"fixture-rights-manifest","license":"MIT","rights":"affirmative","source_revision":"<commit that introduced the new fixture manifest>", ...}
```

`source_revision` must be an ancestor of the checked head whose blob at that path equals
the recorded bytes — cite the fixture-manifest commit. The loader is
`tools/public_content.py:454-469`; the validator is `validate_repository_inventory`
(`tools/public_content.py:471-484`).

---

### `tests/fixture/rights-manifest.json` (config, fixture rights)

**Analog:** `frontend_continuation.source_files` rows, e.g. lines 601-607 (README),
646-652 (first-play), 709-715 (releasing).

**Cascade step 1 (commit first):** for each edited tracked doc, update its row's
`bytes`, `sha256`, and `source_revision`:

```json
{
  "path": "README.md",
  "bytes": 4563,
  "sha256": "eded33ebde5a660fddee11337181c850476e24e54e372417f87222b00ae0f507",
  "license": "MIT",
  "notice": "LICENSE",
  "provenance": "Original Glueyneo player/source overview for the selected MVS profiles; no commercial media, production BIOS payloads, or private captures.",
  "source_revision": "c58b4a4d27468a51cac60b6cbdbb3a5b44d0f2dd"
}
```

The doc rows currently present are README, `docs/audio-contract.md`,
`docs/evidence-schema.md`, `docs/first-play.md`, `docs/first-playable-build.md`,
`docs/frontend-continuation.md`, `docs/mvs-media.md`, `docs/native-save.md`,
`docs/native-state.md`, `docs/ownership-and-errors.md`, `docs/releasing.md`,
`docs/testing.md`. `docs/install-macos.md` is **not** in this list; it is still scanned for
private paths, so no fixture row is required for it.

**Validation semantics** — `tools/verify_playable.py:2231-2415`:
- the checked-head bytes must equal the recorded size/digest;
- the cited revision must resolve, be an ancestor of the checked head, and its blob at the
  path must equal the recorded bytes;
- the outer rights row must pin the complete manifest (see the inventory step above).

Run `python3 tools/verify_playable.py --check-docs` after the rebind commit.

---

### `docs/native-save.md` (docs, measured identity row)

**Analog:** line 312:

```markdown
| `save_source_identity_sha256` | measured | `15b256dfdec74ad1d3e4894b67dbbe39f3adca628dbdc422bf3eef5ee4a0469a` |
```

**Only touch this if the save source bytes change.** The identity is computed over
`SAVE_SOURCE_PATHS` (`tools/verify_sdk.py:144-156`) by
`save_source_identity` (`tools/verify_sdk.py:3191-3197`):

```python
source_material = b"".join(
    relative.encode("utf-8") + b"\0" +
    evidence.sha256_file(root / relative).encode("ascii") + b"\n"
    for relative in sorted(SAVE_SOURCE_PATHS))
return evidence.sha256_bytes(source_material)
```

The merge resolution above leaves every `SAVE_SOURCE_PATHS` file byte-identical to branch
HEAD. Verify with `python3 tools/verify_sdk.py --suite save`; if the measured value differs,
update this row (and the corresponding registration expectations, which read the doc row
dynamically in `tests/sdk/test_save_registration.py`).

---

### `docs/history-allowlist.json` (config, history allowlist)

**Analog:** current file (`base_revision` at line 2, rows at line 3, schema/scope at
1187-1188).

**Pattern:** never hand-edit. After the merge, regenerate with
`python3 tools/verify_playable.py --history-allowlist write --base origin/main`, then
confirm `--history-allowlist ci --base origin/main`. The CI job runs exactly this check
(`.github/workflows/ci.yml:194-199`).

---

### `tests/consumers/check_package.py` (test tool, README contract)

**Analog:** `check_readme_links_and_contracts` at lines 1332-1391; cases
`case_docs_readme`/`case_capabilities` at 1432-1478.

**Edit pattern:** change only the release-boundary phrases that become false, and keep the
positive control strong. The current required claims are quoted in the README section
above. `case_capabilities` also calls the same function, so both the `sdk_package_docs`
and `sdk_package_capabilities` CTests must stay green.

**Do not weaken the exclusion list** at lines ~1415-1424 (`board behavior`, `commercial
game or BIOS compatibility`, `video`, `audio`, `public snapshots`, `replay`, `durable
saves`, `CPU plugins`, `gameplay performance`) — those remain true for v0.4.0.

---

### `tools/verify_playable.py` (tool, docs gate)

**Analog:** `_player_contract_errors` lines 993-1139; `check_player_docs` 1142-1178.

**Edit pattern:** update the README boundary assertion at lines 1105-1108 in lockstep with
README and `check_package.py`, and keep the deliberate positive controls at lines 1121-1139
(extension, firmware, controls, install path). The control list must still reject each
mutation; if the README phrase changes, update the assertion string, not the control set.

---

### `tests/workflow/test_release_identity.py` (test, release workflow contract)

**Analog:** itself. If the phase adds a version assertion, extend this file rather than
creating a new tracked test (a new `tests/` file would need a `TEST_SOURCE_PATHS` entry or
an affirmative rights row).

**Existing assertions to preserve** (lines 157-167, 262-267):

```python
self.assertEqual(manifest['schema_version'], 2)
manifest_names = {row['name'] for row in manifest['assets']}
self.assertEqual(manifest_names, {
    'glueyneo-source-0.2.0.tar.gz',
    *(f'glueyneo-sdk-0.2.0-{profile}.tar.gz'
      for profile in ('linux-x86_64', 'macos-arm64', 'windows-x86_64')),
    *(name for profile in ('linux-x86_64', 'macos-arm64', 'windows-x86_64')
      for name in (f'glueyneo-player-0.2.0-{profile}.tar.gz',
                   f'glueyneo-player-0.2.0-{profile}.tar.gz.sha256')),
})
...
self.assertIn('path: build/release-assets/*', workflow)
for profile in ('linux-x86_64', 'macos-arm64', 'windows-x86_64'):
    archive = f'glueyneo-player-${{RELEASE_VERSION}}-{profile}.tar.gz'
    self.assertIn(archive, stage)
    self.assertIn(archive + '.sha256', stage)
```

These tests pass at the current branch HEAD (9 tests, verified this session).

---

### `tests/workflow/test_release_recovery.py` (test, release workflow contract)

**Analog:** itself. Preserve the pinned-action and matrix assertions at lines 319-399
(release-please `5c625bf…`, App token `bcd2ba4…`, `draft: true`, three platform names,
`validate-draft`/`verify-download`, lane/runner/compiler identity). 23 tests pass at HEAD.

---

### `tests/workflow/test_build_identity.py` (test, manifest/version source)

**Analog:** itself. This is the executable proof that the manifest version reaches the
core and `.info`:

```python
version = json.loads((self.source / ".release-please-manifest.json").read_text())["."]
display = f"{version} (source {commit})"
...
self.assertIn(f'#define GLUEYNEO_BUILD_DISPLAY_VERSION "{display}"', header)
self.assertIn(f'display_version = "{display}"', info)
```

No change is needed for the merge; it derives the version dynamically. It must pass at the
frozen HEAD before the controls.

---

### `tests/libretro/test_lb2_frontend.py` and `tests/libretro/test_retroarch_smoke.py` (test, control receipts)

**Analog:** themselves. These bind the receipt contracts that the private phase15 runs must
satisfy.

**LB2 receipt/manifest contract** — `tests/libretro/test_lb2_frontend.py:4811-4817`:

```python
manifest = route.load_manifest(self.write_manifest(), self.output)
receipt_path, receipt = self.make_receipt(manifest)
...
with self.assertRaises(route.QualificationError):
    route.validate_receipt(manifest, self.output)
```

and the live-route downgrade at 4856-4871 (an invalid receipt turns a pass into
`status: fail`, `stage: receipt`, `reason: private-route-receipt-did-not-pass-contract`).

**Private-state receipt boundary** — `tests/libretro/test_retroarch_smoke.py:1746-1756`
and the allowlist at 1935-1953. The receipt prints only
`{"mode": "private-state", "status": "pass|fail|blocked_or_unknown"}`; the full private
report stays owner-only.

Do not modify these tests unless the tracked tools change. The phase's private wrappers
must produce receipts that these validators accept.

---

## Shared Patterns

### Version authority (apply to the release-prep commit, docs, and release tests)
**Source:** `release-please-config.json:1-12`, `tools/workflow/release_identity.py:16-60`,
`tools/release_manifest.py:262-274`, `CMakeLists.txt:3-27`.

```json
{
  "$schema": "https://raw.githubusercontent.com/googleapis/release-please/v17.3.0/schemas/config.json",
  "include-component-in-tag": false,
  "packages": { ".": { "release-type": "simple", "include-v-in-tag": true,
                       "draft": true, "force-tag-creation": true } }
}
```

Release-prep operation (run after all tracked changes, before freezing HEAD):

```bash
git commit --allow-empty \
  -m "chore(release): prepare v0.4.0" \
  -m "Release-As: 0.4.0"
```

Then verify the config still creates a draft and forces the tag:

```bash
python3 -c 'import json; c=json.load(open("release-please-config.json")); p=c["packages"]["."]; assert p["draft"] is True and p["force-tag-creation"] is True'
```

Do not use the deprecated `release-as` config key; do not manually tag.

### Release workflow contract (apply to any workflow/tooling edit)
**Source:** `.github/workflows/release.yml` (jobs at lines 30/127/214/344/460/571/654).
- Trusted jobs (`release-control`, `stage-release`, `publish-release`) check out
  `${{ github.sha }}` and receive the scoped App token.
- Build/consumer jobs check out `${{ needs.release-control.outputs.commit }}` and receive
  no secrets.
- Staging downloads the private draft, verifies bytes, and uploads an immutable artifact.
- Three downloaded-consumer jobs rebuild the source offline and run installed consumers.
- Publication requires `commit == workflow_commit`, all three consumers green, and
  `push` or `publish=true`.
- `release-policy` fails when a publication was expected and any consumer is skipped.

### Rights cascade (apply to every tracked doc/source edit)
**Source:** `tools/verify_playable.py:2231-2415`, `tools/public_content.py:471-484`,
`docs/rights-inventory.md:85-122`.

Order is fixed:
1. Commit the doc/source edit.
2. Rebind the fixture-manifest row (`bytes`, `sha256`, `source_revision` = step-1 commit).
3. Commit the fixture manifest.
4. Rebind the inventory outer row for the fixture manifest (`sha256`, `bytes`,
   `source_revision` = step-3 commit).
5. Commit the inventory.
6. Run `python3 tools/verify_playable.py --check-docs`,
   `python3 -c 'import tools.public_content as p; p.validate_repository_inventory()'`,
   and `python3 tools/verify_sdk.py --suite save`.

Do not widen the rebind to unrelated rows.

### Host-readiness and foreground-control gate (apply to all controls)
**Source:** `build/phase12/host-readiness.json` (ignored; currently
`recorded_at: 2026-12-14T20:55:33Z`, stale for this phase).

Fresh record shape:

```json
{"schema": 1, "unlocked": true, "available": true, "confirmed_by_user": true,
 "recorded_at": "<fresh UTC timestamp>"}
```

Record it immediately before the first foreground control; stop if the screen is locked,
the host is busy, or a non-owned RetroArch process is present. The MSX route additionally
needs macOS event-posting access (`CGPreflightPostEventAccess` in
`local/qualification/phase08-zip-terminal-run.zsh`, ignored).

### Path-free private evidence (apply to receipts and logs)
**Source:** `tools/public_content.py:26-28`, `tools/mvs/qualify_local_lb2.py:2145-2160`.
- Manifests must live under ignored paths (`/local/` and `/build/` are ignored;
  `.gitignore:9,17`).
- `load_manifest` rejects a manifest that is not ignored, is a symlink, or has loose
  permissions.
- Receipts must be path-free; private media/captures stay ignored and are never committed.

---

## Contract Test Map (the exact tests that bind release, version, and receipts)

| Binding | Test file / function | Exact command |
|---|---|---|
| Release workflow identity, staging, publish, schema-v2 inventory | `tests/workflow/test_release_identity.py` | `python3 tests/workflow/test_release_identity.py` (9 tests) |
| Release-please action pins, draft config, matrix lanes, draft verification | `tests/workflow/test_release_recovery.py` | `python3 tests/workflow/test_release_recovery.py` (23 tests) |
| Recovery build reuse and packaging-helper blob | `tests/workflow/test_release_build_reuse.py` | `python3 tests/workflow/test_release_build_reuse.py` (18 tests) |
| Manifest version → core/info identity | `tests/workflow/test_build_identity.py` | `python3 tests/workflow/test_build_identity.py` |
| CI aggregate, release-policy docs, App variable | `tests/workflow/test_ci_policy.py` | `python3 tests/workflow/test_ci_policy.py --hosted` (CI) / `python3 tools/verify_sdk.py --suite ci-policy` |
| README release boundary | `tests/consumers/check_package.py` (`case_docs_readme`, `case_capabilities`) | `python3 tests/consumers/check_package.py --case docs-readme` and `--case capabilities` |
| README/first-play contract + docs gate | `tools/verify_playable.py` (`_player_contract_errors`, `check_docs`) | `python3 tools/verify_playable.py --check-docs` |
| Staged/platform/public-download delivered bytes | `tests/consumers/test_delivery_contract.py` | `--mode platform --distribution staged`, `--mode public-download` |
| Installed consumer + `player-core-system-info` | `tests/consumers/test_release_consumer.py` | `python3 tests/consumers/test_release_consumer.py --verify-downloaded ...` |
| Rights inventory / history | `tools/public_content.py`, `tests/workflow/test_public_content.py` | `python3 -c 'import tools.public_content as p; p.validate_repository_inventory()'`; `python3 tools/verify_playable.py --history-allowlist ci --base origin/main` |
| LB2 receipt/manifest contract | `tests/libretro/test_lb2_frontend.py` | `python3 tests/libretro/test_lb2_frontend.py` (focused) |
| Private-state receipt boundary | `tests/libretro/test_retroarch_smoke.py` | `python3 tests/libretro/test_retroarch_smoke.py` |
| Save identity | `tools/verify_sdk.py` + `tests/sdk/test_save_registration.py` | `python3 tools/verify_sdk.py --suite save` |

The release-recovery CI suite is defined at `tools/verify_sdk.py:3635-3644` and discovers
`tests/workflow/test_release_*.py`.

---

## Regression-Control Patterns (private phase15 tree)

### `local/qualification/phase15/allocate_fresh_manifests.py` (IGNORED)
**Tracked analog for the schema:** `tools/mvs/qualify_local_lb2.py:2145-2260`.
**Private template:** `build/phase09/allocate_fresh_manifests.py` (IGNORED — do not commit).

Copy the template's shape:

```python
from tools.mvs import qualify_local_lb2 as route
base = Path('local/qualification/phase09/task01-input-compat-...-manifest.json')
route.load_manifest(base, None, allow_current_code=True)
prefix = 'current-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:12]
root = Path('local/qualification/phase15')
...
route.load_manifest(path, output)
```

Adapt the root/prefix to `phase15` and re-pin `core`, `observed_core`, `witness`,
`route_tool` to the post-merge HEAD bytes. The strict schema is enforced by
`load_manifest`:

```python
set(value) != {"schema", "selected_media", "game_zip", "bios_zip",
               "core", "observed_core", "witness", "route_tool", "frontend",
               "configuration", "route", "output_dir", "bios_source",
               "shared_screenshot_directory", "visual_reference",
               "selector_parent_reference"}
```

**Hazard — pinned-core path is phase09-hardcoded.** `load_manifest` accepts cores under
`build/owned-debug` or `local/qualification/phase09/pinned-cores` (lines 2215-2244). For
phase15 you can either:
- point the fresh manifests at `build/owned-debug/glueyneo_libretro*.dylib` (no tracked
  change; simplest), or
- change the tracked pin root to a phase-agnostic path (requires a rights rebind and a
  `tests/libretro/test_lb2_frontend.py` update).

Prefer the first unless a stable private pin is required. Do not commit the manifests.

### `local/qualification/phase15/run-controls.zsh` (IGNORED)
**Private template:** `local/qualification/phase08-zip-terminal-run.zsh` (IGNORED).
**Tracked CLI analogs:** `tools/mvs/qualify_local_boot.py:8667-8729`,
`tools/mvs/qualify_local_lb2.py:11415-11424`, `tools/mvs/qualify_local_state.py:396-410`,
`tests/libretro/retroarch_smoke.py:12668-12692`.

Wrapper conventions to copy from the phase08 launcher:
- `set -u`, refuse to overwrite an existing report/log, generate a nonce, and tee a log.
- Preflight read-only checks before any frontend launch.
- `cmake --preset owned-debug ...` then build `glueyneo_libretro` (or the observation
  target for the continuation route).
- Print `report=` and `log=` and record the exit status.
- Never put the launcher under a tracked path (it contains an absolute repo root).

Control command shapes (from the tracked tools):

```sh
# MSX route (Phase 08 ZIP/BIOS campaign)
python3 tools/mvs/qualify_local_boot.py \
  --active-scene frontend \
  --scene-contract local/qualification/phase06-contract.json \
  --sound-contract local/qualification/phase07-sound-contract.json \
  --content-route zip \
  --zip-input-manifest local/qualification/phase08-inputs.json \
  --phase08-report <fresh-private-report>

# LB2 accepted order: input-compatibility -> route -> audio prepare -> audio -> finalize
# -> continuation -> policies, then the five no-launch validators.
python3 tools/mvs/qualify_local_lb2.py --mode route \
  --input-manifest <fresh-route-manifest> --output-dir <fresh-route-output>
python3 tools/mvs/qualify_local_lb2.py --mode route \
  --input-manifest <fresh-route-manifest> --output-dir <fresh-route-output> --validate-receipt
# ... audio / continuation / policies with --validate-receipt each

# MSX state/continuation contract
cmake --preset owned-debug -DGLUEYNEO_LIBRETRO_CONTINUATION_OBSERVATIONS=ON
cmake --build --preset owned-debug --target glueyneo_libretro_observed sdk_state_process
python3 tests/libretro/retroarch_smoke.py \
  --retroarch "$GLUEYNEO_RETROARCH_APP" \
  --core build/owned-debug/glueyneo_libretro.dylib \
  --observed-core build/owned-debug/glueyneo_libretro_observed.dylib \
  --content "$GLUEYNEO_PRIVATE_MVS_BUNDLE" \
  --private-contract "$GLUEYNEO_PRIVATE_SCENE_CONTRACT" \
  --witness build/owned-debug/sdk_state_process \
  --continuation-route private-state \
  --report "$GLUEYNEO_FRONTEND_WORK/private-state.json" \
  --timeout 120

# Isolation controls
ctest --test-dir build/owned-debug -R '^(sdk_state_isolation|mvs_lb2_isolation_contract|sdk_state_process)$' --output-on-failure --no-tests=error
python3 tools/verify_sdk.py --suite sanitizer
```

### `build/phase15/host-readiness.json` and `build/phase15/**` (IGNORED)
Copy the `build/phase12/host-readiness.json` shape and the phase09 receipt/output
conventions. Preserve failed/incomplete runs; never relabel an older receipt as current.

---

## No Analog Found

| File / operation | Role | Data Flow | Reason |
|---|---|---|---|
| `Release-As: 0.4.0` release-prep commit | git operation | batch | No file; release-please's footer parser is the implementation. Document it in `docs/releasing.md`. |
| Official v0.4.0 publication | CI outcome | event-driven | No local analog; the existing `release.yml` jobs are the implementation. Do not add a parallel release path. |
| A new tracked release-contract test | test | — | Not required: the existing tests derive version/assets from the manifest and workflow. If one is added, register it in `tools/public_content.py:TEST_SOURCE_PATHS` or add an affirmative rights row. |
| `docs/install-macos.md` official layout | docs | transform | No existing official-install doc; use the player archive layout from `tools/release_manifest.py` and the verified sidecar format. |

---

## Tracked-vs-Ignored Hazards

1. **`build/` and `local/` are gitignored** (`.gitignore:9,17`). All phase15 manifests,
   overlays, receipts, captures, logs, and launchers belong there. Never `git add -f` them.
2. **The phase08 launcher contains a hardcoded absolute repository root** (a personal local path).
   Keep the phase15 launcher ignored; never copy it into a tracked path.
3. **The worktree is dirty at mapping time**: `.planning/HANDOFF.json` and
   `v0.3-MILESTONE-AUDIT.md` are deleted, several `.planning`/`AGENTS.md` files are
   modified, and six untracked files exist. Commit or stash these before `git merge`;
   the merge will refuse otherwise.
4. **`.planning` conflicts are the bulk of the 450 conflicts.** Resolve ours and accept
   main-only `.planning` additions; do not spend the release on reconciling planning
   history. The only main-only non-planning file is `CHANGELOG.md`.
5. **New tracked tests/docs trigger the rights cascade.** A new `tests/` path is a rights
   candidate unless listed in `tools/public_content.py:TEST_SOURCE_PATHS`; a new `docs/`
   path needs a fixture-manifest row. Prefer editing existing files.
6. **The private controls are source evidence, not delivered-byte evidence.** They are
   built at the PR head with the manifest at `0.2.3`; the release PR then writes `0.4.0`
   and changes the core bytes. Record both identities and do not claim the private core
   hash equals the released core hash.
7. **The hosted release path is unproven on this lineage.** Preserve a failed draft and
   recover with `workflow_dispatch` + `reuse_build_run`; never delete or replace assets.

---

## Metadata

**Analog search scope:** repository root, `docs/`, `tools/`, `tests/`, `.github/workflows/`,
`cmake/`, and the ignored `build/phase09`/`local/qualification` private trees.
**Files scanned:** ~60 (read or grepped); 17 tracked analogs read in detail.
**Tracked-source gate:** every tracked analog path above is `git ls-files`-verified. The
only ignored paths named are explicitly labeled `(IGNORED)` private templates/evidence.
**Pattern extraction date:** 2026-12-15.
