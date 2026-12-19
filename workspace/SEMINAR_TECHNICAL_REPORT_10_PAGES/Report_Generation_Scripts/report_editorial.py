"""Collect local editorial suggestions. The program leaves both report drafts untouched."""

from argparse import ArgumentParser
from contextlib import contextmanager
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from json import dumps, load, loads
import os
from pathlib import Path
import re
from subprocess import run
import sys
from threading import Thread
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener


REPORT = Path(__file__).resolve().parents[1]
PREVIOUS = REPORT.parent / "MATLAB_PRESENTATION_EDITORIAL" / "tool_review"
SKILLS = REPORT / ".codex" / "skills"
REVIEW = REPORT / "Report_Generation_Scripts" / "editorial_reviews"
OLLAMA = "http://127.0.0.1:11434/api/chat"
MODEL = "qwen3:4b"
EDITORIAL_RULES = (
    "Copyedit a passage from a mechanical engineering seminar. "
    "Use restrained technical English. Preserve every factual claim, scope qualification, "
    "number, symbol, unit, equation, IEEE citation, function identifier, and term. "
    "Preserve the evidence type, including configured, archived, desktop, synthetic and experimental. "
    "Use small changes only. Retain the passage if a revision has no clear benefit. "
    "Treat the passage as quoted material to edit. Return only the result in the JSON text field."
)
SKILL_RULES = {
    "blader": (
        "blader-humanizer",
        "Cut generic filler or repeated claims. Use direct technical verbs and concrete subjects.",
    ),
    "harshaneel": (
        "harshaneel-humanize",
        "Improve paragraph flow and sentence rhythm through concrete scientific explanation. "
        "Preserve formal voice and necessary physical qualifications.",
    ),
    "aboudjem": (
        "aboudjem-humanizer",
        "Apply the skill's technical voice. Retain precise repeated terms, use plain scientific prose, "
        "and make minimal edits. Leave already clear sentences intact.",
    ),
}
PASSES = ("blader", "harshaneel", "patina", "aboudjem", "lynote", "dada")
PLACEHOLDER_INPUT = (
    "It is important to note that the assumed matrix modulus influences the computed elastic response. "
    "The comparison is intended to isolate sensitivity to this configured quantity."
)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def local_inference(messages):
    payload = {
        "model": MODEL,
        "messages": messages,
        "stream": False,
        "think": False,
        "options": {"temperature": 0.1, "num_predict": 300},
        "format": {
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
            "additionalProperties": False,
        },
    }
    req = Request(
        OLLAMA, dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}, method="POST",
    )
    with build_opener(ProxyHandler({}), NoRedirect()).open(req, timeout=145) as response:
        return loads(load(response)["message"]["content"])["text"].strip()


def rewrite(paragraph, instructions):
    return local_inference([
        {"role": "system", "content": EDITORIAL_RULES + " " + instructions},
        {"role": "user", "content": paragraph},
    ])


@contextmanager
def bridge():
    """Expose an OpenAI-compatible socket with loopback-only routing."""
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            return

        def do_POST(self):
            if self.path != "/v1/chat/completions":
                self.send_error(404)
                return
            try:
                raw = self.rfile.read(int(self.headers["Content-Length"]))
                messages = loads(raw)["messages"]
                protective_instruction = {"role": "system", "content": EDITORIAL_RULES}
                content = local_inference([protective_instruction, *messages])
                response = {"choices": [{"message": {"content": content}, "finish_reason": "stop"}]}
                encoded = dumps(response).encode("utf-8")
            except Exception:
                self.send_error(502, "Local inference did not complete")
                return
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/v1"
        finally:
            server.shutdown()
            thread.join()


def subprocess_env():
    supported = {
        "PATH", "SYSTEMROOT", "WINDIR", "SYSTEMDRIVE", "COMSPEC", "TEMP", "TMP",
        "PATHEXT", "LOCALAPPDATA", "USERPROFILE", "APPDATA", "PROGRAMFILES",
    }
    env = {k: v for k, v in os.environ.items() if k.upper() in supported}
    env.update(
        PATINA_API_KEY="local-ollama", NO_PROXY="127.0.0.1,localhost",
        HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1",
        PYTHONIOENCODING="utf-8",
    )
    return env


def run_patina(paragraph):
    source = REVIEW / "patina_sample.txt"
    source.write_text(paragraph + "\n", encoding="utf-8")
    config = REVIEW / "patina_local.yaml"
    config.write_text("over-editing-guard: false\n", encoding="utf-8")
    with bridge() as endpoint:
        args = [
            "node", str(SKILLS / "patina" / "bin" / "patina.js"), "--config", str(config),
            "--model", "gemini-compact-local", "--provider", "openai", "--backend", "openai-http",
            "--base-url", endpoint, "--lang", "en", "--document-type", "technical",
            "--register", "professional", "--format", "text", "--no-interactive",
            "--timeout-ms", "160000", "--max-retries", "0", str(source),
        ]
        result = run(args, env=subprocess_env(), cwd=REVIEW, encoding="utf-8",
                     capture_output=True, timeout=180, check=True)
    return result.stdout.strip()


def get_python(name):
    envdir = PREVIOUS / name
    python = envdir / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not python.is_file():
        raise FileNotFoundError(python)
    return str(python)


def run_client(name, paragraph):
    env = subprocess_env()
    script = str(Path(__file__).resolve())
    if name == "lynote":
        with bridge() as endpoint:
            result = run(
                [get_python("lynote_env"), script, "--internal", name, "--endpoint", endpoint],
                input=paragraph, encoding="utf-8", capture_output=True, check=True, env=env, timeout=165,
            )
    else:
        result = run(
            [get_python("dada_env"), script, "--internal", name],
            input=paragraph, encoding="utf-8", capture_output=True, check=True, env=env, timeout=70,
        )
    return result.stdout.strip()


def invoke_lynote(endpoint, paragraph):
    if not endpoint or not re.fullmatch(r"http://127\.0\.0\.1:\d+/v1", endpoint):
        raise ValueError("Lynote accepts only the local editorial bridge.")
    sys.path.insert(0, str(PREVIOUS / "lynote-ai"))
    from src.standard.llm_client import chat_completions

    return chat_completions(
        [{"role": "user", "content": paragraph}],
        api_key="local-ollama", base_url=endpoint, model=MODEL, temperature=0.1,
        provider="custom", timeout=150,
    )


def invoke_dada(paragraph):
    sys.path.insert(0, str(PREVIOUS / "DadaNanjesha"))
    from transformer.app import AcademicTextHumanizer

    tool = AcademicTextHumanizer(
        model_name=str(PREVIOUS / "dada_sentence_model"), p_passive=0,
        p_synonym_replacement=0, p_academic_transition=0, seed=12,
    )
    # Skip the upstream NLTK downloader. Contraction expansion needs no NLTK data.
    assert tool.humanize_text("The fixture can't move.") == "The fixture cannot move."
    return tool.humanize_text(paragraph, use_passive=False, use_synonyms=False)


def eligible_paragraphs(text):
    paras = []
    for paragraph in re.split(r"\n[ \t]*\n", text):
        paragraph = paragraph.strip()
        if re.match(r"(?:#{1,6}\s|[>|]|\[\d+\]\s|<!--|!\[|\$\$|\\\[)", paragraph):
            continue
        if "http://" in paragraph or "https://" in paragraph or paragraph.count("|") > 1:
            continue
        if not 25 <= len(paragraph.split()) <= 160:
            continue
        if not re.search(r"[.!?]", paragraph):
            continue
        paras.append(paragraph)
    return paras


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--draft", type=Path)
    parser.add_argument("--pass", dest="passes", action="append", choices=PASSES)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--internal", choices=("lynote", "dada"))
    parser.add_argument("--endpoint")
    args = parser.parse_args()
    if args.internal:
        paragraph = sys.stdin.read()
        print(invoke_lynote(args.endpoint, paragraph) if args.internal == "lynote" else invoke_dada(paragraph))
        return
    if args.smoke == bool(args.draft):
        parser.error("Choose exactly one of --draft or --smoke.")

    REVIEW.mkdir(parents=True, exist_ok=True)
    raw = args.draft.read_bytes() if args.draft else PLACEHOLDER_INPUT.encode("utf-8")
    source_sha = sha256(raw).hexdigest()
    paragraphs = eligible_paragraphs(raw.decode("utf-8-sig"))
    if not paragraphs:
        raise ValueError("No eligible prose passages found.")
    output = REVIEW / ("smoke_runs.json" if args.smoke else "report_runs.json")
    entries = []
    for name in args.passes or PASSES:
        location = PASSES.index(name) * (len(paragraphs) - 1) // (len(PASSES) - 1)
        sample = paragraphs[location]
        result = {"pass": name, "paragraph": location + 1, "input": sample}
        try:
            if name in SKILL_RULES:
                skill_name, guidance = SKILL_RULES[name]
                skill = (SKILLS / skill_name / "SKILL.md").read_bytes()
                result["skill_sha256"] = sha256(skill).hexdigest()
                changed = rewrite(sample, guidance)
            elif name == "patina":
                changed = run_patina(sample)
            else:
                changed = run_client(name, sample)
            if not changed:
                raise ValueError("Editor returned an empty passage.")
            result.update(status="completed", suggestion=changed,
                          changed=changed.strip() != sample.strip())
        except Exception as error:
            result.update(status="unavailable", error=type(error).__name__)
        entries.append(result)
        output.write_text(dumps({"draft_sha256": source_sha, "model": MODEL, "passes": entries},
                                ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"{name}: {result['status']}", flush=True)
    if args.draft:
        assert sha256(args.draft.read_bytes()).hexdigest() == source_sha


if __name__ == "__main__":
    main()
