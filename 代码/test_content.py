from catalog import seed, upgrade, topics
from library_data import articles
from test_server import call
from pathlib import Path
import copy


def test_baseline():
    assert len([x for x in seed if "answer" in x]) == 30
    for topic in topics:
        assert sum(x.get("topic") == topic for x in seed) >= 4
    for item in seed:
        for key in ["url", "audio"]:
            if item.get(key):
                assert Path(item[key][1:]).is_file()


def test_upgrade():
    rows = copy.deepcopy(seed[:12])
    for x in rows:
        x.pop("sourceKey")
    rows[0]["active"] = False
    rows[9]["stock"] = 3
    rows.append(dict(id=13, title="本地", kind="图文", active=True))
    state = dict(items=rows)
    upgrade(state)
    upgrade(state)
    assert len(rows) == len(seed) + 1
    assert (
        rows[12]["title"] == "本地" and rows[9]["stock"] == 3 and not rows[0]["active"]
    )
    assert all(x["id"] == i + 1 for i, x in enumerate(rows))


def test_five_and_edit(call):
    data = call("state")
    assert len(set(x["kind"] for x in data["items"] if x.get("a"))) == 5
    call(
        "save",
        staff=True,
        kind="图文",
        title="花园",
        body="记录",
        topic="兴趣爱好",
        featured=True,
        cover="/media/sample.jpg",
    )
    x = call("state")["items"][-1]
    assert x["featured"] and x["topic"] == "兴趣爱好"
    call(
        "save",
        staff=True,
        bad=True,
        kind="图文",
        title="错误",
        body="示例",
        topic="任意",
    )
