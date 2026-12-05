#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PhET 离线模拟库 · 本地启动器

用法：
    python start.py                 # 默认 8000 端口，自动打开浏览器
    python start.py -p 9000         # 指定端口
    python start.py --no-browser    # 只启动服务，不打开浏览器
"""
import argparse
import functools
import http.server
import os
import socket
import socketserver
import sys
import threading
import time
import webbrowser

ROOT = os.path.dirname(os.path.abspath(__file__))


class Handler(http.server.SimpleHTTPRequestHandler):
    """带缓存头的静态文件服务，关闭日志噪声。"""

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, fmt, *args):
        # 只输出异常状态，正常 200/206/304 不刷屏
        if len(args) >= 2 and str(args[1]) in ("200", "206", "304"):
            return
        sys.stdout.write("  [HTTP] %s\n" % (fmt % args))


def find_free_port(start: int) -> int:
    for port in range(start, start + 50):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    raise SystemExit("端口 %d-%d 都被占用，请用 -p 指定其他端口。" % (start, start + 49))


def main():
    ap = argparse.ArgumentParser(description="PhET 离线模拟库本地服务")
    ap.add_argument("-p", "--port", type=int, default=8000, help="起始端口，默认 8000")
    ap.add_argument("--no-browser", action="store_true", help="不自动打开浏览器")
    ap.add_argument("--host", default="127.0.0.1", help="监听地址，默认 127.0.0.1")
    args = ap.parse_args()

    if not os.path.isfile(os.path.join(ROOT, "index.html")):
        raise SystemExit("未找到 index.html，请确认在 phet-offline 目录下运行本脚本。")

    port = find_free_port(args.port)
    handler = functools.partial(Handler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.ThreadingTCPServer((args.host, port), handler)

    url = "http://%s:%d/index.html" % (args.host, port)

    print("=" * 56)
    print("  PhET 离线模拟库已启动")
    print("  地址：%s" % url)
    print("  目录：%s" % ROOT)
    print("  按 Ctrl+C 停止服务")
    print("=" * 56)

    if not args.no_browser:
        threading.Timer(1.2, lambda: webbrowser.open(url)).start()

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n正在停止服务…")
    finally:
        httpd.server_close()
        time.sleep(0.1)
        print("已停止。")


if __name__ == "__main__":
    main()
