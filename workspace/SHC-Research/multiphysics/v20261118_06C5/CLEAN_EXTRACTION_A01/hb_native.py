"""Strict assembled-real-symmetric Harwell-Boeing reader. No FULL C extension."""
from common import sha
import pathlib
import re,numpy as np
from scipy.sparse import csc_matrix,diags
def fmt(spec):
 m=re.fullmatch(r'\(\s*(?:(\d+)P,)?\s*(\d*)\s*([IDEFidef])\s*(\d+)(?:\.\d+)?(?:E\d+)?\s*\)',spec.strip())
 if not m:raise ValueError('Unsupported Fortran format '+spec)
 return int(m.group(2) or 1),m.group(3).upper(),int(m.group(4))
def decode(lines,spec,count,integer=False):
 repeat,kind,width=fmt(spec);result=[]
 for line in lines:
  for j in range(repeat):
   text=line[j*width:(j+1)*width].strip()
   if text:result.append(int(text) if integer else float(text.replace('D','E').replace('d','e')))
 if len(result)!=count:raise ValueError(f'HB field count {len(result)} != {count}')
 return np.array(result,dtype=np.int64 if integer else float)
def read(path):
 lines=pathlib.Path(path).read_text().splitlines()
 counts=[int(lines[1][i:i+14]) for i in range(0,70,14)];total,ptrn,indn,valn,rhsn=counts;typ=lines[2][:3].strip();dims=[int(lines[2][i:i+14]) for i in range(14,70,14)];nr,nc,nnz,elemental=dims
 if typ!='RSA' or nr!=nc or elemental!=0:raise ValueError('Unsupported HB type/shape '+typ)
 if total!=ptrn+indn+valn+rhsn:raise ValueError('HB card totals inconsistent')
 specs=[lines[3][:16],lines[3][16:32],lines[3][32:52],lines[3][52:72]];offset=5 if rhsn else 4
 if len(lines)!=offset+total:raise ValueError('Truncated/extra HB records')
 ptr=decode(lines[offset:offset+ptrn],specs[0],nc+1,True)-1;offset+=ptrn
 ind=decode(lines[offset:offset+indn],specs[1],nnz,True)-1;offset+=indn
 values=decode(lines[offset:offset+valn],specs[2],nnz);offset+=valn
 if ptr[0]!=0 or ptr[-1]!=nnz or np.any(np.diff(ptr)<0) or np.any(ind<0) or np.any(ind>=nr) or not np.isfinite(values).all():raise ValueError('Corrupt CSC structure')
 col=np.repeat(np.arange(nc),np.diff(ptr))
 if not np.all(ind>=col):raise ValueError('Expected native lower triangle; do not silently transpose an unsupported export')
 for c in range(nc):
  rows=ind[ptr[c]:ptr[c+1]]
  if len(np.unique(rows))!=len(rows):raise ValueError('Duplicate assembled entry')
 lower=csc_matrix((values,ind,ptr),shape=(nr,nc));matrix=lower+lower.T-diags(lower.diagonal());rhs=None
 if rhsn:
  rhstype=lines[4][:3].strip();nrhs=int(lines[4][14:28]);rhsindices=int(lines[4][28:42])
  if rhstype!='F' or nrhs!=1:raise ValueError('Unsupported RHS variant '+rhstype)
  rhs=decode(lines[offset:offset+rhsn],specs[3],nr)
 return matrix.tocsc(),rhs,dict(type=typ,rows=nr,stored_nonzeros=nnz,expanded_nonzeros=matrix.nnz,negative_stored_values=int(sum(values<0)),positive_stored_values=int(sum(values>0)),declared_symmetry='NATIVE_RSA_HEADER; mirrored triangle is not an independent symmetry measurement',sha256=sha(path))
def mapping(path,n):
 rows=[]
 for line in pathlib.Path(path).read_text().splitlines():
  m=re.fullmatch(r'\s*(\d+)\s+(\d+)\s+(UX|UY|UZ)\s*',line)
  if m:rows.append((int(m[1])-1,int(m[2]),['UX','UY','UZ'].index(m[3])))
 if len(rows)!=n or [r[0] for r in rows]!=list(range(n)) or len({r[1:] for r in rows})!=n:raise ValueError('Invalid native equation mapping')
 return rows
