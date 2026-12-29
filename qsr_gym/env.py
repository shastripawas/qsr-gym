import gymnasium as gym
import numpy as np
import pandas as pd

from .catalog import CONFIG, COOKED
from .engine import BuildSimpyEnv
from .workflow.store_ops import store_ops

QUEUES = ("dt_order_window_queue", "dt_pickup_queue", "fc_kiosk_queue", "fc_pickup_queue")
STAGES = (
    "dt_orders_assembly_queue",
    "fc_orders_assembly_queue",
    "fulfillment_order_queue",
    "handoff_order_queue_dt",
    "handoff_order_queue_fc",
)


class QSREnv(gym.Env):
    """Every 15 minutes choose a staffing table and how much to cook ahead."""

    metadata = {"render_modes": []}
    STAFFING = (4, 6, 8, 10, 12, 14, 16)
    COOK_LEVELS = (0.0, 0.5, 1.0, 1.5, 2.0)

    def __init__(
        self,
        step_minutes=15,
        day_minutes=14 * 60,
        traffic=(600, 1600),
        wait_cost=0.05,
        unserved_cost=5.0,
        reward_scale=100.0,
    ):
        self.step_minutes, self.day_minutes = step_minutes, day_minutes
        self.traffic, self.reward_scale = traffic, reward_scale
        self.wait_cost, self.unserved_cost = wait_cost, unserved_cost
        self.context = pd.read_csv(CONFIG / "context.csv").astype({"init": float})
        self.metrics = pd.read_csv(CONFIG / "metrics.csv")
        self.staffing = []
        for n in self.STAFFING:
            self.staffing.append(pd.read_csv(CONFIG / "staffing" / f"staff_{n}.csv"))
        self.action_space = gym.spaces.MultiDiscrete(
            [len(self.STAFFING)] + [len(self.COOK_LEVELS)] * len(COOKED)
        )
        size = 4 + len(QUEUES) + len(STAGES) + 2 * len(COOKED)
        self.observation_space = gym.spaces.Box(0.0, 1.0, (size,), np.float32)

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        traffic = (options or {}).get("day_traffic", self.np_random.uniform(*self.traffic))
        context = self.context.copy()
        context.loc[context["vars"] == "day_traffic", "init"] = traffic
        context.loc[context["vars"] == "simulation_timestep", "init"] = self.step_minutes
        self.staff = self.STAFFING.index(10)
        self.sim = BuildSimpyEnv(
            context,
            self.staffing[self.staff],
            self.metrics,
            store_ops,
            seed=int(self.np_random.integers(2**63)),
        )
        self.served = 0
        self.before = self.sim.record()
        return self._obs(self.before), {"day_traffic": float(traffic)}

    def step(self, action):
        staff, *levels = (int(a) for a in action)
        if staff != self.staff:
            self.sim.update_entities(self.staffing[staff])
            self.staff = staff
        for item, level in zip(COOKED, levels, strict=True):
            self.sim.simulation_variables["cook_level_" + item] = self.COOK_LEVELS[level]

        self.sim.run_process(self.sim.env.now + self.step_minutes)
        after = {k: v[-1] for k, v in self.sim.data.items()}
        change = {k: after[k] - self.before.get(k, 0) for k in after}
        finished = self.sim.stores["txn_store"].items[self.served :]
        self.served += len(finished)

        # Count a sale when the food is handed over, not when it is ordered.
        sales = sum(o["order_value"] for o in finished)
        costs = change["cost_of_sales"] + change["cost_of_labor"] + change["cost_of_waste"]
        waiting = sum(o["handoff_time"] - o["order_time"] for o in finished)
        profit = sales - costs - self.wait_cost * waiting - 1.0 * change["traffic_lost"]
        terminated = self.sim.env.now >= self.day_minutes
        if terminated:
            profit -= self.unserved_cost * (after["total_orders"] - self.served)
        self.before = after
        info = {
            "sales": sales,
            "costs": costs,
            "served": len(finished),
            "lost": change["traffic_lost"],
            "wait_minutes": waiting,
        }
        return self._obs(after, change), float(profit / self.reward_scale), bool(terminated), False, info

    def _obs(self, m, change=None):
        change = change or {}
        raw = [
            m["timestep"] / self.day_minutes,
            self.staff / (len(self.STAFFING) - 1),
            change.get("total_traffic", 0) / 60,
            change.get("traffic_lost", 0) / 60,
        ]
        raw += [m[q] / 20 for q in QUEUES]
        raw += [m[s] / 50 for s in STAGES]
        raw += [m["inventory_" + k] / 200 for k in COOKED]
        raw += [m[k + "_orders_queue"] / 200 for k in COOKED]
        return np.clip(np.asarray(raw, np.float32), 0.0, 1.0)
