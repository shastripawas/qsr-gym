from qsr_gym.process.fulfillment import fulfillment
from qsr_gym.workflow import (
    assembly,
    cooking,
    cooking_forecast,
    handoff,
    labor_cost,
    order_taking,
    traffic_and_ordering_queue,
    waste_removal,
)


def store_ops(env, containers, resources, stores, simulation_variables):
    containers["fc_kiosk_queue"]._capacity = simulation_variables["fc_kiosk_queue_threshold"]
    resources["entity"][resources["role"]["fc_kiosks"]]._capacity = simulation_variables["n_fc_kiosks"]

    processes = []

    processes.append(
        env.process(
            traffic_and_ordering_queue.traffic_and_ordering_queue_process(
                env, containers, resources, stores, simulation_variables
            )
        )
    )

    processes.append(
        env.process(
            order_taking.order_taking_process(env, containers, resources, stores, simulation_variables)
        )
    )

    processes.append(
        env.process(
            cooking_forecast.cooking_forecast_process(
                env, containers, resources, stores, simulation_variables
            )
        )
    )

    processes.append(
        env.process(cooking.cooking_process(env, containers, resources, stores, simulation_variables))
    )

    processes.append(
        env.process(
            waste_removal.expired_waste_removal_process(
                env, containers, resources, stores, simulation_variables
            )
        )
    )

    processes.append(
        env.process(assembly.assembly_process(env, containers, resources, stores, simulation_variables))
    )

    for _ in range(2):  # one process per possible fulfillment worker
        processes.append(
            env.process(
                fulfillment.fulfillment_process(env, containers, resources, stores, simulation_variables)
            )
        )

    processes.append(
        env.process(handoff.handoff_process(env, containers, resources, stores, simulation_variables))
    )

    processes.append(
        env.process(labor_cost.col_process(env, containers, resources, stores, simulation_variables))
    )

    yield env.all_of(processes)
