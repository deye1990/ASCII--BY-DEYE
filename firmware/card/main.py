import os
import time
import struct
import machine
import network
import espnow
from machine import Pin, I2C

import card_config as C

# 降频：先设主频，再初始化 I2C / 无线，避免外设按旧频率配好
try:
    machine.freq(C.CPU_HZ)
except Exception:
    pass
print("CPU", machine.freq(), "Hz")

BCAST = b"\xff\xff\xff\xff\xff\xff"

try:
    import cal
    OFFSET = cal.OFFSET
    SCALE = cal.SCALE
except ImportError:
    OFFSET = (0.0, 0.0, 0.0)
    SCALE = (16384.0, 16384.0, 16384.0)
    print("没找到 cal.py，先用默认校准值，建议先跑 imu_cal.py")

led = Pin(C.PIN_LED, Pin.OUT)
led.value(1 - C.LED_ON)
btn = Pin(C.PIN_BTN, Pin.IN, Pin.PULL_UP)

sta = network.WLAN(network.STA_IF)
sta.active(True)
e = espnow.ESPNow()
e.active(True)
e.add_peer(BCAST)

seq = os.urandom(1)[0]
led_off_at = 0
led_lit = False

i2c = I2C(0, sda=Pin(C.PIN_SDA), scl=Pin(C.PIN_SCL), freq=400000)


def imu_init():
    found = i2c.scan()
    for a in (0x1D, 0x1E):
        if a in found and i2c.readfrom_mem(a, 0x0F, 1)[0] == 0x3F:
            # CTRL_REG4：ODR=400 Hz，BDU=1，X/Y/Z 全开
            i2c.writeto_mem(a, 0x20, bytes([C.ODR_REG4]))
            i2c.writeto_mem(a, 0x24, bytes([0x00]))   # 量程 ±2g，对应 16384 计数/g
            i2c.writeto_mem(a, 0x25, bytes([0x10]))
            time.sleep_ms(50)
            return a
    return None


addr = imu_init()


def read_g():
    r = struct.unpack("<hhh", i2c.readfrom_mem(addr, 0x28, 6))
    return ((r[0] - OFFSET[0]) / SCALE[0],
            (r[1] - OFFSET[1]) / SCALE[1],
            (r[2] - OFFSET[2]) / SCALE[2])


def length(v):
    return (v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) ** 0.5


def blink(n):
    for _ in range(n):
        led.value(C.LED_ON)
        time.sleep_ms(120)
        led.value(1 - C.LED_ON)
        time.sleep_ms(120)


def _send(key, led_ms=200):
    global seq, led_off_at, led_lit
    seq = (seq + 1) & 0xFF
    msg = key + bytes([seq])
    for _ in range(C.SEND_REPEAT):
        try:
            e.send(BCAST, msg)
        except OSError as ex:
            print("发送出错:", ex)
        time.sleep_ms(C.SEND_GAP_MS)
    led.value(C.LED_ON)
    led_lit = True
    led_off_at = time.ticks_add(time.ticks_ms(), led_ms)
    return seq


def send_feed():
    s = _send(C.FEED_KEY, 200)
    print("已发送撒鱼食，序号", s)


def send_swim():
    # 长亮 0.8 秒表示"鱼进缸"，和撒食的短闪区分开
    s = _send(C.SWIM_KEY, 800)
    print("已发送鱼进缸，序号", s)


def capture_ref():
    avg = [0.0, 0.0, 0.0]
    for _ in range(10):
        s = [0.0, 0.0, 0.0]
        lo = [9.0, 9.0, 9.0]
        hi = [-9.0, -9.0, -9.0]
        for _ in range(40):
            g = read_g()
            for i in range(3):
                s[i] += g[i]
                if g[i] < lo[i]:
                    lo[i] = g[i]
                if g[i] > hi[i]:
                    hi[i] = g[i]
            time.sleep_ms(10)
        avg = [s[0] / 40, s[1] / 40, s[2] / 40]
        if max(hi[i] - lo[i] for i in range(3)) < 0.15:
            break
        print("姿势没放稳，重新记")
    return avg


def load_pose():
    try:
        import pose
        v = pose.REF
        return [v[0], v[1], v[2]]
    except Exception:
        return None


def save_pose(v):
    try:
        with open("pose.py", "w") as f:
            f.write("REF = (%.4f, %.4f, %.4f)\n" % (v[0], v[1], v[2]))
    except OSError as ex:
        print("姿势没存成:", ex)


lp = [0.0, 0.0, 1.0]
ref_u = [0.0, 0.0, 1.0]


def set_pose():
    global lp, ref_u, flipped, hits, sess_hits, sess_feeds
    global in_burst, flip_at
    time.sleep_ms(500)
    avg = capture_ref()
    n = length(avg)
    ref_u = [avg[0] / n, avg[1] / n, avg[2] / n]
    save_pose(ref_u)
    lp = list(avg)
    flipped = False
    flip_at = time.ticks_ms()
    in_burst = False
    hits = 0
    sess_hits = 0
    sess_feeds = 0
    blink(2)
    print("姿势已保存")


if addr is None:
    print("没找到加速度计，只能用 BOOT 键发送，先跑 imu_test.py 检查")
else:
    saved = load_pose()
    if saved is not None:
        ref_u = saved
        lp = list(saved)
        print("已读取保存的姿势，开机不用再静止")
    else:
        led.value(C.LED_ON)
        print("还没有保存的姿势，请把卡片放在平时拿的姿势，别动，正在记")
        lp = capture_ref()
        n = length(lp)
        ref_u = [lp[0] / n, lp[1] / n, lp[2] / n]
        save_pose(ref_u)
        led.value(1 - C.LED_ON)
        print("姿势已记下并保存，合力 %.2f" % n)

print("短按喂食，双击让鱼进缸，长按 2 秒重记姿势")

flipped = False
flip_at = 0
last_feed = 0
hits = 0
sess_hits = 0
sess_feeds = 0
in_burst = False
burst_start = 0
burst_last = 0
burst_peak = 0.0
burst_flipped = False
dot = 1.0
dyn = 0.0
last_dbg = 0
btn_prev = btn.value()   # 按开机的真实电平初始化，否则会凭空吃一次"按下"
press_at = 0
hold_marked = False
clicks = 0
click_at = 0
prev_ms = time.ticks_ms()
boot_at = prev_ms
samp_n = 0
samp_t = prev_ms
hz = 0

while True:
    now = time.ticks_ms()
    dt = time.ticks_diff(now, prev_ms)
    if dt > 0:
        prev_ms = now

    b = btn.value()
    if b == 0 and btn_prev == 1:
        press_at = now
        hold_marked = False
    elif b == 0:
        if (not hold_marked and addr is not None
                and time.ticks_diff(now, press_at) >= C.POSE_HOLD_MS):
            hold_marked = True
            clicks = 0          # 长按优先，取消还没结算的单击
            led.value(C.LED_ON)
            print("松手就保存当前姿势")
    elif btn_prev == 0:
        held = time.ticks_diff(now, press_at)
        if time.ticks_diff(now, boot_at) < C.BOOT_MUTE_MS:
            pass                # 开机那一下（USB 插拔/上电抖动）不理会
        elif hold_marked:
            led.value(1 - C.LED_ON)
            clicks = 0
            set_pose()
        elif held < C.SHORT_PRESS_MS and C.BTN_FEED:
            if clicks == 1 and time.ticks_diff(now, click_at) <= C.DOUBLE_MS:
                clicks = 0
                send_swim()
            else:
                clicks = 1
                click_at = now
    btn_prev = b

    # 单击：等过双击窗口再撒食，好让"双击"有机会被认出来
    if clicks == 1 and time.ticks_diff(now, click_at) > C.DOUBLE_MS:
        clicks = 0
        send_feed()

    if addr is not None:
        try:
            gx, gy, gz = read_g()
        except OSError as ex:
            addr = imu_init()
            in_burst = False
            if addr is None:
                print("加速度计掉线，稍后重试:", ex)
            else:
                print("加速度计重新连上了，拿稳后长按按钮 2 秒可重记姿势")
            time.sleep_ms(200)
            continue

        # 重力低通：按实际 dt 换算系数，采样快慢变化时时间常数不变
        a = dt / C.TAU_MS
        if a > 1.0:
            a = 1.0
        lp[0] += a * (gx - lp[0])
        lp[1] += a * (gy - lp[1])
        lp[2] += a * (gz - lp[2])
        n = length(lp)
        if n > 0.2:
            dot = (lp[0] * ref_u[0] + lp[1] * ref_u[1] + lp[2] * ref_u[2]) / n
        dyn = length((gx - lp[0], gy - lp[1], gz - lp[2]))

        samp_n += 1
        if time.ticks_diff(now, samp_t) >= 2000:
            hz = samp_n * 1000 // time.ticks_diff(now, samp_t)
            samp_n = 0
            samp_t = now

        if in_burst:
            pass  # 晃动中不改姿态：甩动会让 dot 乱跳，别把"倒过来"冲掉
        elif not flipped and dot < C.FLIP_ON:
            flipped = True
            flip_at = now
            print("倒过来了")
        elif flipped and dot > C.FLIP_OFF:
            flipped = False
            flip_at = now
            print("放回去了")

        # 晃动识别：一次晃动 = 一段连续的冲击，间隔小于 BURST_GAP_MS 的合并
        if dyn > C.SHAKE_G:
            if not in_burst:
                in_burst = True
                burst_start = now
                burst_peak = dyn
                burst_flipped = flipped
            elif dyn > burst_peak:
                burst_peak = dyn
            burst_last = now
        elif in_burst and time.ticks_diff(now, burst_last) >= C.BURST_GAP_MS:
            in_burst = False
            dur = time.ticks_diff(burst_last, burst_start)
            why = None
            if C.REQUIRE_FLIP and not (flipped or burst_flipped):
                why = "没倒过来"
            elif C.REQUIRE_FLIP and time.ticks_diff(burst_start, flip_at) < C.SETTLE_MS:
                why = "刚翻转"
            elif burst_peak < C.MIN_PEAK_G:
                why = "太轻"
            elif time.ticks_diff(burst_start, boot_at) < C.BOOT_MUTE_MS:
                why = "刚开机"
            elif time.ticks_diff(burst_start, last_feed) < C.FEED_LOCKOUT_MS:
                why = "刚撒完"
            if why is None:
                sess_hits += 1
                hits += 1
                print("晃动 %d  峰值 %.2f g  %d ms  攒 %d/%d" % (
                    sess_hits, burst_peak, dur, hits, C.SHAKES))
                if hits >= C.SHAKES:
                    hits -= C.SHAKES
                    if C.MAX_FEEDS == 0 or sess_feeds < C.MAX_FEEDS:
                        sess_feeds += 1
                        send_feed()
                        last_feed = time.ticks_ms()
            elif burst_peak >= 1.5:
                print("忽略 %.2f g：%s" % (burst_peak, why))

        if sess_hits > 0 and time.ticks_diff(now, burst_last) >= C.QUIET_MS:
            print("这一轮：晃动 %d 次，撒 %d 次，攒着 %d/%d" % (
                sess_hits, sess_feeds, hits, C.SHAKES))
            sess_hits = 0
            sess_feeds = 0

        if C.DEBUG and time.ticks_diff(now, last_dbg) >= C.DEBUG_MS:
            last_dbg = now
            print("夹角余弦 %+.2f  倒过来 %d  偏离 %.2f  采样 %d Hz  计数 %d" % (
                dot, flipped, dyn, hz, hits))

    if led_lit and time.ticks_diff(now, led_off_at) >= 0:
        led.value(1 - C.LED_ON)
        led_lit = False
