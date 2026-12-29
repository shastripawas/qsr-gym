from qsr_gym.staff import acquire


def mains_cooking(env, containers, resources, stores, simulation_variables):
    raw = containers["inventory_prepped_mains"]
    load = ["mains_load_worker_1", "mains_load_worker_2", "mains_load_worker_3"]
    unload = ["mains_unload_worker_1", "mains_unload_worker_2", "mains_unload_worker_3"]
    cooker_name = resources["role"]["mains_cooker"]
    while True:
        if raw.level <= 0:
            yield raw.changed()
            continue
        with resources["entity"][cooker_name].request() as cooker:
            yield cooker
            start = env.now
            job = yield from acquire(env, resources, load, priority=4)
            batch = min(simulation_variables["batch_size_mains_cooking"], raw.level)
            if batch <= 0:
                job.release()
                continue
            yield raw.get(batch)
            yield env.timeout(simulation_variables["activity_time_mains_load"])
            yield containers["mains_being_cooked"].put(batch)
            job.release()
            yield env.timeout(simulation_variables["activity_time_mains_cooking"])
            job = yield from acquire(env, resources, unload, priority=3)
            yield containers["mains_being_cooked"].get(batch)
            yield env.timeout(simulation_variables["activity_time_mains_unload"])
            for _ in range(int(batch)):
                yield stores["inventory_mains"].put({"quantity": 1, "cooked_time": env.now})
                yield containers["total_mains_cooked_qty"].put(1)
            job.release()
            resources["utilization"][cooker_name].put(env.now - start)
