"""Write every file in qsr_gym/config from the invented assumptions below.

The store is fictional. Change a number here, run this script, then run pytest.
"""

from math import exp
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).parents[1] / "qsr_gym" / "config"
COOKED = ["mains", "sides", "breads"]
COMPONENTS = COOKED + ["salads", "sauces", "drinks"]
VARIETIES = {"sauces": 6, "drinks": 8}
CHANNELS = ["dt", "di", "ta", "del", "cs"]

# item: price, food cost share, average number per order, then components
MENU = {
    "Single Main": (3.0, 0.35, 0.10, 1, 0, 0, 0, 0, 0),
    "Side": (2.5, 0.25, 0.10, 0, 1, 0, 0, 0, 0),
    "Bread": (1.5, 0.25, 0.05, 0, 0, 1, 0, 0, 0),
    "Salad": (3.5, 0.35, 0.08, 0, 0, 0, 1, 0, 0),
    "Extra Sauce": (0.5, 0.30, 0.20, 0, 0, 0, 0, 1, 0),
    "Small Drink": (2.0, 0.10, 0.10, 0, 0, 0, 0, 0, 1),
    "Large Drink": (3.0, 0.10, 0.10, 0, 0, 0, 0, 0, 1),
    "Sandwich": (5.0, 0.30, 0.15, 1, 0, 1, 0, 1, 0),
    "Sandwich Meal": (8.0, 0.30, 0.20, 1, 1, 1, 0, 1, 1),
    "Small Meal": (7.0, 0.30, 0.15, 1, 1, 0, 0, 1, 1),
    "Regular Meal": (9.0, 0.30, 0.25, 2, 1, 1, 0, 1, 1),
    "Large Meal": (12.0, 0.35, 0.10, 3, 1, 1, 1, 2, 1),
    "Sharing Box": (24.0, 0.40, 0.05, 8, 2, 2, 0, 4, 0),
    "Party Box": (45.0, 0.40, 0.01, 16, 4, 4, 0, 8, 0),
}

HOUR_MIX = [0.02, 0.04, 0.07, 0.11, 0.12, 0.08, 0.05, 0.05, 0.07, 0.11, 0.12, 0.09, 0.05, 0.02]
CHANNEL_MIX = {"dt": 0.50, "di": 0.20, "ta": 0.15, "del": 0.10, "cs": 0.05}

SETTINGS = {
    "simulation_timestep": 15,
    "day_traffic": 1100,
    "forecast_period": 5,
    "col_per_hour_per_worker": 15,
    # ordering
    "n_fc_kiosks": 3,
    "fc_order_time_kiosk": 1.0,
    "fc_kiosk_queue_threshold": 50,
    "cs_queue_threshold": 50,
    "dt_order_taking_time": 0.5,
    "n_dt_lanes": 2,
    "dt_window_lane_capacity": 8,
    "dt_pickup_lane_capacity": 8,
    # cooking: minutes and batch sizes
    "batch_size_mains_prep": 40,
    "activity_time_mains_prep": 0.5,
    "batch_size_mains_cooking": 20,
    "activity_time_mains_load": 0.2,
    "activity_time_mains_cooking": 5.0,
    "activity_time_mains_unload": 0.2,
    "batch_size_sides_cooking": 8,
    "activity_time_sides_load": 0.2,
    "activity_time_sides_cooking": 4.0,
    "activity_time_sides_unload": 0.2,
    "batch_size_breads_cooking": 15,
    "activity_time_breads_load": 1.0,
    "activity_time_breads_cooking": 3.0,
    "activity_time_breads_unload": 1.0,
    # holding: minutes, and dollars lost per discarded item
    "mains_expiry_time": 20,
    "sides_expiry_time": 10,
    "breads_expiry_time": 10,
    "unit_cost_mains": 1.0,
    "unit_cost_sides": 0.6,
    "unit_cost_breads": 0.4,
    # packing and handing over
    "activity_time_dt_assembly": 0.9,
    "activity_time_fc_assembly": 0.9,
    "activity_time_order_fulfillment": 0.25,
    "activity_time_dt_drinks": 0.3,
    "activity_time_fc_drinks": 0.3,
    "activity_time_handoff_dt": 0.2,
    "activity_time_handoff_fc": 0.4,
    "activity_time_cs": 0.5,
}

EQUIPMENT = {"fc_kiosks": SETTINGS["n_fc_kiosks"], "mains_cooker": 3, "sides_cooker": 2, "breads_cooker": 1}
# Stations in the order food moves. Small teams share neighbouring stations.
KITCHEN = [
    ["prep_worker"],
    ["mains_load_worker", "mains_unload_worker"],
    ["sides_cook", "breads_cook"],
    ["dt_assembly_worker"],
    ["fc_assembly_worker"],
]
FRONT = [
    ["dt_order_taker"],
    ["fulfillment_worker"],
    ["drinks_work_dt", "drinks_work_fc"],
    ["handoff_worker_dt"],
    ["handoff_worker_fc"],
]
# Who the sixth, seventh and eighth person on each side helps.
KITCHEN_EXTRA = ["dt_assembly_worker", "fc_assembly_worker", "prep_worker"]
FRONT_EXTRA = ["dt_order_taker", "fulfillment_worker", "handoff_worker_dt"]
SLOTS = {
    "mains_load_worker": 3,
    "mains_unload_worker": 3,
    "sides_cook": 0,
    "breads_cook": 0,
    "drinks_work_dt": 0,
    "drinks_work_fc": 0,
}  # numbered slots per role; default 2


def menu_table():
    return pd.DataFrame.from_dict(
        MENU, orient="index", columns=["price", "cost_ratio", "per_order", *COMPONENTS]
    ).rename_axis("item")


def context_table(menu):
    values = dict(SETTINGS)
    values.update({f"hour_mix_{h:02d}": v for h, v in enumerate(HOUR_MIX)})
    values.update({f"channels_mix_{c}": v for c, v in CHANNEL_MIX.items()})
    for item, row in menu.iterrows():
        values[f"price_{item}"] = row["price"]
        values[f"cost_ratio_{item}"] = row["cost_ratio"]
        values[f"qpt_{item}"] = row["per_order"]
    # Forecast rate per order. Empty orders are redrawn, which raises the average.
    not_empty = 1 - exp(-menu["per_order"].sum())
    for part in COOKED:
        values[f"qpt_{part}"] = round((menu["per_order"] * menu[part]).sum() / not_empty, 4)
    return pd.DataFrame(
        {"vars": values.keys(), "var_type": "sim_var", "init": [float(v) for v in values.values()]}
    )


def metrics_table():
    rows = []

    def add(kind, names, init=0, high=np.nan):
        rows.extend({"vars": n, "var_type": kind, "init": init, "high": high} for n in names)

    for c in CHANNELS:
        add("Container", [f"{c}_total_traffic", f"{c}_traffic_queue", f"{c}_order_queue"])
    add(
        "Container",
        [
            "total_traffic",
            "traffic_lost",
            "total_orders",
            "total_sales",
            "cost_of_sales",
            "cost_of_labor",
            "cost_of_waste",
        ],
    )
    add(
        "Container",
        ["dt_order_window_queue", "dt_pickup_queue", "fc_kiosk_queue", "fc_pickup_queue", "cs_pickup_queue"],
        high=100,
    )
    add("Container", [f"total_{p}_ordered_qty" for p in COMPONENTS])
    for p in COOKED:
        add("Container", [f"{p}_to_cook", f"{p}_orders_queue", f"{p}_being_cooked", f"total_{p}_cooked_qty"])
        add("Store", [f"inventory_{p}", f"{p}_waste"], high=100_000)
    add("Container", ["inventory_prepped_mains"])
    add("Container", ["inventory_salads"], init=10_000)
    for part, count in VARIETIES.items():
        add("Container", [f"inventory_{part}_{i}" for i in range(1, count + 1)], init=10_000)
    add(
        "Store",
        [
            "dt_orders_assembly_queue",
            "fc_orders_assembly_queue",
            "fulfillment_order_queue",
            "handoff_order_queue_dt",
            "handoff_order_queue_fc",
            "txn_store",
        ],
        high=100_000,
    )
    return pd.DataFrame(rows)


def staffing_table(size):
    rows = [("equipment", f"{role}_equipment", role, n) for role, n in EQUIPMENT.items()]
    kitchen = (size + 1) // 2
    for side, seats, stations, extra in (
        ("kitchen", kitchen, KITCHEN, KITCHEN_EXTRA),
        ("front", size - kitchen, FRONT, FRONT_EXTRA),
    ):
        owner = {}
        shared = np.array_split(np.arange(len(stations)), min(seats, len(stations)))
        for seat, group in enumerate(shared, start=1):
            for station in group:
                for role in stations[station]:
                    slots = SLOTS.get(role, 2)
                    names = [f"{role}_{i}" for i in range(1, slots + 1)] or [role]
                    owner.update({name: f"{side}_{seat}" for name in names})
        for seat in range(len(stations) + 1, seats + 1):
            owner[f"{extra[seat - len(stations) - 1]}_2"] = f"{side}_{seat}"
        rows += [("worker", person, role, 1) for role, person in owner.items()]
    return pd.DataFrame(rows, columns=["entity_type", "entity", "roles", "capacity"])


if __name__ == "__main__":
    assert abs(sum(HOUR_MIX) - 1) < 1e-9 and abs(sum(CHANNEL_MIX.values()) - 1) < 1e-9
    (OUT / "staffing").mkdir(parents=True, exist_ok=True)
    menu = menu_table()
    menu.to_csv(OUT / "menu_items.csv")
    context_table(menu).to_csv(OUT / "context.csv", index=False)
    metrics_table().to_csv(OUT / "metrics.csv", index=False)
    for size in range(4, 17):
        table = staffing_table(size)
        assert table.loc[table["entity_type"] == "worker", "entity"].nunique() == size
        table.to_csv(OUT / "staffing" / f"staff_{size}.csv", index=False)
