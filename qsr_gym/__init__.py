import gymnasium as gym

from .env import QSREnv

__all__ = ["QSREnv"]

gym.register(id="QSR-v0", entry_point="qsr_gym.env:QSREnv")
