# 第三方组件与授权

本仓库包含、或衍生自以下第三方作品。原始授权文本一并保留如下。

---

## ASCII-TANK（含 ASCII-Fish 与 FISH FOOD）

- **作者**：Discontent
- **授权**：MIT License，Copyright (c) 2026 Discontent
- **用于本仓库**：`firmware/tank/` 全部、`firmware/card/` 的初版基础

本仓库对你的原始代码做了修改，包括但不限于：重写撒食识别算法、新增 `FISHSWIM` 协议与鱼缸端 `swim_in()`、修改 `feed_rx.poll()` 的返回格式、调整两块板子的运行频率。

```
MIT License

Copyright (c) 2026 Discontent

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## Pete（@_re_pete）— ASCII 电子鱼缸

ASCII-TANK 的灵感来源，也是这一波"赛博鱼缸"的源头之一：

- <https://x.com/_re_pete>

本仓库不包含其代码，仅在此致意。

---

## DejaVu 字体

`firmware/tank/fontdata.py` 里的平滑字体字符数据，是用 **DejaVu Sans Mono Bold** 渲染生成的位图。

- **授权**：Bitstream Vera License（允许自由使用、修改、分发，需保留版权声明）
- **许可全文**：<https://dejavu-fonts.github.io/License.html>

---

## B 站 @Chiphome芯片之家

「拿卡片对着缸口晃一晃就落食」的交互灵感来源：

- <https://www.bilibili.com/video/BV1gnyJziEtv/>

---

## 其他

- **MicroPython**（MIT）—— 运行环境
- **MicroPython 的 espnow / machine 模块** —— 由 Espressif 贡献
