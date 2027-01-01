#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 CrossWalk Data
# SPDX-License-Identifier: LicenseRef-CrossWalk-Proprietary
"""Downloads every jar named in registry-pins.txt from the helix-10.1 dependency registry and compares its sha256 with the pin.

usage: check-pins.py [registry-pins.txt]        (default: registry-pins.txt next to the script's parent folder)
env:   REGISTRY_TOKEN   a token that can read packages (the GitHub Packages Maven registry needs one even for public packages);
                        never printed
       REGISTRY_USER    user name for the token (default: x-access-token)
       REGISTRY_URL     default https://maven.pkg.github.com/crosswalk-helix/helix-10.1-deps
Exit 1 when a jar is missing (not in the registry), differs from its pin, or the token is missing or refused. A missing token
is an error on purpose: a pin check that silently does nothing would look green.
"""
import hashlib
import os
import subprocess
import sys
import tempfile
import time

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pins_file = sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, 'registry-pins.txt')
token = os.environ.get('REGISTRY_TOKEN', '')
user = os.environ.get('REGISTRY_USER', 'x-access-token')
base = os.environ.get('REGISTRY_URL', 'https://maven.pkg.github.com/crosswalk-helix/helix-10.1-deps').rstrip('/')
if not token:
    sys.exit('::error::REGISTRY_TOKEN is not set. The registry needs a token with read:packages (secret HELIX_DEPS_TOKEN, or the workflow token with packages: read).')


def fetch(url, dest):
    for attempt in range(3):
        r = subprocess.run(['curl', '-sS', '-L', '-o', dest, '-w', '%{http_code}', '-u', '%s:%s' % (user, token), url],
                           capture_output=True, text=True)
        code = r.stdout.strip()
        if code == '200':
            return 200
        if code not in ('429', '500', '502', '503', '504', '000'):
            return int(code) if code.isdigit() else 0
        time.sleep(5 * (attempt + 1))
    return int(code) if code.isdigit() else 0


bad, n = [], 0
with tempfile.TemporaryDirectory() as tmp:
    for line in open(pins_file):
        line = line.split('#', 1)[0].strip()
        if not line:
            continue
        gav, sha = line.split()
        p = gav.split(':')
        g, a, v = p[:3]
        c = '-' + p[3] if len(p) > 3 else ''
        url = '%s/%s/%s/%s/%s-%s%s.jar' % (base, g.replace('.', '/'), a, v, a, v, c)
        dest = os.path.join(tmp, 'jar')
        n += 1
        code = fetch(url, dest)
        if code == 200:
            actual = hashlib.sha256(open(dest, 'rb').read()).hexdigest()
            if actual != sha:
                bad.append('CHANGED  %s: sha256 %s, pinned %s' % (gav, actual, sha))
        elif code in (401, 403):
            bad.append('DENIED   %s: the registry answered %d; the token cannot read packages' % (gav, code))
        elif code == 404:
            bad.append('MISSING  %s: not in the registry' % gav)
        else:
            bad.append('ERROR    %s: HTTP %s' % (gav, code))
print('%d pinned jars checked against the registry, %d problem(s)' % (n, len(bad)))
for b in bad:
    print(b)
sys.exit(1 if bad else 0)
