# 一键刷固件 · 电子鱼缸 + 撒食卡片

不用装 Thonny，双击就能刷。插上 USB，软件自动认出是「鱼缸」还是「撒食卡片」，然后把对应固件写进板子，最后复位并回显开机日志。

## 怎么用

1. 用 USB 线把板子插到电脑（鱼缸、卡片，一块一块来，也可以两块都插）。
2. 双击 **一键刷固件.cmd**。
3. 点「重新检测」，下拉框里会列出端口，并标出型号：
   - `COM5 - 撒食卡片 ESP32-C3`
   - `COM9 - 鱼缸 ESP32-S3`
4. 选中要刷的那一块，点「开始刷写」，确认后等进度条跑完。
5. 下面日志框会逐行显示写入的文件和板子重启后的开机日志。

刷完拔线换上电池就能用。

## 识别原理

ESP32-C3 的原生 USB 是 `VID_303A&PID_1001`，ESP32-S3 是 `VID_303A&PID_4001`，所以插上就能认出来，不用猜。
如果用的是 CH340 之类的串口芯片板子（认不出来），软件会连上去读 `os.uname().machine` 再判断。

## 命令行用法

```powershell
# 只列端口
powershell -ExecutionPolicy Bypass -File flash.ps1 -List

# 连上去问芯片型号（会短暂打断程序，问完自动复位）
powershell -ExecutionPolicy Bypass -File flash.ps1 -Probe

# 直接刷某个口
powershell -ExecutionPolicy Bypass -File flash.ps1 -Port COM5
```

## 固件放在哪

```
flasher\
  firmware\
    card\      card_config.py  main.py          （刷到 ESP32-C3）
    tank\      config.py  main.py  tank.py  ... （刷到 ESP32-S3，共 9 个）
```

改了源码之后，把新文件覆盖到这两个目录，再刷一次就行。不用改脚本。

## 注意

- 刷写时不要拔线。
- 如果板子 USB 卡住（写不进去），软件会自动复位重试一次；还不行就把板子拔下来重插。
- 鱼缸刷完会打印 `CPU 160000000 Hz`，卡片会打印 `CPU 80000000 Hz`，看到这两行说明刷对了。
- 卡片刷完的日志里会有一行 `夹角余弦 ... 采样 614 Hz`，这是正常的调试输出。

## 文件说明

| 文件 | 作用 |
|---|---|
| `一键刷固件.cmd` | 双击入口 |
| `flash.ps1` | 主程序（界面 + 命令行） |
| `firmware\card\` | 卡片固件 |
| `firmware\tank\` | 鱼缸固件 |

## 常见问题

### Q：没用过的全新板子能直接用吗？

分两种情况：

- **出厂就带 MicroPython 的板子**（合宙、微雪、DFRobot 等）→ 能，插上直接刷。
- **空白板 / 出厂是 Arduino、CircuitPython、ESP-IDF 固件的**（淘宝散装 SuperMini 基本属于这类）→ 不能直接刷，会提示「板子没有回应」或「还停在 USB 下载模式」。

原因很简单：这个工具是通过 MicroPython 自带的 raw REPL 把 .py 文件写进去的。板子里得先有 MicroPython 这个「操作系统」，工具才有地方落脚。

**一次性的准备**：用 Thonny 打开 → 菜单「运行 → 配置解释器」→ 选 ESP32 系列 → 点「安装或更新 MicroPython」→ 按提示烧一次（约 1 分钟）。烧完这块板子就永久带 MicroPython 了，以后都能用本工具一键刷。

### Q：别的型号的板子能用吗？

| 板子 | 能不能 | 说明 |
|---|---|---|
| ESP32-C3 / ESP32-S3 | ✅ 直接识别 | 现在支持的两块 |
| ESP32-C6 / S2 / H2 / 经典 ESP32 | ⚠️ 协议通用，需加目录 | 复制一份 `firmware\xxx\` 放固件，再把它的 USB ID 加进识别表 |
| RP2040 / Pico（跑 MicroPython） | ⚠️ 同上 | raw REPL 协议一样，只是 VID 不是 303A |
| Arduino / STM32 / 单片机裸机 | ❌ | 没有 MicroPython 的 REPL，得用各自的烧写器 |

识别表在 `flash.ps1` 的 `Get-EspPorts` 函数里，加一行 `if ($pid4 -eq "xxxx") { $kind = "xxx" }` 就行。认不出来的板子，程序会自动连上去读 `os.uname().machine` 兜底，所以只要跑着 MicroPython，基本都能刷。

### Q：别的电脑能用吗？

能，只要满足：

- **Windows 10 / 11**（自带 PowerShell 5.1 和 .NET，不用装任何东西）；
- ESP32-C3 / S3 是原生 USB，**免驱**，插上就识别；
- 如果用的是 CH340 串口芯片的板子，要先装 CH340 驱动；
- 执行策略已经在 `一键刷固件.cmd` 里用 `-ExecutionPolicy Bypass` 绕过了，不会被拦；
- 整个文件夹拷过去就能用（路径带中文也没问题）。

Mac / Linux 用不了（脚本是 PowerShell 写的）。要在 Mac 上用，直接用 `mpremote` 或 Thonny 传文件即可。
## 固件与板子的匹配检查

每个固件包里可以放一个 `manifest.json`，声明它是给哪块板子的：

```json
{
  "name": "撒食卡片",
  "chip": "ESP32C3",
  "expect": ["CPU", "采样"],
  "note": "ESP32-C3 SuperMini + 墨水屏 + LIS3DSH"
}
```

刷写前，工具会：

1. 先问板子「你是什么芯片」（`os.uname().machine`）；
2. 拿它和固件包声明的 `chip` 比；
3. 不一致就**停下，一个文件都不写**，并提示「固件是给 ESP32C3 的，板子是 ESP32S3」。

`expect` 是刷完之后的启动自检：软复位后抓 2.8 秒串口日志，看有没有出现这些关键词。没看到会警告「刷完但没看到预期输出」，说明固件不对或板子没启动起来。

### 别的固件包怎么加

- 放到 `firmware\任意名字\` 下（里面放 .py 文件），会自动出现在「固件包」下拉框里；
- 想让它参与匹配检查，就加一个 `manifest.json`；
- **不加也行**：工具会扫描代码猜芯片（看到 `st7789` 猜 S3，看到 `FISHFEED`/`lis3ds` 猜 C3），猜不准就标「未标注」，照样能刷，只是不做匹配检查；
- 刷成功之后，工具会**自动给这个包补一个 `manifest.json`**，记下实测到的芯片型号，以后就能参与匹配了。

界面上的「选择其它固件…」可以直接挑电脑上任意文件夹，不一定要放在 `firmware\` 里。
## 导入别人的固件包

界面上「导入固件…」按钮：选一个放了 `.py` 文件的文件夹，工具会把它**复制**进 `flasher\firmware\你的文件夹名\`，然后自动出现在下拉框里，可以像内置固件一样刷。

复制的时候会顺手生成一份 `manifest.json`：

- `name` 用文件夹名；
- `chip` 优先沿用原来 manifest 里的，没有就扫代码猜（`st7789` → S3，`FISHFEED` → C3）；
- 猜不出来就留空，刷写时仍会先问板子芯片再提示，不会盲刷。

命令行也能导入：

```powershell
powershell -ExecutionPolicy Bypass -File flash.ps1 -Import "D:\我的固件"
```

重名会自动加后缀（`我的固件-2`），不会覆盖已有的包。