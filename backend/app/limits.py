"""Keep strangers from using up the free AI checks.

Counts live in memory only, so they reset when the server restarts or sleeps.
That suits one small server. Several servers would need a shared store.
"""

import ipaddress
import time
from collections import deque

HOUR, DAY = 3600, 86400


def visitor_key(ip: str) -> str:
    """One home or phone can have many IPv6 addresses, so group them by network."""
    try:
        addr = ipaddress.ip_address(ip.strip())
    except ValueError:
        return "unknown"
    if addr.version == 6:
        return str(ipaddress.ip_network((addr, 64), strict=False))
    return str(addr)


class Limiter:
    def __init__(self, per_hour: int = 10, everyone_per_day: int = 300, clock=time.monotonic):
        self.per_hour, self.everyone_per_day, self.clock = per_hour, everyone_per_day, clock
        self.visitors: dict[str, deque] = {}
        self.everyone: deque = deque()

    def allow(self, visitor: str) -> bool:
        now = self.clock()
        while self.everyone and self.everyone[0] <= now - DAY:
            self.everyone.popleft()
        # Forget visitors as soon as their hour is over.
        for key in [k for k, times in self.visitors.items() if times[-1] <= now - HOUR]:
            del self.visitors[key]
        times = self.visitors.get(visitor, deque())
        while times and times[0] <= now - HOUR:
            times.popleft()
        if len(times) >= self.per_hour or len(self.everyone) >= self.everyone_per_day:
            return False
        times.append(now)
        self.visitors[visitor] = times
        self.everyone.append(now)
        return True
