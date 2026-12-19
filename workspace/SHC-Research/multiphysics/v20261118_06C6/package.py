"""Seal targeted reproducibility material and preserve all excluded native evidence by hash."""

import shutil
from zipfile import ZIP_DEFLATED, ZipFile

from common import BASE, HERE, ROOT, data, receipt, safe, save, sha


NATIVE_BINARY = {".rst",".full",".db",".esav",".rdb",".ldhi",".r001"}
PORTABLE = {".md",".py",".json",".csv",".log",".png",".out",".inp",".err",".mntr",".stat"}
PRIVATE = {"PRIVATE_TOOL_DATA","LOCAL_MCP_STDERR"}


def baseline_subset():
    include = [
       "common.py","build_basic_benchmarks.py","build_cracked_benchmark.py","evaluate_cracked_benchmark.py",
       "lifting.py","REVISED_CONTACT_BENCHMARK_DEFINITIONS.json","FROZEN_REVISED_ACCEPTANCE_CRITERIA.json",
       "REVISED_CONTACT_ADMISSION_PROPOSAL.json","HERTZ_DIAGNOSTIC_RESULTS.json",
       "CRACK_PRISM_RESULTS.json","CRACK_PRISM_INDEPENDENT_PAIR_FIELDS.csv",
    ]
    index = {p["path"]:p for p in data(BASE/"DELIVERED_MANIFEST.json")}
    folder=HERE/"BASELINE"/BASE.name
    folder.mkdir(parents=True,exist_ok=False)
    files=[]
    for name in include:
        src=safe(BASE,name)
        r=receipt(src,BASE)
        if r!=index[name]:
            raise ValueError("Historical package file changed")
        target=folder/name
        with target.open("xb") as out,src.open("rb") as stream:
            shutil.copyfileobj(stream,out)
        files.append(receipt(target,HERE))
    copied=folder/"DELIVERED_MANIFEST.json"
    shutil.copyfile(BASE/"DELIVERED_MANIFEST.json",copied)
    files.append(receipt(copied,HERE))
    return files


def main():
    zip_path=HERE/"REPRODUCIBLE_EVIDENCE_PACKAGE.zip"
    manifest=HERE/"DELIVERED_MANIFEST.json"
    if zip_path.exists() or manifest.exists():
        raise FileExistsError("This evidence directory is already sealed")
    baseline_subset()
    native=[]
    include=[]
    for p in sorted(HERE.rglob("*"),key=lambda f:f.relative_to(HERE).as_posix()):
        rel=p.relative_to(HERE)
        if not p.is_file() or set(rel.parts)&PRIVATE:
            continue
        if p.is_symlink() or not p.resolve().is_relative_to(HERE):
            raise PermissionError("Unsafe evidence link")
        ext=p.suffix.lower()
        selected_rst=ext==".rst" and p.parent.name.startswith("FRACTURE_")
        if ext in NATIVE_BINARY:
            native.append({**receipt(p,ROOT),"absolute_path":str(p.resolve()),"packaged":selected_rst})
        if ext in PORTABLE or selected_rst:
            include.append(p)
    index=HERE/"NATIVE_FILE_INDEX.json"
    save(index,native)
    include.append(index)
    entries=[receipt(p,HERE) for p in sorted(include)]
    if len({p["path"].casefold() for p in entries})!=len(entries):
        raise ValueError("Case-insensitive file name collision")
    save(manifest,entries)
    with ZipFile(zip_path,"x",compression=ZIP_DEFLATED,compresslevel=6) as z:
        for r in entries:
            z.write(safe(HERE,r["path"]),r["path"])
        z.write(manifest,manifest.name)
    save(HERE/"PACKAGE_SHA256.json",{
        **receipt(zip_path,HERE),"total_files_inside_archive":len(entries)+1,
        "native_file_count_indexed":len(native),"native_rst_files_inside_archive":sum(r["packaged"] for r in native)})
    print("sealed",len(entries),"files.",len(native),"native records",flush=True)


if __name__=="__main__":
    main()
