"""
CyberShield UZ — buyruq va APK yuklash tezligini cheklash.
"""
import os
import time
from collections import defaultdict

_window = int(os.getenv("RATE_LIMIT_WINDOW", "60"))
# Sukutiy: daqiqada 30 ta buyruq, 5 ta APK. 0 = limit o'chiq (RATE_LIMIT_CMD=0).
_max_cmd = int(os.getenv("RATE_LIMIT_CMD", "30"))
_max_apk = int(os.getenv("RATE_LIMIT_APK", "5"))

_store: dict[tuple[int, str], list[float]] = defaultdict(list)


def check_rate_limit(user_id: int, key: str = "cmd") -> bool:
    """True = ruxsat, False = limit oshdi. max_count=0 bo'lsa limit o'chiq (har doim True)."""
    max_count = _max_apk if key == "apk" else _max_cmd
    if max_count <= 0:
        return True
    k = (user_id, key)
    now = time.time()
    cutoff = now - _window
    _store[k] = [t for t in _store[k] if t > cutoff]
    if len(_store[k]) >= max_count:
        return False
    _store[k].append(now)
    return True
