class Job:
    """One worker, held for one task. Call release() when the task ends."""

    def __init__(self, env, resources, name, request):
        self.env, self.resources = env, resources
        self.name, self.request, self.start = name, request, env.now

    def release(self):
        self.resources["entity"][self.name].release(self.request)
        busy = self.env.now - self.start
        if busy > 0:
            self.resources["utilization"][self.name].put(busy)


def acquire(env, resources, roles, priority):
    """Wait for exactly one of the workers who currently fill `roles`."""
    while True:
        names = dict.fromkeys(resources["role"][role] for role in roles)
        requests = {n: resources["entity"][n].request(priority=priority) for n in names}
        yield env.any_of([*requests.values(), resources["staffing_changed"]])
        winner = next((n for n, r in requests.items() if r.triggered), None)
        for name, request in requests.items():
            if name == winner:
                continue
            if request.triggered:
                resources["entity"][name].release(request)
            else:
                request.cancel()
        if winner is not None:
            return Job(env, resources, winner, requests[winner])
