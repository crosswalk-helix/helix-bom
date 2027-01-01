#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 CrossWalk Data
# SPDX-License-Identifier: LicenseRef-CrossWalk-Proprietary
#
# Semantic version of the BOM, which is the Helix server version (CWBA-1308). VERSION is the single source of truth; this
# script copies it into pom.xml and checks that they agree. Same commands as the plugin repositories' version.sh.
#
#   scripts/version.sh                 print the current version (same as `get`)
#   scripts/version.sh set 0.2.0       set VERSION and pom.xml (X.Y.Z[-pre], e.g. 0.2.0-rc.1)
#   scripts/version.sh sync            copy VERSION into pom.xml
#   scripts/version.sh check           exit 1 when pom.xml disagrees with VERSION
#   scripts/version.sh valid 0.2.0     exit 1 unless the argument is a semantic version
#   scripts/version.sh release         print the release version: VERSION without -SNAPSHOT
#   scripts/version.sh next minor      print the next development version (patch|minor|major)
#
# pom.xml is generated (scripts/bom.py generate); `sync` only rewrites the project version, which generate also reads from VERSION.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION_FILE="$ROOT/VERSION"
SEMVER='^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(-[0-9A-Za-z-]+(\.[0-9A-Za-z-]+)*)?$'
die() { echo "version.sh: $*" >&2; exit 1; }
current() { [[ -f "$VERSION_FILE" ]] || die "no VERSION file"; tr -d ' \t\r\n' < "$VERSION_FILE"; }
valid() { [[ "$1" =~ $SEMVER ]] || die "'$1' is not a semantic version (X.Y.Z or X.Y.Z-prerelease)"; }
pom_version() { perl -0ne 'print $1 if m{<artifactId>helix-bom</artifactId>\s*<version>\s*([^<\s]+)\s*</version>}' "$ROOT/pom.xml"; }
set_pom() { V="$1" perl -0pi -e 's{(<artifactId>helix-bom</artifactId>\s*<version>)\s*[^<\s]+\s*(</version>)}{$1$ENV{V}$2}' "$ROOT/pom.xml"; }
cmd="${1:-get}"; [[ $# -eq 0 ]] || shift
case "$cmd" in
  get) current ;;
  valid) [[ $# -eq 1 ]] || die "usage: valid <version>"; valid "$1" ;;
  set) [[ $# -eq 1 ]] || die "usage: set <version>"; valid "$1"; echo "$1" > "$VERSION_FILE"; set_pom "$1" ;;
  sync) v="$(current)"; valid "$v"; set_pom "$v" ;;
  check) v="$(current)"; valid "$v"; found="$(pom_version)"
         [[ "$found" == "$v" ]] || die "pom.xml has $found, VERSION has $v"; echo "$v" ;;
  release) echo "$(current)" | sed 's/-SNAPSHOT$//' ;;
  next) [[ $# -eq 1 ]] || die "usage: next patch|minor|major"; v="$(current)"; v="${v%-SNAPSHOT}"; valid "$v"
        IFS=. read -r ma mi pa <<< "${v%%-*}"
        case "$1" in patch) echo "$ma.$mi.$((pa + 1))-SNAPSHOT" ;; minor) echo "$ma.$((mi + 1)).0-SNAPSHOT" ;; major) echo "$((ma + 1)).0.0-SNAPSHOT" ;; *) die "next needs patch, minor or major" ;; esac ;;
  *) die "unknown command '$cmd'" ;;
esac
