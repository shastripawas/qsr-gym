def expired_waste_removal_items(env, containers, resources, stores, simulation_variables, item_name):
    store = stores["inventory_" + item_name]
    expiry = simulation_variables[item_name + "_expiry_time"]
    while True:
        yield env.timeout(expiry / 2)
        # Oldest first. Looping over store.items while removing skips every other item.
        while store.items and env.now - store.items[0]["cooked_time"] > expiry:
            item = yield store.get()
            yield stores[item_name + "_waste"].put(item)
            yield containers["cost_of_waste"].put(simulation_variables["unit_cost_" + item_name])
