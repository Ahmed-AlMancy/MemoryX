"""Translation Lookaside Buffer (TLB) associative cache model."""

from typing import List, Optional
from core.memory.models import TLBEntry


class TLBCache:
    """Small hardware cache storing recent Page -> Frame mappings with LRU eviction."""

    def __init__(self, capacity: int, enabled: bool = True) -> None:
        self.capacity = capacity
        self.enabled = enabled
        self.entries: List[TLBEntry] = []

    def clear(self) -> None:
        self.entries.clear()

    def lookup(self, page_number: int) -> Optional[TLBEntry]:
        for entry in self.entries:
            if entry.page_number == page_number:
                return entry
        return None

    def invalidate(self, page_number: int) -> None:
        self.entries = [e for e in self.entries if e.page_number != page_number]

    def insert(self, page_number: int, frame_number: int, clock: int) -> None:
        if not self.enabled:
            return
        existing = self.lookup(page_number)
        if existing is not None:
            existing.frame_number = frame_number
            existing.last_used_step = clock
            return
        if len(self.entries) >= self.capacity:
            victim = min(self.entries, key=lambda e: e.last_used_step)
            self.entries.remove(victim)
        self.entries.append(
            TLBEntry(
                page_number=page_number,
                frame_number=frame_number,
                loaded_at_step=clock,
                last_used_step=clock,
            )
        )
