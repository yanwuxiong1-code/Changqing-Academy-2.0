def question(kind, title, body, a, b, answer, tip):
    return dict(
        kind=kind, title=title, body=body, a=a, b=b, answer=answer, tip=tip, locked=True
    )


seed = [
    question(
        "模拟电话",
        "来自快递客服的电话",
        "“您好，您的快递需要理赔，请先转到私人聊天。”",
        "挂断，在购物平台核实",
        "继续按来电指示操作",
        0,
        "主动打开原订单联系平台客服。",
    ),
    question(
        "图片辨别",
        "照片里的家人",
        "陌生号码发来一张疑似 AI 合成的家人住院照片，催你立刻汇款。",
        "看到照片就相信",
        "用原来保存的号码联系家人",
        1,
        "熟悉的脸也可能由软件生成。用自己保存的号码确认。",
    ),
    question(
        "模拟聊天",
        "老朋友换号码了",
        "“我是老刘，换号了，帮我先垫一笔钱吧。”",
        "先联系共同认识的朋友",
        "头像一样就可以转账",
        0,
        "头像和姓名都可以复制，先通过其他渠道核实。",
    ),
    question(
        "生活情景",
        "免费旅行邀请",
        "有人邀请你参加免费旅行，但要先付一笔押金。",
        "先付钱保留名额",
        "先核实活动主办方和条款",
        1,
        "不要因为限时催促而仓促付款。",
    ),
    question(
        "视频辨别",
        "屏幕里的推荐",
        "一段视频里，熟悉的主持人推荐一款昂贵商品。你会怎么做？",
        "核对原始发布渠道",
        "看到熟人就购买",
        0,
        "视频和声音可以合成，先核实来源。",
    ),
    question(
        "模拟电话",
        "陌生的中奖通知",
        "“恭喜您中奖了，需要先交手续费。”",
        "立即缴费",
        "挂断并向官方渠道查证",
        1,
        "陌生来电要求先交钱时，应先停止操作。",
    ),
    dict(
        kind="图文",
        title="把手机里的字调大一点",
        body="先打开手机的设置，在顶部搜索“字体大小”。\n\n进入字体或显示设置后，向右移动字号滑块。观察屏幕上的示例文字，选择自己阅读最舒服的大小。\n\n回到常用的聊天软件试读一条消息。如果文字仍然偏小，还可以查看应用内的字号设置。",
    ),
    dict(
        kind="公告",
        title="周六手机小课堂开课啦",
        body="周六上午九点，社区一楼活动室。带上手机，一起学习调大字号、拍照和整理相册。",
    ),
    dict(
        kind="视频",
        title="一分钟学会核实消息",
        body="遇到陌生消息时，记住这三个动作。",
        url="/media/lesson.mp4",
    ),
    dict(kind="礼品", title="环保购物袋", cost=20, stock=30),
    dict(kind="礼品", title="纯棉毛巾", cost=50, stock=15),
    dict(kind="礼品", title="便携保温杯", cost=100, stock=8),
]
for i, row in enumerate(seed, 1):
    row.update(id=i, active=True)
from library_data import topics, extra, articles


def enrich():
    for x, pic in zip(seed, [20, 16, 21, 24, 19, 23, 13, 0, 23]):
        x["pic"] = pic
    seed[6]["topic"] = topics[4]
    seed[8].update(topic=topics[3], duration=61, featured=True)
    seed[1]["body"] = "陌生号码发来一张家人住院的照片，催你立刻汇款。你准备怎么做？"
    for i, (kind, pic, title, body, right, wrong, tip) in enumerate(extra):
        a, b = (wrong, right) if i % 2 else (right, wrong)
        row = question(kind, title, body, a, b, i % 2, tip)
        row.update(pic=pic, id=len(seed) + 1, active=True)
        seed.append(row)
    for i, (cat, pic, title, first, last) in enumerate(articles):
        seed.append(
            dict(
                id=len(seed) + 1,
                active=True,
                kind="图文",
                topic=topics[cat],
                pic=pic,
                title=title,
                body=first + "\n\n" + last,
            )
        )
    for pic, title, cat, seconds in [
        (8, "阳台养花，从光照开始", 2, 18),
        (9, "一朵花的手机摄影课", 2, 17),
        (14, "和家人聊聊今天的小事", 5, 15),
    ]:
        seed.append(
            dict(
                id=len(seed) + 1,
                kind="视频",
                active=True,
                pic=pic,
                title=title,
                body="跟着短片试一试，把今天学到的小技巧分享给家人。",
                topic=topics[cat],
                duration=seconds,
                url=f"/media/scene{pic}.mp4",
            )
        )
    for x in seed:
        if x["kind"] == "视频辨别":
            x["url"] = f"/media/scene{x['pic']}.mp4"
        if x["kind"] == "模拟电话":
            x["audio"] = f"/media/call{x['id']}.mp3"
        if x["kind"] in ["模拟电话", "模拟聊天"]:
            x["follow"] = {
                1: ["您准备到哪里核对这笔订单？", "是快递理赔的事，您会怎么处理？"],
                3: [
                    "咱们以前认识，你打算怎么确认我是谁？",
                    "我现在不方便见面，你能先帮我垫钱吗？",
                ],
                6: [
                    "您想通过什么渠道确认中奖信息？",
                    "领奖之前有一笔费用，您打算怎么办？",
                ],
                13: [
                    "您想联系哪位工作人员确认？",
                    "这次是电话登记，您愿意直接提供资料吗？",
                ],
                14: ["我的声音听起来熟悉吗？", "我现在有急事，您会怎么联系家里人？"],
                15: ["您打算在哪里核对订单？", "这是退货售后的事，您准备怎么处理？"],
                16: ["您会从哪里查看自己的会员记录？", "关于会员扣费，您会怎么处理？"],
                17: ["你怎么确认是我本人呢？", "我是想要家里的资料，方便发一下吗？"],
                18: ["你准备向谁核实这张通知？", "通知上写着今天缴费，你准备怎么做？"],
                19: ["你准备在哪里查包裹？", "是配送信息需要核实，你会从哪里查？"],
                20: ["你准备怎么确认到账？", "我发了截图，现在方便发货吗？"],
                21: ["你想先了解主办方吗？", "活动需要报名费，你打算怎么做？"],
            }[x["id"]]
        elif "answer" in x:
            x["locked"] = False
        if x["kind"] == "图片辨别":
            x["tip"] += " 本题配图由 AI 生成，不能作为身份凭据。"
        x["sourceKey"] = x["id"]


enrich()


def upgrade(state):
    # Old user-created IDs may start at 13, keep them intact.
    if state.get("libraryVersion", 0) >= 2:
        return
    rows = state["items"]
    if not rows or not rows[0].get("sourceKey"):
        for x in rows:
            if x["id"] <= 12:
                default = seed[x["id"] - 1]
                if x.get("locked"):
                    active = x["active"]
                    x.update(default, active=active)
                else:
                    for k, v in default.items():
                        x.setdefault(k, v)
            if x["kind"] in ["图文", "视频"]:
                x.setdefault("topic", topics[0])
        for x in seed[12:]:
            rows.append(dict(x, id=len(rows) + 1))
    state["libraryVersion"] = 2
