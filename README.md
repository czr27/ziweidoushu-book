# 紫微斗数快查（ZiWeiDouShu-Book）

简体中文 | [English](./README_EN.md)

> 带导航目录的紫微斗数快查电子书与速查网页工具。**数据（JSON）与 UI 完全分离**，独立零外部依赖，支持 Windows 一键启动与 iOS Pyto 内嵌浏览器运行。

## 功能特性

- **结构化斗数知识库**：完整整理星曜正文（性质、十二宫、四化、庙陷、文献出处）、十二宫宫性与地支方位脏腑、星曜推算表、特殊成格与联动条件、四化含义及首字母检索索引。
- **数据与 UI 完全分离**：所有核心知识库均以标准 `data/*.json` 存储，提供配套 `ziwei` Python 数据读取接口，网页端与脚本共用同一套数据源。
- **跨平台零依赖运行**：Windows 双击 `run.bat` 即可自动分配可用端口并打开浏览器；iOS 环境下拷贝目录至 Pyto 直接运行 `serve.py`，自动以 `WKWebView`（`inapp_browser.py`）内联注入数据呈现。

## 环境要求

- **操作系统**：Windows 10 / 11，或 iOS（Pyto）
- **Python 版本**：Python 3.8+（零第三方依赖）

## 快速开始

### Windows 一键启动

双击根目录 `run.bat`，或在终端执行：

```powershell
python serve.py 5280
```

若 `5280` 端口被占用将自动顺延可用端口，并在浏览器打开界面（请勿使用 `file://` 直接打开 `index.html`）。

### Pyto / iOS 运行

将整个 `ZiWeiDouShu-Book` 目录导入 Pyto 后直接运行根目录 `serve.py`，将自动弹出内嵌 `WKWebView` 界面（点击顶部 `Done` 关闭）。如需强制启用 HTTP 模式：

```bash
python serve.py --http
```

### Python 数据接口示例

```python
from ziwei import load_all, get_star, palace_of, list_patterns

data = load_all()
star = get_star("紫微")          # 或 get_star("ziwei")
ming = palace_of("ziwei", "命宫")
```

运行自检与示例脚本：

```bash
python tools/read_data.py
python tools/smoke_test.py
```

## 目录结构

```text
ZiWeiDouShu-Book/
├── run.bat                # Windows 一键启动脚本
├── serve.py               # 本地 HTTP / Pyto 内嵌浏览器启动入口
├── inapp_browser.py       # Pyto WKWebView 桥接
├── index.html             # 快查前端页面
├── css/app.css            # 页面样式
├── js/app.js              # 前端交互与渲染逻辑
├── ziwei/                 # Python 数据读取封装包
├── data/                  # 独立 JSON 知识库（stars / palaces / patterns / sihua 等）
└── tools/                 # 数据维护、合并与自检脚本
```

## 文献依据

详见 `data/sources.json`：《紫微斗数全书》、《紫微斗数全集》、倪海厦《天纪》、子午流注。

## 更新日志

### v1.0.0 (2026-12-03)
- 初始公开发布：提供完整紫微斗数 JSON 知识库、带导航与首字母检索的离线速查网页、`ziwei` Python 数据接口及 Windows / iOS Pyto 双端运行支持。

## 作者与许可

- **作者**：[czr27](https://github.com/czr27)
- **邮箱**：[czr27@qq.com](mailto:czr27@qq.com)
- **GitHub**：https://github.com/czr27
- **开源协议**：[CC BY-NC-SA 4.0](./LICENSE)（署名-非商业性使用-相同方式共享 4.0 国际许可协议，**仅供个人学习与非商业用途，严禁任何商业使用**）

## 支持与赞赏

如果这个项目对你有帮助，欢迎点亮右上角的 **⭐ Star** 支持一下！你的鼓励是持续维护与更新的最大动力。也欢迎通过微信扫码赞赏，请作者喝杯咖啡 ☕：

<p align="center">
  <img src="https://raw.githubusercontent.com/czr27/.github/main/assets/wechat-sponsor.jpg" width="200" alt="微信赞赏码" />
</p>
