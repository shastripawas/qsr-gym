from qsr_gym.catalog import COOKED, VARIETIES, menu_items, menu_map
from qsr_gym.staff import acquire


def menu_to_base(items_ordered, menu_map, rng):
    base_items_ordered = {}
    for key in items_ordered.keys():
        for key_1, val_1 in menu_map[key].items():
            if val_1 != 0:
                if key_1 in VARIETIES:
                    name = f"{key_1}_{rng.integers(1, VARIETIES[key_1] + 1)}"
                else:
                    name = key_1
                base_items_ordered[name] = base_items_ordered.get(name, 0) + items_ordered[key] * val_1
    return base_items_ordered


def menu_item_selection(simulation_variables, rng):
    items_ordered = {}
    order_value = 0
    cos = 0
    while len(items_ordered) == 0:
        for item in menu_items:
            qpt_item = simulation_variables["qpt_" + item]
            qty_ordered = rng.poisson(qpt_item)
            if qty_ordered > 0 and simulation_variables["price_" + item] > 0:
                items_ordered[item] = qty_ordered
                order_value += simulation_variables["price_" + item] * qty_ordered
                cos += (
                    simulation_variables["price_" + item]
                    * simulation_variables["cost_ratio_" + item]
                    * qty_ordered
                )
    return items_ordered, order_value, cos


def create_txn(simulation_variables, channel, rng):
    txn = {}
    txn["txnid"] = rng.bytes(16).hex()
    txn["order_time"] = None
    txn["channel"] = channel
    items_ordered, order_value, cos = menu_item_selection(simulation_variables, rng)
    txn["menu_items_ordered"] = items_ordered
    txn["items_ordered"] = menu_to_base(items_ordered, menu_map, rng)
    txn["order_value"] = order_value
    txn["cos"] = cos
    txn["assembly_time"] = None
    txn["fulfillment_time"] = None
    txn["handoff_time"] = None
    return txn


def place_order(env, containers, resources, stores, simulation_variables, channel, assembly):
    """Create an order, send it to the kitchen and record the sale."""
    order = create_txn(simulation_variables, channel, resources["rng"]["orders_" + channel])
    order["order_time"] = env.now
    stores[assembly + "_orders_assembly_queue"].put(order)
    items = order["items_ordered"]
    for name in COOKED:
        if items.get(name, 0) > 0:
            containers[name + "_orders_queue"].put(items[name])
    containers["total_orders"].put(1)
    if order["order_value"] > 0:
        containers["total_sales"].put(order["order_value"])
        containers["cost_of_sales"].put(order["cos"])
    for name, quantity in items.items():
        component = name.split("_")[0]  # sauces_3 counts towards sauces
        containers[f"total_{component}_ordered_qty"].put(quantity)


def del_order_taking(env, containers, resources, stores, simulation_variables, channel):
    """Delivery and curbside: orders arrive ready made, so no one takes them."""
    while True:
        yield containers[channel + "_order_queue"].get(1)
        place_order(env, containers, resources, stores, simulation_variables, channel, "fc")
        if channel == "cs":
            containers["cs_pickup_queue"].put(1)


def fc_order_taking(env, containers, resources, stores, simulation_variables, channel):
    """Dine-in and takeaway: customers order at a kiosk."""
    kiosks = resources["role"]["fc_kiosks"]
    while True:
        yield containers[channel + "_order_queue"].get(1)
        with resources["entity"][kiosks].request() as kiosk:
            yield kiosk
            minutes = simulation_variables["fc_order_time_kiosk"]
            yield env.timeout(minutes)
            yield containers["fc_kiosk_queue"].get(1)
            place_order(env, containers, resources, stores, simulation_variables, channel, "fc")
            yield containers["fc_pickup_queue"].put(1)
            resources["utilization"][kiosks].put(minutes)


def dt_order_taking(env, containers, resources, stores, simulation_variables):
    """Drive-through: a worker takes the order, then the car moves to the pickup lane."""
    while True:
        yield containers["dt_order_queue"].get(1)
        job = yield from acquire(env, resources, ["dt_order_taker_1", "dt_order_taker_2"], priority=1)
        yield env.timeout(simulation_variables["dt_order_taking_time"])
        place_order(env, containers, resources, stores, simulation_variables, "dt", "dt")
        job.release()
        # The car stays in the order lane until the pickup lane has room.
        lane = simulation_variables["n_dt_lanes"] * simulation_variables["dt_pickup_lane_capacity"]
        while containers["dt_pickup_queue"].level >= lane:
            yield containers["dt_pickup_queue"].changed()
        containers["dt_pickup_queue"].put(1)
        yield containers["dt_order_window_queue"].get(1)
