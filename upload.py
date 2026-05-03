from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from huggingface_hub import HfApi
from huggingface_hub.errors import RepositoryNotFoundError
from huggingface_hub.utils import HfHubHTTPError

REPO_ROOT = Path(__file__).resolve().parent
REPO_ID = "CortexSwarm/EdgeMMEval"  # ← change this
LOCAL_DIR = REPO_ROOT / "data/test"

# Junk often picked up when browsing data/test on macOS / Windows
IGNORE_PATTERNS = [
    "*.pyc",
    "__pycache__",
    "*.bak",
    ".DS_Store",
    "Thumbs.db",
    "*.tmp",
    ".gitkeep",
]


def _die(msg: str, code: int = 1) -> None:
    print(msg, file=sys.stderr)
    raise SystemExit(code)


def main() -> None:
    if not LOCAL_DIR.is_dir():
        _die(f"Missing dataset folder: {LOCAL_DIR}")

    meta = LOCAL_DIR / "metadata.jsonl"
    if not meta.is_file():
        _die(f"Missing metadata: {meta}")

    api = HfApi()
    try:
        api.whoami()
    except HfHubHTTPError as e:
        _die(
            "Not authenticated with Hugging Face Hub "
            "(run `huggingface-cli login` or set HF_TOKEN).\n"
            f"Details: {e}"
        )
    except Exception as e:
        _die(f"Hugging Face auth check failed: {e}")

    try:
        api.repo_info(REPO_ID, repo_type="dataset")
    except RepositoryNotFoundError:
        _die(
            f"Dataset repo not found: {REPO_ID}\n"
            "Create it at https://huggingface.co/new-dataset (choose Dataset), "
            "then retry."
        )
    except HfHubHTTPError as e:
        _die(f"Cannot access repo {REPO_ID}: {e}")

    print("Running scripts/validate.py …")
    r = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "validate.py")],
        cwd=str(REPO_ROOT),
    )
    if r.returncode != 0:
        _die("Validation failed — fix errors above before uploading.", r.returncode)

    readme = REPO_ROOT / "README.md"
    if not readme.is_file():
        print(f"⚠ Warning: no {readme} — dataset card will not be updated", file=sys.stderr)

    row_count = sum(1 for line in meta.read_text(encoding="utf-8").splitlines() if line.strip())
    data_commit = f"Upload EdgeMMEval — {row_count} test cases"

    # ── Upload all data files ─────────────────────────────────────────────
    api.upload_folder(
        folder_path=str(LOCAL_DIR),
        repo_id=REPO_ID,
        repo_type="dataset",
        path_in_repo="data/test",
        ignore_patterns=IGNORE_PATTERNS,
        commit_message=data_commit,
    )
    print(f"✓ Data uploaded → https://huggingface.co/datasets/{REPO_ID}")

    # ── Upload README ───────────────────────────────────────────────────
    if readme.is_file():
        api.upload_file(
            path_or_fileobj=str(readme),
            path_in_repo="README.md",
            repo_id=REPO_ID,
            repo_type="dataset",
            commit_message="Add README",
        )
        print("✓ README uploaded")


if __name__ == "__main__":
    main()
