# -*- coding: utf-8 -*-
"""Channel registry — Muse gap-filling mode.

Only channels that fill gaps in Muse's built-in capabilities are registered:
Bilibili, V2EX, YouTube and linux.do. Xiaohongshu and Reddit are intentionally NOT
exposed (user does not use them). GitHub, generic web, X/Twitter, Instagram,
Facebook, Threads and other platforms are handled by Muse's own
connectors/browser first and are intentionally NOT exposed here.
"""

from typing import List, Optional

from .base import Channel
from .bilibili import BilibiliChannel
from .v2ex import V2EXChannel
from .linuxdo import LinuxDoChannel
from .youtube import YouTubeChannel

ALL_CHANNELS: List[Channel] = [
    BilibiliChannel(),
    V2EXChannel(),
    YouTubeChannel(),
    LinuxDoChannel(),
]


def get_channel(name: str) -> Optional[Channel]:
    """Get a channel by name."""
    for ch in ALL_CHANNELS:
        if ch.name == name:
            return ch
    return None


def get_all_channels() -> List[Channel]:
    """Get all registered channels."""
    return ALL_CHANNELS


__all__ = [
    "Channel",
    "ALL_CHANNELS",
    "get_channel",
    "get_all_channels",
]
