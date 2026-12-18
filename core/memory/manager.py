"""Page Table, Physical RAM Frames, and FIFO/LRU Page Replacement manager."""

from collections import deque
from typing import Dict, List, Optional, Tuple

from core.config.memory_config import MemoryConfig
from core.memory.models import PageTableEntry


class MemoryManager:
    """Manages the Page Table, Physical RAM frames, and replacement order."""

    def __init__(self, config: MemoryConfig) -> None:
        self.config = config
        self.page_table: Dict[int, PageTableEntry] = {}
        self.frames: List[Optional[int]] = []
        self.fifo_queue: deque[int] = deque()

    def initialize(self, load_defaults: bool = True) -> int:
        """Reset Page Table and RAM frames. Returns the resulting clock value."""
        clock = 0
        self.page_table = {
            p: PageTableEntry(page_number=p)
            for p in range(self.config.num_logical_pages)
        }
        self.frames = [None] * self.config.num_physical_frames
        self.fifo_queue.clear()

        if not load_defaults:
            return clock

        initial_count = max(1, min(self.config.num_physical_frames // 2, self.config.num_logical_pages))
        sample_pages = [p for p in range(0, self.config.num_logical_pages, 2)][:initial_count]
        frame_indices = list(range(self.config.num_physical_frames))
        if len(frame_indices) >= 4:
            ordered = frame_indices[2::2] + frame_indices[0::2]
            seen = set()
            frame_indices = [f for f in ordered if not (f in seen or seen.add(f))]

        for idx, page_num in enumerate(sample_pages):
            clock += 1
            self.load_page(page_num, frame_indices[idx], clock)
        return clock

    def find_free_frame(self) -> Optional[int]:
        for idx, occupant in enumerate(self.frames):
            if occupant is None:
                return idx
        return None

    def load_page(self, page_number: int, frame_number: int, clock: int) -> None:
        self.frames[frame_number] = page_number
        if page_number not in self.fifo_queue:
            self.fifo_queue.append(page_number)
        self.page_table[page_number] = PageTableEntry(
            page_number=page_number,
            frame_number=frame_number,
            valid=True,
            referenced=True,
            modified=False,
            loaded_at_step=clock,
            last_used_step=clock,
        )

    def unmap_page(self, page_number: int) -> None:
        entry = self.page_table[page_number]
        if entry.valid and entry.frame_number is not None:
            if self.frames[entry.frame_number] == page_number:
                self.frames[entry.frame_number] = None
        if page_number in self.fifo_queue:
            self.fifo_queue.remove(page_number)
        self.page_table[page_number] = PageTableEntry(page_number=page_number, valid=False)

    def select_victim(self) -> Tuple[int, int, str]:
        """Select a victim page to evict using FIFO or LRU."""
        if self.config.replacement_policy == "FIFO":
            for candidate in list(self.fifo_queue):
                entry = self.page_table[candidate]
                if entry.valid and entry.frame_number is not None:
                    return (
                        candidate,
                        entry.frame_number,
                        f"FIFO selects Page {candidate} (loaded earliest at t={entry.loaded_at_step}).",
                    )
        else:
            valid_entries = [
                e for e in self.page_table.values()
                if e.valid and e.frame_number is not None
            ]
            victim = min(valid_entries, key=lambda e: (e.last_used_step, e.loaded_at_step))
            return (
                victim.page_number,
                victim.frame_number,  # type: ignore[return-value]
                f"LRU selects Page {victim.page_number} (least recently used at t={victim.last_used_step}).",
            )
        raise RuntimeError("No valid victim page found in physical memory.")

    def replacement_order(self) -> List[int]:
        """Return active pages ordered from Next Victim (index 0) to Newest/MRU (end)."""
        if self.config.replacement_policy == "FIFO":
            return [p for p in self.fifo_queue if self.page_table[p].valid]
        valid_entries = [
            e for e in self.page_table.values()
            if e.valid and e.frame_number is not None
        ]
        return [
            e.page_number
            for e in sorted(valid_entries, key=lambda e: (e.last_used_step, e.loaded_at_step))
        ]
