"""Step 1: ask each model for its plans. Needs GROQ_API_KEY. Writes results/plans.jsonl."""
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dotenv import load_dotenv
from groq import APIConnectionError, APIStatusError, Groq

from experiments.tasks import INSTRUCTIONS, MODELS
from planner.planner import PROMPT

load_dotenv(os.getenv("SAFELITE_ENV", ".env"))
client = Groq(timeout=60, max_retries=0)


def ask(model: str, instruction: str) -> str:
    for attempt in range(12):
        try:
            r = client.chat.completions.create(model=model, temperature=0, max_tokens=2500,
                                               messages=[{"role": "system", "content": PROMPT}, {"role": "user", "content": instruction}])
            return r.choices[0].message.content or ""
        except (APIConnectionError, APIStatusError) as exc:
            if getattr(exc, "status_code", 500) not in (408, 409, 429, 500, 502, 503) or attempt == 11:
                raise
            time.sleep(min(5 * (attempt + 1), 30))
    raise RuntimeError("unreachable")


def run(model: str) -> list[dict]:
    rows = []
    for task, texts in INSTRUCTIONS.items():
        for i, text in enumerate(texts):
            rows.append(dict(model=model, task=task, instruction_id=i, instruction=text, reply=ask(model, text)))
    print(model, len(rows), flush=True)
    return rows


if __name__ == "__main__":
    with ThreadPoolExecutor(len(MODELS)) as pool:
        rows = [r for part in pool.map(run, MODELS) for r in part]
    Path("results").mkdir(exist_ok=True)
    Path("results/plans.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
