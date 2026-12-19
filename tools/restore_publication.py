"""Offline SHA-256 verification and fresh-directory restoration of a publication.

Run beside package_research.py, or pass --package-tool. No network requests are
made. Original source locations in catalogs are used only to forbid unsafe
destinations; source bytes come from the Git publication and supplied groups.
"""
from __future__ import annotations

import argparse
import ctypes
import datetime as dt
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import tempfile

BLOCK = 8 * 1024 ** 2
REPARSE = 0x400
RESERVED = {"con", "prn", "aux", "nul", "conin$", "conout$", "clock$",
            *(f"{prefix}{digit}" for prefix in ("com", "lpt") for digit in "123456789¹²³")}


def stamp():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def safe_relative(value, *, root=False):
    if root and value in ("", "."):
        return ""
    if not isinstance(value, str) or not value or any(c in value for c in ("\\", ":", "\x00")):
        raise ValueError("Unsafe relative path")
    parts = value.split("/")
    if PurePosixPath(value).is_absolute() or any(part in ("", ".", "..") for part in parts):
        raise ValueError("Unsafe relative path")
    for part in parts:
        if (part.endswith((".", " ")) or part.split(".", 1)[0].casefold() in RESERVED or
                any(ord(c) < 32 or c in '<>"|?*' for c in part) or
                len(part.encode("utf-16-le", errors="surrogatepass")) // 2 > 255):
            raise ValueError("Unsafe or aliased Windows path component")
    return value


def safe_root(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*", value):
        raise ValueError("Unsafe root label")
    return safe_relative(value)


def no_reparse(path):
    path = Path(path).absolute()
    for item in reversed((path, *path.parents)):
        info = os.lstat(item)
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & REPARSE:
            raise ValueError("Symbolic links and Windows reparse points are not allowed")


def inside(path, parent):
    return os.path.commonpath((str(path), str(parent))).casefold() == str(parent).casefold() \
        if path.anchor.casefold() == parent.anchor.casefold() else False


def digest(path):
    result, size = hashlib.sha256(), 0
    with Path(path).open("rb") as stream:
        while block := stream.read(BLOCK):
            result.update(block)
            size += len(block)
    return result.hexdigest(), size


def jsonl(path):
    path = Path(path).absolute()
    no_reparse(path)
    opener = gzip.open if path.suffix.lower() == ".gz" else open
    with opener(path, "rt", encoding="utf-8-sig") as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError(f"Catalog line {number} is not an object")
            yield value


def integer(value, label, *, nonnegative=False):
    if not isinstance(value, int) or isinstance(value, bool) or (nonnegative and value < 0):
        raise ValueError("Invalid integer metadata: " + label)
    return value


def validate_file(row):
    safe_root(row.get("root_label"))
    safe_relative(row.get("relative_path"))
    if not re.fullmatch(r"[0-9a-f]{64}", row.get("sha256", "")):
        raise ValueError("Invalid lowercase SHA-256")
    integer(row.get("size_bytes"), "size_bytes", nonnegative=True)
    integer(row.get("created_ns"), "created_ns")
    integer(row.get("mtime_ns"), "mtime_ns")


class Namespace:
    """Validate the complete Windows namespace before creating a destination."""
    def __init__(self):
        self.entries = {}
        self.explicit_directories = set()

    def add(self, parts, kind, *, explicit=False):
        parts = tuple(parts)
        for length in range(1, len(parts)):
            self._one(parts[:length], "directory")
        key = self._one(parts, kind)
        if explicit:
            if key in self.explicit_directories:
                raise ValueError("Duplicate directory metadata")
            self.explicit_directories.add(key)

    def _one(self, parts, kind):
        key = tuple(part.casefold() for part in parts)
        previous = self.entries.get(key)
        if previous is not None:
            if previous[0] != parts:
                raise ValueError("Case-colliding restored paths are not allowed")
            if previous[1] != kind or kind == "file":
                raise ValueError("Duplicate file or file/directory path collision")
        self.entries[key] = (parts, kind)
        return key

    def require_directory_metadata(self):
        missing = {key for key, (_, kind) in self.entries.items() if kind == "directory"} - self.explicit_directories
        if missing:
            raise ValueError("Directory catalog is missing metadata for an allowed ancestor")


def load_packager(tool=None):
    candidates = [Path(tool)] if tool else [Path(__file__).with_name("package_research.py"),
                                           Path(__file__).parent.parent / "packaging" / "package_research.py"]
    for path in candidates:
        if path.is_file():
            no_reparse(path)
            spec = importlib.util.spec_from_file_location("publication_package_research", path)
            module = importlib.util.module_from_spec(spec)
            previous_bytecode_setting = sys.dont_write_bytecode
            try:
                sys.dont_write_bytecode = True
                spec.loader.exec_module(module)
            finally:
                sys.dont_write_bytecode = previous_bytecode_setting
            return module
    raise FileNotFoundError("Place package_research.py beside this script or pass --package-tool")


def infer_original_root(row):
    source = row.get("path") or row.get("source_path")
    if not isinstance(source, str) or not Path(source).is_absolute():
        return None
    result = Path(source).absolute()
    relative_parts = tuple(row["relative_path"].split("/"))
    # Generated derivatives/captures can have a logical namespace unrelated to
    # their physical artifact layout. Only infer when the suffix actually agrees.
    # Otherwise walking blindly can reach a drive root and forbid every restore.
    if len(result.parts) < len(relative_parts):
        return None
    physical_suffix = tuple(os.path.normcase(part) for part in result.parts[-len(relative_parts):])
    logical_suffix = tuple(os.path.normcase(part) for part in relative_parts)
    if physical_suffix != logical_suffix:
        return None
    for _ in relative_parts:
        result = result.parent
    return result


def original_root_map(path):
    if path is None or not Path(path).is_file():
        return []
    no_reparse(path)
    value = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if isinstance(value, dict) and "roots" in value:
        value = value["roots"]
    if isinstance(value, dict):
        value = list(value.values())
    if not isinstance(value, list):
        raise ValueError("Source roots must be a mapping or list")
    result = []
    for row in value:
        source = row.get("path", row.get("source_root")) if isinstance(row, dict) else row
        if isinstance(source, str) and Path(source).is_absolute():
            result.append(Path(source).absolute())
    return result


def load_publication(repo, group_dirs, git_catalog=None, directories=None, roots=None, package_tool=None,
                     aliases=None):
    repo = Path(repo).absolute()
    no_reparse(repo)
    if not repo.is_dir():
        raise ValueError("Publication repository must be a regular directory")
    git_catalog = Path(git_catalog) if git_catalog else repo / "catalogs" / "git_files.jsonl.gz"
    directories = Path(directories) if directories else repo / "catalogs" / "directories.jsonl.gz"
    roots = Path(roots) if roots else repo / "catalogs" / "source_roots.json"
    namespace = Namespace()
    base_sources = {}
    original_roots = original_root_map(roots)
    git_rows = list(jsonl(git_catalog))
    for row in git_rows:
        validate_file(row)
        safe_relative(row.get("publication_path"))
        namespace.add((row["root_label"], *row["relative_path"].split("/")), "file")
        base_sources[(row["root_label"], row["relative_path"])] = row
        inferred = infer_original_root(row)
        if inferred is not None:
            original_roots.append(inferred)
    package = load_packager(package_tool) if group_dirs else None
    groups = []
    seen_group_dirs = set()
    for group_dir in group_dirs:
        group_dir = Path(group_dir).absolute()
        no_reparse(group_dir)
        if str(group_dir).casefold() in seen_group_dirs:
            raise ValueError("A package group was supplied more than once")
        seen_group_dirs.add(str(group_dir).casefold())
        no_reparse(group_dir / "plan.json")
        no_reparse(group_dir / "file_catalog.jsonl")
        directory, plan = package.load_plan(group_dir)
        by_id, expected = {}, set()
        for bundle in plan["bundles"]:
            bundle_id = bundle.get("bundle_id", "")
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,100}", bundle_id) or bundle_id in by_id:
                raise ValueError("Invalid or duplicate bundle identity")
            by_id[bundle_id] = bundle
            no_reparse(directory / bundle_id)
            no_reparse(directory / bundle_id / "bundle_manifest.json")
            no_reparse(directory / bundle_id / "completion.json")
            bundle_manifest = json.loads((directory / bundle_id / "bundle_manifest.json").read_text(encoding="utf-8"))
            for part in bundle_manifest["parts"]:
                name = safe_relative(part.get("filename"))
                if "/" in name:
                    raise ValueError("Bundle part must have one portable filename")
                no_reparse(directory / bundle_id / name)
                if not stat.S_ISREG(os.lstat(directory / bundle_id / name).st_mode):
                    raise ValueError("Bundle parts must be regular files")
            objects = set()
            for obj in bundle["objects"]:
                sha, size = obj.get("sha256", ""), obj.get("size_bytes")
                if not re.fullmatch(r"[0-9a-f]{64}", sha):
                    raise ValueError("Invalid package object SHA-256")
                integer(size, "object size", nonnegative=True)
                if obj.get("member") != "objects/sha256/" + sha or sha in objects:
                    raise ValueError("Invalid or duplicate package object member")
                objects.add(sha)
                expected.add((bundle_id, sha, size))
        rows = list(jsonl(directory / "file_catalog.jsonl"))
        referenced = set()
        for row in rows:
            validate_file(row)
            identity = (row.get("bundle_id"), row["sha256"], row["size_bytes"])
            if identity not in expected:
                raise ValueError("Catalog occurrence does not belong to its declared bundle")
            if "member" in row and row["member"] != "objects/sha256/" + row["sha256"]:
                raise ValueError("Catalog occurrence has an invalid object member")
            referenced.add(identity)
            namespace.add((row["root_label"], *row["relative_path"].split("/")), "file")
            base_sources[(row["root_label"], row["relative_path"])] = row
            inferred = infer_original_root(row)
            if inferred is not None:
                original_roots.append(inferred)
        if referenced != expected or plan.get("original_file_count") != len(rows):
            raise ValueError("Package plan/catalog coverage mismatch")
        groups.append({"directory": directory, "plan": plan, "rows": rows})
    alias_catalog = Path(aliases) if aliases is not None else repo / "catalogs" / "release_aliases.jsonl.gz"
    alias_rows = list(jsonl(alias_catalog)) if aliases is not None or os.path.lexists(alias_catalog) else []
    for row in alias_rows:
        validate_file(row)
        safe_root(row.get("source_root_label"))
        safe_relative(row.get("source_relative_path"))
        source_key = (row["source_root_label"], row["source_relative_path"])
        source = base_sources.get(source_key)
        if source is None:
            raise ValueError("Alias source must be a direct Git or release catalog occurrence; chains and cycles are not allowed")
        if (row["sha256"], row["size_bytes"]) != (source["sha256"], source["size_bytes"]):
            raise ValueError("Alias SHA-256 and size must match its source catalog occurrence")
        namespace.add((row["root_label"], *row["relative_path"].split("/")), "file")
        inferred = infer_original_root(row)
        if inferred is not None:
            original_roots.append(inferred)
    directory_rows = list(jsonl(directories))
    for row in directory_rows:
        safe_root(row.get("root_label"))
        relative = safe_relative(row.get("relative_path"), root=True)
        integer(row.get("created_ns"), "directory created_ns")
        integer(row.get("mtime_ns"), "directory mtime_ns")
        row["relative_path"] = relative
        parts = (row["root_label"], *(relative.split("/") if relative else ()))
        namespace.add(parts, "directory", explicit=True)
    namespace.require_directory_metadata()
    return {"repo": repo, "git_rows": git_rows, "groups": groups, "alias_rows": alias_rows,
            "directory_rows": directory_rows,
            "original_roots": original_roots, "namespace": namespace, "package": package}


def git_env():
    env = os.environ.copy()
    env.update({"GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"})
    for key in list(env):
        if key.startswith(("GIT_TRACE", "GCM_TRACE")) or key in {"GIT_CURL_VERBOSE", "GIT_ASKPASS", "SSH_ASKPASS"}:
            env.pop(key, None)
    return env


def git_head(repo):
    result = subprocess.run(["git", "-C", str(repo), "rev-parse", "--verify", "HEAD^{commit}"],
                            env=git_env(), capture_output=True, text=True, check=False)
    head = result.stdout.strip()
    if result.returncode or not re.fullmatch(r"[a-f0-9]{40,64}", head):
        raise ValueError("Git publication HEAD is not an available commit")
    return head


def stream_checked(source, row, output=None):
    result, size = hashlib.sha256(), 0
    while block := source.read(BLOCK):
        size += len(block)
        if size > row["size_bytes"]:
            raise ValueError("Source exceeds the catalog size")
        result.update(block)
        if output is not None:
            output.write(block)
    if (result.hexdigest(), size) != (row["sha256"], row["size_bytes"]):
        raise ValueError("SHA-256 or size does not match the publication catalog")


def git_file(repo, head, row, output=None):
    path = repo.joinpath(*row["publication_path"].split("/"))
    usable = False
    if os.path.lexists(path):
        no_reparse(path)
        usable = path.is_file() and path.stat().st_size == row["size_bytes"] and digest(path) == (row["sha256"], row["size_bytes"])
    if usable:
        with path.open("rb") as source:
            stream_checked(source, row, output)
        return "verified_git_worktree"
    process = subprocess.Popen(["git", "-C", str(repo), "cat-file", "blob", head + ":" + row["publication_path"]],
                               env=git_env(), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    try:
        stream_checked(process.stdout, row, output)
        if process.wait() != 0:
            raise ValueError("Catalog publication path is unavailable in Git HEAD")
    except BaseException:
        if process.poll() is None:
            process.terminate()
        process.wait()
        raise
    finally:
        process.stdout.close()
    return "verified_git_HEAD_blob"


def windows_file_time(path, nanoseconds, *, creation=True):
    if os.name != "nt":
        return "not_applied_non_windows"
    from ctypes import wintypes
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
                                  wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    kernel.CreateFileW.restype = wintypes.HANDLE
    kernel.SetFileTime.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.FILETIME), ctypes.c_void_p, ctypes.c_void_p]
    kernel.SetFileTime.restype = wintypes.BOOL
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    ticks = nanoseconds // 100 + 116444736000000000
    if not 0 <= ticks <= 0xffffffffffffffff:
        return "not_applied_outside_windows_FILETIME_range"
    no_reparse(path)
    handle = kernel.CreateFileW(str(path), 0x100, 7, None, 3, 0x02000000 | 0x00200000, None)
    if handle == ctypes.c_void_p(-1).value:
        return "not_applied_winerror_" + str(ctypes.get_last_error())
    try:
        value = wintypes.FILETIME(ticks & 0xffffffff, ticks >> 32)
        if not kernel.SetFileTime(handle, ctypes.byref(value) if creation else None,
                                  None, None if creation else ctypes.byref(value)):
            return "not_applied_winerror_" + str(ctypes.get_last_error())
    finally:
        kernel.CloseHandle(handle)
    return "applied_windows_100ns_precision"


def apply_times(path, row, creation_requested):
    no_reparse(path)
    creation_status = windows_file_time(path, row["created_ns"]) if creation_requested else "not_requested_original_retained_in_metadata"
    if os.name == "nt":
        status = windows_file_time(path, row["mtime_ns"], creation=False)
        if not status.startswith("applied_"):
            raise OSError("Could not apply Windows modification time: " + status)
    else:
        os.utime(path, ns=(row["mtime_ns"], row["mtime_ns"]), follow_symlinks=False)
    no_reparse(path)
    actual = path.stat()
    return {"original_created_ns": row["created_ns"], "original_mtime_ns": row["mtime_ns"],
            "restored_mtime_ns": actual.st_mtime_ns, "mtime_applied_exactly": actual.st_mtime_ns == row["mtime_ns"],
            "restored_creation_ns": getattr(actual, "st_birthtime_ns", None), "creation_time_status": creation_status}


def secure_directory(destination, parts):
    current = destination
    no_reparse(current)
    for part in parts:
        current /= part
        if not os.path.lexists(current):
            current.mkdir()
        no_reparse(current)
        if not current.is_dir():
            raise ValueError("A destination ancestor is not a regular directory")
    return current


def verify_publication(publication):
    head = git_head(publication["repo"]) if publication["git_rows"] else None
    methods = {}
    for row in publication["git_rows"]:
        method = git_file(publication["repo"], head, row)
        methods[method] = methods.get(method, 0) + 1
    bundles = []
    for group in publication["groups"]:
        for bundle in group["plan"]["bundles"]:
            bundles.append(publication["package"].verify_bundle(group["directory"] / bundle["bundle_id"],
                bundle, group["plan"]["plan_sha256"]))
    aliases = publication.get("alias_rows", [])
    original_occurrences = len(publication["git_rows"]) + sum(len(g["rows"]) for g in publication["groups"]) + len(aliases)
    return {"status": "offline_SHA256_verified", "verified_at": stamp(), "git_commit": head,
            "git_files": len(publication["git_rows"]), "git_methods": methods,
            "package_groups": len(publication["groups"]), "bundles": len(bundles),
            "package_original_occurrences": sum(len(g["rows"]) for g in publication["groups"]),
            "release_alias_occurrences": len(aliases),
            "release_alias_logical_bytes": sum(row["size_bytes"] for row in aliases),
            "release_alias_unique_referenced_contents": len({(row["sha256"], row["size_bytes"]) for row in aliases}),
            "total_original_occurrences": original_occurrences,
            "directories_cataloged": len(publication["directory_rows"])}


def restore_publication(publication, destination, *, creation_times=False, extra_original_roots=()):
    destination = Path(destination).absolute()
    if os.path.lexists(destination):
        raise FileExistsError("Restore destination must be fresh and must not already exist")
    if not destination.parent.is_dir():
        raise ValueError("Restore destination parent must already exist")
    no_reparse(destination.parent)
    protected = [publication["repo"], *(g["directory"] for g in publication["groups"]),
                 *publication["original_roots"], *(Path(p).absolute() for p in extra_original_roots)]
    if any(inside(destination, root) for root in protected):
        raise ValueError("Restore destination must be outside original roots and publication inputs")
    head = git_head(publication["repo"]) if publication["git_rows"] else None
    destination.mkdir(exist_ok=False)
    root_names = {key[0] for key in publication["namespace"].entries}
    metadata_name = "__publication_restore_metadata__"
    while metadata_name.casefold() in root_names:
        metadata_name += "_"
    metadata = secure_directory(destination, (metadata_name,))
    cache = secure_directory(destination, (metadata_name, "temporary_objects"))
    summary = {"status": "restore_incomplete", "started_at": stamp(), "git_commit": head,
               "destination": str(destination), "metadata_directory": metadata_name, "files_restored": 0,
               "directories_restored": 0, "creation_times_requested": creation_times,
               "alias_files_restored": 0,
               "creation_times_applied": 0, "creation_times_unrestored": 0, "mtime_nonexact_count": 0,
               "note": "Original creation/modification nanoseconds remain in per-path metadata even when the destination filesystem cannot apply them."}
    receipt = metadata / "restore_manifest.json"

    def save_summary():
        temporary = receipt.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        os.replace(temporary, receipt)

    def record_times(row, path, method, stream):
        times = apply_times(path, row, creation_times)
        restored = {"root_label": row["root_label"], "relative_path": row["relative_path"], "method": method, **times}
        if "sha256" in row:
            restored.update(sha256=row["sha256"], size_bytes=row["size_bytes"])
        if "source_root_label" in row:
            restored.update(source_root_label=row["source_root_label"], source_relative_path=row["source_relative_path"])
        stream.write(json.dumps(restored, ensure_ascii=True) + "\n")
        stream.flush()
        summary["creation_times_applied"] += times["creation_time_status"].startswith("applied_")
        summary["creation_times_unrestored"] += not times["creation_time_status"].startswith("applied_")
        summary["mtime_nonexact_count"] += not times["mtime_applied_exactly"]

    def output_target(row):
        parts = (row["root_label"], *row["relative_path"].split("/"))
        parent = secure_directory(destination, parts[:-1])
        target = parent / parts[-1]
        if os.path.lexists(target):
            raise FileExistsError("A restored file unexpectedly already exists")
        return target

    save_summary()
    try:
        for row in sorted(publication["directory_rows"], key=lambda r: (r["relative_path"].count("/"), r["root_label"], r["relative_path"])):
            secure_directory(destination, (row["root_label"], *(row["relative_path"].split("/") if row["relative_path"] else ())))
        with (metadata / "file_restore_metadata.jsonl").open("x", encoding="utf-8", newline="\n") as records:
            for row in publication["git_rows"]:
                target = output_target(row)
                with target.open("xb") as output:
                    method = git_file(publication["repo"], head, row, output)
                record_times(row, target, method, records)
                summary["files_restored"] += 1
            for index, group in enumerate(publication["groups"], 1):
                for bundle in group["plan"]["bundles"]:
                    # Isolate both group and bundle: identical content in different batches is valid.
                    with tempfile.TemporaryDirectory(prefix=f"group{index:05d}_{bundle['bundle_id']}_", dir=cache) as temporary:
                        objects = Path(temporary)
                        publication["package"].verify_bundle(group["directory"] / bundle["bundle_id"], bundle,
                            group["plan"]["plan_sha256"], restore_objects=objects)
                        for row in group["rows"]:
                            if row["bundle_id"] != bundle["bundle_id"]:
                                continue
                            source = objects / row["sha256"]
                            no_reparse(source)
                            target = output_target(row)
                            with source.open("rb") as input_file, target.open("xb") as output:
                                stream_checked(input_file, row, output)
                            record_times(row, target, "verified_release_bundle_object", records)
                            summary["files_restored"] += 1
                    save_summary()
            # All material occurrences now exist and have passed byte verification.
            # Aliases resolve only to those base occurrences, never to another alias.
            for row in publication.get("alias_rows", []):
                source = destination / row["source_root_label"]
                source = source.joinpath(*row["source_relative_path"].split("/"))
                no_reparse(source)
                if not stat.S_ISREG(os.lstat(source).st_mode):
                    raise ValueError("Alias source is not a restored regular file")
                target = output_target(row)
                with source.open("rb") as input_file, target.open("xb") as output:
                    stream_checked(input_file, row, output)
                no_reparse(source)
                record_times(row, target, "verified_content_alias", records)
                summary["files_restored"] += 1
                summary["alias_files_restored"] += 1
            save_summary()
        with (metadata / "directory_restore_metadata.jsonl").open("x", encoding="utf-8", newline="\n") as records:
            for row in sorted(publication["directory_rows"], key=lambda r: len(r["relative_path"].split("/")) if r["relative_path"] else 0, reverse=True):
                target = destination / row["root_label"]
                if row["relative_path"]:
                    target = target.joinpath(*row["relative_path"].split("/"))
                record_times(row, target, "directory_timestamp_after_all_children", records)
                summary["directories_restored"] += 1
        summary.update(status="restored_and_SHA256_verified", completed_at=stamp())
        save_summary()
        return summary
    except BaseException as error:
        summary.update(stopped_at=stamp(), error_type=type(error).__name__,
                       error="Partial new destination preserved; original sources and publication inputs were not modified.")
        save_summary()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("verify", "restore"))
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--group", type=Path, action="append", default=[])
    parser.add_argument("--git-catalog", type=Path)
    parser.add_argument("--directories", type=Path)
    parser.add_argument("--source-roots", type=Path)
    parser.add_argument("--aliases", type=Path, help="Optional direct content alias catalog; defaults to catalogs/release_aliases.jsonl.gz when present")
    parser.add_argument("--original-root", type=Path, action="append", default=[])
    parser.add_argument("--package-tool", type=Path)
    parser.add_argument("--dest", type=Path)
    parser.add_argument("--restore-creation-times", action="store_true")
    parser.add_argument("--report", type=Path, help="Optional new verification report file; never overwrites")
    args = parser.parse_args()
    if args.command == "restore" and args.report:
        parser.error("--report applies only to verify; restore writes receipts inside its new destination")
    publication = load_publication(args.repo, args.group, args.git_catalog, args.directories,
                                   args.source_roots, args.package_tool, aliases=args.aliases)
    if args.command == "verify":
        if args.dest or args.restore_creation_times:
            parser.error("--dest and --restore-creation-times apply only to restore")
        result = verify_publication(publication)
    else:
        if args.dest is None:
            parser.error("restore requires --dest")
        result = restore_publication(publication, args.dest, creation_times=args.restore_creation_times,
                                     extra_original_roots=args.original_root)
    if args.report:
        report = args.report.absolute()
        protected = [publication["repo"], *publication["original_roots"],
                     *(g["directory"] for g in publication["groups"]),
                     *(p.absolute() for p in args.original_root)]
        if any(inside(report, root) for root in protected):
            raise ValueError("Verification report must be outside original roots and publication inputs")
        no_reparse(report.parent)
        with args.report.open("x", encoding="utf-8") as stream:
            json.dump(result, stream, indent=2)
            stream.write("\n")
    print(json.dumps(result, ensure_ascii=True), flush=True)


if __name__ == "__main__":
    main()
