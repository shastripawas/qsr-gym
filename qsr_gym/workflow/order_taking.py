from qsr_gym.process.order_taking import order_taking


def order_taking_process(env, containers, resources, stores, simulation_variables):
    processes = []

    # 1. Delivery
    for channel in ["del", "cs"]:
        processes.append(
            env.process(
                order_taking.del_order_taking(
                    env, containers, resources, stores, simulation_variables, channel
                )
            )
        )

    # 2. DI and TA
    for channel in ["di", "ta"]:
        for _ in range(int(resources["entity"][resources["role"]["fc_kiosks"]].capacity)):
            processes.append(
                env.process(
                    order_taking.fc_order_taking(
                        env, containers, resources, stores, simulation_variables, channel
                    )
                )
            )

    # 3. DT
    for _ in range(2):
        processes.append(
            env.process(
                order_taking.dt_order_taking(env, containers, resources, stores, simulation_variables)
            )
        )

    yield env.all_of(processes)
