from qsr_gym.staff import acquire


def breads_cooking(env, containers, resources, stores, simulation_variables):
    to_cook = containers["breads_to_cook"]
    machine_name = resources["role"]["breads_cooker"]
    while True:
        if to_cook.level <= 0:
            yield to_cook.changed()
            continue
        with resources["entity"][machine_name].request() as machine:
            yield machine
            start = env.now
            job = yield from acquire(env, resources, ["breads_cook"], priority=4)
            batch = min(simulation_variables["batch_size_breads_cooking"], to_cook.level)
            if batch <= 0:
                job.release()
                continue
            yield to_cook.get(batch)
            yield env.timeout(simulation_variables["activity_time_breads_load"])
            yield containers["breads_being_cooked"].put(batch)
            job.release()
            yield env.timeout(simulation_variables["activity_time_breads_cooking"])
            job = yield from acquire(env, resources, ["breads_cook"], priority=3)
            yield env.timeout(simulation_variables["activity_time_breads_unload"])
            yield containers["breads_being_cooked"].get(batch)
            for _ in range(int(batch)):
                yield stores["inventory_breads"].put({"quantity": 1, "cooked_time": env.now})
                yield containers["total_breads_cooked_qty"].put(1)
            job.release()
            resources["utilization"][machine_name].put(env.now - start)
