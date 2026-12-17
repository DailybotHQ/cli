"""`install.sh` on Linux: uv/pipx beat the self-extracting binary when present.

The script runs against a sandboxed PATH: real coreutils plus recording fakes
for `uname`, `curl`, `python3`, `uv`, `pipx` and `dailybot`. Every install step
is a fake, so nothing touches the network or the host's tool installs.
"""

import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

INSTALL_SH: Path = Path(__file__).resolve().parent.parent / "install.sh"

# Real tools the installer needs on its Linux path.
REAL_TOOLS: tuple[str, ...] = (
    "bash",
    "cat",
    "chmod",
    "grep",
    "head",
    "mv",
    "sed",
    "sort",
    "tail",
    "tr",
)

pytestmark = pytest.mark.skipif(
    sys.platform == "win32" or shutil.which("bash") is None,
    reason="install.sh is a bash installer",
)


def _write_fake(bin_dir: Path, name: str, body: str) -> None:
    path: Path = bin_dir / name
    path.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
    path.chmod(0o755)


def _sandbox(
    tmp_path: Path, *, with_tools: tuple[str, ...], binary_installed: bool = False
) -> tuple[Path, Path]:
    """Build a PATH holding only the needed real tools plus recording fakes."""
    bin_dir: Path = tmp_path / "bin"
    bin_dir.mkdir()
    log: Path = tmp_path / "calls.log"
    log.touch()
    for tool in REAL_TOOLS:
        real: str | None = shutil.which(tool)
        assert real is not None, f"{tool} is required to run this test"
        (bin_dir / tool).symlink_to(real)
    # Passes the installer's version probe, is not a virtualenv, and records
    # every other call (pip installs) instead of running it.
    _write_fake(
        bin_dir,
        "python3",
        'case "$*" in\n'
        "  *version_info*) echo yes ;;\n"
        "  *real_prefix*) exit 1 ;;\n"
        "  --version) echo Python 3.12.0 ;;\n"
        f'  *) echo "python3 $*" >> "{log}" ;;\n'
        "esac",
    )
    _write_fake(bin_dir, "uname", 'if [ "$1" = "-m" ]; then echo x86_64; else echo Linux; fi')
    # Any curl call means the binary path ran; fail it so the script falls back.
    _write_fake(bin_dir, "curl", f'echo "curl $*" >> "{log}"; exit 22')
    if binary_installed:
        # An ELF header is all the installer inspects to recognise the binary.
        (bin_dir / "dailybot").write_bytes(b"\x7fELF" + b"\0" * 60)
        (bin_dir / "dailybot").chmod(0o755)
    else:
        _write_fake(bin_dir, "dailybot", 'echo "dailybot 9.9.9"')
    for tool in with_tools:
        _write_fake(bin_dir, tool, f'echo "{tool} $*" >> "{log}"')
    return bin_dir, log


def _run(
    bin_dir: Path, extra_env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    env: dict[str, str] = {"PATH": str(bin_dir), "HOME": str(bin_dir.parent)}
    env.update(extra_env or {})
    return subprocess.run(
        [str(bin_dir / "bash"), str(INSTALL_SH)],
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
        check=False,
    )


@pytest.mark.parametrize("tool", ["uv", "pipx"])
def test_python_tool_manager_skips_the_binary(tmp_path: Path, tool: str) -> None:
    bin_dir, log = _sandbox(tmp_path, with_tools=(tool,))
    result: subprocess.CompletedProcess[str] = _run(bin_dir)
    calls: str = log.read_text(encoding="utf-8")
    assert result.returncode == 0, result.stderr
    assert "curl" not in calls  # the binary was never downloaded
    assert f"{tool} " in calls and "install dailybot-cli" in calls


def test_binary_override_still_tries_the_binary(tmp_path: Path) -> None:
    bin_dir, log = _sandbox(tmp_path, with_tools=("uv",))
    result: subprocess.CompletedProcess[str] = _run(bin_dir, {"DAILYBOT_INSTALL_METHOD": "binary"})
    calls: str = log.read_text(encoding="utf-8")
    assert result.returncode == 0, result.stderr
    assert "curl" in calls  # binary attempted first
    assert "uv tool install" in calls  # then the documented fallback


def test_without_a_tool_manager_the_binary_is_tried_first(tmp_path: Path) -> None:
    bin_dir, log = _sandbox(tmp_path, with_tools=())
    _run(bin_dir)
    calls: str = log.read_text(encoding="utf-8")
    assert calls.startswith("curl ")
    assert "python3 -m pip install" in calls  # the fallback, recorded not run


def test_existing_binary_is_updated_in_place(tmp_path: Path) -> None:
    """Re-running the installer over a binary must not add a shadowed uv copy."""
    bin_dir, log = _sandbox(tmp_path, with_tools=("uv",), binary_installed=True)
    _run(bin_dir)
    assert log.read_text(encoding="utf-8").startswith("curl ")


def test_installer_checksum_matches() -> None:
    """CI's installer_checksums job enforces this too; fail fast locally."""
    digest: str = hashlib.sha256(INSTALL_SH.read_bytes()).hexdigest()
    recorded: str = (INSTALL_SH.parent / "install.sh.sha256").read_text(encoding="utf-8")
    assert recorded.split()[0] == digest
    assert os.path.basename(recorded.split()[1]) == "install.sh"
