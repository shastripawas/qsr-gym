"""Containers and stores that can wake a process when their contents change."""

import simpy


class _Notifies:
    _signal = None

    def changed(self):
        """An event that fires the next time something is added or removed."""
        if self._signal is None:
            self._signal = self._env.event()
        return self._signal

    def _notify(self):
        if self._signal is not None:
            signal, self._signal = self._signal, None
            signal.succeed()

    def _do_put(self, event):
        result = super()._do_put(event)
        if event.triggered:
            self._notify()
        return result

    def _do_get(self, event):
        result = super()._do_get(event)
        if event.triggered:
            self._notify()
        return result


class Container(_Notifies, simpy.Container):
    pass


class Store(_Notifies, simpy.Store):
    pass
