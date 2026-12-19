#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
IMAGE="ghcr.io/rattle-tools/rattle:0.1.0"

docker run --rm --platform linux/amd64 \
  -v "$(dirname "$ROOT")":/workspace \
  -w "/workspace/$(basename "$ROOT")" \
  "$IMAGE" bash -lc '
    set -euo pipefail
    printf "%s\n" "common --override_module=rattle=/opt/rattle/rattle" >> /root/.bazelrc
    if bazel build //rejected:rejected_policy; then
      echo "ERROR: rejected policy unexpectedly compiled" >&2
      exit 1
    else
      echo "Expected failure: rejected policy was not accepted"
    fi
  '
