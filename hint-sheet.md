# Hint sheet: worker permission file

`worker-permissions.json` has three entries:

| Entry | Meaning |
|---|---|
| `identity` | Which workload this file is for. Don't change it. |
| `job` | What the worker is for. Read it before you decide what it needs. |
| `can_read` | A list of folders the worker may read. |

In `can_read`, `*` means "anything". So `storage/*` matches every folder under `storage`.

To allow one folder, write its exact path, for example `"storage/team-x"`. Keep the square brackets and the double quotes. A missing quote or comma makes the file invalid, and the test tells you which line.

Before you edit, ask: what does the `job` line say the worker needs? Give it that, and nothing else.
