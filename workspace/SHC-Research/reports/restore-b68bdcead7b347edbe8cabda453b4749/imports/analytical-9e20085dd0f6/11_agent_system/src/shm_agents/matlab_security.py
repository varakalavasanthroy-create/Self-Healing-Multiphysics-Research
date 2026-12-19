"""Conservative preflight for numeric MATLAB functions (not an OS sandbox)."""
from __future__ import annotations

import re

IDENTIFIER = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")
DENIED = {
    "system", "unix", "dos", "eval", "evalin", "evalc", "feval", "builtin",
    "assignin", "clear", "clearvars", "delete", "rmdir", "mkdir", "movefile",
    "copyfile", "fopen", "fclose", "fprintf", "fwrite", "fread", "load", "save",
    "diary", "web", "webread", "webwrite", "urlread", "urlwrite", "sendmail",
    "addpath", "rmpath", "path", "cd", "java", "javaobject", "javamethod",
    "javaclasspath", "py", "python", "pyrun", "pyrunfile", "perl", "winopen",
    "actxserver", "actxcontrol", "com", "net", "global", "persistent", "classdef",
    "import", "parfor", "spmd", "parfeval", "batch", "timer", "oncleanup",
    "str2func", "function_handle", "mex", "run", "input", "keyboard", "quit",
    "exit", "errorhandler", "matlab", "checkcode", "jsonencode", "jsondecode",
    "fullfile", "getenv", "setenv", "dir", "who", "whos", "mfilename",
    "figure", "plot", "uigetfile", "uiputfile", "recycle", "diary",
}
BUILTINS = {
    "sqrt", "abs", "sin", "cos", "tan", "asin", "acos", "atan", "atan2",
    "sinh", "cosh", "tanh", "exp", "log", "log10", "log2", "hypot",
    "min", "max", "sum", "prod", "mean", "median", "std", "var", "norm",
    "dot", "cross", "diff", "cumsum", "cumprod", "size", "length", "numel",
    "reshape", "repmat", "zeros", "ones", "eye", "true", "false", "isfinite",
    "isnan", "isinf", "all", "any", "isempty", "isscalar", "isvector",
    "isnumeric", "islogical", "isreal", "isequal", "isequaln", "struct", "string", "double",
    "single", "logical", "floor", "ceil", "round", "mod", "rem", "sort",
    "linspace", "logspace", "error", "assert", "mustBePositive", "mustBeFinite",
    "mustBeNonnegative", "mustBeReal", "mustBeNumeric", "mustBeInteger",
}
KEYWORDS = {"function", "arguments", "end", "if", "elseif", "else", "for", "while",
            "switch", "case", "otherwise", "return", "break", "continue"}


def identifier(value: object, label: str = "identifier") -> str:
    if not isinstance(value, str) or not IDENTIFIER.fullmatch(value):
        raise ValueError(f"Invalid MATLAB {label}: {value!r}")
    return value


def signature(code: str) -> tuple[str, list[str], list[str]]:
    cleaned = re.sub(r"%[^\n]*", "", code).lstrip()
    match = re.match(r"function\s+(?:(\[[^\]\n]+\]|[A-Za-z]\w*)\s*=\s*)?([A-Za-z]\w*)\s*\(([^)\n]*)\)", cleaned)
    if not match:
        raise ValueError("Expected one named MATLAB function with explicit inputs/outputs")
    outputs = [x.strip() for x in (match.group(1) or "").strip("[]").split(",") if x.strip()]
    inputs = [x.strip() for x in match.group(3).split(",") if x.strip()]
    for name in inputs + outputs:
        identifier(name)
    return match.group(2), inputs, outputs


def _expression_issues(expression: str, defined: set[str], function_name: str) -> list[str]:
    """MATLAB bare names can call zero-argument functions; check every read.

    This is a deliberately conservative definite-assignment scan, not a MATLAB
    parser or sandbox. Property names are data, while their root must be defined.
    Numeric exponents must not be mistaken for function identifiers.
    """
    expression = re.sub(r'""', " ", expression)
    expression = re.sub(r"(?<![\w.])(?:\d+(?:\.\d*)?|\.\d+)(?:[eEdD][+-]?\d+)?", "0", expression)
    allowed = defined | BUILTINS | {"pi", "NaN", "Inf", "nan", "inf", "eps", "end", function_name}
    return ["Unbound MATLAB identifier (possible implicit function call): " + match[0]
            for match in re.finditer(r"(?<![\w.])[A-Za-z][A-Za-z0-9_]*", expression)
            if match[0] not in allowed]


def _binding_issues(cleaned: str, function_name: str, inputs: list[str]) -> list[str]:
    # Join continuation lines before processing statements. We intentionally do
    # not accept unknown symbols merely because they are assigned later.
    text = re.sub(r"\.\.\.\s*\n", " ", cleaned)
    defined = set(inputs)
    blocks: list[dict] = []
    issues = []
    for raw in re.split(r"[;\n]", text):
        line = raw.strip()
        if not line or line.startswith("function "):
            continue
        if line == "arguments":
            blocks.append({"kind": "arguments", "entry": defined.copy()})
            continue
        if line == "end":
            if not blocks:
                continue
            block = blocks.pop()
            if block["kind"] in {"if", "switch"}:
                branches = block["branches"] + [defined]
                if not block["has_default"]:
                    branches.append(block["entry"])
                defined = set.intersection(*branches)
            elif block["kind"] in {"for", "while"}:
                defined = block["entry"]
            continue
        if blocks and blocks[-1]["kind"] == "arguments":
            declaration = re.fullmatch(r"([A-Za-z]\w*(?:\.[A-Za-z]\w*)?)\s*(?:\([\d,:\s]+\))?\s*"
                                       r"(?:(double|single|logical)\b)?\s*(?:\{([^}]*)\})?\s*(?:=\s*(.*))?", line)
            if not declaration or declaration[1].split(".")[0] not in inputs:
                issues.append("Unsupported arguments declaration: " + line[:80])
                continue
            issues.extend(_expression_issues(declaration[3] or "", defined, function_name))
            issues.extend(_expression_issues(declaration[4] or "", defined, function_name))
            continue
        branch = re.match(r"^(elseif|else|case|otherwise)\b(.*)$", line)
        if branch:
            if not blocks or blocks[-1]["kind"] not in {"if", "switch"}:
                issues.append("Unsupported branch structure")
                continue
            block = blocks[-1]
            block["branches"].append(defined.copy())
            defined = block["entry"].copy()
            if branch[1] in {"else", "otherwise"}:
                block["has_default"] = True
            issues.extend(_expression_issues(branch[2], defined, function_name))
            continue
        control = re.match(r"^(if|while|switch)\b(.*)$", line)
        if control:
            issues.extend(_expression_issues(control[2], defined, function_name))
            blocks.append({"kind": control[1], "entry": defined.copy(), "branches": [], "has_default": False})
            continue
        loop = re.match(r"^for\s+([A-Za-z]\w*)\s*=\s*(.*)$", line)
        if loop:
            issues.extend(_expression_issues(loop[2], defined, function_name))
            blocks.append({"kind": "for", "entry": defined.copy()})
            defined.add(loop[1])
            continue
        if line in {"return", "break", "continue"}:
            continue
        assignment = re.match(r"^(\[[A-Za-z][\w,\s]*\]|[A-Za-z]\w*(?:\.[A-Za-z]\w*)*(?:\([^=]*?\))?)\s*=(?!=)(.*)$", line)
        if assignment:
            lhs, rhs = assignment[1], assignment[2]
            issues.extend(_expression_issues(rhs, defined, function_name))
            if lhs.startswith("["):
                defined.update(re.findall(r"[A-Za-z]\w*", lhs))
            else:
                root = re.match(r"[A-Za-z]\w*", lhs)[0]
                if "(" in lhs:
                    issues.extend(_expression_issues(lhs[lhs.index("(") + 1:-1], defined, function_name))
                defined.add(root)
        else:
            issues.extend(_expression_issues(line, defined, function_name))
    return issues


def preflight(code: str, function_name: str, inputs: list[str], outputs: list[str]) -> list[str]:
    """Only numeric pure functions, literals and allowlisted intrinsic calls execute.

    Deliberately excludes handles, scripts, helper functions, objects, command syntax,
    character literals, graphics and file/network/path APIs. Comments are not code.
    """
    problems: list[str] = []
    try:
        actual = signature(code)
        if actual != (function_name, inputs, outputs):
            problems.append(f"Function signature differs from spec: {actual!r}")
    except ValueError as exc:
        return [str(exc)]
    # Remove double-quoted strings before comments so '%' in text is handled.
    cleaned = re.sub(r'"(?:""|[^"\n])*"', '""', code)
    cleaned = re.sub(r"%[^\n]*", "", cleaned)
    if any(line.count('"') % 2 for line in cleaned.splitlines()):
        problems.append("Unterminated or multiline string is outside the executable subset")
    if "%{" in code or "%}" in code:
        problems.append("Block comments are outside the executable subset")
    if any(char in cleaned for char in ("'", "@", "!", "`")):
        problems.append("Handles, shell escapes and character/transpose syntax are prohibited")
    tokens = re.findall(r"[A-Za-z][A-Za-z0-9_]*", cleaned)
    bad = sorted({token for token in tokens if token.lower() in DENIED})
    if bad:
        problems.append("Prohibited MATLAB names: " + ", ".join(bad))
    if len(re.findall(r"\bfunction\b", cleaned)) != 1:
        problems.append("Exactly one function is permitted; no local/helper functions")
    method_scan = re.sub(r"(?m)^\s*[A-Za-z]\w*\.[A-Za-z]\w*\s*\([\d,:\s]+\)\s+(?:double|single|logical)\b[^\n]*", "", cleaned)
    if re.search(r"\.[A-Za-z]\w*\s*\(", method_scan):
        problems.append("Object/method invocation is prohibited")
    if re.search(r"\.\s*\(", cleaned):
        problems.append("Dynamic field access is outside the executable subset")
    locals_ = set(inputs + outputs)
    locals_.update(re.findall(r"(?m)^\s*([A-Za-z]\w*)\s*(?:\([^\n]*?\))?\s*=(?!=)", cleaned))
    locals_.update(re.findall(r"\bfor\s+([A-Za-z]\w*)\s*=", cleaned))
    locals_.update(re.findall(r"\[([^\]\n]+)\]\s*=", cleaned)[0].replace(",", " ").split()
                   if re.findall(r"\[([^\]\n]+)\]\s*=", cleaned) else [])
    for call in re.findall(r"(?<![\w.])([A-Za-z]\w*)\s*\(", cleaned):
        if call not in BUILTINS and call not in locals_ and call != function_name:
            problems.append(f"Non-allowlisted call: {call}")
    problems.extend(_binding_issues(cleaned, function_name, inputs))
    # Command form ('foo bar') and standalone commands are excluded.
    for statement in re.split(r"[;\n]", cleaned):
        line = statement.strip().rstrip("...").strip()
        if not line or line.startswith("function "):
            continue
        match = re.match(r"([A-Za-z]\w*)\s+([A-Za-z]\w*)", line)
        argument_declaration = bool(re.match(r"[A-Za-z]\w*(?:\.[A-Za-z]\w*)?\s+(double|single|logical)\b", line))
        if match and match.group(1) not in KEYWORDS and not argument_declaration:
            problems.append("Command-style statement is prohibited: " + line[:80])
        if IDENTIFIER.fullmatch(line) and line not in KEYWORDS:
            problems.append("Standalone command is prohibited: " + line)
    return sorted(set(problems))
