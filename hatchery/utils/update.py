import subprocess
import requests
import yaml
from pathlib import Path
from packaging import version
from .logging import log

PRECOMMIT_CONFIG = Path(__file__).parent.parent.parent / ".pre-commit-config.yaml"


def _run_autoupdate_command(command: list[str]) -> bool:
    """Run a pre-commit autoupdate command with one safe retry path."""
    result = subprocess.run(command, check=False, capture_output=True, text=True)
    if result.returncode == 0:
        return True

    stderr = result.stderr or ""
    if "InvalidManifestError" in stderr and ".pre-commit-hooks.yaml is not a file" in stderr:
        log.warn("pre-commit cache contains an invalid manifest; running 'pre-commit clean' and retrying once.")
        subprocess.run(["pre-commit", "clean"], check=False, capture_output=True, text=True)
        retry = subprocess.run(command, check=False, capture_output=True, text=True)
        if retry.returncode == 0:
            return True
        stderr = retry.stderr or stderr

    message = stderr.strip() or (result.stdout or "").strip() or "Unknown pre-commit error."
    log.error(f"Autoupdate failed: {message}")
    return False


def _get_latest_tag(repo_url: str) -> str | None:
    """
    Supports GitHub repos of the form:
    https://github.com/OWNER/REPO
    """
    if "github.com" not in repo_url:
        return None  # only GitHub supported for now

    try:
        owner, repo = repo_url.rstrip("/").split("/")[-2:]
        api_url = f"https://api.github.com/repos/{owner}/{repo}/tags"
        response = requests.get(api_url, timeout=5)

        if response.status_code != 200:
            return None

        tags = response.json()
        if not tags:
            return None

        return tags[0]["name"]  # most recent tag
    except Exception:
        return None


def check_for_new_versions(filters: list[str] | None = None) -> None:
    if not PRECOMMIT_CONFIG.exists():
        log.warn("No .pre-commit-config.yaml found.")
        return

    filters = [f.lower() for f in (filters or [])]

    config = yaml.safe_load(PRECOMMIT_CONFIG.read_text())
    repos = config.get("repos", [])

    outdated = []

    for entry in repos:
        repo_url = entry.get("repo")
        rev = entry.get("rev")
        hooks = entry.get("hooks", [])

        if not repo_url or not rev:
            continue

        hook_ids = [h["id"] for h in hooks]
        hook_ids_str = ", ".join(hook_ids)

        # Filtering logic
        if filters:
            repo_name = repo_url.rstrip("/").split("/")[-1].lower()

            # Check if ANY filter matches repo name or hook id
            if not any(
                f in repo_name or any(f in h.lower() for h in hook_ids)
                for f in filters
            ):
                continue

        latest = _get_latest_tag(repo_url)

        if latest and version.parse(latest) > version.parse(rev):
            outdated.append((repo_url, rev, hook_ids_str, latest))

    if not outdated:
        log.success("All matching pre-commit hooks are up to date.")
        return

    log.warn("Some pre-commit hooks have newer versions available:")
    for repo_url, current, hooks, latest in outdated:
        log.warn(f" - {repo_url:<50s}: {current:<10s} → {latest:<10s}{hooks}")
    log.info("Run 'hatchery update-hooks' to update them.")


def update_hooks(filters: list[str] | None = None) -> None:
    filters = [f.lower() for f in (filters or [])]

    if not PRECOMMIT_CONFIG.exists():
        log.error("No .pre-commit-config.yaml found.")
        return

    config = yaml.safe_load(PRECOMMIT_CONFIG.read_text())
    repos = config.get("repos", [])

    # If no filters → update everything
    if not filters:
        log.info("Updating all pre-commit hooks...")
        if _run_autoupdate_command(["pre-commit", "autoupdate"]):
            log.success("All hooks updated.")
        else:
            log.error("Failed to update hooks.")
        return

    # Selective update
    updated_any = False

    for entry in repos:
        repo_url = entry.get("repo")
        hooks = entry.get("hooks", [])

        if not repo_url:
            continue

        repo_name = repo_url.rstrip("/").split("/")[-1].lower()
        hook_ids = [h["id"].lower() for h in hooks]

        # Check if any filter matches repo name or hook id
        if not any(
            f in repo_name or any(f in h for h in hook_ids)
            for f in filters
        ):
            continue

        log.info(f"Updating hooks for repo: {repo_url}")
        if _run_autoupdate_command(["pre-commit", "autoupdate", "--repo", repo_url]):
            updated_any = True
        else:
            log.warn(f"Skipped repo after failed update: {repo_url}")

    if updated_any:
        log.success("Selected hooks updated.")
    else:
        log.warn("No matching hooks found for the given filters.")
