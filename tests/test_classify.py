"""Offline tests for the classify step with fake LLM clients. / 가짜 클라이언트로 분류 단계 테스트."""
import json
from types import SimpleNamespace

from newsflow import classify as C

ITEM = {"id": "1", "title": "x", "link": "l"}


def _anthropic_client(payload: str, calls: list):
    def create(**kw):
        calls.append(kw)
        return SimpleNamespace(content=[
            SimpleNamespace(type="thinking", thinking=""),
            SimpleNamespace(type="text", text=payload),
        ])
    return SimpleNamespace(messages=SimpleNamespace(create=create))


def _openai_client(payload: str, calls: list):
    def create(**kw):
        calls.append(kw)
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=payload))])
    return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))


def test_classify_anthropic_structured_output(monkeypatch):
    calls = []
    payload = json.dumps({"category": "AI", "summary": "New model released."})
    monkeypatch.setattr(C, "_llm", lambda: ("anthropic", _anthropic_client(payload, calls)))
    out = C.classify_one(ITEM)
    assert out["category"] == "AI" and out["summary"] == "New model released."
    req = calls[0]
    assert req["messages"][-1]["role"] == "user"  # no prefill
    assert req["output_config"]["format"]["schema"] == C.CLASSIFY_SCHEMA
    assert req["max_tokens"] >= 1024


def test_classify_openai_json_mode(monkeypatch):
    calls = []
    client = _openai_client('{"category": "Tech", "summary": "s"}', calls)
    monkeypatch.setattr(C, "_llm", lambda: ("openai", client))
    assert C.classify_one(ITEM)["category"] == "Tech"
    assert calls[0]["response_format"] == {"type": "json_object"}


def test_classify_validates_category_and_bad_json(monkeypatch):
    monkeypatch.setattr(C, "_llm", lambda: ("openai", _openai_client('{"category": "Gossip", "summary": "s"}', [])))
    assert C.classify_one(ITEM)["category"] == "Other"
    monkeypatch.setattr(C, "_llm", lambda: ("openai", _openai_client("garbage", [])))
    out = C.classify_one(ITEM)
    assert out["category"] == "Other" and out["summary"] == ""
