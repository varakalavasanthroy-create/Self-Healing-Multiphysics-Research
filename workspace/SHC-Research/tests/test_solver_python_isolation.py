"""Real child interpreter check for the ANSYS embedded-Python path conflict."""
import json
import os
import subprocess
import sys
import unittest

class PythonIsolation(unittest.TestCase):
    def test_solver_child_ignores_incompatible_embedded_python_environment(self):
        env=os.environ.copy();env['PYTHONHOME']='C:/Program Files/ANSYS Inc/v261/commonfiles/CPython/3_10/winx64/Release/python';env['PYTHONPATH']=env['PYTHONHOME']+'/Lib'
        child=subprocess.run([sys.executable,'-E','-c','import argparse,re,json,sys;print(json.dumps({"minor":sys.version_info.minor,"regex_file":re.__file__}))'],env=env,capture_output=True,text=True,timeout=15)
        self.assertEqual(child.returncode,0,child.stderr);result=json.loads(child.stdout);self.assertEqual(result['minor'],sys.version_info.minor);self.assertNotIn('3_10',result['regex_file'])

if __name__=='__main__':unittest.main()
