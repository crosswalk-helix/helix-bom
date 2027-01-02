# helix-bom

Bill of materials of released Helix platform versions: exact versions of the platform's release units and of the
helix-10.1 registry artifacts that a Helix server is built from. Maven: `com.crosswalkdata.helix:helix-bom`, imported with
`<scope>import</scope>` (the imports come with CWBA-1309; nothing imports it yet).

| File | What |
|---|---|
| `VERSION` | the Helix server version, `X.Y.Z-SNAPSHOT` until a release (starts at 0.1.0-SNAPSHOT) |
| `registry-pins.txt` | artifacts of the helix-10.1 dependency registry, exact version and sha256 of each jar (same format as the platform's `.github/ci/registry-pins.txt`) |
| `platform-units.txt` | artifacts of the platform's release units, with the unit's version (`-SNAPSHOT` for a unit without a release) |
| `pom.xml` | generated from the two lists by `scripts/bom.py generate`; do not edit |

Scripts (all need only Python 3 and, for the pin check, curl):

- `scripts/bom.py generate | check | update-from-platform <pentaho-platform checkout> | compare <pentaho-platform checkout>`
- `scripts/check-pins.py`: downloads every pinned jar from the registry and compares its sha256. Needs `REGISTRY_TOKEN` (a token that reads packages).
- `scripts/version.sh`: the server version, same commands as the plugin repositories.

CI (`.github/workflows/ci.yml`): `bom check`, `registry pins`, and `platform drift (report only)`. A range, a missing pin, a
pom that is not what the lists generate, or a jar whose sha256 differs from its pin fails. No release, tag or publish happens here.

Nightly (`.github/workflows/nightly.yml`, CWBA-1311): the server built from this BOM with pentaho-platform at the head of
helix-10.1; a failure names the component whose head changed last (`scripts/last-change.py`) in the run summary and in an
issue. The schedule waits for the repository variable `HELIX_ASSEMBLY_READY=true`; a manual run always runs.

To change a version: edit the list, run `scripts/bom.py generate`, commit both. A registry version never changes once published:
a new build is a new version (see helix-10.1-deps).
