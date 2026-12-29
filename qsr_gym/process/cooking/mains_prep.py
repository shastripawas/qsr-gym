from qsr_gym.staff import acquire


def mains_prep(env, containers, resources, stores, simulation_variables):
    while True:
        if containers["mains_to_cook"].level <= 0:
            yield containers["mains_to_cook"].changed()
            continue
        job = yield from acquire(env, resources, ["prep_worker_1", "prep_worker_2"], priority=5)
        # Size the batch now, not before the wait for a worker.
        batch = min(simulation_variables["batch_size_mains_prep"], containers["mains_to_cook"].level)
        if batch > 0:
            yield containers["mains_to_cook"].get(batch)
            yield env.timeout(simulation_variables["activity_time_mains_prep"])
            yield containers["inventory_prepped_mains"].put(batch)
        job.release()
