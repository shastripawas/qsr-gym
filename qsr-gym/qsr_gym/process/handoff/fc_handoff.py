from qsr_gym.catalog import VARIETIES
from qsr_gym.staff import acquire


def fc_handoff(env, containers, resources, stores, simulation_variables):
    while True:
        order = yield stores["handoff_order_queue_fc"].get()
        drinks = {i: order["items_ordered"].get(f"drinks_{i}", 0) for i in range(1, VARIETIES["drinks"] + 1)}
        if any(drinks.values()):
            job = yield from acquire(env, resources, ["drinks_work_fc"], priority=0)
            for i, qty in drinks.items():
                if qty > 0:
                    yield containers[f"inventory_drinks_{i}"].get(qty)
            yield env.timeout(simulation_variables["activity_time_fc_drinks"])
            job.release()
        job = yield from acquire(env, resources, ["handoff_worker_fc_1", "handoff_worker_fc_2"], priority=0)
        yield env.timeout(simulation_variables["activity_time_handoff_fc"])
        if order["channel"] == "cs":
            yield env.timeout(simulation_variables["activity_time_cs"])
            yield containers["cs_pickup_queue"].get(1)
        elif order["channel"] in ("di", "ta"):
            yield containers["fc_pickup_queue"].get(1)
        order["handoff_time"] = env.now
        yield stores["txn_store"].put(order)
        job.release()
