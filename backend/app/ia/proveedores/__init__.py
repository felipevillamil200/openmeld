"""Adaptadores CLI de suscripción. Misma idea que los de API key."""
from .claude_cli import ClaudeCLI
from .codex import Codex
from .cursor_cli import CursorCLI
from .gemini_cli import GeminiCLI

CLIS: dict[str, Codex | GeminiCLI | ClaudeCLI | CursorCLI] = {
    "cursor": CursorCLI(),
    "codex": Codex(),
    "gemini": GeminiCLI(),
    "claude": ClaudeCLI(),
}

__all__ = ["CLIS", "Codex", "GeminiCLI", "ClaudeCLI", "CursorCLI"]
