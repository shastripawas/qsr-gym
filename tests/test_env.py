import gc

import gymnasium as gym
import numpy as np
import pytest
from gymnasium.utils.env_checker import check_env

from qsr_gym import QSREnv


def rollout(seed, policy, **options):
    env = QSREnv()
    env.reset(seed=seed, options=options)
    done, rewards, t = False, [], 0
    while not done:
        _, r, done, _, _ = env.step(policy(t))
        rewards.append(r)
        t += 1
    return rewards, env


def mixed(t):
    return np.array([t % 7, t % 5, (t + 1) % 5, (t + 2) % 5])


def test_api():
    check_env(gym.make("QSR-v0").unwrapped, skip_render_check=True)


def test_same_seed_same_day():
    assert rollout(1, mixed)[0] == rollout(1, mixed)[0]
    assert rollout(1, mixed)[0] != rollout(2, mixed)[0]


def test_actions_do_not_change_arrivals():
    few, many = (rollout(3, lambda t, s=s: [s, 2, 2, 2])[1] for s in (0, 6))
    assert few.sim.data["total_traffic"] == many.sim.data["total_traffic"]


@pytest.mark.parametrize("traffic", [600, 1100, 1600])
@pytest.mark.parametrize("staff", [0, 3, 6])
def test_drive_through_never_locks(traffic, staff):
    _, env = rollout(1, lambda t: [staff, 2, 2, 2], day_traffic=traffic)
    log = env.sim.stores["txn_store"].items
    assert max(o["handoff_time"] for o in log if o["channel"] == "dt") > 12 * 60


def test_labor_matches_staff():
    _, env = rollout(1, lambda t: [6 if t < 28 else 0, 2, 2, 2])
    assert env.sim.containers["cost_of_labor"].level == pytest.approx(15 * 7 * (16 + 4))


def test_order_quantities_add_up():
    from qsr_gym.catalog import menu_map
    from qsr_gym.process.order_taking.order_taking import menu_to_base

    items = menu_to_base({"Regular Meal": 1, "Single Main": 1}, menu_map, np.random.default_rng(0))
    assert items["mains"] == menu_map["Regular Meal"]["mains"] + 1


def test_old_episodes_are_cleaned_up(recwarn):
    _, env = rollout(1, mixed)
    del env
    gc.collect()
    assert not [w for w in recwarn if "Unraisable" in type(w.message).__name__]
