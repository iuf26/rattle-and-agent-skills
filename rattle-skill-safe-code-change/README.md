# Minimal Rattle behavioral-policy proof for an Agent Skill

This experiment models two rules for a repository-change skill:

1. The skill may write only after the target was inspected.
2. The skill may report success only after tests pass.

The policy is in `verified/src/lib.rt`. Its contracts are the behavior claims:

- `can_write` may return `true` only for state `1` (`inspected`).
- `can_report_success` may return `true` only when `tests_passed` is true.

`rejected/src/lib.rt` deliberately returns `true` for every write request while
keeping the same contract. Rattle should reject that package because the code
cannot satisfy the policy for all possible states.

## What this proves

The Rattle build checks that the policy implementation satisfies its formal
behavior contracts. It does not yet execute Claude/Copilot or touch a real
repository. A later adapter would convert real tool events into these states
and call this policy before allowing a tool action.

## Build

The upstream Rattle toolchain currently targets Linux x86-64 with AVX2. On an
Apple Silicon Mac, use Docker's amd64 emulation:

```sh
docker run --rm -it --platform linux/amd64 \
  -v "$PWD":/workspace \
  ghcr.io/rattle-tools/rattle:0.1.0
```

Inside the container:

```sh
cd /workspace/rattle-skill-safe-code-change
echo 'common --override_module=rattle=/opt/rattle/rattle' >> ~/.bazelrc
bazel build //verified:verified_policy
bazel build //rejected:rejected_policy   # expected to fail
```

The Docker image is a community-maintained distribution of the Rattle
compiler, not an Anthropic release. Rattle itself is a research preview and
not security-audited; do not use this experiment as a production security
boundary.

## Run the proof on GitHub Actions

This repository includes `.github/workflows/rattle-skill-proof.yml`. Push the
repository to GitHub, open **Actions**, select **Rattle skill policy proof**,
and choose **Run workflow**. The workflow uses `ubuntu-24.04`, installs
`rattle-tools/setup-rattle@v1`, proves `//verified:verified_policy`, and checks
that `//rejected:rejected_policy` fails.

The GitHub runner is required because the current toolchain supports Linux
x86-64 with AVX2; the Apple-Silicon Docker emulation path fails with
`Illegal instruction` before the proof build starts.
