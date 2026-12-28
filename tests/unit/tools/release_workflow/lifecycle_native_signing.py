"""The native scenarios of signed release commits, with throwaway keys, homes and agents.

Step 14 of v0.14.0 build-release-lifecycle (plan decision Q03). A key made for one
scenario signs the release commit of a new repository through the engine of this
checkout, with the person's own keys, homes and agents out of reach: each program
gets a home of its own through `GNUPGHOME`, or an agent of its own through
`SSH_AUTH_SOCK`. The agents are ended and the homes removed whatever a scenario
does. A program that is not installed fails its check by name; none is skipped.

A passphrase nobody cached must make the release fail, without a window and within
a bound, and give the project back as it was.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING

from tests.unit.tools.release_workflow.lifecycle_native_releases import (
    RELEASE,
    after,
    ask_git,
    releasable,
)
from tests.unit.tools.release_workflow.lifecycle_native_scenarios import (
    LIMIT,
    build_values,
    each,
    environment,
)

if TYPE_CHECKING:
    from collections.abc import Generator, Mapping

    from tests.unit.tools.release_workflow.lifecycle_native_scenarios import Project

_EMAIL = "user@example.invalid"
_USER = f"Release User <{_EMAIL}>"
_NO_PROMPT = 30.0


def _program(name: str) -> str:
    """Find a program among those Git brings, then on the path; name it when it is missing."""
    git = shutil.which("git")
    beside = [] if git is None else [folder / "usr/bin" / f"{name}.exe" for folder in Path(git).resolve().parents]
    found = next((str(path) for path in beside if path.is_file()), None) or shutil.which(name)
    if found is None:
        msg = f"{name} is not installed, and the signing checks need it"
        raise FileNotFoundError(msg)
    return found


def _run(name: str, *arguments: str, values: Mapping[str, str], check: bool = True) -> str:
    """Run one of the signing programs without a console to ask in; a failure says what the program printed."""
    done = subprocess.run([_program(name), *arguments], env=dict(values), check=False, capture_output=True, stdin=subprocess.DEVNULL,  # noqa: S603
                          timeout=LIMIT, creationflags=subprocess.CREATE_NO_WINDOW)
    if check and done.returncode:
        msg = f"{name} ended with {done.returncode}: {done.stderr.decode('utf-8', 'replace')[-300:]}"
        raise RuntimeError(msg)
    return done.stdout.decode("utf-8", "replace")


@contextmanager
def _ssh_agent(home: Path) -> Generator[dict[str, str]]:
    """Start an agent without any key; end it and remove its home at the end."""
    home.mkdir(parents=True)
    values = environment(home / "temp", {})
    started = _run("ssh-agent", "-s", values=values)
    found = dict(re.findall(r"(SSH_AUTH_SOCK|SSH_AGENT_PID)=([^;]+);", started))
    try:
        yield found
    finally:
        _run("ssh-agent", "-k", values={**values, **found}, check=False)
        shutil.rmtree(home, ignore_errors=True)


@contextmanager
def _openpgp_home(home: Path) -> Generator[dict[str, str]]:
    """Give OpenPGP a home of its own; end its agent and remove the home at the end."""
    home.mkdir(parents=True)
    # The OpenPGP program Git brings reads paths as its own shell writes them.
    found = {"GNUPGHOME": f"/{home.drive[0].lower()}{home.as_posix()[2:]}"}
    try:
        yield found
    finally:
        _run("gpgconf", "--kill", "all", values=environment(home.with_name("temp"), found), check=False)
        shutil.rmtree(home, ignore_errors=True)


def _release(held: Project, *settings: tuple[str, str]) -> dict[str, object]:
    """Release with these signing settings, and check the signature Git finds on the commit."""
    for name, value in (("commit.gpgSign", "true"), *settings):
        ask_git(held, "config", name, value)
    start = time.monotonic()
    done = held.build(f"{RELEASE} --non-interactive")
    elapsed = time.monotonic() - start
    verified = subprocess.run(["git", "verify-commit", "HEAD"], cwd=held.root, env=build_values(held), check=False, capture_output=True,  # noqa: S607
                              stdin=subprocess.DEVNULL, timeout=LIMIT)
    return {"status": done.status, "in_time": elapsed < _NO_PROMPT, "verified": verified.returncode == 0,
            "tag_signed": "BEGIN" in ask_git(held, "for-each-ref", "--format=%(contents:signature)", "refs/tags"),
            "names_the_agent": "ssh-add" in done.err,
            "after": after(held) if list(held.root.glob(".reviews/a.release-transaction.*/record.json")) else "nothing"}


def _with_ssh(scratch: Path, name: str) -> dict[str, object]:
    """Release with an SSH key the agent holds, or does not."""
    with _ssh_agent(scratch / f"{name}-ssh") as agent:
        held = releasable(scratch, name, None, **agent)
        key = scratch / f"{name}-ssh/key"
        values = environment(scratch / f"{name}-ssh/temp", agent)
        _run("ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", _EMAIL, "-f", str(key), values=values)
        signers = scratch / f"{name}-signers"
        signers.write_text(f"{_EMAIL} {key.with_suffix('.pub').read_text(encoding='utf-8')}", encoding="utf-8", newline="\n")
        if name == "ssh":
            _run("ssh-add", "-q", str(key), values=values)
        return _release(held, ("gpg.format", "ssh"), ("user.signingKey", f"{key}.pub"), ("gpg.ssh.allowedSignersFile", str(signers)))


def _with_openpgp(scratch: Path, name: str) -> dict[str, object]:
    """Release with an OpenPGP key that has no passphrase, or one nobody cached."""
    with _openpgp_home(scratch / f"{name}-home/g") as home:
        held = releasable(scratch, name, None, **home)
        values = environment(scratch / f"{name}-home/temp", home)
        passphrase = "" if name == "openpgp" else "not cached"
        _run("gpg", "--batch", "--pinentry-mode", "loopback", "--passphrase", passphrase, "--quick-generate-key", _USER, "ed25519", "sign", "never", values=values)
        # A new agent has cached nothing, whatever the generation left in the first one.
        _run("gpgconf", "--kill", "gpg-agent", values=values)
        return _release(held, ("gpg.format", "openpgp"), ("gpg.program", Path(_program("gpg")).as_posix()), ("user.signingKey", _EMAIL))


def check_signing(scratch: Path) -> dict[str, object]:
    """A held key signs the release commit; a key the agent lacks is refused first; an uncached passphrase fails without asking."""
    for name in ("ssh-keygen", "ssh-agent", "ssh-add", "gpg", "gpgconf"):
        _program(name)
    cases = {"ssh": _with_ssh, "ssh-not-held": _with_ssh, "openpgp": _with_openpgp, "openpgp-uncached": _with_openpgp}
    found: dict[str, object] = dict(zip(cases, each(cases, lambda name: cases[name](scratch, name)), strict=True))
    homes = [path.name for path in scratch.rglob("*") if path.name in {"g", "ssh-ssh", "ssh-not-held-ssh"}]
    return {**found, "homes_left": homes}


# eof
