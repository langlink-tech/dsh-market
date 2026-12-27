import copy
import json
from pathlib import Path

import pytest

from scripts.check_market import validate_index, verify_release


@pytest.fixture()
def plugin():
    return {
        "name": "@langlink/dsh-l10n",
        "versions": [
            {
                "version": "1.0.1",
                "publishTimestamp": 1767225600,
                "engines": {"dsh": ">=0.2.1-rc.2 <0.3.0"},
                "source": {"type": "npm"},
            }
        ],
    }


@pytest.fixture()
def registry(plugin):
    release = plugin["versions"][0]
    return {
        "name": plugin["name"],
        "dist-tags": {"latest": "1.0.1"},
        "time": {"1.0.1": "2026-01-01T00:00:00.987Z"},
        "versions": {
            "1.0.1": {
                "name": plugin["name"],
                "version": "1.0.1",
                "engines": dict(release["engines"], node=">=22"),
            }
        },
    }


def test_served_contract():
    data = json.loads((Path(__file__).parents[1] / "index.json").read_text())
    validate_index(data)


def test_matching_latest_release(plugin, registry):
    verify_release(plugin, registry)


@pytest.mark.parametrize(
    "field", ["latest", "name", "deprecated", "engines", "time", "version"]
)
def test_registry_drift_is_not_silent(plugin, registry, field):
    if field == "latest":
        registry["dist-tags"]["latest"] = "1.1.0"
    elif field == "time":
        registry["time"]["1.0.1"] = "2026-01-02T00:00:00Z"
    else:
        registry["versions"]["1.0.1"][field] = (
            {"dsh": ">=0.4"} if field == "engines" else "different"
        )
    with pytest.raises(ValueError):
        verify_release(plugin, registry)


@pytest.mark.parametrize(
    "kind", ["duplicate", "out_of_order", "source", "package", "removed"]
)
def test_index_cannot_hide_a_newer_entry_or_change_origin(plugin, kind):
    other = copy.deepcopy(plugin)
    other["name"] = "@langlink/dsh-memoq"
    index = {"format": 1, "plugins": [plugin, other]}
    validate_index(index)
    if kind == "duplicate":
        plugin["versions"] *= 2
    elif kind == "out_of_order":
        plugin["versions"].append(dict(plugin["versions"][0], version="1.0.10"))
    elif kind == "source":
        plugin["versions"][0]["source"] = {"type": "url"}
    elif kind == "package":
        plugin["name"] = "@not-langlink/other"
    else:
        index["plugins"].pop()
    with pytest.raises(ValueError):
        validate_index(index)
