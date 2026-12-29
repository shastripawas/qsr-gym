"""Train PPO and score it on the same unseen days as the baselines.

pip install -e ".[train]"
python examples/train_ppo.py --seed 0
"""

import argparse
import json
from pathlib import Path

import torch
from baselines import evaluate, staffing_rule
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import BaseCallback
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.vec_env import SubprocVecEnv

from qsr_gym import QSREnv


class Curve(BaseCallback):
    """Record the average training reward as learning proceeds."""

    def __init__(self):
        super().__init__()
        self.points = []

    def _on_step(self):
        return True

    def _on_rollout_end(self):
        recent = [episode["r"] for episode in self.model.ep_info_buffer]
        if recent:
            self.points.append([self.num_timesteps, round(sum(recent) / len(recent), 2)])


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--steps", type=int, default=200_000)
    parser.add_argument("--envs", type=int, default=8)
    parser.add_argument("--days", type=int, default=50)
    parser.add_argument("--out", type=Path, default=Path("results"))
    args = parser.parse_args()

    torch.set_num_threads(1)
    envs = SubprocVecEnv([lambda: Monitor(QSREnv()) for _ in range(args.envs)])
    model = PPO(
        "MlpPolicy",
        envs,
        n_steps=224,  # four simulated days per copy
        batch_size=256,
        learning_rate=5e-4,
        gamma=0.99,
        ent_coef=0.003,
        seed=args.seed,
        device="cpu",
    )
    curve = Curve()
    model.learn(args.steps, callback=curve)
    envs.close()

    scores = evaluate(lambda obs: model.predict(obs, deterministic=True)[0], args.days)
    rule = evaluate(staffing_rule, args.days)
    gap = scores - rule
    result = {
        "seed": args.seed,
        "steps": args.steps,
        "ppo": round(float(scores.mean()), 2),
        "rule": round(float(rule.mean()), 2),
        "gap": round(float(gap.mean()), 2),
        "gap_standard_error": round(float(gap.std() / args.days**0.5), 2),
        "curve": curve.points,
    }
    args.out.mkdir(parents=True, exist_ok=True)
    model.save(args.out / f"ppo_seed{args.seed}")
    (args.out / f"ppo_seed{args.seed}.json").write_text(json.dumps(result))
    print({k: v for k, v in result.items() if k != "curve"})


if __name__ == "__main__":
    main()
