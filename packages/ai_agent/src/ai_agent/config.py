"""Environment-driven configuration for the OpenAI-compatible LLM adapter."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def load_dotenv_if_present() -> None:
    """Load key=value pairs from the nearest .env file without overwriting existing env vars."""
    candidates: list[Path] = []
    for base in (Path.cwd(), Path(__file__).resolve()):
        for parent in (base, *base.parents):
            env_path = parent / ".env"
            if env_path.is_file() and env_path not in candidates:
                candidates.append(env_path)
            if parent.name == "HCLtech_hackathon":
                break

    for env_path in candidates:
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key:
                os.environ.setdefault(key, value)
        break


@dataclass(frozen=True, slots=True)
class AgentConfig:
    """Configuration for the OpenAI-compatible chat-completions endpoint."""

    llm_base_url: str
    llm_api_key: str
    llm_model: str
    llm_timeout_seconds: float = 30.0

    @classmethod
    def from_env(cls) -> AgentConfig:
        """Load configuration from environment variables or .env without hardcoded defaults."""
        load_dotenv_if_present()
        raw_timeout = os.getenv("LLM_TIMEOUT_SECONDS", "").strip()
        timeout = 30.0
        if raw_timeout:
            try:
                parsed = float(raw_timeout)
                if parsed > 0:
                    timeout = parsed
            except ValueError:
                timeout = 30.0

        return cls(
            llm_base_url=os.getenv("LLM_BASE_URL", "").strip(),
            llm_api_key=os.getenv("LLM_API_KEY", "").strip(),
            llm_model=os.getenv("LLM_MODEL", "").strip(),
            llm_timeout_seconds=timeout,
        )

    def validate_for_remote_call(self) -> None:
        """Raise ValueError if required endpoint settings are missing."""
        if not self.llm_base_url:
            raise ValueError("LLM_BASE_URL is not configured.")
        if not self.llm_model:
            raise ValueError("LLM_MODEL is not configured.")
