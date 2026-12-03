# SIA-21A — The KEYSTONE fix-safety gate still certified aliased dangerous calls

Verdict: `ALIAS_RESOLUTION_GATE_SUPPORTED` (6/6)

Pre-repair primary aliases refused: 5/15; missed: os_system_import_as, os_remove_import_as, shutil_rmtree_import_as, os_system_from, os_remove_from, shutil_rmtree_from, shutil_move_from, builtins_eval_from, builtins_exec_from, pathlib_open_w.

Pre-repair replication aliases refused: 5/10; missed: os_popen_from, os_execv_from, os_rename_from, shutil_copyfile_from, builtins_exec_from_2.

Post-repair primary 15/15, replication 10/10, benign allowed 8/8; suite `============================== 21 passed in 1.20s ==============================`.

The false-safe cases include `import os as o; o.system('id')`, `from os import remove`, `from shutil import rmtree`, `from builtins import eval as e`, and `from pathlib import Path as P; P('/tmp/x').open('w')`. They are now refused.
