import pytest
from fastapi.testclient import TestClient
import server
from concurrent.futures import ThreadPoolExecutor


@pytest.fixture
def call(tmp_path, monkeypatch):
    monkeypatch.setattr(server, "db", str(tmp_path / "test.db"))
    client = TestClient(server.app)

    def auth(phone):
        p = {"phone": phone}
        p["code"] = client.post("/api/code", json=p).json()["code"]
        return client.post("/api/login", json=p).json()["token"]

    user, admin = auth("13800000001"), auth(server.admin)

    def post(op, staff=False, bad=False, **data):
        r = client.post(
            "/api/" + op, json=data, headers={"token": admin if staff else user}
        )
        assert r.status_code == (400 if bad else 200), r.text
        return r.json()

    return post


def test_access(call):
    call("collect", bad=True, code="123456")
    assert call("state", staff=True)["admin"]
    call("save", staff=True, bad=True, id=1, kind="生活情景")


def test_daily(call, monkeypatch):
    d = call("state")["day"]["ids"]
    assert len(set(d)) == 5 and d == call("state")["day"]["ids"]
    for id in d:
        p = dict(
            date=server.today(),
            id=id,
            retry=False,
            choice=1 - server.seed[id - 1]["answer"],
        )
        old = call("state")["balance"]
        assert call("answer", **p)["balance"] == old
        p.update(retry=True, choice=0)
        assert call("answer", **p)["balance"] == old + 10
        assert call("answer", **p)["balance"] == old + 10
    assert call("state")["balance"] == 50
    monkeypatch.setattr(server, "today", lambda: "2099-01-01")
    assert not call("state")["day"]["done"]


def test_study(call):
    def study(sec, k):
        return call("study", id=7, date=server.today(), request=str(k), sec=sec)[
            "balance"
        ]

    assert study(59, 0) == 0 and study(1, 1) == 1 and study(1, 1) == 1
    for i in range(2, 54):
        study(60, i)
    assert call("state")["balance"] == 50


def test_redeem(call):
    call("redeem", id=10, request="no", bad=True)
    for i in call("state")["day"]["ids"][:2]:
        call(
            "answer",
            id=i,
            date=server.today(),
            choice=server.seed[i - 1]["answer"],
            retry=False,
        )

    def redeem(_):
        return call("redeem", id=10, request="same")

    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(redeem, range(2)))
    assert all(x["balance"] == 0 and len(x["orders"]) == 1 for x in results)
    assert next(x for x in results[0]["items"] if x["id"] == 10)["stock"] == 29
    code = results[0]["orders"][0]["code"]
    call("collect", staff=True, code=code)
    call("collect", staff=True, code=code, bad=True)
    assert call("state")["orders"][0]["used"]
