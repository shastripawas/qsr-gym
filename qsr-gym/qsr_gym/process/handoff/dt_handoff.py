from qsr_gym.catalog import VARIETIES
from qsr_gym.staff import acquire


def dt_handoff(env, containers, resources, stores, simulation_variables):
    while True:
        order = yield stores["handoff_order_queue_dt"].get()
        drinks = {i: order["items_ordered"].get(f"drinks_{i}", 0) for i in range(1, VARIETIES["drinks"] + 1)}
        if any(drinks.values()):
            job = yield from acquire(env, resources, ["drinks_work_dt"], priority=0)
            for i, qty in drinks.items():
                if qty > 0:
                    yield containers[f"inventory_drinks_{i}"].get(qty)
            yield env.timeout(simulation_variables["activity_time_dt_drinks"])
            job.release()
        job = yield from acquire(env, resources, ["handoff_worker_dt_1", "handoff_worker_dt_2"], priority=0)
        yield env.timeout(simulation_variables["activity_time_handoff_dt"])
        order["handoff_time"] = env.now
        yield containers["dt_pickup_queue"].get(1)
        yield stores["txn_store"].put(order)
        job.release()
