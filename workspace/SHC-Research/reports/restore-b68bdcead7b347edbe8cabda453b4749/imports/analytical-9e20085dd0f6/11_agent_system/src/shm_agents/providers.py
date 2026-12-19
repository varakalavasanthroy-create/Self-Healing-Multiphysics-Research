"""Optional local Ollama JSON generation; no provider is silently substituted."""
from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from .errors import ConfigurationError, ProviderError


class OllamaGenerator:
    def __init__(self, base_url: str, model: str, timeout_seconds: int = 120):
        parsed = urlparse(base_url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc or parsed.username or parsed.password:
            raise ConfigurationError("Ollama base_url must be an HTTP URL without embedded credentials")
        if not model or not isinstance(model, str):
            raise ConfigurationError("Ollama mode requires an explicit installed model name")
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout_seconds

    def generate_json(self, system: str, payload: dict) -> dict:
        # Official API: https://docs.ollama.com/api/chat . No shell or SDK needed.
        body = {"model": self.model, "messages": [{"role": "system", "content": system},
                {"role": "user", "content": json.dumps(payload, allow_nan=False)}], "format": "json", "stream": False}
        request = Request(self.base_url + "/api/chat", data=json.dumps(body).encode(),
                          headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urlopen(request, timeout=self.timeout) as response:
                raw = json.loads(response.read(16 * 1024 * 1024))
            result = json.loads(raw["message"]["content"])
            if not isinstance(result, dict):
                raise ValueError("Model content was not a JSON object")
            return result
        except (HTTPError, URLError, TimeoutError, OSError, ValueError, KeyError, TypeError) as exc:
            # Exclude response bodies which may contain corpus passages or secrets.
            raise ProviderError(f"Ollama JSON generation failed ({type(exc).__name__}); check service, model and JSON response") from exc


def create_generator(config: dict):
    if config.get("mode", "offline") == "offline":
        return None
    return OllamaGenerator(config.get("base_url", "http://localhost:11434"),
                           config.get("model", ""), config.get("timeout_seconds", 120))
