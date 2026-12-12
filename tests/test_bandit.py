import random
import runpy
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
utils = runpy.run_path(str(ROOT / "src/utils.py"))


def test_full_schedule_and_seed_isolation():
    cfg = yaml.safe_load((ROOT / "config/config.yaml").read_text(encoding="utf8"))
    labels, pairs = utils["block_conditions"](cfg["condition_generation"]["block_probabilities"], 4)
    assert labels == ["L75_R25", "L25_R75", "L65_R35", "L35_R65"]
    assert pairs[labels[2]] == (.65, .35)
    rng = random.Random(cfg["task"]["overall_seed"])
    seeds = [rng.randint(0, 99999) for _ in labels]
    draws = [utils["trial_rngs"](seeds[i // 40] * 1000 + i + 1) for i in range(160)]
    assert len({r.random() for pair in draws for r in pair}) == 320


def test_invalid_schedule():
    for rows in ([], [{"left": 0.5, "right": 1.1}], [{"left": -1, "right": 0.4}]):
        with pytest.raises(ValueError):
            utils["block_conditions"](rows, 1)


def test_forced_side_controls_payoff():
    fallback, reward = utils["trial_rngs"](123)
    assert utils["get_fallback_choice"]("right", "f", "j", fallback) == "j"
    assert utils["draw_bandit_reward"](0, 1, "right", reward)
    assert not utils["draw_bandit_reward"](0, 1, "left", reward)


@pytest.mark.parametrize("suffix,mode", [
    ("", "human"), ("_qa", "qa"), ("_scripted_sim", "sim"), ("_sampler_sim", "sim"),
])
def test_profile_separation(suffix, mode):
    raw = yaml.safe_load((ROOT / "config" / f"config{suffix}.yaml").read_text(encoding="utf8"))
    utils["validate_profile"](raw, mode)
    for other in {"qa", "sim", "human"} - {mode}:
        with pytest.raises(ValueError):
            utils["validate_profile"](raw, other)
    if mode == "qa":
        assert not raw["qa"]["enable_scaling"]
        assert {"synthetic_fixture", "schedule_seed", "trial_seed"} <= set(
            raw["qa"]["acceptance_criteria"]["required_columns"])
    raw["condition_generation"]["block_probabilities"].reverse()
    with pytest.raises(ValueError, match="schedule"):
        utils["validate_profile"](raw, mode)


@pytest.mark.parametrize("field,bad", [
    ("total_trials", 12), ("reward_win", 20), ("left_key", "j"), ("voice_enabled", True),
])
def test_inconsistent_protocol_rejected(field, bad):
    raw = yaml.safe_load((ROOT / "config/config.yaml").read_text(encoding="utf8"))
    raw["task"][field] = bad
    with pytest.raises(ValueError):
        utils["validate_profile"](raw, "human")
