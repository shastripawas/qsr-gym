from qsr_gym.catalog import CHANNELS
from qsr_gym.process.traffic import traffic_generation


def traffic_and_ordering_queue_process(env, containers, resources, stores, simulation_variables):

    processes = []
    for channel in CHANNELS:
        processes.append(
            env.process(
                traffic_generation.traffic_generator(
                    env, containers, resources, stores, simulation_variables, channel
                )
            )
        )
        processes.append(
            env.process(
                traffic_generation.ordering_queues(
                    env, containers, resources, stores, simulation_variables, channel
                )
            )
        )

    yield env.all_of(processes)
