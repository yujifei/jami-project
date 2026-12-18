"""Generate ignored per-device build settings from a file outside the checkout."""
import argparse
import json
import os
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
    values = {}
    for key in ("bootstrap", "turn", "username", "realm", "password"):
        value = settings[key]
        if not isinstance(value, str) or not value.isascii() or not value.isprintable() or not value.strip():
            raise ValueError("Expected a nonempty printable ASCII value for " + key)
        values[key] = json.dumps(value)
    if len(settings["password"]) < 16:
        raise ValueError("Use a relay password of at least 16 characters")
    outputs = {
        "private_relay.inc": values["password"] + "\n",
        "lanqiao_local.h": HEADER.format(**values),
    }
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
