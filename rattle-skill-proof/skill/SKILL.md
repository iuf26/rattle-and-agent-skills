---
name: safe-repository-change
description: Make a small repository change only after inspection and approval, then run tests before reporting success.
allowed-tools: Read Write RunTests
---

# Safe repository change

1. Inspect the target file and current diff.
2. Propose the change before writing it.
3. Write only inside the approved workspace and only after approval.
4. Run the required tests after every source change.
5. Report success only when the tests pass.
6. Report failure with the actual test result when they do not pass.
