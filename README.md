# One-Armed Bandit Task

![Maturity: draft](https://img.shields.io/badge/Maturity-draft-64748b?style=flat-square&labelColor=111827)

| Field | Value |
|---|---|
| Name | One-Armed Bandit Task |
| Version | v0.2.2-dev |
| URL / Repository | https://github.com/TaskBeacon/T000020-one-armed-bandit |
| Short Description | Two-option bandit learning task with block-wise probability reversals. |
| Created By | TaskBeacon |
| Date Updated | 2026-12-13 |
| PsyFlow Version | 0.1.9 |
| PsychoPy Version | 2025.1.1 |
| Modality | Behavior |
| Language | Chinese |
| Voice Name | zh-CN-YunyangNeural |

## 1. Task Overview

The historical One-Armed Bandit title identifies a two-option bandit with blockwise reversals. On each trial, participants choose left or right, receive stochastic reward feedback, and update behavior across repeated trials. Reward probabilities are stable within a block and change across blocks to test learning and adaptation.

## 2. Task Flow

![Task Flow](task_flow.png)

### Block-Level Flow

| Step | Description |
|---|---|
| 1. Parse mode/config | `main.py` loads runtime mode and YAML config. |
| 2. Initialize runtime | Window, keyboard, trigger runtime, stimulus bank, and task schedule settings are initialized. |
| 3. Prepare block schedule | BlockUnit repeats the configured probability label throughout the block. |
| 4. Execute trials | `BlockUnit(...).run_trial(...)` executes all planned trials. |
| 5. Block summary | Voluntary response rate and cumulative points are displayed. |
| 6. Final summary | Final cumulative metrics are shown and data are saved. |

### Trial-Level Flow

| Step | Description |
|---|---|
| Pre-choice fixation | Central fixation before choice. |
| Bandit choice | Two options are displayed and response is captured (`F/J`). |
| Choice confirmation | Selected option is highlighted briefly. |
| Outcome feedback | Reward/no-reward feedback and running total are displayed. |
| Inter-trial interval | Fixation before next trial. |

### Controller Logic

| Component | Description |
|---|---|
| Architecture note | No adaptive controller object is used; static condition-generation settings and task utilities drive scheduling/outcomes. |
| Block probabilities | Per-block left/right reward probabilities are configured. |
| Reward sampling | Bernoulli draw from selected-side probability. |
| No-response fallback | Configured policy imputes a choice when no response is made. |
| State tracking | `RewardTracker` tracks cumulative reward. |

### Runtime Context Phases

| Phase Label | Meaning |
|---|---|
| `pre_choice_fixation` | Fixation stage before choice. |
| `bandit_choice` | Choice response window. |
| `choice_confirmation` | Selected-option confirmation stage. |
| `outcome_feedback` | Trial outcome feedback stage. |
| `iti` | ITI stage. |

## 3. Configuration Summary

### a. Subject Info

| Field | Meaning |
|---|---|
| `subject_id` | Participant identifier. |

### b. Window Settings

| Parameter | Value |
|---|---|
| `size` | `[1280, 720]` |
| `units` | `pix` |
| `screen` | `0` |
| `bg_color` | `black` |
| `fullscreen` | `false` |
| `monitor_width_cm` | `35.5` |
| `monitor_distance_cm` | `60` |

### c. Stimuli

| Name | Type | Description |
|---|---|---|
| `fixation` | text | Central fixation marker. |
| `machine_left/right` | rect | Left/right option panels. |
| `machine_left_label/right_label` | text | Option labels. |
| `highlight_left/right` | rect | Selected option highlight. |
| `choice_prompt` | text | Choice prompt with response deadline. |
| `target_prompt` | text | Choice confirmation after a valid keypress. |
| `forced_prompt` | text | System selection after a timeout. |
| `feedback_win/loss` | text | Reward outcome feedback. |
| `block_break` / `good_bye` | text | Block/final summary pages. |

### d. Timing

| Phase | Duration |
|---|---|
| pre_choice_fixation_duration | 0.5 s |
| bandit_choice_duration | 2.5 s |
| choice_confirmation_duration | 0.4 s |
| outcome_feedback_duration | 0.8 s |
| iti_duration | 0.6 s |

### e. Triggers and data

Native onset codes are 20, 30, 40, 50/51 and 60. Left/right responses use 31/32 and a timeout uses 33 followed by imputation marker 34. The default driver is mock.

On timeout, choice_key, choice_side, choice_rt and choice_prob are empty. Analyze voluntary decisions using choice_made. The effective_key, effective_side and effective_prob fields include system selections for scoring. Preserve these outcomes when modeling feedback history. The bundled recording predates the revised instructions. Leave voice playback disabled until it is replaced. The shared seed is 2025. For trial_seed = 1000 × block_seed + trial_id, the reward draw uses seed +31 and random imputation uses +100000000. The sampler sees true probabilities for testing and is not a behavioral fit.

### f. Run profiles

Use `python main.py human` for four blocks of 40. The left reward probabilities are .75, .25, .65 and .35. Right probabilities are complementary. The task checks mode, timing, payoff, keys and reversal order before registration. Archived narration cannot be enabled.

Use `psyflow-qa . --config config/config_qa.yaml --no-maturity-update` or `python main.py sim --config config/config_sampler_sim.yaml`. QA, scripted simulation and sampled simulation run two blocks of six with a 1.2 s response window. Output files are `outputs/qa/qa_trace.csv`, `outputs/sim/sim_trace.csv` and `outputs/sim_sampler/sim_trace.csv`. Reruns replace these traces. Keep only rows with `run_mode=human` and `synthetic_fixture=false` for participant analysis. Each row includes subject_id and schedule_seed, the actual block seed.

## 4. Methods (for academic publication)

Across four blocks of 40 decisions, participants repeatedly chose between two bandit options under uncertain reward contingencies. Choice was followed by explicit selection confirmation and immediate reward/no-reward feedback. This design supports estimation of trial-wise value learning and choice bias.

Reward probabilities were manipulated at the block level. Within each block, option probabilities remained fixed; across blocks, probabilities changed to induce strategy adaptation. Core outcomes include side choice proportions, reward rate, cumulative score, and response timing.

The implementation supports `human`, `qa`, and `sim` modes under a shared trial pipeline with standardized context instrumentation.
