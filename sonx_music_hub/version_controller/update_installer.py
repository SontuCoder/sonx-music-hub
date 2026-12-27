import json
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

from .release_config import RELEASE_CHANNEL, INDEX_URLS
from .update_checker import PACKAGE_NAME

@dataclass
class InstallResult:
    success: bool
    output: str
    error: Optional[str] = None


def get_pipx_metadata_path() -> Optional[Path]:
    """Find and validate the active pipx environment."""

    diagnostic_file = Path.home() / "sonx_update_diagnostics.txt"
    metadata_path = Path(sys.prefix) / "pipx_metadata.json"

    lines = [
    f"Command arguments: {sys.argv}",
    f"Python executable: {sys.executable}",
    f"Python prefix: {sys.prefix}",
    f"Python base prefix: {sys.base_prefix}",
    f"Script directory: {sys.path[0]}",
    f"VIRTUAL_ENV: {os.environ.get('VIRTUAL_ENV')}",
    f"PIPX_HOME: {os.environ.get('PIPX_HOME')}",
    f"Expected package: {PACKAGE_NAME}",
    f"Metadata path: {metadata_path}",
    f"Metadata exists: {metadata_path.is_file()}",
]

    if not metadata_path.is_file():
        diagnostic_file.write_text(
            "\n".join(lines),
            encoding="utf-8",
        )
        return None

    try:
        metadata = json.loads(
            metadata_path.read_text(encoding="utf-8")
        )

        package = metadata.get("main_package", {}).get("package")

        lines.append(f"Detected package: {package}")

        diagnostic_file.write_text(
            "\n".join(lines),
            encoding="utf-8",
        )

        if package != PACKAGE_NAME:
            return None

        return metadata_path

    except (OSError, json.JSONDecodeError) as error:
        lines.append(f"Metadata error: {error}")

        diagnostic_file.write_text(
            "\n".join(lines),
            encoding="utf-8",
        )
        return None

    
def build_upgrade_command() -> list[str]:
    """Build the upgrade command for the selected release channel."""

    pipx = shutil.which("pipx")

    if not pipx:
        raise RuntimeError(
            "pipx was not found. Please install pipx and try again."
        )

    metadata_path = get_pipx_metadata_path()

    if metadata_path is None:
        raise RuntimeError(
            "Sonx Music Hub is not running from a detected pipx "
            "environment. Automatic updating is unavailable."
        )

    command = [
        pipx,
        "upgrade",
        PACKAGE_NAME,
        "--backend",
        "uv",
    ]

    index_url = INDEX_URLS[RELEASE_CHANNEL]

    if index_url:
        command.extend([
            "--index-url",
            index_url,
            "--pip-args",
            "--extra-index-url https://pypi.org/simple/ --index-strategy unsafe-best-match",
        ])

    return command

def install_update(
    on_output: Optional[Callable[[str], None]] = None,
) -> InstallResult:
    """Upgrade Sonx through pipx."""

    try:
        command = build_upgrade_command()

        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )

        output_lines = []

        assert process.stdout is not None

        for line in process.stdout:
            line = line.rstrip()
            output_lines.append(line)

            if on_output:
                on_output(line)

        return_code = process.wait()

        output = "\n".join(output_lines)

        if return_code != 0:
            return InstallResult(
                success=False,
                output=output,
                error=f"pipx upgrade failed with exit code {return_code}.",
            )

        return InstallResult(
            success=True,
            output=output,
        )

    except (OSError, RuntimeError) as error:
        return InstallResult(
            success=False,
            output="",
            error=str(error),
        )

def restart_application() -> None:
    """Launch the installed application again."""

    executable = shutil.which("sonx-music-hub")

    if not executable:
        raise RuntimeError(
            "Could not find the Sonx Music Hub launcher."
        )

    subprocess.Popen([executable])