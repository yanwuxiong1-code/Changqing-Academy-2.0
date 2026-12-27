// Run against a disposable test database only
const { chromium } = require("playwright"),
  assert = require("node:assert/strict");
(async () => {
  const b = await chromium.launch({ channel: "msedge" });
  try {
    const m = await b.newPage({ viewport: { width: 390, height: 844 } }),
      a = await b.newPage({ viewport: { width: 1280, height: 800 } });
    const click = (p, n) =>
      p.getByRole("button", { name: n, exact: true }).click();
    const see = (p, n) => p.getByText(n, { exact: false }).first().waitFor();
    for (let p of [m, a]) {
      p.on("pageerror", (e) => console.log(e.message));
      p.setDefaultTimeout(3000);
      await p.goto("http://127.0.0.1:18023");
      if (p === a) await click(a, "切换到管理员演示账号");
      await click(p, "获取验证码");
      await see(p, "已填入");
      await click(p, "登录学堂");
    }
    await see(a, "近期兑换");
    for (let [i, v] of ["王阿姨", "65", "2号楼"].entries())
      await m.locator("input").nth(i).fill(v);
    await click(m, "保存资料");
    await see(m, "开始练习");
    await m.screenshot({ path: "../home.png" });
    await m.evaluate(
      () =>
        (window.open = (url) => {
          window.targetURL = url;
        }),
    );
    await m.locator(".guide").click();
    assert(
      (await m.evaluate(() => window.targetURL)).startsWith(
        "https://www.bjdx.gov.cn/",
      ),
    );
    await click(m, "生活");
    await m.waitForTimeout(550);
    await m.screenshot({ path: "../life.png" });
    for (let label of ["社区", "健康", "兴趣", "防骗", "智能", "家庭"]) {
      await click(m, label);
      assert((await m.locator(".story").count()) >= 4);
    }
    await click(m, "情景练习");
    await m.waitForTimeout(400);
    await m.screenshot({ path: "../tasks.png" });
    for (let kind of [
      "模拟电话",
      "图片辨别",
      "模拟聊天",
      "生活情景",
      "视频辨别",
    ]) {
      await m.locator("button.tile").filter({ hasText: kind }).first().click();
      if (kind === "模拟电话") {
        await click(m, "接听练习");
        await see(m, "通话中");
        await click(m, "挂断");
        continue;
      }
      if (kind === "图片辨别") {
        await m.locator(".enlarge").click();
        await m.locator(".zoom").click();
      }
      if (kind === "模拟聊天") {
        await click(m, "请再说清楚一点。");
        await see(m, "您会怎么做");
        await m.screenshot({ path: "../chat.png" });
      }
      if (kind === "视频辨别") {
        await m.locator("video").evaluate((v) => v.play());
        await m.waitForTimeout(600);
        await m.screenshot({ path: "../clip.png" });
      }
      await click(m, "返回");
    }
    await click(m, "首页");
    for (let i = 0; i < 2; i++) {
      await click(m, i ? "继续练习" : "开始练习");
      await see(m, /接听练习|您会怎么做|我想先核实/);
      if (await m.getByText("接听练习").count()) await click(m, "接听练习");
      if (await m.getByText("我想先核实一下。").count())
        await click(m, "我想先核实一下。");
      await see(m, "您会怎么做");
      await m.locator("main button.tile").first().click();
      await see(m, /再想一想|获得 10 积分/);
      if (await m.getByText("再想一想").count())
        await click(m, "先停下来，通过可信渠道核实");
      await see(m, "获得 10 积分");
      await click(m, "首页");
    }
    await click(m, "去兑换");
    await m.getByText("兑换礼品").first().click();
    await click(m, "确认兑换");
    await see(m, "待领取");
    let pin = await m.locator("strong").first().innerText();
    assert.match(pin, /^\d{6}$/);
    await click(a, "兑换核销");
    await a.locator("input").fill(pin);
    await see(a, "确认交付");
    await a.screenshot({ path: "../admin.png" });
    await click(a, "确认交付");
    await see(a, "领取成功");
    await click(m, "刷新");
    await see(m, "已领取");
    await click(a, "学习内容");
    await click(a, "＋ 新增");
    await a.getByLabel("标题").fill("新课堂");
    await a.locator("textarea").fill("周五来上课");
    await click(a, "保存");
    await see(a, "新课堂");
    await click(m, "刷新");
    await click(m, "生活");
    await see(m, "新课堂");
    await m.getByText("一分钟学会核实消息").first().click();
    await m.locator("video").evaluate((v) => v.play());
    await m.waitForTimeout(1200);
    assert(await m.locator("video").evaluate((v) => v.currentTime > 0));
    console.log(
      "PASS login, profile, tasks, redemption, collect, content, video",
    );
  } finally {
    await b.close();
  }
})();
