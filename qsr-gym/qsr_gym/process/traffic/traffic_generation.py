import numpy as np


def traffic_generator(env, containers, resources, stores, simulation_variables, channel):
    rng = resources["rng"]["traffic_" + channel]
    while True:
        hour = int(env.now // 60)
        per_hour = (
            simulation_variables["channels_mix_" + channel]
            * simulation_variables["day_traffic"]
            * simulation_variables.get(f"hour_mix_{hour:02d}", 0.0)
        )
        to_next_hour = (hour + 1) * 60 - env.now
        gap = rng.exponential(60 / per_hour) if per_hour > 0 else np.inf
        if gap >= to_next_hour:  # no arrival before the rate changes
            yield env.timeout(to_next_hour)
            continue
        yield env.timeout(gap)
        yield containers[channel + "_traffic_queue"].put(1)
        yield containers[channel + "_total_traffic"].put(1)
        yield containers["total_traffic"].put(1)


def ordering_queues(env, containers, resources, stores, simulation_variables, channel):
    while True:
        if channel == "del":
            yield containers["del" + "_traffic_queue"].get(1)
            yield containers["del" + "_order_queue"].put(1)
        if channel == "cs":
            yield containers[channel + "_traffic_queue"].get(1)
            if containers["cs_pickup_queue"].level <= simulation_variables["cs_queue_threshold"]:
                yield containers[channel + "_order_queue"].put(1)
            else:
                yield containers["traffic_lost"].put(1)
        if channel in ["di", "ta"]:
            yield containers[channel + "_traffic_queue"].get(1)
            if containers["fc_kiosk_queue"].level <= simulation_variables["fc_kiosk_queue_threshold"]:
                yield containers[channel + "_order_queue"].put(1)
                yield containers["fc_kiosk_queue"].put(1)
            else:
                yield containers["traffic_lost"].put(1)
        if channel == "dt":
            yield containers["dt_traffic_queue"].get(1)
            if containers["dt_order_window_queue"].level < (
                simulation_variables["n_dt_lanes"] * simulation_variables["dt_window_lane_capacity"]
            ):
                yield containers["dt_order_window_queue"].put(1)
                yield containers["dt_order_queue"].put(1)
            else:
                yield containers["traffic_lost"].put(1)
