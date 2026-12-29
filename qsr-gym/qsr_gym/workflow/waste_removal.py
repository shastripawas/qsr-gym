from qsr_gym.catalog import COOKED
from qsr_gym.process.waste_removal import expired_waste_removal


def expired_waste_removal_process(env, containers, resources, stores, simulation_variables):
    processes = []
    for item_name in COOKED:
        processes.append(
            env.process(
                expired_waste_removal.expired_waste_removal_items(
                    env, containers, resources, stores, simulation_variables, item_name
                )
            )
        )
    yield env.all_of(processes)
