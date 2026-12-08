PIN_SDA = 4
PIN_SCL = 5
PIN_LED = 8
LED_ON = 0
PIN_BTN = 9

# CPU 主频：160 MHz 全速跑时采到 ~826 Hz，纯属浪费；
# 80 MHz 仍然远高于 400 Hz 的 ODR，晃动幅度和计数都不受影响。
CPU_HZ = 80_000_000

FEED_KEY = b"FISHFEED1"
SWIM_KEY = b"FISHSWIM1"      # 双击：让鱼游进缸（鱼缸端按包头区分）

BTN_FEED = True
SHORT_PRESS_MS = 1000        # 短按 = 撒一份
POSE_HOLD_MS = 2000          # 长按 = 重记姿势
DOUBLE_MS = 350              # 两次短按间隔小于这个值 = 双击（让鱼进缸）

SEND_REPEAT = 3
SEND_GAP_MS = 20

# ---- 采样 ----
# 原来 CTRL_REG4 = 0x6F 是 100 Hz，再配合 LOOP_MS = 10 的主循环，
# 手抖一下只有 10~20 ms 的峰，经常整个被漏掉。这里提到 400 Hz 并全速读。
ODR_REG4 = 0x7F        # CTRL_REG4：ODR=400 Hz，BDU=1，X/Y/Z 全开

# 重力低通的等效时间常数（ms）。按每个样本的实际 dt 换算 alpha，
# 所以采样率变了也不用改算法。
TAU_MS = 200

# ---- 姿态 ----
FLIP_ON = -0.5         # 夹角余弦低于这个值 → 认为倒过来了
FLIP_OFF = 0.10        # 高于这个值 → 认为放回去了（原来 -0.15 太窄，甩两下就退出）
SETTLE_MS = 400        # 翻转后多久才开始计晃动（躲开翻转动作本身的冲击）
BOOT_MUTE_MS = 500     # 开机这么久内不计（重力低通还在收敛）

# ---- 晃动 ----
SHAKE_G = 0.40         # 冲击峰值超过这个 g 才算一次冲击（起判，含滞回）
MIN_PEAK_G = 0.80      # 一段冲击的峰值要超过这个值才算一次晃动（滤掉撒手后的小回弹）
BURST_GAP_MS = 300     # 两次冲击间隔小于这个值 → 算同一次晃动
QUIET_MS = 1200        # 这么久没动静就打印这一轮的统计

SHAKES = 2             # 摇几下撒一份（1 = 摇一次撒一份，2 = 要连摇两次）
FEED_LOCKOUT_MS = 500  # 撒完这么久内不再接受新的晃动

# 是否必须"先把卡片倒过来"才计数。
# False = 拿在手里直接晃就出食（像视频里那样对着鱼缸晃）；
# True  = 只有倒过来之后晃才计数，用来避免放在桌上被碰。
REQUIRE_FLIP = False

MAX_FEEDS = 0          # 一轮最多撒几份，0 = 不限

DEBUG = True
DEBUG_MS = 500
