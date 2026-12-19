from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import sys
from urllib.error import URLError
from urllib.request import urlopen

from .config import Config
from .errors import AgentError
from .manager import AgentManager, record_review


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(prog="shm-agents", description="Research, cited extraction and reviewed MATLAB staging")
    result.add_argument("--config", type=Path, help="JSON configuration; paths resolve against configured workspace")
    result.add_argument("--workspace", type=Path, help="Workspace override when no JSON config is supplied")
    commands = result.add_subparsers(dest="command", required=True)
    commands.add_parser("index", help="Build a local corpus index")
    commands.add_parser("doctor", help="Read-only configuration and capability report")
    for name in ("research", "extract", "pipeline"):
        sub = commands.add_parser(name)
        sub.add_argument("query")
        sub.add_argument("--index", type=Path)
        sub.add_argument("--top-k", type=int, default=8)
        if name in {"research", "pipeline"}:
            sub.add_argument("--online", action="store_true", help="Read Crossref metadata; no article downloads")
        if name in {"extract", "pipeline"}:
            sub.add_argument("--material", help="Required material system for extraction")
        if name == "pipeline":
            sub.add_argument("--spec", type=Path)
    sub = commands.add_parser("implement")
    sub.add_argument("--spec", required=True, type=Path)
    sub.add_argument("--evidence", type=Path)
    sub.add_argument("--approval", "--evidence-approval", dest="approval", type=Path, help="Human evidence review for exact saved evidence artifact")
    sub = commands.add_parser("test")
    sub.add_argument("--bundle", required=True, type=Path)
    sub.add_argument("--execute", action="store_true", help="Execute only with exact reviewed bundle approval")
    sub.add_argument("--approval", type=Path, help="Separate human MATLAB execution approval")
    sub = commands.add_parser("review", help="Record your own human decision after inspecting an artifact")
    sub.add_argument("--artifact", required=True, type=Path)
    sub.add_argument("--reviewer", required=True)
    sub.add_argument("--type", dest="review_type", choices=["evidence", "matlab_execution"], required=True)
    sub.add_argument("--record-id", action="append", default=[], help="Reviewed evidence ID; repeat for each approved record")
    return result


def doctor(config: Config) -> dict:
    provider = config.provider
    report = {"status": "COMPLETED", "python": sys.version.split()[0], "configuration": config.public_dict(),
              "corpus": [{"path": str(p), "exists": p.is_dir()} for p in config.corpus_roots],
              "pypdf_available": importlib.util.find_spec("pypdf") is not None,
              "matlab_available": bool(config.matlab_executable and config.matlab_executable.is_file()),
              "scientific_validation": "NOT_EXECUTED", "ollama": {"requested": provider.get("mode", "offline") == "ollama"}}
    if report["ollama"]["requested"]:
        from .providers import create_generator
        generator = create_generator(provider)
        try:
            with urlopen(generator.base_url + "/api/tags", timeout=5) as response:
                models = json.loads(response.read(1024 * 1024)).get("models", [])
            names = [row.get("name") for row in models if isinstance(row, dict)]
            report["ollama"].update({"reachable": True, "models": names, "configured_model": generator.model,
                                      "model_available": generator.model in names})
        except (URLError, TimeoutError, OSError, ValueError) as exc:
            report["ollama"].update({"reachable": False, "error_class": type(exc).__name__})
    return report


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    if hasattr(args, "top_k") and not 1 <= args.top_k <= 100:
        parser().error("--top-k must be an integer from 1 to 100")
    try:
        config = Config.load(args.config, args.workspace)
        if args.command == "doctor":
            result = doctor(config)
        elif args.command == "review":
            result = record_review(config, args.artifact, args.reviewer, args.review_type, args.record_id)
        else:
            manager = AgentManager(config)
            match args.command:
                case "index":
                    result = manager.index()
                case "research":
                    result = manager.research(args.query, top_k=args.top_k, online=args.online, index_path=args.index)
                case "extract":
                    result = manager.extract(args.query, top_k=args.top_k, requested_material=args.material, index_path=args.index)
                case "implement":
                    result = manager.implement(args.spec, args.evidence, args.approval)
                case "test":
                    result = manager.test(args.bundle, args.execute, args.approval)
                case "pipeline":
                    result = manager.pipeline(args.query, spec_path=args.spec, top_k=args.top_k, online=args.online,
                                              index_path=args.index, requested_material=args.material)
                case _:
                    raise AgentError("Unknown command")
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
        return 1 if result.get("status") in {"FAILED", "BLOCKED", "EMPTY_CORPUS", "NO_EVIDENCE", "NEEDS_EVIDENCE"} else 0
    except (AgentError, OSError, ValueError, TypeError, KeyError) as exc:
        print(json.dumps({"status": "FAILED", "error_class": type(exc).__name__, "reason": str(exc)}, indent=2), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
