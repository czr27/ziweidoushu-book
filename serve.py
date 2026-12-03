# -*- coding: utf-8 -*-
"""本地/局域网静态服务：python serve.py [port]

Windows：HTTP + 系统浏览器（不变）。
Pyto / iOS：内嵌 WKWebView（inapp_browser），注入 data/*.json，不弹 Safari。
"""
from __future__ import print_function

import argparse
import json
import os
import socket
import sys
import threading
import time
import webbrowser

try:
    from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
except ImportError:
    from http.server import HTTPServer as ThreadingHTTPServer, SimpleHTTPRequestHandler


ROOT = os.path.dirname(os.path.abspath(__file__))

DATA_FILES = (
    "meta.json",
    "nav.json",
    "stars.json",
    "palaces.json",
    "calculation.json",
    "sihua.json",
    "patterns.json",
    "sources.json",
    "star_initials.json",
    "guides.json",
)


def port_free(host, port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((host, port))
        return True
    except OSError:
        return False
    finally:
        s.close()


def pick_port(preferred):
    if preferred and port_free("0.0.0.0", preferred):
        return preferred
    for p in range(2000, 9000):
        if port_free("0.0.0.0", p):
            return p
    raise RuntimeError("找不到可用端口")


def lan_ips():
    ips = []
    try:
        hostname = socket.gethostname()
        for info in socket.getaddrinfo(hostname, None, socket.AF_INET):
            ip = info[4][0]
            if not ip.startswith("127.") and ip not in ips:
                ips.append(ip)
    except Exception:
        pass
    return ips


def running_in_pyto():
    """仅在非 Windows 且能 import pyto_ui 时视为 Pyto（不影响 Windows）。"""
    if sys.platform.startswith("win"):
        return False
    try:
        import pyto_ui  # noqa: F401

        return True
    except Exception:
        return False


def _read_text(rel):
    path = os.path.join(ROOT, rel)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _load_data_bundle():
    out = {}
    for name in DATA_FILES:
        rel = "data/" + name
        path = os.path.join(ROOT, rel)
        with open(path, "r", encoding="utf-8") as f:
            out[rel] = json.load(f)
    return out


def build_pyto_html():
    """把 index + css + js + data 打成单页，供 WKWebView loadHTMLString。"""
    html = _read_text("index.html")
    css = _read_text("css/app.css")
    js = _read_text("js/app.js")
    data = _load_data_bundle()

    html = html.replace(
        '<link rel="stylesheet" href="css/app.css" />',
        "<style>\n" + css + "\n</style>",
        1,
    )
    html = html.replace(
        '<script src="js/app.js" defer></script>',
        "<script>\n" + js + "\n</script>",
        1,
    )
    boot = (
        "<script>window.__ZW_DATA="
        + json.dumps(data, ensure_ascii=False)
        + ";</script>\n"
    )
    if "</head>" in html:
        html = html.replace("</head>", boot + "</head>", 1)
    else:
        html = boot + html
    return html


def bridge_handler(msg):
    cmd = str((msg or {}).get("cmd") or "").strip().lower()
    if cmd in ("done", "close"):
        try:
            import inapp_browser

            inapp_browser.close_browser()
        except Exception:
            pass
        return {"ok": True}

    if cmd == "hello":
        return {"ok": True, "title": "紫微快查"}

    if cmd == "load_json":
        path = str((msg or {}).get("path") or "").replace("\\", "/")
        if ".." in path or not path.startswith("data/") or not path.endswith(".json"):
            return {"ok": False, "error": "非法路径"}
        name = os.path.basename(path)
        if name not in DATA_FILES:
            return {"ok": False, "error": "不允许读取: " + name}
        full = os.path.join(ROOT, "data", name)
        try:
            with open(full, "r", encoding="utf-8") as f:
                return {"ok": True, "path": path, "data": json.load(f)}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    return {"ok": False, "error": "unknown cmd: " + cmd}


def run_pyto_ui():
    """Pyto：弹出内嵌浏览器，阻塞直到关闭。"""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, ROOT)

    import inapp_browser

    html = build_pyto_html()
    inapp_browser._message_handler = bridge_handler
    print("Pyto 内嵌浏览器打开紫微快查（Done 关闭）", flush=True)
    # 带目录 baseURL，减轻 opaque origin 下 storage / 交互异常
    return bool(inapp_browser.open_html(html, title="紫微快查", base_url=ROOT))


def run_http_server(port, open_browser=True):
    os.chdir(ROOT)
    if not os.path.isfile("index.html"):
        print("[错误] 目录内没有 index.html：", ROOT, file=sys.stderr)
        return 1

    try:
        port = pick_port(port)
    except RuntimeError as e:
        print("[错误]", e, file=sys.stderr)
        return 1

    with open(os.path.join(ROOT, ".dev-port"), "w", encoding="ascii") as f:
        f.write(str(port))

    handler = SimpleHTTPRequestHandler
    try:
        server = ThreadingHTTPServer(("0.0.0.0", port), handler)
    except OSError as e:
        print("[错误] 无法监听 0.0.0.0:%s — %s" % (port, e), file=sys.stderr)
        print("提示：换端口试 python serve.py 5280", file=sys.stderr)
        return 1

    url = "http://127.0.0.1:%s/" % port
    lines = [
        "========================================",
        "  紫微斗数快查",
        "========================================",
        "  目录: %s" % ROOT,
        "  监听: 0.0.0.0:%s" % port,
        "  本机: %s" % url,
    ]
    for ip in lan_ips():
        lines.append("  局域网: http://%s:%s/" % (ip, port))
    lines.extend([
        "========================================",
        "  Ctrl+C 停止服务",
        "",
    ])
    print("\n".join(lines), flush=True)

    if open_browser:
        def _open():
            time.sleep(0.6)
            webbrowser.open(url)

        threading.Thread(target=_open, daemon=True).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止。")
    finally:
        server.server_close()
    return 0


def main():
    # Windows 双击/管道下强制行缓冲，避免窗口里看不到地址
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

    parser = argparse.ArgumentParser(description="紫微斗数快查本地服务")
    parser.add_argument("port", nargs="?", type=int, default=1234, help="端口，默认 1234；占用则自动换")
    parser.add_argument("--no-browser", action="store_true", help="不自动打开浏览器")
    parser.add_argument(
        "--http",
        action="store_true",
        help="强制走 HTTP（Pyto 下默认用内嵌浏览器）",
    )
    args = parser.parse_args()

    # Pyto：内嵌 WKWebView，避免 Safari 弹出文件目录页
    if running_in_pyto() and not args.http:
        try:
            if run_pyto_ui():
                return 0
            print("[提示] 内嵌浏览器未能呈现，回退 HTTP", flush=True)
        except Exception as e:
            print("[提示] Pyto 内嵌浏览器不可用，回退 HTTP:", e, flush=True)

    return run_http_server(args.port, open_browser=not args.no_browser)


if __name__ == "__main__":
    sys.exit(main())
