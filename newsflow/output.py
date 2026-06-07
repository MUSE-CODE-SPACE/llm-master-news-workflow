"""Step 3: output — Slack webhook if set, else console. / 3단계: 출력(Slack 또는 콘솔)."""
import httpx

from newsflow.settings import settings


def deliver(items: list[dict]) -> None:
    by_cat: dict[str, list[dict]] = {}
    for it in items:
        by_cat.setdefault(it["category"], []).append(it)
    lines = []
    for cat, group in sorted(by_cat.items()):
        lines.append(f"*{cat}* ({len(group)})")
        for it in group:
            lines.append(f"  • {it['summary']}  <{it['link']}>")
    text = "\n".join(lines) or "(nothing new)"
    if settings.slack_webhook_url:
        httpx.post(settings.slack_webhook_url, json={"text": text}, timeout=10)
        print("posted to Slack.")
    else:
        print("── digest (no Slack webhook → console) ──")
        print(text)
