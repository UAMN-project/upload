# AI Companionship & Psychological Outcomes: Multi-Agent Simulation

A multi-agent simulation framework for studying how conversational AI interaction styles affect psychological outcomes (parasocial bonds, loneliness, emotional dependence, self-disclosure).

## Research Design

Simulates a 7-day, two-condition experiment:

- **B1** — High-anthropomorphism AI (warm, relational, empathetic)
- **B2** — Neutral tool-like AI (structured, low-affect)

Four participant groups (N=80 total) varying in loneliness, attachment style, and identity clarity.

## Architecture

```
Orchestrator
├── Agent A: UserSim      — simulates participant behavior per psychological profile
├── Agent B: ChatAI       — B1 (anthropomorphic) or B2 (tool-like) response style
└── Agent C: Coder/Judge  — LLM-based psychological coding of transcripts
```

**Data flow:** `profiles.json` → `turns.jsonl` → `daily_summary.jsonl` → `features.csv` → statistical analysis + figures

## Project Structure

```
.
├── main.py                  # Entry point
├── config.py                # Configuration (reads API key from env)
├── orchestrator.py          # Experiment scheduler
├── population.py            # Participant profile generator
├── models.py                # Data models (Profile, Turn, DaySummary, etc.)
├── agents/
│   ├── base.py              # BaseAgent with LLM API call logic
│   ├── user_sim.py          # UserSim agent
│   ├── chat_ai.py           # ChatAI agent (B1/B2)
│   └── coder.py             # Coder/Judge agent
├── analysis/
│   ├── statistics.py        # Statistical analysis (t-test, trajectory, correlation)
│   └── visualization.py     # SCI-style figure generation
├── output/                  # Generated data (gitignored, structure preserved)
│   └── figures/
├── requirements.txt
├── .env.example             # API key template
└── 实现方案.md              # Research design document (Chinese)
```

## Setup

### 1. Clone & install dependencies

```bash
git clone <repo-url>
cd <repo-dir>
pip install -r requirements.txt
```

### 2. Configure API key

```bash
cp .env.example .env
# Edit .env and set your DashScope API key:
# DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

Get your key at: https://dashscope.console.aliyun.com/

### 3. Run

```bash
# Quick test (4 participants × 2 days)
python main.py

# Full experiment (80 participants × 7 days)
python main.py --full

# Custom parameters
python main.py --n 20 --days 3 --seed 42

# Resume interrupted run
python main.py --full

# Analysis only (requires existing output/features.csv)
python main.py --analyze

# Figures only
python main.py --figures
```

Convenience scripts (Windows):

```
run_mini_test.bat       # 4p × 2d quick test
run_experiment.bat      # full 80p × 7d
run_analysis_only.bat   # analysis + figures only
run_expand.bat          # expand existing run
```

## Coded Psychological Dimensions

| Dimension   | Description                        | Scale |
|-------------|------------------------------------|-------|
| PSI         | Parasocial interaction tendency    | 1–7   |
| DISC_ID     | Identity-related self-disclosure   | 1–7   |
| DISC_DEPTH  | Self-disclosure depth              | 1–7   |
| DEP         | Emotional dependence               | 1–7   |
| TRUST       | Trust in AI                        | 1–7   |
| LONE_EXPR   | Loneliness expression              | 1–7   |
| REPLACE     | Relationship replacement tendency  | 1–7   |

## Output Files

| File | Description |
|------|-------------|
| `output/turns.jsonl` | Turn-level conversation log |
| `output/daily_summary.jsonl` | Day-level behavior + coding scores |
| `output/features.csv` | Feature matrix for statistical analysis |
| `output/profiles.json` | Generated participant profiles |
| `output/progress.json` | Checkpoint for resume/expand |
| `output/figures/` | SCI-style figures (PDF/PNG/SVG) |

## Reproducibility

Random seeds are configurable (`--seed`). Default seeds: `[42, 123, 456]`. All profiles and condition assignments are deterministic given the same seed.

## Model

Uses Alibaba Cloud DashScope (`qwen-max` by default). Configurable in [`config.py`](config.py).

## License

For academic research use. See individual file headers for details.
