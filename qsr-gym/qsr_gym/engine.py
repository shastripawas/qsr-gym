"""BuildSimpyEnv, adapted so an outside caller can seed it, step it and restaff it."""

import math

import numpy as np
import simpy as sm

from .catalog import CHANNELS
from .resources import Container, Store

STREAMS = [f"{kind}_{channel}" for kind in ("traffic", "orders") for channel in CHANNELS]


class BuildSimpyEnv:
    def __init__(self, context_config, entities_config, metrics_config, simulation_function, seed=None):
        self.env = sm.Environment()
        self.containers, self.stores, self.data = {}, {}, {"timestep": []}
        self.resources = {
            "entity": {},
            "entity_type": {},
            "role": {},
            "utilization": {},
            "staffing_changed": self.env.event(),
        }

        seeds = np.random.SeedSequence(seed).spawn(len(STREAMS))
        self.resources["rng"] = {k: np.random.default_rng(s) for k, s in zip(STREAMS, seeds, strict=True)}

        rows = metrics_config[metrics_config["var_type"] == "Container"]
        for name, init, high in rows[["vars", "init", "high"]].values:
            capacity = float("inf") if math.isnan(high) else high
            self.containers[name] = Container(self.env, init=init, capacity=capacity)
        rows = metrics_config[metrics_config["var_type"] == "Store"]
        for name, high in rows[["vars", "high"]].values:
            self.stores[name] = Store(self.env, capacity=high)

        self.simulation_variables = {}
        self.update_context(context_config)
        self.update_entities(entities_config)
        self.env.process(
            simulation_function(
                self.env, self.containers, self.resources, self.stores, self.simulation_variables
            )
        )

    def update_context(self, context_config):
        rows = context_config[context_config["var_type"] == "sim_var"]
        self.simulation_variables.update(dict(rows[["vars", "init"]].values))

    def update_entities(self, entities_config):
        """Switch to another staffing table. Jobs under way finish first."""
        capacity = entities_config.groupby("entity")["capacity"].max().to_dict()
        types = dict(entities_config[["entity", "entity_type"]].values)
        for name in capacity:
            if name not in self.resources["entity"]:
                self.resources["entity"][name] = sm.PriorityResource(self.env, capacity=1)
                self.resources["utilization"][name] = sm.Container(self.env)
        known = set(self.resources["entity_type"])
        self.resources["entity_type"].update(types)
        for name, resource in self.resources["entity"].items():
            if self.resources["entity_type"][name] == "worker" or name not in known:
                resource._capacity = int(capacity.get(name, 0))  # absent workers go home
        self.resources["role"].update(dict(entities_config[["roles", "entity"]].values))
        # Wake every process that is waiting for a worker so it looks again.
        changed, self.resources["staffing_changed"] = (self.resources["staffing_changed"], self.env.event())
        changed.succeed()

    def run_process(self, until):
        self.env.run(until=until)
        self.record()

    def record(self):
        """One row per call, taken after the interval has finished."""
        row = {"timestep": self.env.now}
        row.update({k: c.level for k, c in self.containers.items()})
        row.update({k: len(s.items) for k, s in self.stores.items()})
        row.update({k: u.level for k, u in self.resources["utilization"].items()})
        row.update({k + "_occupied": r.count for k, r in self.resources["entity"].items()})
        for key, value in row.items():
            column = self.data.setdefault(key, [0] * (len(self.data["timestep"]) - (key != "timestep")))
            column.append(value)
        return row
