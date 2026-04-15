from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # ── App ────────────────────────────────────────────────────────────────────
    app_env: str = "development"
    app_debug: bool = True
    app_host: str = "0.0.0.0"
    app_port: int = 8000

    # ── Auth (JWT) ─────────────────────────────────────────────────────────────
    jwt_secret: str = "change-me-in-production-use-a-long-random-string"
    jwt_expire_minutes: int = 480          # 8 hours
    admin_username: str = "admin"
    admin_password_hash: str = ""          # set via: python scripts/create_admin.py

    # ── LLM Provider ──────────────────────────────────────────────────────────
    # Options: openai | anthropic | ollama
    llm_provider: str = "openai"

    # OpenAI
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    # Anthropic / Claude
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-6"

    # Ollama (local)
    ollama_model: str = "llama3"
    ollama_base_url: str = "http://localhost:11434"

    # ── SMTP ──────────────────────────────────────────────────────────────────
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from_email: str = "support@example.com"
    smtp_use_tls: bool = True

    # ── IMAP Ingestion ────────────────────────────────────────────────────────
    imap_host: str = ""
    imap_port: int = 993
    imap_username: str = ""
    imap_password: str = ""
    imap_mailbox: str = "INBOX"
    imap_use_ssl: bool = True
    imap_poll_interval_minutes: int = 5

    # ── LangSmith (optional tracing) ──────────────────────────────────────────
    langchain_tracing_v2: bool = False
    langchain_api_key: str = ""
    langchain_project: str = "customer-support-email-agent"


settings = Settings()
