import socket, threading, webbrowser, os
import uvicorn
from pathlib import Path

if __name__ == "__main__":
    os.chdir(Path(__file__).resolve().parent)
    print("常青学堂 | 仅限可信局域网演示，请勿输入真实资料")
    print("电脑访问 http://127.0.0.1:8023   关闭窗口即可停止")
    for ip in socket.gethostbyname_ex(socket.gethostname())[2]:
        if not ip.startswith("127."):
            print("手机连接地址候选 http://" + ip + ":8023")
    threading.Timer(2, lambda: webbrowser.open("http://127.0.0.1:8023")).start()
    uvicorn.run("server:app", host="0.0.0.0", port=8023)
