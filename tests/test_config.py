"""The config tables must agree with each other and with the code."""

import re
from pathlib import Path

import pandas as pd
import pytest

from qsr_gym import catalog

context = pd.read_csv(catalog.CONFIG / "context.csv").set_index("vars")["init"]
metrics = set(pd.read_csv(catalog.CONFIG / "metrics.csv")["vars"])
SOURCE = "\n".join(p.read_text() for p in Path(catalog.__file__).parent.rglob("*.py"))
SOURCE = re.sub(r"\s+", " ", SOURCE.replace('"', "'"))  # one quote style, one line


def test_every_menu_item_has_its_settings():
    for item in catalog.menu_items:
        assert {f"price_{item}", f"cost_ratio_{item}", f"qpt_{item}"} <= set(context.index)


def test_shares_add_up():
    assert context.filter(regex="^hour_mix_").sum() == pytest.approx(1)
    assert context.filter(regex="^channels_mix_").sum() == pytest.approx(1)


def test_every_component_is_tracked():
    for part in catalog.COMPONENTS:
        assert f"total_{part}_ordered_qty" in metrics
    for part, count in catalog.VARIETIES.items():
        assert {f"inventory_{part}_{i}" for i in range(1, count + 1)} <= metrics


def test_literal_names_in_code_exist_in_config():
    read = set(re.findall(r"simulation_variables\['([a-z_]+[a-z])'\]", SOURCE))
    used = set(re.findall(r"(?:containers|stores)\['([a-z_]+[a-z])'\]", SOURCE))
    assert not read - set(context.index)
    assert not used - metrics


@pytest.mark.parametrize("size", range(4, 17))
def test_every_role_is_staffed(size):
    table = pd.read_csv(catalog.CONFIG / "staffing" / f"staff_{size}.csv")
    lists = re.findall(r"acquire\( ?env, resources, \[(.*?)\]", SOURCE)
    lists += re.findall(r"load = \[(.*?)\]", SOURCE)  # both mains_cooking lists
    roles = set(re.findall(r"'(\w+)'", " ".join(lists)))
    roles |= set(re.findall(r"\['role'\]\['(\w+)'\]", SOURCE))
    assert len(roles) > 20
    assert roles <= set(table["roles"])
    assert table[table["entity_type"] == "worker"]["entity"].nunique() == size
