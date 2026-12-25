# Preview Worker: Least-Privilege Practice

A local practice setup for narrowing a workload's access. The preview worker (`service-account-preview-worker`) has a permission file that decides which storage folders it may read. Synthetic files only; no cloud account.

| File | Purpose |
|---|---|
| `worker-permissions.json` | The worker's permissions. `can_read` lists the folders it may read. |
| `storage/team-a`, `team-b`, `team-c` | Six synthetic documents, two per team. |
| `worker_access.py` | `test`: one team-a read and one team-b read as the worker. `check`: writes `result-check.log`. `reset`: restores the original file. |
| `hint-sheet.md` | How to read `can_read`. |

```sh
python3 worker_access.py test     # before you change anything
# edit worker-permissions.json
python3 worker_access.py test     # after
python3 worker_access.py check
```

Every run is added to `worker-access.log`. Python 3 only, no installs.

**Limits:** this is a practice permission file, not a cloud provider's policy language. It shows the idea of narrowing a workload's scope; real clouds express scope with their own policy formats.
