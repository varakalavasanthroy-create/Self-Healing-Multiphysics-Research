"""Serialization-only successor to preserved generator; mechanics unchanged.

MAPDL's %C writes at most 30 characters per argument. Segment long CSV headers
so exported columns remain machine readable. The first solved v1 case and its
truncated raw headers are preserved; readers use an explicit schema for it.
"""
from pathlib import Path
import generate_cases as baseline

def repair_headers(path):
    lines=path.read_text(encoding='ascii').splitlines()
    for i,line in enumerate(lines[:-1]):
        if line.startswith("*VWRITE,'") and line.endswith("'") and lines[i+1]=='%C':
            header=line[len("*VWRITE,'"):-1]
            parts=[header[j:j+24] for j in range(0,len(header),24)]
            lines[i]='*VWRITE,'+','.join("'"+p+"'" for p in parts)
            lines[i+1]='%C'*len(parts)
    path.write_text('\n'.join(lines)+'\n',encoding='ascii')

def capsule_deck(c,folder,*args):
    result=baseline.capsule_deck(c,folder,*args);repair_headers(folder/'capsule.inp');return result

def crack_deck(c,folder,*args):
    result=baseline.crack_deck(c,folder,*args);repair_headers(folder/'crack.inp');return result

validate=baseline.validate
FAMILIES=baseline.FAMILIES
