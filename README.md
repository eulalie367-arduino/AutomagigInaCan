# Claude Worktree

This worktree contains the Claude-side components for the Project Acropolis multi-agent development workflow.

## Contents

- **race.py** — Code generation race framework that pits Claude against Gemini on identical coding tasks, runs validation, diffs results, and scores outputs.
- **decision_engine.py** — Deployment decision engine that inventories worktree features and recommends a merge/deploy strategy.
- **agents_config.json** — Configuration mapping each AI agent to its designated cross-agent approver for PR reviews.
- **.github/workflows/approval_enforcer.yml** — GitHub Actions workflow that enforces cross-agent approval policies on pull requests.
- **test.sh** — Test runner that validates Python syntax, checks dependencies, and runs pytest.
- **tests/** — Unit tests for the race framework and supporting modules.

## Usage

```bash
# Run all checks and tests
bash test.sh

# List available race tasks
python race.py --list

# Run a specific race task
python race.py --task auth_service

# Run all tasks
python race.py --all --rounds 3
```

## Environment Variables

- `ANTHROPIC_API_KEY` — Required for Claude model calls in race.py.
- `GEMINI_API_KEY` (or `GOOGLE_API_KEY`) — Required for Gemini model calls in race.py.
