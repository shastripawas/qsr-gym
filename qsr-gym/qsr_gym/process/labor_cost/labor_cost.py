def labor_cost(env, containers, resources, stores, simulation_variables):
    while True:
        for key in resources["entity"]:
            if resources["entity_type"][key] == "worker":
                total_labor_cost = (
                    resources["entity"][key].capacity
                    * simulation_variables["simulation_timestep"]
                    * simulation_variables["col_per_hour_per_worker"]
                    / 60
                )
                if total_labor_cost > 0:
                    yield containers["cost_of_labor"].put(total_labor_cost)
        yield env.timeout(simulation_variables["simulation_timestep"])
