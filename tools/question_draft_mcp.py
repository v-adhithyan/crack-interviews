# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp==1.26.0", "httpx>=0.28,<1"]
# ///
"""Local MCP bridge for authoring inactive Crack Interviews questions."""

import os
from pathlib import Path
import subprocess
from urllib.parse import urlsplit

import httpx
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations


PROMPT = Path(__file__).resolve().parents[1] / "prompts/generate-question-and-test-cases-json.md"
mcp = FastMCP(
    "Crack Interviews question drafts",
    instructions=(
        "Call get_question_prompt before generating a coding problem. Generate one JSON payload with both "
        "reference solutions and sample and hidden test cases. Call validate_question before saving. "
        "When the user requests a save, call save_question_draft and report the admin link."
    ),
)


def connection():
    origin = os.environ.get("CRACK_INTERVIEWS_ORIGIN", "").rstrip("/")
    target = urlsplit(origin)
    if not (
        target.hostname
        and not (target.path or target.query or target.fragment or target.username or target.password)
        and (target.scheme == "https" or (
            target.scheme == "http" and target.hostname in {"localhost", "127.0.0.1", "::1"}
        ))
    ):
        raise ValueError("Configure CRACK_INTERVIEWS_ORIGIN as the Django HTTPS origin.")

    token = os.environ.get("CRACK_INTERVIEWS_DRAFT_TOKEN")
    if not token:
        result = subprocess.run(
            [
                "/usr/bin/security", "find-generic-password", "-s", "crack-interviews-question-drafts",
                "-a", origin, "-w",
            ],
            capture_output=True, text=True, timeout=15, check=False,
        )
        token = result.stdout.strip() if result.returncode == 0 else ""
    if not token:
        raise ValueError("Add the draft credential to macOS Keychain for the configured Django origin.")
    return origin, token


def send(payload, endpoint):
    origin, token = connection()
    try:
        response = httpx.post(
            f"{origin}/api/question-drafts/{endpoint}",
            headers={"Authorization": f"Bearer {token}"},
            json=payload,
            timeout=15,
            follow_redirects=False,
        )
    except httpx.HTTPError:
        raise ValueError("Could not reach the Django question draft API.") from None
    try:
        data = response.json()
    except ValueError:
        raise ValueError(f"The Django draft endpoint returned HTTP {response.status_code}. Check the origin and deployment.") from None
    if response.is_error or response.is_redirect:
        detail = data.get("detail") if isinstance(data, dict) else None
        raise ValueError(f"Draft API HTTP {response.status_code}: {detail or response.reason_phrase}")
    return data, origin


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True))
def get_question_prompt() -> str:
    """Read the repository's instructions and JSON format for generating a programming problem."""
    return PROMPT.read_text(encoding="utf-8") + (
        "\nFor MCP, generate a single JSON object as the tool argument. The app always saves inactive drafts."
    )


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True))
def validate_question(payload: dict) -> dict:
    """Check a generated question's JSON and slug availability in Django without saving."""
    result, _ = send(payload, "validate/")
    return result


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False))
def save_question_draft(payload: dict) -> dict:
    """Create a new inactive question and its test cases. Returns a Django admin review URL."""
    result, origin = send(payload, "")
    return {**result, "admin_url": origin + result["admin_path"]}


if __name__ == "__main__":
    mcp.run(transport="stdio")
