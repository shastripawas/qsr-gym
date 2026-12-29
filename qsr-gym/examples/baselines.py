"""Score simple policies on the same unseen days.

python examples/baselines.py            # the scores in the README
python examples/baselines.py --days 5   # a quick look
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial

import numpy as np

from qsr_gym import QSREnv

TEST_SEED = 10_000  # test days are seeds 10000, 10001, ...
STAFF = range(len(QSREnv.STAFFING))
LEVELS = range(len(QSREnv.COOK_LEVELS))


def fixed(staff, level, obs):
    """The same staffing and cook-ahead level all day."""
    return [staff, level, level, level]


def staffing_rule(obs, quiet=10, steady=50, busy=110):
    """Match staff to arrivals per hour, estimated from the last 15 minutes."""
    per_hour = obs[2] * 60 * 4
    staff = 0 if per_hour < quiet else 1 if per_hour < steady else 3 if per_hour < busy else 5
    return [staff, 1, 1, 1]


class Random:
    def __init__(self):
        self.rng = np.random.default_rng(0)

    def __call__(self, obs):
        return self.rng.integers([len(STAFF)] + [len(LEVELS)] * 3)


def run_day(policy, seed):
    env = QSREnv()
    obs, _ = env.reset(seed=seed)
    total, done = 0.0, False
    while not done:
        obs, reward, done, _, _ = env.step(policy(obs))
        total += reward
    return total


def evaluate(policy, days, first_seed=TEST_SEED):
    """Return the reward of each test day."""
    return np.array([run_day(policy, first_seed + d) for d in range(days)])


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--days", type=int, default=50)
    days = parser.parse_args().days

    policies = {"Random actions": Random(), "Staffing rule": staffing_rule}
    for staff in STAFF:
        for level in LEVELS:
            name = f"Fixed: {QSREnv.STAFFING[staff]} workers, cook level {QSREnv.COOK_LEVELS[level]}"
            policies[name] = partial(fixed, staff, level)
    with ProcessPoolExecutor() as pool:
        scores = dict(zip(policies, pool.map(partial(evaluate, days=days), policies.values()), strict=True))

    print(f"Average daily reward over {days} test days (standard error in brackets)")
    for name, days_scored in sorted(scores.items(), key=lambda kv: -kv[1].mean()):
        print(f"{days_scored.mean():7.1f} ({days_scored.std() / days**0.5:.1f})  {name}")


if __name__ == "__main__":
    main()
