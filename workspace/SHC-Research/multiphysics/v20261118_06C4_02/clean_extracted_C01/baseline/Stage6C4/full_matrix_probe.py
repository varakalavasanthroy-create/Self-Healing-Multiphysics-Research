"""Isolated read-only reader attempt; compiled-reader failure cannot lose evidence."""
from common import *
import subprocess
def main():
 p=HERE/'NATIVE_CONTACT_ATTEMPTS/AL_GAUSS/patch.full';digest=sha(p)
 code="from ansys.mapdl import reader; import sys; print('Opening FULL',flush=True); f=reader.read_binary(sys.argv[1]); print('Header parsed; reading stiffness',flush=True); dof,k,m=f.load_km(); print('Read shape',k.shape,flush=True)"
 r=subprocess.run([sys.executable,'-B','-u','-c',code,str(p)],capture_output=True,text=True,timeout=30)
 note(HERE/'NATIVE_FULL_READER_PROBE.log',r.stdout+r.stderr)
 save(HERE/'NATIVE_FULL_READER_PROBE.json',dict(command=[sys.executable,'-B','-u','-c',code,str(p)],exit_code=r.returncode,source_sha256=digest,source_unchanged=sha(p)==digest,full_native_conditioning='BLOCKED' if r.returncode else 'MATRIX_READ_ONLY_NOT_YET_SCALED_OR_QUALIFIED',native_solver_executed=False))
 print('Isolated FULL reader exit',r.returncode,'source unchanged',sha(p)==digest)
if __name__=='__main__':main()
