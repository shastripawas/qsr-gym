from qsr_gym.staff import acquire


def sides_cooking(env, containers, resources, stores, simulation_variables):
    to_cook = containers["sides_to_cook"]
    machine_name = resources["role"]["sides_cooker"]
    while True:
        if to_cook.level <= 0:
            yield to_cook.changed()
            continue
        with resources["entity"][machine_name].request() as machine:
            yield machine
            start = env.now
            job = yield from acquire(env, resources, ["sides_cook"], priority=4)
            batch = min(simulation_variables["batch_size_sides_cooking"], to_cook.level)
            if batch <= 0:
                job.release()
                continue
            yield to_cook.get(batch)
            yield env.timeout(simulation_variables["activity_time_sides_load"])
            yield containers["sides_being_cooked"].put(batch)
            job.release()
            yield env.timeout(simulation_variables["activity_time_sides_cooking"])
            job = yield from acquire(env, resources, ["sides_cook"], priority=3)
            yield env.timeout(simulation_variables["activity_time_sides_unload"])
            yield containers["sides_being_cooked"].get(batch)
            for _ in range(int(batch)):
                yield stores["inventory_sides"].put({"quantity": 1, "cooked_time": env.now})
                yield containers["total_sides_cooked_qty"].put(1)
            job.release()
            resources["utilization"][machine_name].put(env.now - start)
