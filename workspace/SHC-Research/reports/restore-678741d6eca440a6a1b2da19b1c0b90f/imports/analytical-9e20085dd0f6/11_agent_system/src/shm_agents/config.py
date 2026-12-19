from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .errors import ConfigurationError
from .storage import ensure_within, read_json


def discover_workspace(start: Path | None = None) -> Path:
    for initial in (start or Path.cwd(), Path(__file__).resolve()):
        current = initial if initial.is_dir() else initial.parent
        for candidate in (current, *current.parents):
            if (candidate / "03_architecture").is_dir():
                return candidate.resolve()
    return (start or Path.cwd()).resolve()


@dataclass(frozen=True)
class Config:
    workspace: Path
    corpus_roots: tuple[Path, ...]
    output_root: Path
    provider: dict[str, Any] = field(default_factory=lambda: {"mode": "offline"})
    matlab_executable: Path | None = None
    matlab_timeout: int = 120

    @classmethod
    def load(cls, config_path: Path | None = None, workspace: Path | None = None) -> "Config":
        raw = read_json(config_path) if config_path else {}
        base = config_path.resolve().parent if config_path else discover_workspace(workspace)
        configured = Path(raw.get("workspace", workspace or base))
        root = (base / configured).resolve() if not configured.is_absolute() else configured.resolve()
        if not root.is_dir():
            raise ConfigurationError(f"Workspace is not a directory: {root}")
        def local(value: str) -> Path:
            candidate = Path(value)
            return ensure_within(candidate if candidate.is_absolute() else root / candidate, root)
        corpus = tuple(local(p) for p in raw.get("corpus_roots", ["research/PAPER_BY_PAPER_EXTRACTION"]))
        output = local(raw.get("output_root", "11_agent_system/runs"))
        if output == root or any(output == p or output in p.parents or p in output.parents for p in corpus):
            raise ConfigurationError("Output must be a dedicated workspace directory outside the research corpus")
        for protected in (root / "11_agent_system/src", root / "11_agent_system/tests", root / "11_agent_system/templates"):
            if output == protected or protected in output.parents or output in protected.parents:
                raise ConfigurationError("Output cannot overlap agent implementation, tests or templates")
        if output.exists() and (not output.is_dir() or any(not child.name.startswith(("run-", "review-", "attempts")) for child in output.iterdir())):
            raise ConfigurationError("An existing output directory may contain only agent run/review/attempt directories")
        provider = raw.get("provider", {"mode": "offline"})
        if not isinstance(provider, dict) or provider.get("mode", "offline") not in {"offline", "ollama"}:
            raise ConfigurationError("Provider mode must be offline or ollama")
        if any(key.lower() in {"api_key", "token", "password", "secret"} for key in provider):
            raise ConfigurationError("Credentials must not be embedded in the project configuration")
        provider_timeout = provider.get("timeout_seconds", 120)
        if not isinstance(provider_timeout, int) or isinstance(provider_timeout, bool) or provider_timeout <= 0:
            raise ConfigurationError("Provider timeout_seconds must be a positive integer")
        matlab = raw.get("matlab", {})
        executable = Path(matlab["executable"]) if matlab.get("executable") else None
        timeout = matlab.get("timeout_seconds", 120)
        if not isinstance(timeout, int) or isinstance(timeout, bool) or timeout <= 0:
            raise ConfigurationError("MATLAB timeout_seconds must be a positive integer")
        return cls(root, corpus, output, provider, executable, timeout)

    def public_dict(self) -> dict[str, Any]:
        return {"workspace": str(self.workspace), "corpus_roots": [str(p) for p in self.corpus_roots],
                "output_root": str(self.output_root), "provider_mode": self.provider.get("mode", "offline"),
                "matlab_executable": str(self.matlab_executable) if self.matlab_executable else None}
