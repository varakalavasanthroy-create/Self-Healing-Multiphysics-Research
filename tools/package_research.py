"""Content-addressed ZIP64 bundles split into bounded parts, with verified restore.

Input JSONL is one row per original occurrence: sha256,size_bytes,path,root_label,
relative_path,created_ns,mtime_ns. This utility never deletes input or partial output.
"""
from __future__ import annotations

import argparse
import bisect
import datetime as dt
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys
import time
import zipfile
import zlib

CHUNK = 8 * 1024**2
REPARSE = 0x400
STORED = {".zip", ".7z", ".rar", ".gz", ".bz2", ".xz", ".tgz", ".wbpz", ".docx", ".pptx", ".xlsx", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".mp4", ".mp3", ".pdf"}


def stamp():
    return dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00", "Z")


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def write_json(path, obj):
    with Path(path).open("x", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def digest_file(path):
    h = hashlib.sha256()
    size = 0
    with Path(path).open("rb") as f:
        while chunk := f.read(CHUNK):
            h.update(chunk)
            size += len(chunk)
    return h.hexdigest(), size


def safe_relative(value):
    if not isinstance(value, str) or not value or "\\" in value or ":" in value or "\x00" in value:
        raise ValueError("Unsafe relative path")
    parts = value.split("/")
    if any(p in {"", ".", ".."} for p in parts) or PurePosixPath(value).is_absolute():
        raise ValueError("Unsafe relative path")
    reserved = {"con", "prn", "aux", "nul", *("com" + str(i) for i in range(1, 10)), *("lpt" + str(i) for i in range(1, 10))}
    if any(p.endswith((".", " ")) or p.split(".")[0].casefold() in reserved or any(ord(c) < 32 or c in '<>"|?*' for c in p) for p in parts):
        raise ValueError("Unsafe Windows path component")
    return value


def safe_root(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*", value) or value in {".", ".."} or value.endswith("."):
        raise ValueError("Unsafe root label")
    safe_relative(value)
    return value


def check_no_reparse(path):
    path = Path(path).absolute()
    for candidate in reversed((path, *path.parents)):
        s = os.lstat(candidate)
        if getattr(s, "st_file_attributes", 0) & REPARSE or stat.S_ISLNK(s.st_mode):
            raise ValueError("Reparse point not allowed: " + str(candidate))


def stat_info(s):
    return {"size_bytes": s.st_size, "mtime_ns": s.st_mtime_ns,
            "created_ns": getattr(s, "st_birthtime_ns", s.st_ctime_ns),
            "inode": s.st_ino, "device": s.st_dev,
            "file_attributes": getattr(s, "st_file_attributes", 0)}


def same_stat(a, b):
    same_identity = not (a.st_ino and b.st_ino) or (a.st_ino == b.st_ino and a.st_dev == b.st_dev)
    return same_identity and a.st_size == b.st_size and a.st_mtime_ns == b.st_mtime_ns


def load_plan(directory):
    directory = Path(directory).absolute()
    plan = json.loads((directory / "plan.json").read_text(encoding="utf-8"))
    fingerprint = plan.pop("plan_sha256")
    if hashlib.sha256(canonical(plan)).hexdigest() != fingerprint:
        raise ValueError("Plan integrity mismatch")
    plan["plan_sha256"] = fingerprint
    catalog_sha, catalog_bytes = digest_file(directory / "file_catalog.jsonl")
    if catalog_sha != plan["catalog_sha256"] or catalog_bytes != plan["catalog_bytes"]:
        raise ValueError("Catalog integrity mismatch")
    return directory, plan


def create_plan(manifest, output, target=16 * 1024**3, part_bytes=1024**3):
    if target < 1 or part_bytes < 1 or part_bytes > 1024**3:
        raise ValueError("Target must be positive and parts must be at most 1 GiB")
    manifest = Path(manifest).absolute()
    output = Path(output).absolute()
    if output.exists():
        raise FileExistsError("Output plan directory already exists")
    rows, objects, keys, hash_sizes = [], {}, set(), {}
    with manifest.open(encoding="utf-8") as source:
        for line in source:
            row = json.loads(line)
            safe_root(row["root_label"])
            safe_relative(row["relative_path"])
            if not re.fullmatch(r"[0-9a-f]{64}", row["sha256"]):
                raise ValueError("SHA256 must be lowercase 64-character hex")
            if not isinstance(row["size_bytes"], int) or row["size_bytes"] < 0:
                raise ValueError("Invalid object size")
            for field in ("created_ns", "mtime_ns"):
                if not isinstance(row[field], int):
                    raise ValueError("Nanosecond timestamps are required")
            if not Path(row["path"]).is_absolute():
                raise ValueError("Absolute source path required")
            key = (row["root_label"].casefold(), row["relative_path"].casefold())
            if key in keys:
                raise ValueError("Duplicate or case-conflicting original path")
            keys.add(key)
            if row["sha256"] in hash_sizes and hash_sizes[row["sha256"]] != row["size_bytes"]:
                raise ValueError("Same SHA256 with inconsistent sizes; cannot use SHA-only member names")
            hash_sizes[row["sha256"]] = row["size_bytes"]
            row = dict(row, object_id=row["sha256"] + ":" + str(row["size_bytes"]), member="objects/sha256/" + row["sha256"])
            rows.append(row)
            objects.setdefault(row["object_id"], []).append(row)
    unique, bundles, current, total = [], [], [], 0
    for object_id, occurrences in sorted(objects.items()):
        selected = sorted(occurrences, key=lambda r: (r["root_label"], r["relative_path"], r["path"]))[0]
        compression = selected.get("compression", "stored" if Path(selected["path"]).suffix.lower() in STORED else "deflated")
        if compression not in {"stored", "deflated"}:
            raise ValueError("Compression must be stored or deflated")
        obj = {k: selected[k] for k in ("object_id", "sha256", "size_bytes", "member", "path", "root_label", "relative_path", "created_ns", "mtime_ns")}
        obj.update(compression=compression, occurrence_count=len(occurrences))
        if current and total + obj["size_bytes"] > target:
            bundles.append({"bundle_id": "bundle" + str(len(bundles) + 1).zfill(5), "logical_bytes": total, "objects": current})
            current, total = [], 0
        current.append(obj)
        total += obj["size_bytes"]
        unique.append(obj)
    if current:
        bundles.append({"bundle_id": "bundle" + str(len(bundles) + 1).zfill(5), "logical_bytes": total, "objects": current})
    mapping = {o["object_id"]: b["bundle_id"] for b in bundles for o in b["objects"]}
    output.mkdir(parents=True, exist_ok=False)
    catalog_h, catalog_bytes = hashlib.sha256(), 0
    with (output / "file_catalog.jsonl").open("xb") as f:
        for row in sorted(rows, key=lambda r: (r["root_label"], r["relative_path"])):
            row["bundle_id"] = mapping[row["object_id"]]
            data = canonical(row) + b"\n"
            f.write(data)
            catalog_h.update(data)
            catalog_bytes += len(data)
    input_sha, input_bytes = digest_file(manifest)
    plan = {"schema_version": 1, "selected_manifest": str(manifest), "selected_manifest_sha256": input_sha,
            "selected_manifest_bytes": input_bytes, "catalog_sha256": catalog_h.hexdigest(), "catalog_bytes": catalog_bytes,
            "original_file_count": len(rows), "original_logical_bytes": sum(r["size_bytes"] for r in rows),
            "unique_object_count": len(unique), "unique_object_bytes": sum(o["size_bytes"] for o in unique),
            "bundle_target_logical_bytes": target, "maximum_part_bytes": part_bytes, "bundles": bundles,
            "format": "ZIP64 split byte stream; concatenate parts in manifest order for a conventional ZIP",
            "compression": "stored for known compressed suffixes; other objects DEFLATED level 1; source bytes preserved",
            "runtime": {"python": sys.version, "zlib": zlib.ZLIB_VERSION}}
    plan["plan_sha256"] = hashlib.sha256(canonical(plan)).hexdigest()
    write_json(output / "plan.json", plan)
    return plan


class SplitWriter(io.RawIOBase):
    def __init__(self, folder, prefix, limit):
        super().__init__()
        self.folder, self.prefix, self.limit = Path(folder), prefix, limit
        self.parts, self.position, self.fp, self.part_size = [], 0, None, 0
        self.total_hash = hashlib.sha256()

    def writable(self):
        return True

    def seekable(self):
        return False

    def tell(self):
        return self.position

    def seek(self, *args):
        raise io.UnsupportedOperation("unseekable ZIP output")

    def flush(self):
        if self.fp:
            self.fp.flush()

    def _finish_part(self):
        if self.fp:
            self.fp.flush()
            os.fsync(self.fp.fileno())
            self.fp.close()
            self.parts.append({"filename": self.part_name, "size_bytes": self.part_size, "sha256": self.part_hash.hexdigest()})
            self.fp = None

    def write(self, data):
        if self.closed:
            raise ValueError("writer closed")
        view, written = memoryview(data), 0
        while written < len(view):
            if self.fp is None:
                self.part_name = self.prefix + ".zip.part" + str(len(self.parts) + 1).zfill(5)
                self.fp = (self.folder / self.part_name).open("xb")
                self.part_hash, self.part_size = hashlib.sha256(), 0
            n = min(len(view) - written, self.limit - self.part_size)
            piece = view[written:written + n]
            actual = self.fp.write(piece)
            if actual != n:
                raise OSError("Short write")
            self.part_hash.update(piece)
            self.total_hash.update(piece)
            self.part_size += n
            self.position += n
            written += n
            if self.part_size == self.limit:
                self._finish_part()
        return written

    def close(self):
        if not self.closed:
            self._finish_part()
            super().close()


class ConcatReader(io.RawIOBase):
    def __init__(self, folder, parts):
        super().__init__()
        self.folder, self.parts = Path(folder), parts
        self.starts, self.length = [], 0
        for part in parts:
            if Path(part["filename"]).name != part["filename"] or "/" in part["filename"] or "\\" in part["filename"]:
                raise ValueError("Unsafe part filename")
            self.starts.append(self.length)
            self.length += part["size_bytes"]
        self.position, self.index, self.fp = 0, None, None

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=0):
        position = offset if whence == 0 else self.position + offset if whence == 1 else self.length + offset if whence == 2 else -1
        if position < 0:
            raise ValueError("Invalid seek")
        self.position = position
        return position

    def readinto(self, data):
        view, total = memoryview(data), 0
        while total < len(view) and self.position < self.length:
            index = bisect.bisect_right(self.starts, self.position) - 1
            if self.index != index:
                if self.fp:
                    self.fp.close()
                self.fp = (self.folder / self.parts[index]["filename"]).open("rb")
                self.index = index
            offset = self.position - self.starts[index]
            self.fp.seek(offset)
            n = min(len(view) - total, self.parts[index]["size_bytes"] - offset)
            actual = self.fp.readinto(view[total:total + n])
            if actual != n:
                raise OSError("Truncated part")
            total += actual
            self.position += actual
        return total

    def close(self):
        if self.fp:
            self.fp.close()
            self.fp = None
        super().close()


def verify_bundle(folder, bundle, fingerprint, require_completion=True, restore_objects=None):
    folder = Path(folder)
    manifest = json.loads((folder / "bundle_manifest.json").read_text(encoding="utf-8"))
    if manifest["plan_sha256"] != fingerprint or manifest["bundle_id"] != bundle["bundle_id"]:
        raise ValueError("Bundle does not belong to this plan")
    if require_completion:
        completion = json.loads((folder / "completion.json").read_text(encoding="utf-8"))
        if completion.get("status") != "complete_and_verified" or completion["plan_sha256"] != fingerprint or completion["bundle_manifest_sha256"] != digest_file(folder / "bundle_manifest.json")[0]:
            raise ValueError("Completion marker integrity mismatch")
    stream_h, stream_size = hashlib.sha256(), 0
    for part in manifest["parts"]:
        name = part["filename"]
        if Path(name).name != name or "/" in name or "\\" in name:
            raise ValueError("Unsafe part name")
        path = folder / name
        check_no_reparse(path)
        part_h, size = hashlib.sha256(), 0
        with path.open("rb") as f:
            while chunk := f.read(CHUNK):
                part_h.update(chunk)
                stream_h.update(chunk)
                size += len(chunk)
                stream_size += len(chunk)
        if size != part["size_bytes"] or part_h.hexdigest() != part["sha256"]:
            raise ValueError("Part SHA256/size mismatch: " + name)
    if stream_size != manifest["zip_size_bytes"] or stream_h.hexdigest() != manifest["zip_sha256"]:
        raise ValueError("Concatenated ZIP stream integrity mismatch")
    for obj in bundle["objects"]:
        if not re.fullmatch(r"[0-9a-f]{64}", obj["sha256"]) or obj["member"] != "objects/sha256/" + obj["sha256"] or not isinstance(obj["size_bytes"], int) or obj["size_bytes"] < 0:
            raise ValueError("Unsafe object identity/member")
    expected = {o["member"]: o for o in bundle["objects"]}
    if len(expected) != len(bundle["objects"]):
        raise ValueError("Duplicate expected object member")
    with ConcatReader(folder, manifest["parts"]) as stream, zipfile.ZipFile(stream) as archive:
        infos = archive.infolist()
        if len(infos) != len(expected) or {i.filename for i in infos} != set(expected):
            raise ValueError("Unexpected or duplicate ZIP member")
        for info in infos:
            safe_relative(info.filename)
            obj = expected[info.filename]
            if info.file_size != obj["size_bytes"] or info.is_dir():
                raise ValueError("Object size/type mismatch")
            out = None
            if restore_objects:
                outpath = Path(restore_objects) / obj["sha256"]
                out = outpath.open("xb")
            h, size = hashlib.sha256(), 0
            try:
                with archive.open(info) as source:
                    while chunk := source.read(CHUNK):
                        h.update(chunk)
                        size += len(chunk)
                        if out:
                            out.write(chunk)
            finally:
                if out:
                    out.close()
            if size != obj["size_bytes"] or h.hexdigest() != obj["sha256"]:
                raise ValueError("Restored object SHA256/size mismatch")
    return {"bundle_id": bundle["bundle_id"], "status": "verified", "parts": len(manifest["parts"]),
            "objects": len(expected), "logical_bytes": sum(o["size_bytes"] for o in expected.values()),
            "zip_size_bytes": stream_size, "zip_sha256": stream_h.hexdigest()}


def build_bundle(directory, plan, bundle):
    completed = directory / bundle["bundle_id"]
    incomplete = directory / (bundle["bundle_id"] + ".incomplete")
    if completed.exists():
        result = verify_bundle(completed, bundle, plan["plan_sha256"])
        result["status"] = "resumed_completed_bundle_reverified"
        return result
    if incomplete.exists():
        raise FileExistsError("Partial bundle preserved; refusing overwrite: " + str(incomplete))
    if (directory / "STOP_REQUESTED").exists():
        raise InterruptedError("Local stop marker exists; no new bundle started")
    incomplete.mkdir()
    actual_sources = []
    def event(kind, **fields):
        with (directory / "build_progress.jsonl").open("a", encoding="utf-8", newline="\n") as progress:
            progress.write(json.dumps({"utc":stamp(),"bundle_id":bundle["bundle_id"],"event":kind,**fields},ensure_ascii=False)+"\n")
    event("bundle_started", objects=len(bundle["objects"]), logical_bytes=bundle["logical_bytes"])
    try:
        with SplitWriter(incomplete, bundle["bundle_id"], plan["maximum_part_bytes"]) as writer:
            with zipfile.ZipFile(writer, "w", allowZip64=True, compression=zipfile.ZIP_DEFLATED, compresslevel=1) as archive:
                for obj in bundle["objects"]:
                    event("source_started",object_id=obj["object_id"],source_path=obj["path"],size_bytes=obj["size_bytes"])
                    source_path = Path(obj["path"])
                    check_no_reparse(source_path)
                    before = os.lstat(source_path)
                    if not stat.S_ISREG(before.st_mode) or before.st_size != obj["size_bytes"] or before.st_mtime_ns != obj["mtime_ns"]:
                        raise ValueError("Source changed since selected manifest: " + str(source_path))
                    info = zipfile.ZipInfo(obj["member"], date_time=(1980, 1, 1, 0, 0, 0))
                    info.file_size, info.create_system, info.external_attr = obj["size_bytes"], 3, 0o100444 << 16
                    info.compress_type = zipfile.ZIP_STORED if obj["compression"] == "stored" else zipfile.ZIP_DEFLATED
                    info._compresslevel = 1
                    h, size = hashlib.sha256(), 0
                    last_progress=time.monotonic()
                    with source_path.open("rb", buffering=0) as source:
                        if not same_stat(before, os.fstat(source.fileno())):
                            raise ValueError("Source identity changed before read")
                        with archive.open(info, "w", force_zip64=True) as member:
                            while chunk := source.read(CHUNK):
                                h.update(chunk)
                                size += len(chunk)
                                member.write(chunk)
                                if (directory / "STOP_REQUESTED").exists():
                                    raise InterruptedError("Local stop marker requested; partial bundle preserved")
                                if time.monotonic()-last_progress>=5:
                                    event("source_progress",object_id=obj["object_id"],source_bytes_read=size,closed_parts=len(writer.parts),zip_bytes_written=writer.position)
                                    last_progress=time.monotonic()
                        opened_after = os.fstat(source.fileno())
                    after = os.lstat(source_path)
                    check_no_reparse(source_path)
                    if size != obj["size_bytes"] or h.hexdigest() != obj["sha256"] or not same_stat(before, opened_after) or not same_stat(before, after):
                        raise ValueError("Source SHA256/size/stat changed during packaging: " + str(source_path))
                    actual_sources.append({"object_id": obj["object_id"], "source_path": str(source_path), "before": stat_info(before), "after": stat_info(after), "sha256": h.hexdigest()})
                    event("source_verified",object_id=obj["object_id"],source_bytes_read=size,closed_parts=len(writer.parts),zip_bytes_written=writer.position)
        manifest = {"schema_version": 1, "bundle_id": bundle["bundle_id"], "plan_sha256": plan["plan_sha256"],
                    "zip_size_bytes": writer.position, "zip_sha256": writer.total_hash.hexdigest(),
                    "parts": writer.parts, "objects": bundle["objects"], "verified_source_reads": actual_sources}
        write_json(incomplete / "bundle_manifest.json", manifest)
        event("bundle_verifying",parts=len(writer.parts),zip_size_bytes=writer.position)
        result = verify_bundle(incomplete, bundle, plan["plan_sha256"], require_completion=False)
        write_json(incomplete / "completion.json", {**result, "status": "complete_and_verified", "verified_utc": stamp(),
                   "plan_sha256": plan["plan_sha256"], "bundle_manifest_sha256": digest_file(incomplete / "bundle_manifest.json")[0]})
        if completed.exists():
            raise FileExistsError("Completed bundle appeared during build")
        incomplete.rename(completed)
        event("bundle_complete",**result)
        return result
    except BaseException as error:
        failure = incomplete / "FAILED.json"
        if not failure.exists():
            write_json(failure, {"status": "incomplete_not_publishable", "utc": stamp(), "error_type": type(error).__name__, "error": str(error)})
        event("bundle_failed",error_type=type(error).__name__,error=str(error))
        raise


def restore(directory, plan, destination):
    destination = Path(destination).absolute()
    if destination.exists():
        raise FileExistsError("Restore destination must not already exist")
    # Validate the entire catalog before creating or extracting any destination.
    catalog = []
    with (directory / "file_catalog.jsonl").open(encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            safe_root(row["root_label"])
            safe_relative(row["relative_path"])
            if not re.fullmatch(r"[0-9a-f]{64}", row["sha256"]):
                raise ValueError("Unsafe object SHA")
            catalog.append(row)
    destination.mkdir(parents=True, exist_ok=False)
    check_no_reparse(destination)
    objects = destination / "_verified_objects" / "sha256"
    objects.mkdir(parents=True)
    for bundle in plan["bundles"]:
        verify_bundle(directory / bundle["bundle_id"], bundle, plan["plan_sha256"], restore_objects=objects)
    restored = []
    for row in catalog:
        target = destination / row["root_label"] / Path(*row["relative_path"].split("/"))
        target.parent.mkdir(parents=True, exist_ok=True)
        check_no_reparse(target.parent)
        with (objects / row["sha256"]).open("rb") as source, target.open("xb") as output:
            shutil.copyfileobj(source, output, CHUNK)
        os.utime(target, ns=(row["mtime_ns"], row["mtime_ns"]))
        if digest_file(target) != (row["sha256"], row["size_bytes"]):
            raise ValueError("Restored original path integrity mismatch")
        restored.append({"root_label":row["root_label"],"relative_path":row["relative_path"],"path":str(target),"sha256":row["sha256"],"size_bytes":row["size_bytes"],"mtime_ns":target.stat().st_mtime_ns,"original_created_ns_in_catalog":row["created_ns"]})
    result={"status":"restored_and_SHA256_verified","files":len(restored),"created_utc":stamp(),"note":"Original modification times applied; original creation nanoseconds retained in catalog. Creation-time restoration is platform-specific.","restored_files":restored}
    write_json(destination / "restore_manifest.json",result)
    return {k:v for k,v in result.items() if k!="restored_files"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("plan")
    p.add_argument("--manifest", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--bundle-target-bytes", type=int, default=16 * 1024**3)
    p.add_argument("--part-bytes", type=int, default=1024**3)
    for command in ("build", "verify", "restore"):
        p = commands.add_parser(command)
        p.add_argument("--plan-dir", required=True)
        if command != "restore":
            p.add_argument("--bundle-id")
        else:
            p.add_argument("--dest",required=True)
    args = parser.parse_args()
    if args.command == "plan":
        plan = create_plan(args.manifest,args.out,args.bundle_target_bytes,args.part_bytes)
        print(json.dumps({k:plan[k] for k in ("plan_sha256","original_file_count","original_logical_bytes","unique_object_count","unique_object_bytes")}|{"bundles":len(plan["bundles"])}),flush=True)
        return
    directory,plan=load_plan(args.plan_dir)
    if args.command=="restore":
        print(json.dumps(restore(directory,plan,args.dest)),flush=True)
        return
    selected=[b for b in plan["bundles"] if not args.bundle_id or b["bundle_id"]==args.bundle_id]
    if args.bundle_id and not selected:
        raise ValueError("Unknown bundle ID")
    for bundle in selected:
        result=build_bundle(directory,plan,bundle) if args.command=="build" else verify_bundle(directory/bundle["bundle_id"],bundle,plan["plan_sha256"])
        print(json.dumps(result),flush=True)


if __name__=="__main__":
    main()
