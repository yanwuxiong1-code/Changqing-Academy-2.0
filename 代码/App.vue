<script setup lang="ts">
import { ref, computed, onMounted } from "vue";
import { Capacitor } from "@capacitor/core";
import {
  Sprout,
  House,
  BookOpen,
  UserRound,
  MessagesSquare,
  ChevronRight,
  ChevronLeft,
  Gift,
  Coins,
  RefreshCw,
  Phone,
  Image,
  Video,
  Heart,
  Volume2,
  Medal,
  Megaphone,
  CheckCircle,
  ShoppingBag,
  Leaf,
  LogOut,
  Library,
  Users,
  ClipboardCheck,
  LayoutDashboard,
  Settings,
} from "lucide-vue-next";
const connected = ref(false);
const native = Capacitor.isNativePlatform();
const base = ref(localStorage.cqBase || (native ? "" : location.origin));
const phone = ref("13800000001"),
  code = ref(""),
  demo = ref(""),
  s = ref<any>(),
  tab = ref("首页"),
  busy = ref(false),
  notice = ref(""),
  current = ref<any>(),
  form = ref<any>({}),
  msg = ref(""),
  pin = ref(""),
  big = ref(false),
  filter = ref("推荐"),
  config = ref(native && !base.value);
const nav = ["首页", "情景练习", "生活", "我的"],
  menus = [
    "工作台",
    "居民管理",
    "情景题库",
    "学习内容",
    "礼品管理",
    "兑换核销",
  ];
const kinds = [
  "图文",
  "视频",
  "公告",
  "生活情景",
  "图片辨别",
  "视频辨别",
  "礼品",
];
const items = computed<any[]>(() => s.value?.items || []);
const user = computed(() => s.value?.user),
  day = computed(() => s.value?.day);
const questions = computed(
  () =>
    day.value?.ids
      .map((id: number) => items.value.find((x) => x.id === id))
      .filter(Boolean) || [],
);
const next = computed(() => questions.value.find((q: any) => !done(q)));
const posts = computed(() =>
  items.value.filter((x) => ["图文", "视频"].includes(x.kind)).reverse(),
);
const gifts = computed(() => items.value.filter((x) => x.kind === "礼品"));
const selected = computed(() =>
  items.value.find((x) => x.id === current.value?.id),
);
const found = computed(() =>
  s.value?.orders.find((o: any) => o.code === pin.value),
);
const total = computed(() =>
  user.value.ledger
    .filter((l: any) => l.amount > 0)
    .reduce((n: number, l: any) => n + l.amount, 0),
);
const days = computed<any[]>(() =>
  Object.values(user.value.days).filter((d: any) => d.done.length || d.sec),
);
const stats = computed(() => [
  days.value.length,
  days.value.reduce((n, d) => n + d.done.length, 0),
  Math.floor(days.value.reduce((n, d) => n + d.sec, 0) / 60),
]);
const list = computed(() =>
  items.value
    .filter((x) =>
      tab.value === "礼品管理"
        ? x.kind === "礼品"
        : tab.value === "学习内容"
          ? ["视频", "图文", "公告"].includes(x.kind)
          : !!x.a,
    )
    .reverse(),
);
const done = (x: any) => day.value.done.includes(x.id);
const retry = computed(
  () => current.value && day.value?.retry.includes(current.value.id),
);
const icon = (x: any) =>
  x.kind.includes("电话")
    ? Phone
    : x.kind.includes("视频")
      ? Video
      : x.kind.includes("图片")
        ? Image
        : x.kind.includes("聊天")
          ? MessagesSquare
          : BookOpen;
const req = () => Date.now() + "-" + Math.random();
let hide: any,
  seconds = 0,
  video = ref<HTMLVideoElement>();
function toast(text: string) {
  notice.value = text;
  clearTimeout(hide);
  hide = setTimeout(() => (notice.value = ""), 3300);
}
async function api(op: string, p: any = {}) {
  if (busy.value) return;
  busy.value = true;
  try {
    if (!base.value) throw Error("请先填写电脑服务地址");
    const upload = op === "upload";
    const r = await fetch(base.value + "/api/" + op, {
      method: "POST",
      headers: {
        token: localStorage.cqToken || "",
        ...(!upload ? { "Content-Type": "application/json" } : {}),
      },
      body: upload ? p : JSON.stringify(p),
      signal: AbortSignal.timeout(9000),
    });
    const v = await r.json();
    if (r.status === 401) {
      localStorage.removeItem("cqToken");
      s.value = null;
    }
    if (!r.ok) throw Error(v.detail || "操作失败");
    if (op === "code") {
      demo.value = v.code;
      code.value = v.code;
    } else if (op === "login") {
      localStorage.cqToken = v.token;
      busy.value = false;
      await start();
    } else if (op === "logout") {
      localStorage.removeItem("cqToken");
      s.value = null;
      code.value = demo.value = "";
    } else if (!upload) s.value = v;
    return v;
  } catch (e: any) {
    toast(
      e.message === "Failed to fetch"
        ? "连接失败，请检查服务地址和 WiFi"
        : e.message,
    );
  } finally {
    busy.value = false;
  }
}
async function start() {
  if (localStorage.cqToken && (await api("state")))
    go(s.value.admin ? "工作台" : user.value.name ? "首页" : "个人资料");
}
onMounted(start);
function saveHost() {
  let x = base.value.trim().replace(/\/+$/, "");
  if (!/^https?:\/\//.test(x)) x = "http://" + x;
  try {
    base.value = new URL(x).origin;
  } catch {
    return toast("请检查服务地址");
  }
  localStorage.cqBase = base.value;
  localStorage.removeItem("cqToken");
  config.value = false;
}
async function flush() {
  if (!seconds || busy.value || tab.value !== "阅读") return;
  const sec = seconds;
  seconds = 0;
  await api("study", {
    id: current.value.id,
    date: s.value.date,
    sec,
    request: req(),
  });
}
setInterval(() => {
  if (
    s.value &&
    tab.value === "阅读" &&
    !document.hidden &&
    (current.value.kind === "图文" ||
      (video.value && !video.value.paused && video.value.readyState >= 3))
  ) {
    if (++seconds >= 10) flush();
  }
}, 1000);
document.addEventListener("visibilitychange", () => {
  if (document.hidden) {
    audio?.pause();
    video.value?.pause();
    flush();
  } else if (s.value && !busy.value) api("state");
});
function go(t: string, x?: any) {
  if (tab.value === "阅读") flush();
  window.speechSynthesis?.cancel();
  resetScene();
  connected.value = false;
  tab.value = t;
  current.value = x;
  msg.value = "";
  seconds = 0;
  pin.value = "";
  if (t !== "阅读" && t !== "生活") filter.value = "推荐";
  kindFilter.value = "全部";
  window.scrollTo(0, 0);
  if (t === "个人资料") form.value = { ...user.value };
}
async function answer(choice: number) {
  audio?.pause();
  connected.value = false;
  let v = await api("answer", {
    choice,
    id: current.value.id,
    date: s.value.date,
    retry: retry.value,
  });
  if (v) msg.value = v.msg;
}
async function save() {
  if (await api("profile", form.value)) {
    go("首页");
    notice.value = "";
  }
}
async function redeem() {
  if (await api("redeem", { id: current.value.id, request: req() })) {
    go("兑换记录");
    toast("兑换成功，请凭码领取");
  }
}
async function collect() {
  if (await api("collect", { code: pin.value })) {
    pin.value = "";
    toast("领取成功");
  }
}
function edit(x?: any) {
  form.value = x
    ? { ...x }
    : {
        topic: topics[1],
        title: "",
        kind:
          tab.value === "礼品管理"
            ? "礼品"
            : tab.value === "学习内容"
              ? "图文"
              : "生活情景",
        cost: 20,
        stock: 10,
        answer: 0,
      };
  go("编辑", tab.value);
}
async function upload(e: any, field = "url") {
  const f = e.target.files[0];
  if (!f) return;
  let data = new FormData();
  data.append("file", f);
  let v = await api("upload", data);
  if (v) {
    form.value[field] = v.url;
    toast("已上传");
  }
}
function speak() {
  if (!window.speechSynthesis) return toast("当前设备不支持朗读");
  speechSynthesis.cancel();
  let u = new SpeechSynthesisUtterance(current.value.body);
  u.lang = "zh-CN";
  speechSynthesis.speak(u);
}
import Photo from "./Photo.vue";
import { ShieldCheck, Play, PhoneOff, Expand } from "lucide-vue-next";
const topics = [
  "推荐",
  "社区动态",
  "健康养生",
  "兴趣爱好",
  "防骗科普",
  "智能生活",
  "家庭沟通",
];
const preview = ref<any>(null),
  zoom = ref<any>(null),
  kindFilter = ref("全部"),
  elapsed = ref(0),
  dialog = ref(""),
  typing = ref(false),
  firstPart = ref(false);
const official =
  "https://www.bjdx.gov.cn/bjsdxqrmzf/zwfw/ztlm/2190537/bsfw21/2190814/index.html";
function openGuide() {
  if (!navigator.onLine) {
    toast("未联网，请在联网后到手机应用商店搜索“国家反诈中心”");
    return;
  }
  if (native) window.location.assign(official);
  else window.open(official, "_blank", "noopener,noreferrer");
}
const timeText = (n: number) =>
  [Math.floor(n / 60), n % 60].map((v) => String(v).padStart(2, "0")).join(":");
const meta = (x: any) =>
  x.kind === "视频"
    ? x.duration
      ? timeText(x.duration)
      : "视频"
    : "约 " + Math.max(1, Math.ceil(x.body.length / 180)) + " 分钟";
const feed = computed(() => {
  const all = posts.value;
  if (filter.value === "收藏")
    return all.filter((x) => user.value.favorites.includes(x.id));
  if (filter.value !== "推荐")
    return all.filter((x) => x.topic === filter.value);
  const salt = Number(s.value.date.replaceAll("-", ""));
  const rank = (x: any) => Math.sin((salt + x.id) * 13);
  const ordered = [...all].sort(
    (a, b) => Number(!!b.featured) - Number(!!a.featured) || rank(a) - rank(b),
  );
  const head =
    ordered.find((x) => x.kind === "视频" && x.featured) || ordered[0];
  if (!head) return [];
  const result = [head],
    rest = ordered.filter((x) => x !== head);
  while (rest.length) {
    const last = result[result.length - 1];
    const i = rest.findIndex(
      (x) => x.pic !== last.pic && x.topic !== last.topic,
    );
    result.push(rest.splice(Math.max(0, i), 1)[0]);
  }
  return result;
});
let audio: HTMLAudioElement | undefined,
  wait = 0;
function resetScene() {
  clearTimeout(wait);
  audio?.pause();
  audio = undefined;
  dialog.value = "";
  typing.value = false;
  elapsed.value = 0;
  zoom.value = null;
  firstPart.value = false;
}
function playCall() {
  audio?.pause();
  const src = current.value.audio;
  audio = new Audio(
    base.value +
      (firstPart.value
        ? src.replace(
            ".mp3",
            dialog.value.startsWith("我") ? "_0.mp3" : "_1.mp3",
          )
        : src),
  );
  const playing = audio;
  playing.play().catch((e) => {
    if (audio === playing && e.name !== "AbortError")
      toast("请检查音量或阅读屏幕上的对话");
  });
}
function accept() {
  connected.value = true;
  playCall();
}
setInterval(() => {
  if (connected.value && !document.hidden) elapsed.value++;
}, 1000);
function reply(n: number) {
  dialog.value = n ? "请再说清楚一点。" : "我想先核实一下。";
  typing.value = true;
  wait = window.setTimeout(() => {
    typing.value = false;
    firstPart.value = true;
    if (connected.value && current.value.audio) {
      audio?.pause();
      audio = new Audio(
        base.value + current.value.audio.replace(".mp3", "_" + n + ".mp3"),
      );
      audio.play().catch(() => {});
    }
  }, 750);
}
function openPhoto(x: any) {
  zoom.value = x;
}
function questionMedia(x: any) {
  return x.url?.endsWith(".mp4");
}
function autoDuration(e: Event) {
  form.value.duration = Math.ceil((e.target as HTMLVideoElement).duration);
}
</script>
<template>
  <div v-if="notice" class="toast">{{ notice }}</div>
  <div v-if="!s" class="login">
    <section class="welcome">
      <div class="brand"><Sprout />常青学堂</div>
      <h1>每天学一点<br />生活更从容</h1>
      <p>常青社区 · 居民学习服务</p>
    </section>
    <section class="entry">
      <template v-if="config"
        ><h2>连接电脑服务</h2>
        <label
          >电脑地址（含端口）<input
            v-model="base"
            placeholder="http://192.168.1.8:8023" /></label
        ><button class="primary" @click="saveHost">保存地址</button></template
      >
      <template v-else
        ><h2>手机号登录</h2>
        <label
          >手机号码<input
            v-model="phone"
            inputmode="numeric"
            maxlength="11"
            @input="demo = code = ''"
        /></label>
        <label>验证码</label>
        <div class="line">
          <input
            v-model="code"
            inputmode="numeric"
            maxlength="6"
            placeholder="6 位数字"
          /><button class="soft" @click="api('code', { phone })">
            获取验证码
          </button>
        </div>
        <p v-if="demo">模拟短信 · {{ demo }}（已填入）</p>
        <button class="primary" @click="api('login', { phone, code })">
          登录学堂
        </button>
        <small>课程演示 · 首次登录自动注册，请用虚构信息</small>
        <button
          v-if="!native"
          class="link"
          @click="
            phone = phone === '13900000000' ? '13800000001' : '13900000000';
            demo = code = '';
          "
        >
          切换到{{ phone === "13900000000" ? "居民" : "管理员" }}演示账号
        </button>
        <button v-if="native" class="link" @click="config = true">
          <Settings />连接设置
        </button></template
      >
    </section>
  </div>
  <div v-else-if="s.admin" class="board">
    <aside>
      <div class="brand"><Sprout />常青学堂</div>
      <p>社区管理后台</p>
      <button
        v-for="(m, i) in menus"
        :class="{ active: m === tab }"
        @click="
          go(m);
          api('state');
        "
      >
        <component
          :is="
            [
              LayoutDashboard,
              Users,
              MessagesSquare,
              Library,
              Gift,
              ClipboardCheck,
            ][i]
          "
        />{{ m }}</button
      ><button @click="api('logout')"><LogOut />退出登录</button>
    </aside>
    <main>
      <header>
        <h1>{{ tab }}</h1>
        <button @click="api('state')"><RefreshCw />刷新数据</button>
      </header>
      <template v-if="tab === '工作台'"
        ><div class="metrics">
          <section
            v-for="(n, i) in [
              s.users.length,
              items.filter((x) => x.a && x.active).length,
              s.orders.filter((o) => !o.used).length,
            ]"
          >
            {{ ["注册居民", "上架练习", "待领礼品"][i]
            }}<strong>{{ n }}</strong>
          </section>
        </div>
        <h2>近期兑换</h2></template
      >
      <section v-if="tab === '兑换核销'">
        <h2>核对领取码</h2>
        <input
          v-model="pin"
          maxlength="6"
          placeholder="请输入 6 位数字"
          @input="pin.length === 6 && api('state')"
        />
        <div v-if="found">
          <h2>{{ found.name }} · {{ found.title }}</h2>
          <p>{{ found.phone }}　{{ found.date }}</p>
          <button class="primary" :disabled="found.used" @click="collect">
            {{ found.used ? "已领取" : "确认交付" }}
          </button>
        </div>
        <p v-else-if="pin.length === 6">未找到记录</p>
      </section>
      <section v-if="['工作台', '兑换核销'].includes(tab)">
        <div class="row" v-for="o in s.orders">
          <b>{{ o.title }}</b><span>{{ o.name }}</span
          ><span>{{ o.date }}</span
          ><em>{{ o.used ? "已领取" : "待领取" }}</em>
        </div>
        <p v-if="!s.orders.length">暂无兑换记录</p>
      </section>
      <template v-else-if="tab === '居民管理'"
        ><section v-for="u in s.users">
          <details>
            <summary>
              {{ u.name || "未完善" }}　{{ u.phone }}　{{ u.building }}
            </summary>
            <p>年龄 {{ u.age }}　紧急联系人 {{ u.contact }} {{ u.tel }}</p>
            <p v-for="(d, k) in u.days">
              {{ k }} · 完成 {{ d.done.length }} 题，学习 {{ d.sec }} 秒
            </p>
            <div v-for="l in u.ledger">
              {{ l.date }}　{{ l.title }}　{{ l.amount }} 分
            </div>
          </details>
        </section>
        <p v-if="!s.users.length">暂无居民</p></template
      >
      <section v-else-if="tab === '编辑'">
        <select v-if="!form.id" v-model="form.kind">
          <option
            v-for="k in current === '情景题库'
              ? kinds.slice(3, 6)
              : current === '学习内容'
                ? kinds.slice(0, 3)
                : ['礼品']"
          >
            {{ k }}
          </option>
        </select>
        <template v-if="['图文', '视频'].includes(form.kind)"
          ><label
            >内容主题<select v-model="form.topic">
              <option v-for="t in topics.slice(1)">{{ t }}</option>
            </select></label
          ><label class="flag"
            ><input type="checkbox" v-model="form.featured" />优先推荐</label
          ></template
        >
        <label v-if="form.kind !== '礼品'"
          >列表封面（可选）<input
            type="file"
            accept="image/jpeg,image/png,image/webp"
            @change="upload($event, 'cover')"
        /></label>
        <label>标题<input v-model="form.title" /></label
        ><template v-if="form.kind === '礼品'"
          ><label>所需积分<input type="number" v-model="form.cost" /></label
          ><label
            >库存<input type="number" v-model="form.stock" /></label></template
        ><label v-else
          >正文或情景描述<textarea rows="5" v-model="form.body"></textarea>
        </label>
        <template v-if="current === '情景题库'"
          ><input v-model="form.a" placeholder="选项 A" /><input
            v-model="form.b"
            placeholder="选项 B" /><select v-model="form.answer">
            <option :value="0">正确答案 A</option>
            <option :value="1">正确答案 B</option></select
          ><input v-model="form.tip" placeholder="解析与建议"
        /></template>
        <label
          >配图或 MP4（最多 30 MB）<input
            type="file"
            accept="image/*,video/mp4"
            @change="upload" /></label
        ><video
          v-if="form.url?.endsWith('.mp4')"
          controls
          :src="base + form.url"
          @loadedmetadata="autoDuration"
        ></video
        ><button @click="preview = form">预览</button>
        <button
          class="primary"
          @click="api('save', form).then((v) => v && go(current))"
        >
          保存</button
        ><button @click="go(current)">取消</button>
      </section>
      <template v-else
        ><button class="soft" @click="edit()">＋ 新增</button
        ><select v-if="tab === '情景题库'" v-model="kindFilter">
          <option
            v-for="k in [
              '全部',
              '模拟电话',
              '模拟聊天',
              '图片辨别',
              '视频辨别',
              '生活情景',
            ]"
          >
            {{ k }}
          </option>
        </select>
        <section>
          <div
            class="row"
            v-for="x in list.filter(
              (x) => kindFilter === '全部' || x.kind === kindFilter,
            )"
          >
            <Photo v-if="x.a || x.topic" :base="base" :item="x" /><span
              v-if="x.topic"
              >{{ x.topic }}{{ x.featured ? " · 推荐" : ""
              }}<small>{{ meta(x) }}</small></span
            >
            <em>{{ x.kind }}</em><b>{{ x.title }}</b
            ><span v-if="x.cost">{{ x.cost }} 分 · 库存 {{ x.stock }}</span
            ><button v-if="!x.cost" @click="preview = x">预览</button
            ><button v-if="!x.locked" @click="edit(x)">编辑</button
            ><button class="soft" @click="api('toggle', { id: x.id })">
              {{ x.active ? "下架" : "上架" }}
            </button>
          </div>
        </section></template
      >
    </main>
  </div>
  <main v-else class="mobile" :class="{ big }">
    <header>
      <div class="brand" v-if="nav.includes(tab)"><Sprout />常青学堂</div>
      <button
        v-else
        @click="
          go(tab === '阅读' ? '生活' : tab === '答题' ? '情景练习' : '我的')
        "
      >
        <ChevronLeft />返回</button
      ><button @click="big = !big">{{ big ? "标准字" : "大字" }}</button
      ><button aria-label="刷新" @click="api('state')"><RefreshCw /></button>
    </header>
    <template v-if="tab === '首页'"
      ><h1>您好，{{ user.name || "新朋友" }}</h1>
      <section class="hero">
        <b>今日情景练习</b>
        <p>
          <strong>{{ day.done.length }}</strong> / {{ day.ids.length }} 题已完成
        </p>
        <button @click="next ? go('答题', next) : go('情景练习')">
          {{ next ? (day.done.length ? "继续练习" : "开始练习") : "查看练习" }}
          <ChevronRight />
        </button>
      </section>
      <section class="points">
        <div>
          <small>今日获得</small
          ><b
            >+{{
              day.done.length * 10 + Math.min(50, Math.floor(day.sec / 60))
            }}</b
          >
        </div>
        <div>
          <small>积分余额</small><b>{{ s.balance }}</b>
        </div>
        <button @click="go('积分商城')"><Gift />去兑换</button>
      </section>
      <button class="guide" @click="openGuide">
        <ShieldCheck :size="34" />
        <div>国家反诈中心 APP<small>前往政府下载页 · 需联网</small></div>
        <ChevronRight />
      </button>
      <button
        class="tile"
        v-for="x in items.filter((x) => x.kind === '公告').reverse()"
        @click="go('阅读', x)"
      >
        <Megaphone />{{ x.title }}<ChevronRight />
      </button>
      <h2>今日推荐</h2></template
    >
    <template v-if="tab === '情景练习'"
      ><h1>情景练习</h1>
      <p>今日完成 {{ day.done.length }} / {{ day.ids.length }} · 每题 10 分</p>
      <button class="tile" v-for="x in questions" @click="go('答题', x)">
        <Photo :item="x" :base="base" />
        <div>
          <small
            >{{ x.kind }} ·
            {{
              done(x)
                ? "已完成"
                : day.retry.includes(x.id)
                  ? "待纠正"
                  : "待练习"
            }}</small
          >{{ x.title }}
        </div>
        <ChevronRight />
      </button>
      <p v-if="!questions.length">暂时没有练习</p></template
    >
    <template v-if="tab === '答题'"
      ><em>模拟练习 · {{ current.kind }}</em>
      <h1>{{ current.title }}</h1>
      <section
        v-if="
          current.kind === '模拟电话' && !connected && !retry && !done(current)
        "
        class="incoming"
      >
        <Photo :base="base" :item="current" />
        <h2>模拟来电</h2>
        <p>仅供练习，不会拨打真实电话</p>
        <div class="dial">
          <button @click="go('情景练习')"><PhoneOff />拒接退出</button
          ><button @click="accept"><Phone />接听练习</button>
        </div>
      </section>
      <template v-else>
        <section v-if="current.follow" class="conversation">
          <div class="speaker">
            <Photo :base="base" :item="current" /><b>{{
              current.kind === "模拟聊天"
                ? "模拟消息"
                : connected
                  ? "通话中 " + timeText(elapsed)
                  : "通话回顾"
            }}</b>
          </div>
          <p class="bubble">{{ current.body }}</p>
          <div v-if="connected" class="line">
            <button @click="playCall"><Volume2 />重听</button
            ><button @click="go('情景练习')"><PhoneOff />挂断</button>
          </div>
          <p v-if="dialog" class="mine">{{ dialog }}</p>
          <small v-if="typing">{{
            connected ? "正在通话…" : "对方正在输入…"
          }}</small>
          <p v-if="firstPart" class="bubble">
            {{ current.follow[dialog.startsWith("我") ? 0 : 1] }}
          </p>
        </section>
        <section v-else>
          <video
            v-if="questionMedia(current)"
            controls
            playsinline
            :src="base + current.url"
          />
          <button v-else class="enlarge" @click="openPhoto(current)">
            <Photo :base="base" :item="current" detail /><span
              ><Expand :size="17" /> 放大</span
            >
          </button>
          <p>{{ current.body }}</p>
        </section>
        <template v-if="done(current)"
          ><h2>{{ msg || "今天已完成" }}</h2>
          <p>{{ current.tip }}</p>
          <button class="primary" @click="next ? go('答题', next) : go('首页')">
            {{ next ? "下一题" : "返回首页" }}
          </button></template
        >
        <template v-else-if="retry"
          ><section class="hint">
            <b>{{ msg || "纠正学习" }}</b>
            <p>{{ current.tip }}</p>
          </section>
          遇到类似情况，怎么做？<button class="tile" @click="answer(1)">
            先按对方要求操作</button
          ><button class="tile" @click="answer(0)">
            先停下来，通过可信渠道核实
          </button></template
        >
        <template v-else-if="current.follow && !firstPart"
          ><button class="tile" :disabled="typing" @click="reply(0)">
            我想先核实一下。</button
          ><button class="tile" :disabled="typing" @click="reply(1)">
            请再说清楚一点。
          </button></template
        >
        <template v-else
          ><b>您会怎么做？</b
          ><button class="tile" @click="answer(0)">A　{{ current.a }}</button
          ><button class="tile" @click="answer(1)">
            B　{{ current.b }}
          </button></template
        ></template
      ></template
    >
    <template v-if="tab === '生活'">
      <div class="lifeheading">
        <h1>生活学堂</h1>
        <button
          @click="filter = filter === '收藏' ? '推荐' : '收藏'"
          :class="{ soft: filter === '收藏' }"
        >
          <Heart />收藏
        </button>
      </div>
      <small>今日已学 {{ Math.floor(day.sec / 60) }} 分钟 · 每分钟 1 分</small>
      <div class="topics">
        <button
          v-for="(t, i) in topics"
          :class="{ chosen: filter === t }"
          @click="filter = t"
        >
          {{ ["推荐", "社区", "健康", "兴趣", "防骗", "智能", "家庭"][i] }}
        </button>
      </div>
    </template>
    <template v-if="['首页', '生活'].includes(tab)">
      <button
        v-for="(x, i) in feed.slice(0, tab === '首页' ? 3 : feed.length)"
        :key="x.id"
        class="story"
        :class="{
          lead: tab === '生活' && x.kind === '视频' && (i === 0 || i % 5 === 0),
        }"
        @click="go('阅读', x)"
      >
        <div class="picture">
          <Photo :base="base" :item="x" /><span
            v-if="x.kind === '视频'"
            class="watch"
            ><Play :size="15" fill="white" />{{ meta(x) }}</span
          >
        </div>
        <div class="caption">
          {{ x.title
          }}<small
            >{{ x.topic }} · {{ x.kind }}
            {{ x.kind === "视频" ? "" : " · " + meta(x) }}</small
          >
        </div>
      </button>
      <p v-if="!feed.length">
        {{
          filter === "收藏"
            ? "在喜欢的文章或视频里点爱心，就能在这里找到。"
            : "这个栏目暂时没有内容。"
        }}
      </p>
    </template>
    <template v-if="tab === '阅读'"
      ><em>{{ current.topic }} · {{ current.kind }}</em>
      <h1>{{ current.title }}</h1>
      <video
        v-if="current.url?.endsWith('.mp4')"
        controls
        playsinline
        ref="video"
        :src="base + current.url"
      /><button
        class="enlarge"
        v-else-if="current.kind === '图文' || current.url"
        @click="openPhoto(current)"
      >
        <Photo :item="current" :base="base" detail /><span>放大</span>
      </button>
      <div class="line">
        <button
          v-if="current.kind !== '公告'"
          @click="api('favorite', { id: current.id })"
        >
          <Heart />{{
            user.favorites.includes(current.id) ? "已收藏" : "收藏"
          }}</button
        ><button v-if="current.kind !== '视频'" @click="speak">
          <Volume2 />朗读
        </button>
      </div>
      <p class="article">{{ current.body }}</p></template
    >
    <template v-if="tab === '我的'"
      ><h1>{{ user.name || "新朋友" }}</h1>
      <button @click="go('个人资料')">
        {{ user.phone }} · 编辑资料<ChevronRight />
      </button>
      <section>
        <small>可用积分 · 累计获得 {{ total }} 分</small
        ><strong>{{ s.balance }}</strong
        ><button class="primary" @click="go('积分商城')">
          <Gift />积分商城
        </button>
      </section>
      <button
        class="tile"
        v-for="(t, i) in ['兑换记录', '积分明细', '学习成果']"
        @click="go(t)"
      >
        <component :is="[ShoppingBag, Coins, Medal][i]" />{{ t
        }}<ChevronRight />
      </button>
      <button v-if="native" @click="api('logout').then(() => (config = true))">
        更换服务地址</button
      ><button @click="api('logout')">退出登录</button></template
    >
    <template v-if="tab === '个人资料'"
      ><h1>个人资料</h1>
      <section>
        <label
          v-for="(name, k) in {
            name: '姓名',
            age: '年龄',
            building: '楼栋',
            contact: '紧急联系人（选填）',
            tel: '联系人电话（选填）',
          }"
          >{{ name }}<input v-model="form[k]" maxlength="32" /></label
        ><button class="primary" @click="save">保存资料</button>
      </section></template
    >
    <template v-if="tab === '学习成果'"
      ><h1>学习成果</h1>
      <section>
        学习 {{ stats[0] }} 天 · 练习 {{ stats[1] }} 次 · 阅读与观看
        {{ stats[2] }} 分钟
      </section>
      <section v-for="(n, i) in [1, 10, 60]">
        <Medal /> {{ ["初入学堂", "安全小卫士", "学习达人"][i] }} ·
        {{
          stats[i] >= n
            ? "已获得"
            : ["学习 1 天", "完成 10 题", "学习 60 分钟"][i]
        }}
      </section></template
    >
    <template v-if="tab === '积分商城'"
      ><h1>积分商城</h1>
      余额 {{ s.balance }} 分
      <section v-for="x in gifts">
        <img v-if="x.url" :src="base + x.url" /><Gift />
        <h2>{{ x.title }}</h2>
        {{ x.cost }} 积分 · 剩余 {{ x.stock }} 件<button
          :disabled="!x.stock || s.balance < x.cost"
          class="primary"
          @click="current = x"
        >
          {{
            !x.stock ? "已兑完" : s.balance < x.cost ? "积分不足" : "兑换礼品"
          }}
        </button>
      </section>
      <div v-if="current" class="cover">
        <section>
          <h2>兑换{{ current.title }}？</h2>
          确认扣除 {{ current.cost }} 积分<button
            class="primary"
            @click="redeem"
          >
            确认兑换</button
          ><button @click="current = null">取消</button>
        </section>
      </div></template
    >
    <template v-if="tab === '兑换记录'"
      ><h1>兑换记录</h1>
      <section v-for="o in s.orders">
        <b>{{ o.title }} · {{ o.used ? "已领取" : "待领取" }}</b
        ><strong v-if="!o.used">{{ o.code }}</strong
        ><small>{{ o.date }} · 社区服务中心</small>
      </section>
      <p v-if="!s.orders.length">还没有兑换记录</p></template
    >
    <template v-if="tab === '积分明细'"
      ><h1>积分明细</h1>
      <section v-for="l in user.ledger">
        <small>{{ l.date }}</small>{{ l.title }}　<b
          >{{ l.amount > 0 ? "+" : "" }}{{ l.amount }}</b
        >
      </section>
      <p v-if="!user.ledger.length">还没有积分记录</p></template
    >
    <nav>
      <button v-for="(n, i) in nav" :class="{ on: n === tab }" @click="go(n)">
        <component :is="[House, MessagesSquare, BookOpen, UserRound][i]" />{{
          n
        }}
      </button>
    </nav>
  </main>
  <div v-if="preview" class="cover" @click.self="preview = null">
    <section class="preview">
      <button @click="preview = null">关闭预览</button>
      <h2>{{ preview.title }}</h2>
      <Photo :item="preview" :base="base" /><video
        v-if="preview.url?.endsWith('.mp4')"
        controls
        :src="base + preview.url"
      /><img v-else-if="preview.url" :src="base + preview.url" />
      <p>{{ preview.body }}</p>
      <p v-if="preview.a">
        A. {{ preview.a }}<br />B. {{ preview.b }}<br />正确选项
        {{ preview.answer ? "B" : "A" }} · {{ preview.tip }}
      </p>
    </section>
  </div>
  <div v-if="zoom" class="cover" @click="zoom = null">
    <button class="zoom">
      <Photo :item="zoom" :base="base" detail />收起图片
    </button>
  </div>
</template>
