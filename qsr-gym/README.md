# qsr-gym

A quick-service restaurant as a [Gymnasium](https://gymnasium.farama.org)
environment. The agent is the shift manager: every 15 minutes it decides how
many people work and how much food to cook ahead, while customers arrive
through five channels and compete for the same kitchen.

The restaurant is simulated with [SimPy](https://simpy.readthedocs.io). It is
fictional: the menu, prices, traffic, timings and staffing are invented.

## Install

Not yet on PyPI. From a copy of this repository:

    pip install -e .

```python
import gymnasium as gym
import qsr_gym

env = gym.make("QSR-v0")
obs, info = env.reset(seed=0)

done = False
while not done:
    obs, reward, terminated, truncated, info = env.step(env.action_space.sample())
    done = terminated or truncated
```

## The task

One episode is a 14-hour day, or 56 decisions. The number of customers is drawn
between 600 and 1,600 each day and is not shown to the agent. Traffic peaks at
lunch and dinner.

### Actions: `MultiDiscrete([7, 5, 5, 5])`

| Index | Decision | Options |
|---|---|---|
| 0 | Workers on shift | 4, 6, 8, 10, 12, 14, 16 |
| 1 | Cook-ahead level, mains | 0, 0.5, 1, 1.5, 2 times the forecast |
| 2 | Cook-ahead level, sides | same |
| 3 | Cook-ahead level, breads | same |

Small teams share stations. Workers finish their current job before leaving.

### Observations: `Box(0, 1, (19,))`

Each value is divided by the number shown, then clipped to between 0 and 1.

| Index | Meaning | Divided by |
|---|---|---|
| 0 | Time of day | 840 minutes |
| 1 | Current staffing option | 6 |
| 2 | Customers who arrived in the last step | 60 |
| 3 | Customers lost in the last step | 60 |
| 4–7 | Queues: drive-through ordering, drive-through pickup, kiosks, counter pickup | 20 |
| 8–12 | Orders waiting: drive-through assembly, counter assembly, packing, drive-through handoff, counter handoff | 50 |
| 13–15 | Cooked stock: mains, sides, breads | 200 |
| 16–18 | Ordered but not yet packed: mains, sides, breads | 200 |

### Reward

Profit for the step, divided by 100:

    sales handed over
    - food cost of new orders - wages - discarded food
    - $0.05 per minute waited by served customers
    - $1 per customer lost to a full queue

At closing time, each unfinished order costs a further $5. Sales count when the
food is handed over, so taking orders it cannot serve does not help the agent.

`QSREnv` accepts `traffic`, `wait_cost`, `unserved_cost`, `reward_scale`,
`step_minutes` and `day_minutes`. To fix a day's traffic, use
`env.reset(options={"day_traffic": 1000})`.

## Results

Average daily reward on the same 50 unseen days:

| Policy | Reward |
|---|---|
| PPO, training seed 0 | 65.5 |
| PPO, training seed 1 | 65.5 |
| PPO, training seed 2 | 61.9 |
| Simple staffing rule | 62.1 |
| Best fixed setting (8 workers, cook level 0.5) | 60.5 |
| Random actions | 53.4 |

Traffic varies a lot between days, so compare policies on the same days. On
that basis seeds 0 and 1 beat the rule by 3.3 and 3.4 (standard error 0.2),
while seed 2 only matched it. Each run used 200,000 steps, with no tuning of
the PPO settings.

To reproduce these, with full results in `benchmarks/`:

    python examples/baselines.py
    pip install -e ".[train]"
    python examples/train_ppo.py --seed 0

One simulated day takes about 0.3 seconds on one processor core.

## Limits

- Prices are fixed, because demand does not respond to them.
- Customers never leave once they have ordered, however long they wait.
- Staffing can change every 15 minutes, which is more flexible than real shifts.
- Activity times are constant. Randomness comes from arrivals and orders.
- Nothing is calibrated to a real restaurant, so don't use it to staff one.

## Change the restaurant

Every assumption is in `tools/build_config.py`. Edit it, run it, then run
`pytest`, which checks that the config files and the code agree.

## Contributing and licence

See [CONTRIBUTING.md](CONTRIBUTING.md). Released under the [MIT licence](LICENSE).
