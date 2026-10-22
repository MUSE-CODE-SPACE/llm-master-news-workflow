<!-- 🌏 English + 한국어 (English first) -->
# News Summary Workflow / 뉴스 요약 워크플로

> A daily pipeline: **fetch RSS → classify + summarize (LLM, schema-constrained JSON) → deliver (Slack/console) → dedup**. This is a **workflow, not an agent** — the flow is fixed and predictable, so it's stable and cheap. Runs on OpenAI / Anthropic / local SLM (Ollama).
> 매일 도는 파이프라인: RSS 수집 → LLM 분류·요약(JSON 스키마 강제) → 전송(Slack/콘솔) → 중복 추적. **에이전트가 아니라 워크플로** — 흐름이 정해져 예측 가능하고 안정적·저렴. 멀티 벤더.

> 📱 Hands-on code for the **[LLM Master](https://apps.apple.com/app/id6769785318)** course — "실전 프로젝트 3: 뉴스 요약 Workflow".

**Workflow vs Agent**: not everything needs to be an agent. When the flow is fixed (fetch→classify→send), a workflow is simpler, cheaper, and more reliable. / 정해진 흐름엔 에이전트보다 워크플로가 낫다.

## Run / 실행
```bash
python3.12 -m venv .venv && source .venv/bin/activate   # Python 3.12+
pip install -r requirements.txt
cp .env.example .env        # OPENAI_API_KEY (Slack optional)
python -m newsflow.main
```
Real run (console) / 실제 실행:
```
fetched 5  →  new (after dedup) 5
  [AI] White House AI policy adviser to depart ...
  [Business] AI is quietly raising daily costs ...
── digest ──  *AI* (2)  *Business* (2)  *Tech* (1)
```

| Step | File | What / 하는 일 |
|---|---|---|
| 1 fetch | `newsflow/feeds.py` | RSS via feedparser |
| 2 classify | `newsflow/classify.py` | LLM → JSON (category enum + summary), **validated** |
| 3 deliver | `newsflow/output.py` | Slack webhook, else console |
| 4 dedup | `newsflow/db.py` | SQLite — idempotent (don't resend) |
| cron | `deploy/daily.yml.example` | copy to `.github/workflows/` to enable / 활성화하려면 복사 |

`PROVIDER=openai|anthropic|ollama` · `LLM_MODEL` defaults: `gpt-5.4-mini` / `claude-haiku-5-5` / `qwen2.5:7b`. `pytest -q` runs offline. License MIT (educational / 교육용).
