from qsr_gym.catalog import COOKED
from qsr_gym.process.forecast import cooking_forecast


def cooking_forecast_process(env, containers, resources, stores, simulation_variables):
    processes = []
    for item in COOKED:
        processes.append(
            env.process(
                cooking_forecast.items_to_cook_forecast(
                    env, containers, resources, stores, simulation_variables, item
                )
            )
        )
    yield env.all_of(processes)
