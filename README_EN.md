# ZiWeiDouShu-Book (紫微斗数快查)

[简体中文](./README.md) | English

> An offline, zero-dependency Zi Wei Dou Shu (Purple Star Astrology) interactive reference book and knowledge base. **JSON data and UI are cleanly decoupled**, supporting one-click launch on Windows and embedded `WKWebView` execution in Pyto on iOS.

## Features

- **Structured Knowledge Base**: Organized star profiles (attributes across 12 palaces, Four Transformations / Si Hua, brightness tables, classical citations), 12-palace meanings, earthly branch / meridian mappings, formation patterns, and initial-letter search index.
- **Decoupled Data & UI**: All classical data resides in clean `data/*.json` files with a shared `ziwei` Python loader package (`load_all`, `get_star`, `palace_of`, `list_patterns`).
- **Cross-Platform & Zero External Dependencies**: Double-click `run.bat` on Windows (auto-selects an available port and opens your browser), or copy the folder into Pyto on iOS and run `serve.py` directly via `inapp_browser.py`.

## Requirements

- **OS**: Windows 10 / 11 or iOS (Pyto)
- **Python**: Python 3.8+ (standard library only, no third-party packages required)

## Quick Start

### Windows

Double-click `run.bat`, or run in terminal:

```powershell
python serve.py 5280
```

It automatically falls back to the next free port if `5280` is occupied and opens your default browser (do not open `index.html` directly via `file://`).

### Pyto / iOS

Copy the `ZiWeiDouShu-Book` directory into Pyto and run `serve.py`. It opens an embedded `WKWebView` with inlined `data/*.json` (tap `Done` to close). To force HTTP mode:

```bash
python serve.py --http
```

### Python Data API

```python
from ziwei import load_all, get_star, palace_of, list_patterns

data = load_all()
star = get_star("紫微")          # or get_star("ziwei")
ming = palace_of("ziwei", "命宫")
```

Run sample reader & smoke tests:

```bash
python tools/read_data.py
python tools/smoke_test.py
```

## Project Structure

```text
ZiWeiDouShu-Book/
├── run.bat                # Windows one-click launcher
├── serve.py               # Local HTTP / Pyto embedded browser entrypoint
├── inapp_browser.py       # Pyto WKWebView bridge
├── index.html             # Interactive reference book UI
├── css/app.css            # Stylesheet
├── js/app.js              # Frontend search, navigation & rendering
├── ziwei/                 # Python data loader package
├── data/                  # Decoupled JSON knowledge base (stars, palaces, patterns, sihua, etc.)
└── tools/                 # Data maintenance and smoke-test scripts
```

## Classical Sources

See `data/sources.json` for references including *Zi Wei Dou Shu Quan Shu*, *Zi Wei Dou Shu Quan Ji*, and Ni Haixia's *Tian Ji*.

## Changelog

### v1.0.0 (2026-12-03)
- Initial public release with the decoupled JSON knowledge base, interactive offline reference UI, `ziwei` Python API, and Windows / Pyto iOS dual-platform support.

## Author & License

- **Author**: [czr27](https://github.com/czr27)
- **Email**: [czr27@qq.com](mailto:czr27@qq.com)
- **GitHub**: https://github.com/czr27
- **License**: [CC BY-NC-SA 4.0](./LICENSE) (Attribution-NonCommercial-ShareAlike 4.0 International — **Strictly for personal study and non-commercial use only**)

## Support & Sponsor

If you find this project helpful, please consider giving it a **⭐ Star** in the top-right corner! Your support keeps this project alive and growing. You can also buy the author a coffee via WeChat Sponsor ☕:

<p align="center">
  <img src="https://raw.githubusercontent.com/czr27/.github/main/assets/wechat-sponsor.jpg" width="200" alt="WeChat Sponsor QR Code" />
</p>
