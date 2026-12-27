# 常青学堂 2.0 · 局域网演示版

居民端和管理端共用一套 Vue 3、TypeScript、Vite 代码。登录后依据服务端返回的角色进入不同布局。居民端使用 Capacitor 7 打包。FastAPI 服务提供接口、媒体和静态网页。当前版本使用 SQLite 单行 JSON 快照和写事务，面向小规模演示，不适合生产或大量用户。

## 在当前电脑运行

首次从 GitHub 检出后，先按下节安装依赖并执行前端构建。已有依赖和 dist 时，可双击本目录的 **启动学堂.cmd**。脚本优先使用 .venv，其次使用本机 D 盘 Anaconda。保持窗口打开。管理网页地址为 http://127.0.0.1:8023 。停止时关闭窗口。

- 居民演示号 13800000001，管理员演示号 13900000000。点击获取验证码，系统模拟短信并自动填入。仅填写虚构资料。浏览器首次进入可切换账号，双角色同时使用请另开隐私窗口。
- 安装软件交付目录内的调试 APK。手机与电脑连接同一 WiFi，在手机填写启动窗口打印的电脑无线网卡地址，含 http:// 和 :8023。电脑存在虚拟网卡时用 ipconfig 查看无线局域网 IPv4。不要在手机上填 127.0.0.1。
- 手机登录后完成两道练习，兑换环保购物袋。电脑进入兑换核销，输入六位码并核对姓名与礼品，点击确认交付。手机兑换记录页点刷新。
- 仅用于可信局域网课堂演示。服务监听全部网卡，使用 HTTP，模拟码直接返回给请求者，任何可访问服务的人都能使用演示管理员。勿接入公网或放入真实个人数据。若系统询问防火墙权限，仅为可信专用网络启用。
- 业务数据保存在 demo.sqlite；上传素材在 media。内置图片、视频和对话配音随仓库交付，运行后上传的个人素材保存在本地。开发测试可用 CQ_DB 指向另一个演示库，避免改动现有数据。

## 从源码重建

使用 Node 22、Python 3.12 或 3.13，进入本目录后在 PowerShell 执行。

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd ci
npm.cmd run build
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe launch.py
~~~

Android 构建需要 SDK 35、Build Tools 35、JDK 和可用的 Gradle 依赖源。网页构建后执行 npx.cmd cap sync android，在 android 目录执行 .\gradlew.bat assembleDebug。本机已用 Android Studio 自带 JBR 25 与 Gradle 9.5 构建。若包装器下载超时，使用已安装的同版 gradle.bat。输出位于 app/build/outputs/apk/debug/app-debug.apk。

## 源码导航

- App.vue、style.css、land.svg 为居民端和管理端的视图、样式与插画。
- server.py 处理身份、每日任务、计分、内容维护和兑换。catalog.py 和 library_data.py 提供初始内容，旧库通过增量升级补充内容并保留用户与订单。
- test_server.py 使用临时库。smoke.cjs 需要 Playwright 和 Edge。仅在测试库运行，设置 CQ_DB 指向全新测试文件，启动 python -m uvicorn server:app --port 18023，再另开终端运行 node smoke.cjs。测试会写入虚构数据及浏览器截图。
- 现版使用固定场景分支、预制中文音频和教学短片。看图题可放大，电话与聊天支持选择式后续回复。扫码、转账、实际呼叫和真实短信均不属于演示流程。
