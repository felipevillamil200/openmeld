"""Adaptadores CLI de suscripción (Codex, Gemini, Claude). Misma idea que los de API key."""
from .claude_cli import ClaudeCLI
from .codex import Codex
from .gemini_cli import GeminiCLI

CLIS: dict[str, Codex | GeminiCLI | ClaudeCLI] = {
    "codex": Codex(),
    "gemini": GeminiCLI(),
    "claude": ClaudeCLI(),
}

__all__ = ["CLIS", "Codex", "GeminiCLI", "ClaudeCLI"]
