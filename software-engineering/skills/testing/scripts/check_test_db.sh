#!/usr/bin/env bash
# Readiness only. Verify run ownership independently before invoking this probe.
set -euo pipefail

if [[ "${1:-}" = --help ]]; then
    echo "Usage: set TEST_DATABASE_URL or DATABASE_URL_TEST, then run check_test_db.sh"
    echo "Checks a PostgreSQL or MySQL server. Does not verify database identity or access."
    exit 0
fi
if [[ -z "${TEST_DATABASE_URL:-${DATABASE_URL_TEST:-}}" ]]; then
    echo "ERROR: a dedicated test URL is required." >&2
    exit 1
fi

# Never put the URL or credentials on a command line. Reject connection options
# whose destination could differ from the URL authority.
exec python3 - <<'PY'
import os
import re
import shutil
import subprocess
import sys
from urllib.parse import urlsplit

try:
    url = urlsplit(os.getenv("TEST_DATABASE_URL") or os.environ["DATABASE_URL_TEST"])
    host = url.hostname
    if not host or host.startswith("-") or url.query or url.fragment:
        raise ValueError
    if not re.fullmatch(r"/[A-Za-z0-9_.-]+", url.path):
        raise ValueError
    if any(ch in host for ch in ",/%") or any(ch.isspace() for ch in host) or url.port == 0:
        raise ValueError
    port = url.port
except ValueError:
    sys.exit("ERROR: expected a single explicit server and database without URL options.")

if url.scheme in {"postgres", "postgresql"}:
    command = ["pg_isready", "-h", host, "-p", str(port or 5432), "-t", "3"]
    if not shutil.which(command[0]):
        command = ["psql", "-X", "-w", "-h", host, "-p", str(port or 5432),
                   "-d", url.path[1:], "-c", "SELECT 1"]
elif url.scheme == "mysql":
    command = ["mysqladmin", "--no-defaults", "--protocol=TCP", "-h", host,
               "-P", str(port or 3306), "--connect-timeout=3", "ping"]
else:
    sys.exit("ERROR: unsupported server scheme. No readiness check performed.")

if not shutil.which(command[0]):
    print("ERROR: missing database client.", file=sys.stderr)
    sys.exit(3)
try:
    result = subprocess.run(command, env={"PATH": os.environ["PATH"]}, timeout=5,
                            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL)
except subprocess.TimeoutExpired:
    sys.exit(2)
if result.returncode:
    sys.exit(2)
print("Server responded. Database identity, isolation and access are unverified.")
PY
