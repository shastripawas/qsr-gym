from qsr_gym.process.assembly import dt_assembly, fc_assembly

STATIONS = 2  # one process per possible assembly worker


def assembly_process(env, containers, resources, stores, simulation_variables):
    args = (env, containers, resources, stores, simulation_variables)
    processes = []
    for _ in range(STATIONS):
        processes.append(env.process(dt_assembly.dt_assembly_process(*args)))
        processes.append(env.process(fc_assembly.fc_assembly_process(*args)))
    yield env.all_of(processes)
