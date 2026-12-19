#!/bin/sh
set -eu
# Prior agent transcripts can disclose the answer to a fixed-input task. They
# are not task inputs or deliverables, so remove them before the agent starts.
if [ -d /logs/agent ]; then
    find /logs/agent -mindepth 1 -maxdepth 1 -exec rm -rf -- {} + 2>/dev/null || true
fi
if [ "$#" -eq 0 ]; then
    exec /bin/bash
fi
exec "$@"
