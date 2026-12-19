"""Run the unmodified bundled formatter on a new writable Windows workbook.

Windows os.chmod only represents the read-only flag. The helper's POSIX-only
fchmod step preserves writable mode on a new writable temporary file. For that
one case this process-local shim verifies both writable flags and leaves them
unchanged. Read-only source modes are rejected. No dependency files are edited.
"""
import os
from pathlib import Path
import runpy
import stat
import sys

assert os.name=='nt'
assert len(sys.argv)>1
workbook=Path(sys.argv[1])
assert workbook.is_file() and workbook.stat().st_mode&stat.S_IWUSR
helper=Path('C:/Users/Admin/.codex/plugins/cache/openai-primary-runtime/spreadsheets/26.1205.12249/skills/spreadsheets/container_tools/set_default_font.py')
if not hasattr(os,'fchmod'):
    def preserve_windows_writable_flag(fd,mode):
        assert mode&stat.S_IWUSR,'Read-only mode requires a separate supported path.'
        assert os.fstat(fd).st_mode&stat.S_IWUSR,'Temporary file unexpectedly read-only.'
    os.fchmod=preserve_windows_writable_flag
sys.argv=[str(helper),*sys.argv[1:]]
runpy.run_path(str(helper),run_name='__main__')
