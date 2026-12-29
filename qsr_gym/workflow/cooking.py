from qsr_gym.process.cooking import breads_cooking, mains_cooking, mains_prep, sides_cooking


def cooking_process(env, containers, resources, stores, simulation_variables):
    processes = []

    for _ in range(2):  # one process per possible prep worker
        processes.append(
            env.process(mains_prep.mains_prep(env, containers, resources, stores, simulation_variables))
        )

    n_mains_processes = resources["entity"][resources["role"]["mains_cooker"]].capacity
    for _ in range(n_mains_processes):
        processes.append(
            env.process(mains_cooking.mains_cooking(env, containers, resources, stores, simulation_variables))
        )

    n_sides_processes = resources["entity"][resources["role"]["sides_cooker"]].capacity
    for _ in range(n_sides_processes):
        processes.append(
            env.process(sides_cooking.sides_cooking(env, containers, resources, stores, simulation_variables))
        )

    processes.append(
        env.process(breads_cooking.breads_cooking(env, containers, resources, stores, simulation_variables))
    )
    yield env.all_of(processes)
