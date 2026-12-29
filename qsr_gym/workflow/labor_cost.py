from qsr_gym.process.labor_cost import labor_cost


def col_process(env, containers, resources, stores, simulation_variables):
    yield env.process(labor_cost.labor_cost(env, containers, resources, stores, simulation_variables))
