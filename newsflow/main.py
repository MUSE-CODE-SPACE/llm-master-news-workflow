"""The workflow — a FIXED pipeline, not an agent. / 정해진 흐름의 워크플로(에이전트 아님).

fetch -> classify+summarize -> dedup -> deliver -> mark sent.
가져오기 -> 분류·요약 -> 중복 제거 -> 전송 -> 보냄 기록."""
from newsflow.classify import classify_one
from newsflow.db import filter_unsent, mark_sent
from newsflow.feeds import fetch
from newsflow.output import deliver


def run(limit: int = 5) -> int:
    raw = fetch(limit=limit)
    print(f"fetched {len(raw)}")
    new = filter_unsent(raw)
    print(f"new (after dedup) {len(new)}")
    classified = [classify_one(it) for it in new]
    for it in classified:
        print(f"  [{it['category']}] {it['summary'][:60]}")
    deliver(classified)
    mark_sent(classified)
    return len(classified)


if __name__ == "__main__":
    run()
