from common import *
import subprocess,re
def main():
 command=[sys.executable,'-B','-m','unittest','discover','-s',str(HERE),'-p','test_*.py','-v']
 r=subprocess.run(command,cwd=HERE,capture_output=True,text=True)
 note(HERE/'TEST_RESULTS.log',r.stdout+r.stderr)
 n=int(re.search(r'Ran (\d+) tests',r.stderr).group(1))
 save(HERE/'TEST_RESULTS.json',dict(command=command,exit_code=r.returncode,tests=n,passing=n if r.returncode==0 else None,evidence='TEST_RESULTS.log',experimental_validation=False,earlier_failure='Initial analytic test incorrectly wrote 7.75 instead of 2+3/2+4/2+5/4=6.75; only test arithmetic corrected. No native input, result, threshold or pressure changed.'))
 print(n,'tests, return',r.returncode)
 if r.returncode:raise RuntimeError('Tests failed')
if __name__=='__main__':main()
