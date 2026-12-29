from qsr_gym.process.handoff import dt_handoff, fc_handoff


def handoff_process(env, containers, resources, stores, simulation_variables):
    processes = []
    for _ in range(2):  # one process per possible handoff worker
        processes.append(
            env.process(dt_handoff.dt_handoff(env, containers, resources, stores, simulation_variables))
        )
        processes.append(
            env.process(fc_handoff.fc_handoff(env, containers, resources, stores, simulation_variables))
        )

    yield env.all_of(processes)
