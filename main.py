import argparse
import json
import os
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv

try:
    from openai import OpenAI
except Exception:
    OpenAI = None


def parse_tasks(text: str) -> List[str]:
    return [line.strip("- ").strip() for line in text.splitlines() if line.strip()]


def infer_task_type(task: str) -> str:
    lowered = task.lower()
    if any(word in lowered for word in ["support", "ticket", "customer", "helpdesk"]):
        return "support_automation"
    if any(word in lowered for word in ["lead", "sales", "prospect", "outreach"]):
        return "lead_workflow"
    if any(word in lowered for word in ["extract", "parse", "document", "pdf", "json"]):
        return "data_processing"
    if any(word in lowered for word in ["agent", "workflow", "automation", "route"]):
        return "workflow_automation"
    return "general_task"


def infer_priority(task: str) -> str:
    lowered = task.lower()
    if any(word in lowered for word in ["urgent", "asap", "high priority", "critical"]):
        return "high"
    if any(word in lowered for word in ["improve", "build", "create", "need"]):
        return "medium"
    return "low"


def extract_tags(task: str) -> List[str]:
    keywords = []
    candidate_words = [
        "support", "classification", "urgency", "routing", "lead", "sales", "outreach",
        "extract", "document", "pdf", "json", "agent", "workflow", "automation", "api"
    ]
    lowered = task.lower()
    for word in candidate_words:
        if word in lowered:
            keywords.append(word)
    return keywords[:5]


def build_action_plan(task_type: str) -> List[str]:
    plans = {
        "support_automation": [
            "Define categories and urgency rules.",
            "Create structured prompt or classifier logic.",
            "Export JSON output for ticket routing."
        ],
        "lead_workflow": [
            "Define qualification fields and scoring logic.",
            "Generate structured lead records.",
            "Route qualified leads to the next workflow step."
        ],
        "data_processing": [
            "Parse raw input into structured fields.",
            "Validate extracted values.",
            "Export the result for downstream automation."
        ],
        "workflow_automation": [
            "Map workflow steps and desired output.",
            "Create task classification logic.",
            "Produce structured actions for execution."
        ],
        "general_task": [
            "Clarify the task objective.",
            "Define expected output format.",
            "Create a simple repeatable workflow."
        ],
    }
    return plans.get(task_type, plans["general_task"])


def build_summary(task_type: str) -> str:
    summaries = {
        "support_automation": "Automation request related to support triage and structured routing.",
        "lead_workflow": "Workflow request focused on lead qualification and sales process automation.",
        "data_processing": "Automation request related to extraction, parsing, or structured data output.",
        "workflow_automation": "General workflow automation request involving task handling and execution logic.",
        "general_task": "General task requiring a simple structured workflow.",
    }
    return summaries.get(task_type, summaries["general_task"])


def local_process(tasks: List[str]) -> List[Dict[str, Any]]:
    results = []
    for task in tasks:
        task_type = infer_task_type(task)
        results.append(
            {
                "task": task,
                "task_type": task_type,
                "priority": infer_priority(task),
                "tags": extract_tags(task),
                "action_plan": build_action_plan(task_type),
                "summary": build_summary(task_type),
            }
        )
    return results


def enrich_with_llm(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
    base_url = os.getenv("OPENAI_BASE_URL", "").strip()

    if not api_key or OpenAI is None:
        return results

    kwargs = {"api_key": api_key}
    if base_url:
        kwargs["base_url"] = base_url

    client = OpenAI(**kwargs)
    enriched = []

    for item in results:
        prompt = f"""
You are improving a workflow automation record.
Return strict JSON with:
- priority
- summary
- action_plan

Record:
{json.dumps(item, ensure_ascii=False)}
""".strip()

        try:
            response = client.chat.completions.create(
                model=model,
                temperature=0.2,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": "Return JSON only."},
                    {"role": "user", "content": prompt},
                ],
            )
            data = json.loads(response.choices[0].message.content)
            item["priority"] = str(data.get("priority", item["priority"]))
            item["summary"] = str(data.get("summary", item["summary"]))
            action_plan = data.get("action_plan", item["action_plan"])
            if isinstance(action_plan, list):
                item["action_plan"] = [str(x) for x in action_plan][:5]
        except Exception:
            pass

        enriched.append(item)

    return enriched


def save_output(results: List[Dict[str, Any]], output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "workflow_results.json"
    output_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    return output_path


def main() -> None:
    load_dotenv()

    parser = argparse.ArgumentParser(description="AI workflow automation demo")
    parser.add_argument("--input", required=True, help="Path to input text file")
    parser.add_argument("--output-dir", default="outputs", help="Directory for output files")
    parser.add_argument("--enrich", action="store_true", help="Use optional LLM enrichment if API key is set")
    args = parser.parse_args()

    text = Path(args.input).read_text(encoding="utf-8").strip()
    tasks = parse_tasks(text)
    results = local_process(tasks)

    if args.enrich:
        results = enrich_with_llm(results)

    output_file = save_output(results, Path(args.output_dir))

    print(json.dumps(results, indent=2, ensure_ascii=False))
    print(f"\nSaved workflow results to: {output_file}")


if __name__ == "__main__":
    main()
