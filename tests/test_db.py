"""Offline test — dedup logic with a temp DB. / 오프라인: 중복 로직."""
from newsflow import settings as S
from newsflow.db import filter_unsent, mark_sent


def test_dedup(tmp_path):
    S.settings.db_path = str(tmp_path / "t.db")
    items = [{"id": "a"}, {"id": "b"}]
    assert len(filter_unsent(items)) == 2
    mark_sent([{"id": "a"}])
    assert [i["id"] for i in filter_unsent(items)] == ["b"]
