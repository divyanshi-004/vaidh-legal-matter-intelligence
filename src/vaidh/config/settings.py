import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    project_dir: Path
    data_dir: Path
    runtime_dir: Path
    llm_provider: str
    llm_api_key: str | None
    llm_base_url: str | None
    llm_model: str | None
    llm_temperature: float
    llm_max_tokens: int
    llm_timeout_seconds: float = 30.0

    @classmethod
    def from_env(cls, project_dir: Path | None = None) -> "Settings":
        root = (project_dir or Path(__file__).resolve().parents[3]).resolve()
        load_dotenv(root / ".env", override=False)

        configured_data = os.getenv("VAIDH_DATA_DIR")
        data_dir = Path(configured_data).expanduser() if configured_data else root.parent / "VAIDH_Agentic_AI_Data_230"
        if not data_dir.is_absolute():
            data_dir = (root / data_dir).resolve()
        else:
            data_dir = data_dir.resolve()
        load_dotenv(data_dir / ".env", override=False)
        configured_data = os.getenv("VAIDH_DATA_DIR")
        if configured_data:
            data_dir = Path(configured_data).expanduser()
            if not data_dir.is_absolute():
                data_dir = (root / data_dir).resolve()
            else:
                data_dir = data_dir.resolve()

        configured_runtime = os.getenv("VAIDH_RUNTIME_DIR", "./runtime")
        runtime_dir = Path(configured_runtime).expanduser()
        if not runtime_dir.is_absolute():
            runtime_dir = (root / runtime_dir).resolve()

        return cls(
            project_dir=root,
            data_dir=data_dir,
            runtime_dir=runtime_dir,
            llm_provider=os.getenv("LLM_PROVIDER", "openai_compatible").strip(),
            llm_api_key=os.getenv("LLM_API_KEY") or None,
            llm_base_url=os.getenv("LLM_BASE_URL") or None,
            llm_model=os.getenv("LLM_MODEL") or None,
            llm_temperature=float(os.getenv("LLM_TEMPERATURE", "0.1")),
            llm_max_tokens=int(os.getenv("LLM_MAX_TOKENS", "2048")),
            llm_timeout_seconds=float(os.getenv("LLM_TIMEOUT_SECONDS", "30")),
        )

    def validate(self) -> list[str]:
        errors: list[str] = []
        if not self.data_dir.exists():
            errors.append(f"Dataset directory does not exist: {self.data_dir}")
        if self.llm_temperature < 0:
            errors.append("LLM_TEMPERATURE must be zero or greater")
        if self.llm_max_tokens < 1:
            errors.append("LLM_MAX_TOKENS must be greater than zero")
        if self.llm_provider not in {"openai_compatible"}:
            errors.append(f"Unsupported LLM provider: {self.llm_provider}")
        return errors
