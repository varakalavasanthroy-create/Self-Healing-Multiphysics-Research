"""Native POST1 extraction when mixed physical/rotational RST DOFs disagree with a reader."""
import argparse
import subprocess
import time

from common import EXE, HERE, ROOT, load, note, now, save, sha


def scalar_records(label, elements, indices, extra):
    refs = [f"ETABLE,{out},{kind},{seq}" for out, kind, seq in indices]
    # Elements were generated as one contiguous contact group.
    if elements != list(range(elements[0], elements[-1]+1)):
        raise ValueError("Native element output expects contiguous generated contact ids")
    refs += [
        f"*CFOPEN,{label},csv,,APPEND", f"*DO,ie,{elements[0]},{elements[-1]}",
    ]
    for name, _, _ in indices:
        refs.append(f"*GET,{name}v,ELEM,ie,ETAB,{name}")
    refs += [
        "*VWRITE,ctime,ie," + ",".join(name+"v" for name,_,_ in indices),
        f"(E21.13,',',F9.0,{len(indices)}(',',E22.14))",
        "*ENDDO", "*CFCLOS",
    ]
    return refs


def node_records(label, nodes):
    return [
        f"*CFOPEN,{label},csv,,APPEND", f"*DO,jj,1,{len(nodes)}", "nid=watch(jj)",
        "*GET,vx,NODE,nid,U,X","*GET,vy,NODE,nid,U,Y",
        "rx=0","ry=0","*GET,rx,NODE,nid,RF,FX","*GET,ry,NODE,nid,RF,FY",
        "*VWRITE,ctime,nid,vx,vy,rx,ry",
        "(E21.13,',',F9.0,4(',',E22.14))",
        "*ENDDO","*CFCLOS",
    ]


def build_case(name):
    src = HERE / "BENCHMARKS" / name
    deck = (src / "case.inp").read_text(encoding="ascii")
    lines = deck.split("\nFINISH\n/SOLU", 1)[0].splitlines()
    if any(line.split(",")[0].upper() in {"SOLVE","/SOLU","SAVE","WRFULL","/EXIT"} for line in lines):
        raise ValueError("Unexpected command in read-only deck")
    cfg=load(src/"INPUT.json")
    is_hertz = cfg["benchmark"] == "B2_Hertz"
    nface=2 if is_hertz else 4
    seq = [f["element"] for f in cfg["faces"]]
    watched=sorted({a for f in cfg["faces"] for a in f["nodes"]} |
                   set(cfg["bottom_nodes"] if is_hertz else cfg["top_nodes"]) |
                   {cfg["pilot"]})
    if (src/'case.db').exists():
        lines=["/CLEAR",f"RESUME,'{(src/'case').as_posix()}',db"]
    lines += [f"*DIM,watch,ARRAY,{len(watched)}"]
    lines += [f"watch({i})={n}" for i,n in enumerate(watched,1)]
    lines += ["FINISH","/POST1",f"FILE,'{(src/'case').as_posix()}',rst", "RSYS,0",
              "SET,FIRST","*GET,nsaved,ACTIVE,0,SET,NSET","*DO,kk,1,nsaved",
              "SET,,,,,,,kk","*GET,ctime,ACTIVE,0,SET,TIME"]
    lines += node_records(name.lower()+"_nodes",watched)
    lines += ["ETABLE,ERAS"]
    lines += scalar_records(name.lower()+"_pressure",seq,
                            [(f"p{i}","SMISC",i) for i in range(1,nface+1)],None)
    lines += ["ETABLE,ERAS"]
    lines += scalar_records(name.lower()+"_status",seq,
                            [(f"s{i}","NMISC",i) for i in range(1,nface+1)],None)
    lines += ["ETABLE,ERAS"]
    lines += scalar_records(name.lower()+"_pene",seq,
                            [(f"g{i}","NMISC",i+(4 if is_hertz else 8)) for i in range(1,nface+1)],None)
    lines += ["ETABLE,ERAS"]
    lines += scalar_records(name.lower()+"_shear",seq,
                            [("t1","SMISC",3),("t2","SMISC",4)] if is_hertz else
                            [("t1","SMISC",5),("t2","SMISC",6),("t3","SMISC",9),("t4","SMISC",10)],None)
    lines += ["ETABLE,ERAS", "ESEL,S,TYPE,,1", "ETABLE,sen,SENE", "SSUM",
              "*GET,energy,SSUM,0,ITEM,sen", "ALLSEL,ALL",
              f"*CFOPEN,{name.lower()}_energy,csv,,APPEND",
              "*VWRITE,ctime,energy","(E21.13,',',E22.14)","*CFCLOS",
              "*ENDDO", "FINISH"]
    return lines


def execute(label, names):
    import msvcrt
    import psutil
    out=HERE/"NATIVE_READONLY"/label
    out.mkdir(parents=True,exist_ok=False)
    inputs=[HERE/"BENCHMARKS"/n/file for n in names for file in ('case.inp','case.rst','case.db') if (HERE/"BENCHMARKS"/n/file).exists()]
    pins={p.relative_to(HERE).as_posix():sha(p) for p in inputs}
    lines=[]
    for name in names:
        lines += build_case(name)
    lines += ["/EXIT,NOSAVE"]
    note(out/"probe.inp","\n".join(lines)+"\n")
    save(out/"SOURCE_PINS.json",pins)
    with (ROOT/"logs/heavy-solver.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        try:
            heavy=[p.pid for p in psutil.process_iter(["name"]) if any(
                n in (p.info["name"] or "").lower() for n in ("ansys","mapdl","matlab","fluent"))]
            if heavy or psutil.virtual_memory().available<8*2**30:
                raise RuntimeError("Benchmarks or other heavy processes are still running")
            cmd=[str(EXE),"-b","-smp","-np","2","-m","1024","-j","probe","-i","probe.inp","-o","probe.out"]
            with (out/"launcher.log").open("xb") as stream:
                child=subprocess.Popen(cmd,cwd=out,stdout=stream,stderr=subprocess.STDOUT,
                                       creationflags=subprocess.CREATE_NO_WINDOW)
                try:
                    rc=child.wait(timeout=180)
                except subprocess.TimeoutExpired:
                    save(out/"EXECUTION.json",{"status":"DEADLINE_NO_TERMINATION","pid":child.pid})
                    raise
            output=(out/"probe.out").read_text(errors="replace")
            err=(out/"probe.err").read_text(errors="replace")
            changed=[name for name,digest in pins.items() if sha(HERE/name)!=digest]
            save(out/"EXECUTION.json",{"command":cmd,"utc":now(),"exit":rc,"native_errors":err.count("*** ERROR ***"),
                                      "native_warnings":err.count("*** WARNING ***"),"completed":"RUN COMPLETED" in output,
                                      "changed_source_rst":changed,"mode":"READ_ONLY_POST1","solve_commands":0})
            if rc or "*** ERROR ***" in err or changed:
                raise RuntimeError("Native extraction failed. Check the saved read-only probe log.")
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
    print(label,"read-only native probe complete",names)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("label")
    p.add_argument("names",nargs="+")
    a=p.parse_args()
    execute(a.label,a.names)

