"""Step 2: classify + summarize with an LLM (schema-constrained JSON, validated).
2단계: LLM으로 분류·요약 (JSON 스키마 강제 + 카테고리 검증)."""
import json

from newsflow.settings import settings

CATEGORIES = ["AI", "Tech", "Business", "Science", "Other"]
# JSON schema for Claude structured outputs (replaces the old "{" prefill,
# which current Claude models reject). / Claude 구조화 출력 스키마 (prefill 대체).
CLASSIFY_SCHEMA = {
    "type": "object",
    "properties": {
        "category": {"type": "string", "enum": CATEGORIES},
        "summary": {"type": "string"},
    },
    "required": ["category", "summary"],
    "additionalProperties": False,
}
_client = None


def _llm():
    global _client
    if _client is not None:
        return _client
    if settings.provider == "anthropic":
        from anthropic import Anthropic

        _client = ("anthropic", Anthropic(api_key=settings.anthropic_api_key))
    else:
        # openai or ollama (both speak the OpenAI Chat API) / openai·ollama는 같은 API
        from openai import OpenAI

        if settings.provider == "ollama":
            _client = ("openai", OpenAI(base_url=settings.ollama_base_url, api_key="ollama"))
        else:
            _client = ("openai", OpenAI(api_key=settings.openai_api_key))
    return _client


def _complete_json(prompt: str) -> str:
    """Return raw JSON text. One function, three providers. / 한 함수, 세 벤더."""
    kind, client = _llm()
    if kind == "anthropic":
        # Structured outputs constrain the reply to CLASSIFY_SCHEMA; low effort
        # keeps this cheap. Thinking may precede the text, so read blocks by type.
        # 구조화 출력으로 스키마 강제. thinking 블록이 앞설 수 있으니 타입으로 읽기.
        r = client.messages.create(
            model=settings.llm_model, max_tokens=1024,
            output_config={
                "effort": "low",
                "format": {"type": "json_schema", "schema": CLASSIFY_SCHEMA},
            },
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(b.text for b in r.content if b.type == "text")
    r = client.chat.completions.create(
        model=settings.llm_model,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )
    return r.choices[0].message.content


def classify_one(item: dict) -> dict:
    prompt = (
        f"Headline: {item['title']}\n"
        f"Reply JSON: {{\"category\": one of {CATEGORIES}, \"summary\": one short sentence}}."
    )
    raw = _complete_json(prompt)
    try:
        start, end = raw.index("{"), raw.rindex("}") + 1
        data = json.loads(raw[start:end])
    except (ValueError, json.JSONDecodeError):
        data = {}
    cat = data.get("category", "Other")
    if cat not in CATEGORIES:           # validate — LLMs invent categories / 검증
        cat = "Other"
    return {**item, "category": cat, "summary": data.get("summary", "")}
