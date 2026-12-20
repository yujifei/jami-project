"""Generate ignored per-device build settings from a file outside the checkout."""
import argparse
import json
import os
import re
from pathlib import Path

HEADER = """#pragma once
constexpr static const char* const DHT_DEFAULT_BOOTSTRAP = {bootstrap};
constexpr static const char* DEFAULT_TURN_SERVER = {turn};
constexpr static const char* DEFAULT_TURN_USERNAME = {username};
constexpr static const char* DEFAULT_TURN_REALM = {realm};
"""


def generate(daemon, settings):
    directory = daemon.resolve() / "src" / "jamidht"
    if not (directory / "jamiaccount_config.h").is_file():
        raise ValueError("Expected the LanQiao daemon checkout")
    invite = settings.get("invite_only", False)
    if type(invite) is not bool:
        raise ValueError("invite_only must be a boolean")
    if invite:
        # TURN credentials come from authenticated sessions.
        settings = dict(settings, username="", password="")
    values = {}
    for key in ("bootstrap", "turn", "username", "realm", "password"):
        if invite and key in ("username", "password"):
            values[key] = '""'
            continue
        value = settings[key]
        if not isinstance(value, str) or not value.isascii() or not value.isprintable() or not value.strip():
            raise ValueError("Expected a nonempty printable ASCII value for " + key)
        values[key] = json.dumps(value)
    if not invite and len(settings["password"]) < 16:
        raise ValueError("Use a relay password of at least 16 characters")
    outputs = {
        "private_relay.inc": values["password"] + "\n",
        "lanqiao_local.h": HEADER.format(**values),
    }
    url = settings.get("directory_url")
    token = settings.get("directory_token")
    network = settings.get("network_id")
    if invite or url is not None or token is not None or network is not None:
        if type(network) is not int or not 1 <= network <= 2147483647:
            raise ValueError("Set network_id to the nonzero integer used by your private dhtnode")
        if not isinstance(url, str) or not re.fullmatch(r"https://[a-zA-Z0-9.-]+/lanqiao/v1", url):
            raise ValueError("Expected https://host/lanqiao/v1")
        if not isinstance(token, str) or not re.fullmatch(r"[0-9a-f]{64}", token):
            raise ValueError("Expected a 32-byte hex directory credential")
        outputs["lanqiao_directory.h"] = (
            '#pragma once\n#define LANQIAO_DIRECTORY_URL ' + json.dumps(url)
            + '\n#define LANQIAO_DIRECTORY_TOKEN ' + json.dumps(token) + '\n'
            + f'#define LANQIAO_NETWORK_ID {network}U\n'
        )
        if invite:
            outputs["lanqiao_directory.h"] += "#define LANQIAO_INVITE_ONLY 1\n"
    elif (directory / "lanqiao_directory.h").exists():
        raise ValueError("Review the existing private directory header before switching back")
    for name, data in outputs.items():
        target = directory / name
        if target.is_symlink():
            raise ValueError("Refusing symlink " + name)
        with target.open("w", encoding="ascii", newline="\n") as stream:
            stream.write(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("daemon", type=Path)
    parser.add_argument("settings", type=Path)
    args = parser.parse_args()
    for checkout in (Path(__file__).resolve().parents[1], args.daemon.resolve()):
        if args.settings.resolve().is_relative_to(checkout):
            parser.error("Keep settings outside the source tree")
    os.umask(0o077)
    generate(args.daemon, json.loads(args.settings.read_text(encoding="utf8")))
