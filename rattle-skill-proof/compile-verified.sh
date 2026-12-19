#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
IMAGE="ghcr.io/rattle-tools/rattle:0.1.0"

# Rattle upstream currently targets Linux x86-64/AVX2. On Apple Silicon,
# Docker's amd64 emulation may fail with Illegal instruction.
docker run --rm --platform linux/amd64 \
  -v "$(dirname "$ROOT")":/workspace \
  -w "/workspace/$(basename "$ROOT")" \
  "$IMAGE" bash -lc '
    set -euo pipefail
    printf "%s\n" "common --override_module=rattle=/opt/rattle/rattle" >> /root/.bazelrc
    bazel build //verified:verified_policy
  '
