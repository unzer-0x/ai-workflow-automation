# AI Workflow Automation

Practical AI portfolio project for freelance platforms, AI job boards, automation roles, and client demos.

This project is a lightweight workflow automation tool that:
- reads incoming text tasks from a file
- classifies task type
- extracts useful metadata
- generates a structured action plan
- exports results to JSON for downstream workflows

It is designed to look clean on GitHub, run easily, and be useful as a practical AI portfolio project.

## Use cases
- task routing
- workflow triage
- AI operations demos
- support request automation
- lead qualification workflows
- portfolio project for AI builder roles

## Features
- clean Python structure
- local deterministic mode (no API required)
- optional OpenAI-compatible mode
- structured JSON output
- simple task classification
- example input file
- recruiter-friendly README

## Quick start

```bash
pip install -r requirements.txt
cp .env.example .env
python main.py --input examples/sample_tasks.txt
```

## Environment variables

Create a `.env` file from `.env.example` and optionally set:

- `OPENAI_API_KEY`
- `OPENAI_MODEL`
- `OPENAI_BASE_URL`

The project runs without an API key in local mode.

## Demo modes

### 1) Local mode
Uses rule-based logic to classify tasks, assign priority, and generate action plans.

### 2) LLM mode
If an API key is present, the tool can enrich task analysis with cleaner summaries and next steps.

## Example output

```json
[
  {
    "task": "Need a workflow to classify incoming support tickets and assign urgency.",
    "task_type": "support_automation",
    "priority": "high",
    "tags": ["support", "classification", "urgency"],
    "action_plan": [
      "Define categories and urgency rules.",
      "Create structured prompt or classifier logic.",
      "Export JSON output for ticket routing."
    ],
    "summary": "Automation request related to support triage and structured routing."
  }
]
```

## Why this project is useful in a portfolio

It shows practical ability in:
- workflow automation
- task classification
- structured outputs
- lightweight AI logic
- optional LLM integration
- clear engineering for demos and job applications

## File structure

```bash
ai-workflow-automation/
├── main.py
├── requirements.txt
├── .env.example
├── README.md
└── examples/
    └── sample_tasks.txt
```

## Notes
This project is intentionally minimal, practical, and easy to explain. It fits well in a GitHub portfolio for AI automation, operations, workflow tooling, and freelance positioning.
