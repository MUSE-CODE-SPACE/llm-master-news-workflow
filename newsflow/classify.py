"""Step 2: classify + summarize with an LLM (forced JSON, validated).
2단계: LLM으로 분류·요약 (JSON 강제 + 카테고리 검증)."""
import json

from newsflow.settings import settings

CATEGORIES = ["AI", "Tech", "Business", "Science", "Other"]
_client = None


def _llm():
    global _client
    if _client is not None:
        return _client
    from openai import OpenAI

    if settings.provider == "ollama":
        _client = OpenAI(base_url=settings.ollama_base_url, api_key="ollama")
    else:
        _client = OpenAI(api_key=settings.openai_api_key)
    return _client


def classify_one(item: dict) -> dict:
    prompt = (
        f"Headline: {item['title']}\n"
        f"Reply JSON: {{\"category\": one of {CATEGORIES}, \"summary\": one short sentence}}."
    )
    r = _llm().chat.completions.create(
        model=settings.llm_model,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )
    data = json.loads(r.choices[0].message.content)
    cat = data.get("category", "Other")
    if cat not in CATEGORIES:           # validate — LLMs invent categories / 검증
        cat = "Other"
    return {**item, "category": cat, "summary": data.get("summary", "")}
