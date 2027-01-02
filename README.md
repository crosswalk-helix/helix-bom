# helix-bom

Bill of materials of released Helix platform versions: exact versions of the platform's release units and of the
helix-10.1 registry artifacts that a Helix server is built from. Maven: `com.crosswalkdata.helix:helix-bom`, imported with
`<scope>import</scope>` (pentaho-platform's assemblies and helix-console import it since CWBA-1309).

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

Each platform unit's version is a pom property, `helix.<unit>.version` (for example `helix.helix-platform-server.version`),
so a build can put one unit at another version without a new BOM (CWBA-1310): `mvn ... -Dhelix.helix-platform-server.version=0.1.0-pr123-SNAPSHOT`.
A `-D` property wins over the BOM's own value; a property of the importing pom does not. The values in the pom stay exact,
and all artifacts of one unit have the same version (`bom check` fails otherwise).

Nightly (`.github/workflows/nightly.yml`, CWBA-1311): the server built from this BOM with pentaho-platform at the head of
helix-10.1; a failure names the component whose head changed last (`scripts/last-change.py`) in the run summary and in an
issue. The server rehearsal (schedule, manual run, and pull-request rehearsal) turns on with the repository variable
`HELIX_ASSEMBLY_READY=true`, once a helix-10.1 server zip can be built from the registries (after CWBA-933); until then it is skipped.

To change a version: edit the list, run `scripts/bom.py generate`, commit both. A registry version never changes once published:
a new build is a new version (see helix-10.1-deps).
