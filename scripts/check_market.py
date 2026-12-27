"""Validate the curated DSH index. Never install, publish, or auto-select releases."""

import argparse
from datetime import datetime
import json
from pathlib import Path
import re
from urllib.parse import quote
from urllib.request import urlopen


PACKAGES = {"@langlink/dsh-l10n", "@langlink/dsh-memoq"}
VERSION = re.compile(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}")


def validate_index(index):
    plugins = index["plugins"]
    if type(index["format"]) is not int or index["format"] != 1:
        raise ValueError("expected index format 1")
    if len(plugins) != len(PACKAGES) or {p["name"] for p in plugins} != PACKAGES:
        raise ValueError("expected each supported plugin exactly once")
    for plugin in plugins:
        versions = plugin["versions"]
        if not isinstance(versions, list) or not versions:
            raise ValueError("missing versions")
        previous = None
        for release in versions:
            version = release["version"]
            if not VERSION.fullmatch(version):
                raise ValueError(f"invalid stable version {version}")
            current = tuple(map(int, version.split(".")))
            if previous is not None and current >= previous:
                raise ValueError("versions must be unique, newest first")
            previous = current
            timestamp = release["publishTimestamp"]
            engine = release["engines"]["dsh"]
            if type(timestamp) is not int or timestamp <= 0:
                raise ValueError("invalid publishTimestamp")
            if not isinstance(engine, str) or not engine.strip():
                raise ValueError("missing DSH compatibility range")
            if release["source"] != {"type": "npm"}:
                raise ValueError("expected npm source")


def verify_release(plugin, registry):
    name = plugin["name"]
    entry = plugin["versions"][0]
    version = entry["version"]
    latest = registry["dist-tags"]["latest"]
    if latest != version:
        raise ValueError(f"index {version}, npm latest {latest}")
    package = registry["versions"][version]
    published = datetime.fromisoformat(registry["time"][version])
    if (
        registry["name"] != name
        or package["name"] != name
        or package["version"] != version
        or package.get("deprecated")
        or package["engines"]["dsh"] != entry["engines"]["dsh"]
        or published.tzinfo is None
        or int(published.timestamp()) != entry["publishTimestamp"]
    ):
        raise ValueError(f"mismatched or deprecated npm release {version}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", action="store_true", help="also check npm latest")
    args = parser.parse_args()
    index = json.loads(
        (Path(__file__).parents[1] / "index.json").read_text(encoding="utf-8")
    )
    validate_index(index)
    if not args.registry:
        return
    failures = []
    for plugin in index["plugins"]:
        name = plugin["name"]
        try:
            url = "https://registry.npmjs.org/" + quote(name, safe="@")
            with urlopen(url, timeout=15) as response:
                verify_release(plugin, json.load(response))
            print(name, plugin["versions"][0]["version"], "matches npm")
        except (KeyError, ValueError, TypeError, OSError) as exc:
            failures.append(f"{name}: {exc}")
    if failures:
        raise SystemExit("\n".join(failures))


if __name__ == "__main__":
    main()
