# Releasing the BOM (CWBA-1313)

The BOM version is the Helix server version. It is released with the workflow **release** (`.github/workflows/release.yml`).
Nothing is released by a pull request or a merge. A real release needs the written yes of the user and the approval of the
`release` environment's reviewer.

1. Release the platform units first (pentaho-platform, workflow `release-unit`: parent, api, then server and security-web).
2. Run `scripts/bom.py update-from-platform <pentaho-platform checkout>` and merge the result as a normal pull request, so
   `platform-units.txt` and `registry-pins.txt` name released versions only.
3. Run the workflow. Without a version it uses `VERSION` without `-SNAPSHOT` for the first release, and later the last tag
   `helix-X.Y.Z` raised by the highest `bump:*` label of the pull requests merged since (`scripts/next-version.sh`;
   `bump:none` never produces a version; a merged pull request without exactly one bump label stops a real run).
4. `publish` waits for the approval of `release`, commits "Release X.Y.Z", tags `helix-X.Y.Z`, deploys the pom to this repository's
   GitHub Packages (`https://maven.pkg.github.com/crosswalk-helix/helix-bom`), puts `VERSION` on the next snapshot, pushes
   both commits and the tag in one atomic push and creates the GitHub release with the pom, the two lists and their `.sha256`.

A real run starts only from `main`, and stops while `platform-units.txt` or `registry-pins.txt` still has a `-SNAPSHOT`.

## Dry run
Run the workflow with `dry-run` checked (any branch). Nothing is committed, tagged or published and the environment is not used.
The summary shows the version, the next snapshot and how many lines are still at a `-SNAPSHOT`; a `rehearsal` job keeps the files a
release would publish, with their sha256, as an artifact for 7 days.

## The owner's steps
- `RELEASE_DEPLOY_KEY` (deploy key and secret) is needed only if a ruleset on `main` ever refuses `GITHUB_TOKEN`. Today there is
  none; without the secret the checkout uses the token.
- Bump labels and a bump-label check on pull requests are not set up in this repository yet. The first release does not need them;
  a second one does.
