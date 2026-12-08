<div align="center">

# 🐟 ASCII 电子鱼缸

**一块玻璃缸，里面游着几条字符画小鱼；拿着卡片对着缸口晃两下，缸里就落下几粒像素鱼食。**

[![MicroPython](https://img.shields.io/badge/MicroPython-1.29-2b2728?logo=python&logoColor=white)](https://micropython.org)
[![ESP32-C3](https://img.shields.io/badge/ESP32--C3-SuperMini-e7352c)](https://www.espressif.com)
[![ESP32-S3](https://img.shields.io/badge/ESP32--S3-SuperMini-e7352c)](https://www.espressif.com)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

<img src="img/hero.png" width="520" alt="电子鱼缸">

</div>

---

## 这是什么

一个手掌大小的桌面摆件，由两部分组成：

- **鱼缸**：78 × 78 × 96 mm。顶上嵌了一块 25.4 mm 的分光棱镜，把 1.3 寸屏幕上的字符画小鱼"折"进棱镜里，看起来像悬在半空。缸身四周是散热格栅，底盖预留风扇位，内置 18650 电池与充放电模块，插上 Type-C 就能充。
- **喂食卡片**：104 × 76 × 12 mm。正面是一块 2.7 寸墨水屏，显示 `FISH FOOD` 和状态；内置三轴加速度计，对着缸口晃两下，就通过 ESP-NOW 把"撒食"指令发给鱼缸。

两者之间没有任何连线，隔着几米也能用。

## ✨ 特性

- 🪄 **悬浮成像** —— 分光棱镜 + 45° 半透半反，鱼像浮在玻璃里
- 📡 **无线喂食** —— ESP-NOW 广播，卡片晃一下就落食，不用对准
- 🐠 **双击召唤** —— 双击卡片按钮，鱼缸里游进来一条新鱼
- 🔋 **全内置供电** —— 两块板子都带电池，插 Type-C 充电，拔线即用
- 🖨 **参数化外壳** —— 纯 numpy 写的体素 CSG 引擎，改几个数字就能重新生成 STL
- ⚡ **一键刷固件** —— 自动识别板子型号、校验固件是否匹配、刷完自检

## 🎬 玩法

| 动作 | 结果 |
| --- | --- |
| 拿着卡片对着缸口**晃两下** | 缸里落下几粒鱼食，小鱼游过去吃 |
| **双击**卡片正面的按钮 | 鱼缸里游进来一条新鱼（卡片 LED 亮 0.8 秒） |
| **短按**按钮 | 撒一次鱼（不用晃） |
| **长按 2 秒** | 重记当前卡片姿态 |
| 放着不管 | 鱼自己游、自己冒泡、自己找食吃 |

## 🖼 预览

| 鱼缸 | 喂食卡片 |
| --- | --- |
| <img src="img/hero.png" width="300"> | <img src="img/card.png" width="300"> |

| 鱼缸内部布局 | 卡片内部布局 |
| --- | --- |
| <img src="img/layout_tank.png" width="300"> | <img src="img/layout_card.png" width="300"> |

## 🔧 硬件

### 鱼缸

| 件 | 型号 | 说明 |
| --- | --- | --- |
| 主控 | ESP32-S3 SuperMini | 驱动屏幕 + 收 ESP-NOW |
| 屏幕 | 1.3" ST7789 240×240 | SPI，7 针 |
| 光学 | 合胶分光棱镜 25.4 mm | 45° 半透半反 |
| 电池 | 18650（带保护板） | 约 3000 mAh |
| 电源 | 5V 充放电一体模块 | Type-C 进、5V 1A 出 |
| 保护 | SS34 + 1.5A PTC | 防倒灌、防短路 |
| 其他 | KCD1 船型开关、4010 风扇（可选） | 开关开孔 15 × 10.5 |

### 喂食卡片

| 件 | 型号 | 说明 |
| --- | --- | --- |
| 主控 | ESP32-C3 SuperMini | 采样 + 无线 |
| 屏幕 | 2.7" 墨水屏 264×176 | 黑白，局部刷新 0.3 s |
| 传感器 | LIS3DSH / LIS3DH | 三轴加速度，I²C 400 kHz |
| 电池 | 402030 锂电 300 mAh | 藏在屏幕后面 |
| 充电 | TP4056 Type-C | 带过充过放保护 |
| 其他 | SS-12D00 拨动开关、6×6 轻触 | 侧边开关、正面按钮 |

接线图见 [安装教程](docs/安装教程.md)。

## 🖨 外壳

两个外壳都是参数化生成的，不依赖任何 CAD 软件：

- `hardware/voxel.py` —— 自写的体素 CSG 引擎（布尔加/减、圆角棱柱、贪心网格化、光线步进渲染），只用 numpy
- `hardware/gen_tank.py` —— 鱼缸，78 × 78 × 96 mm，约 103 g PLA
- `hardware/gen_card.py` —— 卡片，104 × 76 × 12 mm，约 44 g PLA
- `hardware/stl/` —— 直接可打印的 STL

```bash
python hardware/gen_tank.py   # 重新生成鱼缸 STL + 渲染图
python hardware/gen_card.py   # 重新生成卡片 STL + 渲染图
```

## 📁 仓库结构

```
.
├── firmware/           # 固件源码（板上跑的就是这些）
│   ├── card/           # 喂食卡片 ESP32-C3
│   └── tank/           # 鱼缸 ESP32-S3
├── hardware/           # 外壳生成脚本 + STL
│   ├── voxel.py
│   ├── gen_tank.py
│   ├── gen_card.py
│   └── stl/
├── tools/flasher/      # Windows 一键刷固件工具
├── docs/               # 安装教程、项目介绍
└── img/                # 渲染图与示意图
```

## 🚀 快速开始

1. **打印** —— 5 个 STL，3 道外墙、20% 填充，卡片主体建议加 brim；
2. **焊接** —— 每个部件 4～10 根线，照 [接线图](docs/安装教程.md) 焊；
3. **烧录** —— 双击 `tools/flasher/一键刷固件.cmd`，选端口，开始刷写；
4. **组装** —— M3 × 8 自攻螺丝 ×8（鱼缸）、M2 × 6 自攻 ×4（卡片）。

完整步骤、常见问题都在 [docs/安装教程.md](docs/安装教程.md)。

> 不想用一键工具也行：用 Thonny 把 `firmware/card/*.py` 传到卡片根目录、`firmware/tank/*.py` 传到鱼缸根目录即可。

## 🧰 刷固件工具

`tools/flasher/` 是给这两块板子写的小工具：插上 USB，双击 `一键刷固件.cmd`，选好端口点一下就刷完。Windows 10 / 11 免装环境（自带 PowerShell 5.1，C3/S3 的原生 USB 免驱）。

**它会自己做的事**

| 环节 | 做了什么 |
| --- | --- |
| 认板子 | 读 USB 的 VID/PID：`303A:1001` → 卡片 ESP32-C3，`303A:4001` → 鱼缸 ESP32-S3；蓝牙虚拟串口（COM3/4/6/7）自动过滤 |
| 认不出时 | 连上去问一句 `os.uname().machine` 兜底 |
| 刷之前 | 比对「固件包声明的芯片」和「板子的芯片」，不一致直接停，**一个文件都不写** |
| 刷的过程 | 每个文件 base64 分块写进板子，写完回读字节数核对 |
| 刷之后 | 软复位，抓 2.8 秒开机日志，检查有没有出现该固件应有的关键词（如 `CPU 80000000 Hz`） |
| 出错时 | 端口被占用 / 板子还停在 USB 下载模式 / 里面没有 MicroPython，三种情况给三种不同的提示 |

**三种用法**

1. 双击 `一键刷固件.cmd`（图形界面，推荐）；
2. 命令行：

```powershell
.\flash.ps1 -List               # 列出串口和固件包
.\flash.ps1 -Probe              # 只识别，不刷
.\flash.ps1 -Port COM5          # 自动挑匹配的固件包刷写
.\flash.ps1 -Port COM9 -Force   # 忽略型号检查，强刷
.\flash.ps1 -Import "D:\某固件"  # 导入别人的固件包
```

3. 整个文件夹拷到别的电脑，双击就能用；往 `firmware\某名字\` 里丢一份 `.py`，它就会出现在列表里。

**为什么不用 esptool**：这两块板子跑的是 MicroPython，固件是一个个 `.py` 文件，不是 `.bin`。工具走 MicroPython 的 raw REPL 通道，把文件直接写进板子的文件系统——不需要编译、不需要进下载模式、不用装驱动。

## 🧠 实现要点

**撒食识别**：不是"振动超过阈值就记一次"，而是按"一段冲击"算——加速度计跑 400 Hz，主循环全速读（实测 614 Hz 采样）；合加速度偏离 1g 超过 0.4g 开始记一段，间隔小于 300 ms 的合并；整段只算一次晃动，峰值要过 0.8g 才算数；攒够 2 次撒一份，余数结转。

**通信**：ESP-NOW 广播包，包头区分 `FISHFEED` 与 `FISHSWIM`，接收端各自去重，丢包重发也不会多撒。

**省电**：鱼缸 240 → 160 MHz（fps 反而更稳），卡片 160 → 80 MHz（采样仍有 614 Hz）。

**刷写工具**：按 USB 的 VID/PID 认板子，刷前比对固件包声明的芯片型号，不匹配一个文件都不写；刷完抓开机日志做自检。

## 🗺 路线图

- [ ] 鱼缸内加温度传感器，屏幕上显示水温
- [ ] 多张卡片对应不同鱼种（喂食 = 召唤）
- [ ] 墨水屏显示"今日投喂记录"
- [ ] 温控风扇

## 🙏 致谢

这个项目站在别人的肩膀上，三件事必须说清楚：

**1. 鱼缸端固件来自 Discontent 的 ASCII-TANK**

`firmware/tank/` 里的字符画显示代码（`tank.py`、`st7789.py`、`glyphs.py`、`screen_esp32.py` 等）来自 **Discontent** 开源的 **ASCII-TANK** 项目，MIT 协议，Copyright (c) 2026 Discontent。撒食卡片的初版固件也出自同一仓库的 `FISH FOOD/` 目录，我在它上面重写了撒食识别、加了双击让鱼进缸、降了频。

**2. ASCII 鱼缸这个玩法的源头是 Pete**

ASCII-TANK 的 README 里写明，灵感来自 **Pete（@_re_pete）** 的 ASCII 电子鱼缸视频。往上追，这条线还有 OpenGhost 等开源硬件项目——我只是这条链上最新的一环。

**3. 字体和交互**

- 鱼缸里平滑字体的字符数据用 **DejaVu Sans Mono Bold** 渲染生成，许可见 [Bitstream Vera License](https://dejavu-fonts.github.io/License.html)；
- 「拿卡片对着缸口晃一晃就落食」这个交互，是看了 B 站 [@Chiphome芯片之家 的视频](https://www.bilibili.com/video/BV1gnyJziEtv/) 才想到的。

完整授权文本见 [THIRD_PARTY.md](THIRD_PARTY.md)。

我自己加/改的部分：撒食识别算法（冲击段判定）、双击召唤（`FISHSWIM` 协议 + 鱼缸端 `swim_in()`）、双板降频、3D 外壳（含体素 CSG 引擎）、接线图与安装教程、一键刷固件工具。

## 📄 License

[MIT](LICENSE)
