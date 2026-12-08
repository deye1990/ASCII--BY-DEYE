import network
import espnow
import config


class FeedReceiver:
    """收卡片发来的广播：FISHFEED1+seq = 撒食，FISHSWIM1+seq = 让鱼游进来"""

    def __init__(self):
        sta = network.WLAN(network.STA_IF)
        sta.active(True)
        self.e = espnow.ESPNow()
        self.e.active(True)
        self.kf = config.FEED_KEY
        self.ks = getattr(config, "SWIM_KEY", b"FISHSWIM1")
        self.last_feed = -1
        self.last_swim = -1

    def poll(self):
        ev = []
        while self.e.any():
            mac, msg = self.e.irecv(0)
            if msg is None:
                break
            if len(msg) == len(self.kf) + 1 and msg[:len(self.kf)] == self.kf:
                seq = msg[-1]
                if seq != self.last_feed:
                    self.last_feed = seq
                    ev.append("feed")
            elif len(msg) == len(self.ks) + 1 and msg[:len(self.ks)] == self.ks:
                seq = msg[-1]
                if seq != self.last_swim:
                    self.last_swim = seq
                    ev.append("swim")
        return ev
