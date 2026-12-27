# 常青学堂 2.0

常青学堂服务于同一社区的老年居民和社区工作人员。居民在 Android 手机上练习识别可疑来电、学习日常生活技能，用学习积分兑换礼品。工作人员通过电脑浏览器维护题目和学习内容，在线下发放礼品时核销兑换码。

## 居民和工作人员可以做什么

| 入口 | 主要功能 |
|---|---|
| 首页 | 查看每日练习进度、积分、社区公告和推荐内容，访问国家反诈中心 App 下载入口 |
| 情景练习 | 通过固定分支对话、模拟来电和图片判断练习识别风险。首次答对或完成纠正学习可得 10 分 |
| 生活学堂 | 按社区动态、健康养生、兴趣爱好、防骗科普、智能生活和家庭沟通浏览图文与视频 |
| 我的 | 维护个人资料，查看学习成果和积分明细，选择礼品并获取六位兑换码 |
| 管理后台 | 管理居民、题库、学习内容和礼品库存，输入兑换码核对订单并确认交付 |

## 技术栈

Vue 3、TypeScript 和 Vite 构建居民及管理界面。Capacitor 7 将居民端打包为 Android APK。电脑上的 FastAPI 服务提供接口、网页和媒体，SQLite 保存业务数据。Pytest 验证后端规则，GitHub Actions 在提交 PR 及更新主分支时运行后端测试与前端构建。

## 快速上手

在 Windows 电脑安装 Git、Python 3.12 和 Node.js 22，在 PowerShell 中执行以下命令。首次安装依赖需要联网。

~~~powershell
git clone https://github.com/yanwuxiong1-code/Changqing-Academy-2.0.git
cd Changqing-Academy-2.0/代码
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd ci
npm.cmd run build
.\.venv\Scripts\python.exe launch.py
~~~

1. 保持服务窗口打开，在电脑浏览器访问 `http://127.0.0.1:8023`。用管理员演示号 `13900000000` 获取模拟验证码并登录。
2. 手机安装[内容升级版 APK](软件交付/常青学堂-内容升级版.apk)，连接电脑所在 Wi-Fi。在 App 服务地址栏填写电脑的局域网地址，例如 `http://192.168.1.8:8023`。实际 IPv4 可在电脑运行 `ipconfig` 查看。
3. 使用居民演示号 `13800000001` 登录。完成两道每日练习后，用 20 分兑换环保购物袋，再到电脑后台输入六位兑换码核销。

## 配置与数据

- 服务默认使用 8023 端口。手机连接失败时，检查两台设备能否在局域网内互访，以及 Windows 防火墙是否允许专用网络访问该端口。
- 默认数据库为代码目录下的 `demo.sqlite`。需要独立数据时，在启动服务前执行 `$env:CQ_DB = "$PWD\local-demo.sqlite"`。媒体位于 `代码/media`。
- 当前版本使用 HTTP 和模拟短信验证码，适用于可信局域网及虚构居民资料。
- [源码与 APK 构建说明](代码/README.md) · [验证记录](软件测试/README.md) · [安装与使用说明](软件交付/演示与交付计划.md)
