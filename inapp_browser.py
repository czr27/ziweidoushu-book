"""
Pyto 内嵌 WKWebView + JS bridge（对齐 financial-calc / market_calc）。

导航栏右侧 Done 可关闭；JS 通过 webkit.messageHandlers.zwbridge 调 Python。
"""

from __future__ import annotations

import json
import threading
import time

_nav = None
_webview = None
_on_close = None
_message_handler = None  # callable(dict) -> dict | None
_heartbeat_stop = threading.Event()
_bridge_proxy = None
_BRIDGE_NAME = "zwbridge"


def close_browser():
    global _nav
    nav = _nav
    if nav is None:
        return
    try:
        from mainthread import mainthread

        @mainthread
        def _dismiss():
            try:
                nav.dismissViewControllerAnimated_completion_(True, None)
            except Exception:
                try:
                    nav.dismissViewControllerAnimated(True, completion=None)
                except Exception as e:
                    print("dismiss failed:", e)

        _dismiss()
    except Exception as e:
        print("close_browser:", e)


def eval_js(code: str) -> None:
    wv = _webview
    if wv is None:
        return
    try:
        from mainthread import mainthread

        @mainthread
        def _run():
            try:
                wv.evaluateJavaScript_completionHandler_(code, None)
            except Exception as e:
                print("eval_js failed:", e)

        _run()
    except Exception as e:
        print("eval_js:", e)


def bridge_reply(req_id: str, result: dict) -> None:
    payload = json.dumps(result, ensure_ascii=False)
    rid = json.dumps(req_id)
    eval_js(f"window.__bridgeReply && window.__bridgeReply({rid}, {payload});")


def _start_heartbeat():
    _heartbeat_stop.clear()

    def loop():
        try:
            from mainthread import mainthread
        except Exception:
            return
        while not _heartbeat_stop.is_set():
            try:

                @mainthread
                def _tick():
                    pass

                _tick()
            except Exception:
                pass
            time.sleep(0.05)

    threading.Thread(target=loop, daemon=True).start()


def _stop_heartbeat():
    _heartbeat_stop.set()


def open_html(html: str, title: str = "紫微快查", base_url: str = None) -> bool:
    """
    用 loadHTMLString 打开内嵌页，阻塞直到关闭。
    调用前设置 inapp_browser._message_handler = fn(dict)->dict
    base_url: 建议传项目目录 file://，避免 opaque origin 下 storage/路由异常。
    """
    return _open_browser(title=title, html=html, base_url=base_url)


def open_url(url: str, title: str = "紫微排盘") -> bool:
    """用 loadRequest 打开本地 HTTP 页（排盘 UI 等），阻塞直到关闭。快查仍用 open_html。"""
    return _open_browser(title=title, page_url=url)


def _open_browser(
    title: str = "紫微快查",
    html: str = None,
    base_url: str = None,
    page_url: str = None,
) -> bool:
    global _nav, _webview, _bridge_proxy
    try:
        from rubicon.objc import ObjCClass, objc_method, SEL, send_super, py_from_ns
        from mainthread import mainthread
        import pyto_ui as ui

        UIViewController = ObjCClass("UIViewController")
        UINavigationController = ObjCClass("UINavigationController")
        UIBarButtonItem = ObjCClass("UIBarButtonItem")
        UIColor = ObjCClass("UIColor")
        WKWebView = ObjCClass("WKWebView")
        WKWebViewConfiguration = ObjCClass("WKWebViewConfiguration")
        NSObject = ObjCClass("NSObject")
        NSString = ObjCClass("NSString")
        NSURL = ObjCClass("NSURL")
        NSURLRequest = ObjCClass("NSURLRequest")
    except Exception as e:
        print("in-app browser imports failed:", e)
        return False

    html_text = str(html or "")
    page_url_text = str(page_url or "").strip()
    base_nsurl = None
    if base_url and not page_url_text:
        try:
            path = str(base_url)
            if path.startswith("file:"):
                base_nsurl = NSURL.URLWithString_(path)
            else:
                if not path.endswith("/"):
                    path = path + "/"
                base_nsurl = NSURL.fileURLWithPath_isDirectory_(path, True)
        except Exception as e:
            print("base_url resolve failed:", e)
            base_nsurl = None

    class BridgeProxy(NSObject):
        @objc_method
        def userContentController_didReceiveScriptMessage_(self, controller, message):
            try:
                body = message.body
                try:
                    body = py_from_ns(body)
                except Exception:
                    pass
                if isinstance(body, str):
                    try:
                        body = json.loads(body)
                    except Exception:
                        body = {"cmd": "raw", "data": body}
                if not isinstance(body, dict):
                    body = {"cmd": "unknown", "data": str(body)}

                req_id = str(body.get("id") or "")
                handler = _message_handler

                def _run_handler(b=body, rid=req_id, h=handler):
                    result = {"ok": False, "error": "no handler"}
                    if callable(h):
                        try:
                            result = h(b) or {"ok": True}
                        except Exception as e:
                            print("bridge handler error:", e)
                            result = {"ok": False, "error": str(e)}
                    if rid:
                        bridge_reply(rid, result)

                threading.Thread(target=_run_handler, daemon=True).start()
            except Exception as e:
                print("bridge message error:", e)

    class BrowserVC(UIViewController):
        @objc_method
        def viewDidLoad(self):
            global _webview, _bridge_proxy
            send_super(__class__, self, "viewDidLoad")
            self.title = title
            try:
                self.view.backgroundColor = UIColor.systemBackgroundColor()
            except Exception:
                pass

            config = WKWebViewConfiguration.alloc().init()
            try:
                proxy = BridgeProxy.alloc().init()
                _bridge_proxy = proxy
                config.userContentController.addScriptMessageHandler_name_(proxy, _BRIDGE_NAME)
            except Exception as e:
                print("addScriptMessageHandler failed:", e)

            wv = WKWebView.alloc().initWithFrame_configuration_(self.view.bounds, config)
            try:
                wv.autoresizingMask = (1 << 1) | (1 << 4)
            except Exception:
                pass
            self.view.addSubview_(wv)
            self.webview = wv
            _webview = wv

            if page_url_text:
                try:
                    ns_url = NSURL.URLWithString_(page_url_text)
                    req = NSURLRequest.requestWithURL_(ns_url)
                    wv.loadRequest_(req)
                except Exception as e:
                    print("loadRequest failed:", e)
            else:
                try:
                    ns_html = NSString.stringWithString_(html_text)
                    wv.loadHTMLString_baseURL_(ns_html, base_nsurl)
                except Exception:
                    try:
                        wv.loadHTMLString_baseURL_(html_text, base_nsurl)
                    except Exception:
                        wv.loadHTMLString_baseURL_(html_text, None)

            # UIBarButtonSystemItemDone = 0
            done = UIBarButtonItem.alloc().initWithBarButtonSystemItem_target_action_(
                0, self, SEL("closeBrowser")
            )
            self.navigationItem.rightBarButtonItem = done

        @objc_method
        def viewDidLayoutSubviews(self):
            send_super(__class__, self, "viewDidLayoutSubviews")
            wv = getattr(self, "webview", None)
            if wv is not None:
                wv.frame = self.view.bounds

        @objc_method
        def closeBrowser(self):
            if callable(_on_close):
                try:
                    _on_close()
                except Exception:
                    pass
            self.dismissViewControllerAnimated_completion_(True, None)

    presented = {"ok": False, "err": None}
    _start_heartbeat()

    @mainthread
    def show():
        global _nav, _webview
        try:
            vc = BrowserVC.alloc().init().autorelease()
            nav = UINavigationController.alloc().initWithRootViewController_(vc).autorelease()
            _nav = nav
            presented["ok"] = True
            ui.show_view_controller(nav)
        except Exception as e:
            presented["err"] = e
            print("show_view_controller failed:", e)
        finally:
            _nav = None
            _webview = None
            _stop_heartbeat()

    show()
    if presented["err"] is not None:
        return False
    return presented["ok"]
