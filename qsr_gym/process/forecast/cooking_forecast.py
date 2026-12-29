import numpy as np


def expected_traffic(env, simulation_variables, hour_of_the_day):
    expected_orders = (
        (simulation_variables["forecast_period"] / 60)
        * simulation_variables["day_traffic"]
        * simulation_variables.get("hour_mix_" + hour_of_the_day, 0.0)
    )
    return expected_orders


def items_to_cook_forecast(env, containers, resources, stores, simulation_variables, item):
    while True:
        current_deficit = containers[item + "_orders_queue"].level - len(stores["inventory_" + item].items)
        hour_of_the_day = "{:02d}".format(
            int(np.floor((env.now + simulation_variables["forecast_period"] / 2) / 60))
        )
        expected_orders = expected_traffic(env, simulation_variables, hour_of_the_day)

        level = simulation_variables.get("cook_level_" + item, 1.0)  # agent's lever
        items_to_cook = round(level * expected_orders * simulation_variables["qpt_" + item]) + current_deficit
        if items_to_cook > 0:
            yield containers[item + "_to_cook"].put(items_to_cook)
        yield env.timeout(simulation_variables["forecast_period"])
