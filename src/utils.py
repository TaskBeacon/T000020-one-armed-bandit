from __future__ import annotations
from typing import Optional
import random

class RewardTracker:
    """Tracks cumulative reward across trials."""
    def __init__(self, initial_reward: int = 0):
        self.cumulative_reward = initial_reward

    def update(self, delta: int) -> int:
        self.cumulative_reward += int(delta)
        return self.cumulative_reward


def block_conditions(block_probabilities, total_blocks):
    """Map each block to its declared probability pair without cycling or defaults."""
    if len(block_probabilities) != total_blocks:
        raise ValueError("Each block requires one probability pair.")
    labels = []
    pairs = {}
    for row in block_probabilities:
        left, right = row["left"], row["right"]
        if not all(type(p) in (int, float) and 0 <= p <= 1 for p in (left, right)):
            raise ValueError("Bandit probabilities must be numbers in [0, 1].")
        label = f"L{round(left * 100):02d}_R{round(right * 100):02d}"
        if pairs.setdefault(label, (left, right)) != (left, right):
            raise ValueError("Distinct block probabilities share a condition label.")
        labels.append(label)
    return labels, pairs


def trial_rngs(trial_seed: int):
    """Keep timeout draws outside the reward seed range for PsyFlow block seeds."""
    return random.Random(trial_seed + 100_000_000), random.Random(trial_seed + 31)


def draw_bandit_reward(p_left: float, p_right: float, choice_side: str, rng: Optional[random.Random] = None) -> bool:
    """
    Stochastically draw a reward based on the chosen side.
    """
    if rng is None:
        raise ValueError("draw_bandit_reward requires a seeded rng.")
    p = float(p_left) if choice_side == "left" else float(p_right)
    draw = rng.random()
    return draw < p

def get_fallback_choice(policy: str, left_key: str, right_key: str, rng: Optional[random.Random] = None) -> str:
    """
    Impute a choice in case of timeout.
    """
    policy = str(policy).lower().strip()
    if policy == "left":
        return left_key
    if policy == "right":
        return right_key
    
    if policy != "random":
        raise ValueError(f"Unknown no_choice_policy: {policy}")
    if rng is None:
        raise ValueError("random fallback choice requires a seeded rng.")
    return left_key if rng.random() < 0.5 else right_key
