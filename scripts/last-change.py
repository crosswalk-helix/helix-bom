#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 CrossWalk Data
# SPDX-License-Identifier: LicenseRef-CrossWalk-Proprietary
"""Which component of a nightly server build changed last (CWBA-1311).

usage:
  last-change.py PLATFORM_DIR [BOM_DIR]   print a Markdown report and, as its last line, "last=<component>"

Components: the BOM itself (BOM_DIR, default this repository), and each platform release unit of the pentaho-platform
checkout (the modules scripts/version.sh lists for it; the parent unit is everything else). For each, the newest commit
that touched it, from git log of the checkouts (so they need enough history: the workflow fetches 200 commits). The
component with the newest commit is named as the one that changed last. When a build fails, that is the first suspect.
"""
import os
import subprocess
import sys

UNITS = ('helix-platform-api', 'helix-platform-server', 'helix-security-web')
# used when the checkout's scripts/version.sh has no `poms` command (before CWBA-1309)
FALLBACK = {
    'helix-platform-api': ['api'],
    'helix-platform-server': ['core', 'repository', 'repository-jackrabbit2', 'repository-oak', 'repository-oak-upgrade',
                              'repository-oak-migration', 'mondrian-jakarta', 'extensions'],
    'helix-security-web': ['helix-security-web', 'helix-security-web-plugin'],
}


def git(d, *args):
    return subprocess.run(['git', '-C', d] + list(args), capture_output=True, text=True, check=True).stdout.strip()


def last_commit(d, paths=None, exclude=None):
    """(unix time, short sha, subject) of the newest commit touching paths (all when None), or None"""
    spec = ['--'] + (paths or ['.']) + ['%s' % (':(exclude)' + p) for p in (exclude or [])]
    out = git(d, 'log', '-1', '--format=%ct%x09%h%x09%s', *spec)
    if not out:
        return None
    t, h, s = out.split('\t', 2)
    return int(t), h, s


def components(plat, bom):
    out = {}
    dirs = []
    for u in UNITS:
        vs = os.path.join(plat, 'scripts', 'version.sh')
        r = subprocess.run([vs, 'poms', u], capture_output=True, text=True) if os.path.exists(vs) else None
        paths = [os.path.dirname(p) for p in r.stdout.split()] if r and r.returncode == 0 and r.stdout.strip() else FALLBACK[u]
        dirs += paths
        out['pentaho-platform %s' % u] = last_commit(plat, paths)
    out['pentaho-platform helix-platform-parent (everything else)'] = last_commit(plat, None, dirs)
    out['helix-bom'] = last_commit(bom)
    return out


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    plat = sys.argv[1]
    bom = sys.argv[2] if len(sys.argv) == 3 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    comps = components(plat, bom)
    known = {k: v for k, v in comps.items() if v}
    print('| component | last commit | time (UTC) |\n|---|---|---|')
    for k, v in sorted(known.items(), key=lambda kv: -kv[1][0]):
        when = subprocess.run(['date', '-u', '-d', '@%d' % v[0], '+%Y-%m-%d %H:%M'], capture_output=True, text=True).stdout.strip() \
            or subprocess.run(['date', '-u', '-r', str(v[0]), '+%Y-%m-%d %H:%M'], capture_output=True, text=True).stdout.strip()
        print('| %s | %s %s | %s |' % (k, v[1], v[2].replace('|', '/')[:80], when))
    for k, v in comps.items():
        if not v:
            print('| %s | (no commit in the fetched history) | |' % k)
    last = max(known.items(), key=lambda kv: kv[1][0])[0] if known else 'unknown'
    print('\nChanged last: **%s**' % last)
    print('last=%s' % last)


if __name__ == '__main__':
    main()
