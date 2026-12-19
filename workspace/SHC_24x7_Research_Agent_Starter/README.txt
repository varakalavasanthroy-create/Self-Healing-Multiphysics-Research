SHC 24x7 Starter — Windows SQLite cleanup hotfix

Symptom: unittest errors with PermissionError [WinError 32] in
TemporaryDirectory cleanup for controller_data/research_control.sqlite3.

Cause: sqlite3.Connection used with `with connect() as c:` commits/rolls back
but does NOT itself close the file handle; Windows prevents deletion.

Install:
1) Make sure the SHC controller is NOT currently listening on its configured port (default 8765).
2) Unzip fix_sqlite_windows.py into your existing SHC_24x7_Research_Agent_Starter folder.
3) In that folder, run:
   py -3.12 .\fix_sqlite_windows.py
   py -3.12 -m unittest discover -s tests -v
4) Expect 5 tests, OK. Run your original controller only after they pass.

The patcher checks the expected source code before modifying it, makes a
backup of shc_controller.py, and never touches config.json, data, research
files, or ANSYS/MATLAB outputs. If source layout differs, it aborts safely.
