#!/usr/bin/env python3
"""Send one improve-architecture finding to its owner's ticket desk.

usage: send_ticket.py <finding.json>
       send_ticket.py --init    create ~/.config/aceology/.env from .env.example

The desk is chosen by the owner of the `origin` remote of the repository in the
current directory, from ~/.config/aceology/.env and nowhere else: one per person,
outside every repo and plugin folder, so it survives updates.
Whenever the finding is invalid or the owner has no complete desk, the script
refuses and keeps the finding file: a finding sent to another organization's
desk leaks its code. After a 2xx response it deletes the file.

Standard library only. Exit status: 0 sent, 1 not sent, 2 usage.
"""

import http.client
import json
import os
import re
import socket
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

EXAMPLE = Path(__file__).resolve().parents[1] / ".env.example"  # template only, never read as config
TIMEOUT = 15  # seconds, for git and for the desk
BODY_LIMIT = 4000  # characters of a failed response body to print

FIELDS = ("repo", "title", "strength", "problem", "evidence", "proposed_change",
          "scope", "acceptance_criteria", "verification", "risks", "effort")
CHOICES = {"strength": ("Strong", "Worth exploring", "Speculative"), "effort": ("S", "M", "L")}
TITLE_MAX = 80

PLACEHOLDER = re.compile(r"<[^<>]*>")

_secrets = []  # the desk's key and URL once read; say() never prints them


class Refusal(Exception):
    """Why a finding is not sent. The finding file is kept."""


def say(text):
    for secret in sorted(_secrets, key=len, reverse=True):
        text = text.replace(secret, "[redacted]")
    print(text, flush=True)


def kind(value):
    """Name a parsed JSON value's type, for error messages."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "string" if value.strip() else "empty string"
    if isinstance(value, list):
        return "array" if value else "empty array"
    return "object"


def shown(value):
    text = json.dumps(value, ensure_ascii=False)
    return text if len(text) <= 40 else text[:37] + "..."


def validate(finding):
    """List what is wrong with a parsed finding, naming each field. Empty means valid."""
    if not isinstance(finding, dict):
        return ["the finding must be a JSON object, got " + kind(finding)]
    problems = []

    def text(where, value):
        if isinstance(value, str) and value.strip():
            return True
        problems.append(f"{where} must be a non-empty string, got {kind(value)}")
        return False

    def fields(where, value, expected):
        if not isinstance(value, dict):
            problems.append(f"{where} must be an object with {', '.join(expected)}, got {kind(value)}")
            return False
        problems.extend(f"{where}.{name} is missing" for name in expected if name not in value)
        problems.extend(f"{where}.{name} is not allowed" for name in value if name not in expected)
        return True

    def array(where, value, of):
        if isinstance(value, list) and value:
            return True
        problems.append(f"{where} must be a non-empty array of {of}, got {kind(value)}")
        return False

    for name in FIELDS:
        if name not in finding:
            problems.append(name + " is missing")
            continue
        value = finding[name]
        if name in CHOICES:
            if not isinstance(value, str) or value not in CHOICES[name]:
                problems.append(f"{name} must be one of {', '.join(CHOICES[name])}, got {shown(value)}")
        elif name == "evidence":
            if array(name, value, "{path, line, note}"):
                for i, item in enumerate(value):
                    where = f"evidence[{i}]"
                    if not fields(where, item, ("path", "line", "note")):
                        continue
                    for part in ("path", "note"):
                        if part in item:
                            text(f"{where}.{part}", item[part])
                    line = item.get("line", 1)
                    if isinstance(line, bool) or not isinstance(line, int) or line < 1:
                        problems.append(f"{where}.line must be a positive integer, got {shown(line)}")
        elif name == "scope":
            if fields(name, value, ("in", "out", "preserve")):
                for part in ("in", "out", "preserve"):
                    if part in value:
                        text(f"scope.{part}", value[part])
        elif name == "acceptance_criteria":
            if array(name, value, "strings"):
                for i, item in enumerate(value):
                    text(f"{name}[{i}]", item)
        elif text(name, value) and name == "title" and len(value) > TITLE_MAX:
            problems.append(f"title must be at most {TITLE_MAX} characters, got {len(value)}")
    problems.extend(name + " is not a finding field" for name in finding if name not in FIELDS)
    return problems


def load_finding(path):
    try:
        raw = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise Refusal("the finding is not UTF-8 text")
    except OSError as exc:
        raise Refusal(f"cannot read the finding ({exc.strerror or type(exc).__name__})")
    try:
        finding = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise Refusal(f"the finding is not valid JSON ({exc.msg} at line {exc.lineno} column {exc.colno})")
    problems = validate(finding)
    if problems:
        raise Refusal("invalid finding: " + "; ".join(problems))
    return finding


def parse_remote(url):
    """Return (owner, name) from an https or ssh remote URL, or None."""
    match = re.search(r"[:/]([^/:]+)/([^/:]+?)(?:\.git)?/*$", url.strip(), re.IGNORECASE)
    return match.groups() if match else None


def origin_repo():
    """Return (owner, name) of the origin remote of the repository in the current directory."""
    try:
        result = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True,
                                encoding="utf-8", errors="replace", timeout=TIMEOUT)
    except FileNotFoundError:
        raise Refusal("git is not installed, so there is no origin remote to route by")
    except subprocess.TimeoutExpired:
        raise Refusal("git did not answer, so there is no origin remote to route by")
    url = result.stdout.strip()
    if result.returncode != 0 or not url:
        lines = result.stderr.strip().splitlines()
        detail = f" ({lines[-1]})" if lines else ""
        raise Refusal(f"no origin remote in {os.getcwd()}{detail}, so there is no owner to route by")
    repo = parse_remote(url)
    if repo is None:
        raise Refusal("cannot read an owner/name from the origin remote " + re.sub(r"//[^/@]*@", "//", url))
    return repo


def config_file():
    """The one place desks are configured."""
    return Path.home() / ".config" / "aceology" / ".env"


def init(env):
    """Create the .env from .env.example. Never overwrites, reads, or prints an existing one."""
    if env.exists():
        print(f"already set up: {env} exists")
        return 0
    try:
        template = EXAMPLE.read_bytes()
        env.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(env, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)  # owner-only: it will hold keys
    except OSError as exc:
        if env.exists():  # created since the check above
            print(f"already set up: {env} exists")
            return 0
        print(f"not set up: {exc.strerror or type(exc).__name__}: {exc.filename or env}")
        return 1
    with os.fdopen(fd, "wb") as out:
        out.write(template)
    print(f"created {env}: fill in each desk's URL, HEADER, and KEY, and the OWNER_ lines")
    return 0


def read_config(env):
    """Parse the .env as KEY=value lines, never executing it. Keys are uppercased."""
    if not env.is_file():
        raise Refusal(f"{env} is missing; see Setup in the improve-architecture skill "
                      "(send_ticket.py --init creates it)")
    try:
        text = env.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        raise Refusal(f"cannot read {env} ({type(exc).__name__})")
    config = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        config[key.strip().upper()] = value
    return config


def pick_desk(owner, config, env):
    """Return (desk, url, header, key) for the owner, or refuse."""
    desk = config.get("OWNER_" + owner.upper(), "").strip().upper()
    if not desk:
        raise Refusal(f"owner {owner} has no desk: {env} has no OWNER_{owner.upper()} line")
    names = [f"DESK_{desk}_{part}" for part in ("URL", "HEADER", "KEY")]
    url, header, key = (config.get(name, "") for name in names)
    token = key.partition(" ")[2].strip()  # "Bearer <token>": a desk may echo the token alone
    _secrets.extend(secret for secret in (key, token, url) if secret)

    missing = [name for name, value in zip(names, (url, header, key))
               if not value or PLACEHOLDER.search(value)]
    if missing:
        raise Refusal(f"desk {desk} for owner {owner} is missing {', '.join(missing)} "
                      f"(empty, absent, or still a <placeholder>) in {env}")
    return desk.lower(), url, header, key


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Treat a redirect as a failure: following it could resend the key or turn the POST into a GET."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def post(url, header, key, payload):
    """POST the payload. Return (status, body); raise OSError or HTTPException without a response."""
    request = urllib.request.Request(url, data=payload, method="POST", headers={
        "Content-Type": "application/json",
        "User-Agent": "aceology-improve-architecture/1",
        header: key,
    })
    try:
        with urllib.request.build_opener(_NoRedirect).open(request, timeout=TIMEOUT) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as err:
        try:
            body = err.read()
        except (OSError, http.client.HTTPException):
            body = b""
        return err.code, body


def no_response(exc):
    if isinstance(exc, urllib.error.URLError) and isinstance(exc.reason, BaseException):
        exc = exc.reason
    if isinstance(exc, (socket.timeout, TimeoutError)):
        return f"timed out after {TIMEOUT} s; the desk may have filed it anyway"
    return str(exc) or type(exc).__name__


def main(argv):
    if argv == ["--init"]:
        return init(config_file())
    if len(argv) != 1 or argv[0].startswith("-"):
        print("usage: send_ticket.py <finding.json> | send_ticket.py --init")
        return 2
    path = Path(argv[0])
    where = os.path.abspath(path)
    if not path.is_file():
        say(f"not sent: {where} is not a file")
        return 1
    try:
        env = config_file()
        finding = load_finding(path)
        owner, name = origin_repo()
        origin = f"{owner}/{name}"
        if finding["repo"].strip().lower() != origin.lower():
            raise Refusal(f"the finding's repo {finding['repo']} is not the origin remote's {origin}; "
                          "run from inside the reviewed repository")
        desk, url, header, key = pick_desk(owner, read_config(env), env)
    except Refusal as why:
        say(f"not sent: {why}. finding kept: {where}")
        return 1

    payload = json.dumps({field: finding[field] for field in FIELDS}).encode("ascii")
    try:
        status, body = post(url, header, key, payload)
    except (OSError, http.client.HTTPException) as exc:
        say(f"failed: no response from the {desk} desk ({no_response(exc)}). finding kept: {where}")
        return 1

    if 200 <= status < 300:
        say(f"sent to {desk} desk: HTTP {status}")
        try:
            path.unlink()
        except OSError as exc:
            say(f"could not delete {where} ({exc.strerror or type(exc).__name__})")
        return 0
    say(f"failed: the {desk} desk answered HTTP {status}. finding kept: {where}")
    text = body.decode("utf-8", errors="replace").strip()
    if text:
        say(text if len(text) <= BODY_LIMIT else text[:BODY_LIMIT] + "\n[response truncated]")
    return 1


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    try:
        status = main(sys.argv[1:])
    except KeyboardInterrupt:
        say("not sent: interrupted. finding kept")
        status = 130
    except Exception as exc:  # no traceback: one could carry the key
        say(f"failed: unexpected {type(exc).__name__}: {exc}. finding kept unless 'sent' was printed")
        status = 1
    sys.exit(status)
