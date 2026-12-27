"""Local classroom demo only. No real SMS or personal data."""

import json, os, random, secrets, sqlite3, time, re
from contextlib import closing
from datetime import datetime, timezone, timedelta
from pathlib import Path
from fastapi import FastAPI, HTTPException, Header, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from catalog import seed, upgrade, topics

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost", "https://localhost", "capacitor://localhost"],
    allow_methods=["POST"],
    allow_headers=["*"],
)
admin = os.getenv("CQ_ADMIN", "13900000000")
db = os.getenv("CQ_DB", "demo.sqlite")


def check(ok, msg):
    if not ok:
        raise HTTPException(400, msg)


def today():
    return str(datetime.now(timezone(timedelta(hours=8))).date())


def empty():
    return dict(users={}, sessions={}, codes={}, items=seed, orders=[], requests={})


def run(fn):
    with closing(sqlite3.connect(db, timeout=10)) as c, c:
        c.execute(
            "CREATE TABLE IF NOT EXISTS snapshot(id INTEGER PRIMARY KEY,data TEXT)"
        )
        c.execute("BEGIN IMMEDIATE")
        row = c.execute("SELECT data FROM snapshot WHERE id=1").fetchone()
        s = json.loads(row[0]) if row else json.loads(json.dumps(empty()))
        upgrade(s)
        result = fn(s)
        c.execute(
            "INSERT OR REPLACE INTO snapshot VALUES(1,?)",
            (json.dumps(s, ensure_ascii=False),),
        )
        return result


def identity(s, t):
    uid = s["sessions"].get(t)
    if not uid:
        raise HTTPException(401, "请重新登录")
    return uid


@app.post("/api/upload")
async def upload(file: UploadFile = File(), token: str = Header("")):
    check(run(lambda s: identity(s, token)) == admin, "仅限管理员")
    suffix = Path(file.filename).suffix.lower()
    check(suffix in [".png", ".jpg", ".jpeg", ".webp", ".mp4"], "请选择图片或 MP4")
    content = await file.read(30 * 1024 * 1024 + 1)
    check(len(content) <= 30 * 1024 * 1024, "文件超过 30 MB")
    path = Path("media") / (secrets.token_hex(12) + suffix)
    path.write_bytes(content)
    return "/" + path.as_posix()


@app.post("/api/{op}")
def api(op: str, p: dict, token: str = Header("")):
    return run(lambda s: dispatch(s, op, p, token))


def dispatch(s, op, p, t):
    users, items, orders = s["users"], s["items"], s["orders"]
    date = today()
    if op in ["code", "login"]:
        phone = str(p.get("phone", ""))
        check(re.fullmatch("1[0-9]{10}", phone), "请输入 11 位手机号")
        if op == "code":
            n = f"{secrets.randbelow(1000000):06}"
            s["codes"][phone] = [n, time.time() + 180]
            return dict(code=n)
        code, expire = s["codes"].get(phone, ("", 0))
        check(code == p.get("code") and expire > time.time(), "验证码错误或已过期")
        del s["codes"][phone]
        users.setdefault(
            phone, dict(phone=phone, name="", ledger=[], days={}, favorites=[])
        )
        t = secrets.token_urlsafe()
        s["sessions"][t] = phone
        return dict(token=t)
    uid = identity(s, t)
    if op == "logout":
        del s["sessions"][t]
        return {}
    visible = [x for x in items if x["active"]]
    id_ = p.get("id")
    item = next((x for x in items if x["id"] == id_), None)
    if uid == admin:
        if op == "save":
            kind = p.get("kind")
            check(
                kind
                in ["图文", "视频", "公告", "礼品", "图片辨别", "视频辨别", "生活情景"],
                "不支持该类型",
            )
            check(
                not id_ or (item and not item.get("locked") and kind == item["kind"]),
                "不可修改该脚本",
            )
            data = {
                k: str(p.get(k, "")).strip()
                for k in ["kind", "title", "body", "url", "a", "b", "tip"]
            }
            data["cover"] = str(p.get("cover", ""))
            check(
                not data["cover"]
                or re.fullmatch(
                    r"/media/[a-zA-Z0-9_-]+\.(jpg|png|jpeg|webp)", data["cover"]
                ),
                "封面需为图片",
            )
            if kind in ["图文", "视频"]:
                data["topic"] = p.get("topic") or topics[0]
                check(data["topic"] in topics, "请选择内容分类")
                data["featured"] = bool(p.get("featured"))
                if kind == "视频":
                    data["duration"] = (
                        int(p.get("duration") or 0)
                        if str(p.get("duration")).isdigit()
                        else 0
                    )
            check(data["title"], "请填写标题")
            check(
                not data["url"]
                or re.fullmatch(
                    r"/media/[a-zA-Z0-9_-]+\.(jpg|jpeg|png|webp|mp4)", data["url"]
                ),
                "媒体地址无效",
            )
            if kind == "礼品":
                for key in ["cost", "stock"]:
                    check(
                        type(p.get(key)) == int and p[key] >= int(key == "cost"),
                        "请检查积分和库存",
                    )
                    data[key] = p[key]
            else:
                check(data["body"], "请填写正文")
                if kind == "视频":
                    check(data["url"].endswith(".mp4"), "请上传 MP4")
                if kind.endswith("辨别") or kind == "生活情景":
                    check(
                        data["a"]
                        and data["b"]
                        and data["tip"]
                        and p.get("answer") in [0, 1],
                        "请补齐题目",
                    )
                    data["answer"] = p["answer"]
            if item:
                item.update(data)
            else:
                items.append(dict(**data, id=len(items) + 1, active=True))
        elif op == "toggle":
            check(item, "内容不存在")
            item["active"] = not item["active"]
        elif op == "collect":
            order = next((o for o in orders if o["code"] == p.get("code")), None)
            check(order and not order["used"], "领取码无效或已核销")
            order.update(used=True, usedAt=date)
        else:
            check(op == "state", "无此操作")
        return dict(
            admin=True,
            items=items,
            orders=orders,
            users=[v for k, v in users.items() if k != admin],
        )
    u = users[uid]
    d = u["days"].setdefault(date, dict(ids=[], done=[], retry=[], sec=0))
    questions = [x["id"] for x in visible if "answer" in x]
    d["ids"] = [k for k in d["ids"] if k in questions or k in d["done"]]
    available = list(set(questions) - set(d["ids"]))
    kinds = {x["id"]: x["kind"] for x in items}
    pics = {x["id"]: x.get("pic") for x in items}
    used = {kinds.get(k) for k in d["ids"]}
    previous = max((k for k in u["days"] if k < date), default=None)
    recent = u["days"].get(previous, {}).get("ids", [])
    while available and len(d["ids"]) < 5:
        pool = [k for k in available if kinds[k] not in used] or available
        pool = [k for k in pool if k not in recent] or pool
        selected = {pics[k] for k in d["ids"]}
        pick = random.choice([k for k in pool if pics[k] not in selected] or pool)
        d["ids"].append(pick)
        used.add(kinds[pick])
        available.remove(pick)

    def balance():
        return sum(x["amount"] for x in u["ledger"])

    def add(amount, title):
        if amount:
            u["ledger"].insert(0, dict(amount=amount, title=title, date=date))

    msg = ""
    if op == "profile":
        check(
            p.get("name", "").strip()
            and p.get("building", "").strip()
            and str(p.get("age")).isdigit()
            and 1 <= int(p["age"]) <= 120,
            "请填写姓名、有效年龄和楼栋",
        )
        u.update(
            {
                k: str(p.get(k, ""))[:64]
                for k in ["name", "building", "age", "contact", "tel"]
            }
        )
    elif op == "answer":
        check(
            item in visible and id_ in d["ids"] and p.get("date") == date,
            "任务已变化，请刷新",
        )
        if id_ in d["done"]:
            msg = "今日已完成，不重复计分"
        else:
            retry = id_ in d["retry"]
            check(retry == p.get("retry"), "请重新打开练习")
            if p.get("choice") == (0 if retry else item["answer"]):
                d["done"].append(id_)
                add(10, item["title"])
                msg = "学习完成，获得 10 积分"
            else:
                if not retry:
                    d["retry"].append(id_)
                msg = "再想一想"
    elif op in ["study", "redeem"]:
        key = p.get("request")
        check(isinstance(key, str) and 1 <= len(key) <= 80, "缺少请求编号")
        key = uid + op + key
        if key not in s["requests"]:
            check(item in visible, "已下架")
            if op == "study":
                check(
                    item["kind"] in ["视频", "图文"]
                    and type(p.get("sec")) == int
                    and 0 < p["sec"] <= 60
                    and p.get("date") == date,
                    "无效时长",
                )
                old = d["sec"]
                d["sec"] += p["sec"]
                add(min(50, d["sec"] // 60) - min(50, old // 60), "生活学习")
            else:
                check(item["kind"] == "礼品" and item["stock"] > 0, "库存不足")
                check(balance() >= item["cost"], "积分不足")
                code = f"{secrets.randbelow(1000000):06}"
                while any(x["code"] == code for x in orders):
                    code = f"{secrets.randbelow(1000000):06}"
                item["stock"] -= 1
                add(-item["cost"], "兑换 · " + item["title"])
                orders.insert(
                    0,
                    dict(
                        code=code,
                        date=date,
                        phone=uid,
                        name=u["name"],
                        title=item["title"],
                        used=False,
                    ),
                )
            s["requests"][key] = date
    elif op == "favorite":
        f = u["favorites"]
        if id_ in f:
            f.remove(id_)
        else:
            f.append(id_)
    else:
        check(op == "state", "仅限管理员")
    return dict(
        user=u,
        date=date,
        day=d,
        balance=balance(),
        msg=msg,
        items=[
            {k: v for k, v in x.items() if k != "answer"}
            for x in visible
            if "answer" not in x or x["id"] in d["ids"]
        ],
        orders=[o for o in orders if o["phone"] == uid],
    )


app.mount("/media", StaticFiles(directory="media"))
app.mount("/", StaticFiles(directory="dist", html=True, check_dir=False))
