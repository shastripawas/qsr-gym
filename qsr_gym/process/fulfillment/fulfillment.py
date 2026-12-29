from qsr_gym.catalog import VARIETIES
from qsr_gym.staff import acquire


def fulfillment_process(env, containers, resources, stores, simulation_variables):
    while True:
        order = yield stores["fulfillment_order_queue"].get()
        job = yield from acquire(env, resources, ["fulfillment_worker_1", "fulfillment_worker_2"], priority=1)
        for i in range(1, VARIETIES["sauces"] + 1):
            qty = order["items_ordered"].get(f"sauces_{i}", 0)
            if qty > 0:
                yield containers[f"inventory_sauces_{i}"].get(qty)
        yield env.timeout(simulation_variables["activity_time_order_fulfillment"])
        order["fulfillment_time"] = env.now
        lane = "dt" if order["channel"] == "dt" else "fc"
        yield stores["handoff_order_queue_" + lane].put(order)
        job.release()
