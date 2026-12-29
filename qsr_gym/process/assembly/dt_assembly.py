from qsr_gym.catalog import COOKED
from qsr_gym.staff import acquire


def dt_assembly_process(env, containers, resources, stores, simulation_variables):
    while True:
        order = yield stores["dt_orders_assembly_queue"].get()
        items = order["items_ordered"]
        while True:
            short = [k for k in COOKED if len(stores["inventory_" + k].items) < items.get(k, 0)]
            if not short:
                break
            yield stores["inventory_" + short[0]].changed()
        # Everything is in stock. Take it at once so another order cannot get in between.
        for k in COOKED:
            for _ in range(int(items.get(k, 0))):
                stores["inventory_" + k].get()
        job = yield from acquire(env, resources, ["dt_assembly_worker_1", "dt_assembly_worker_2"], priority=2)
        if items.get("salads", 0) > 0:
            yield containers["inventory_salads"].get(items["salads"])
        yield env.timeout(simulation_variables["activity_time_dt_assembly"])
        order["assembly_time"] = env.now
        yield stores["fulfillment_order_queue"].put(order)
        for k in COOKED:
            if items.get(k, 0) > 0:
                yield containers[k + "_orders_queue"].get(items[k])
        job.release()
