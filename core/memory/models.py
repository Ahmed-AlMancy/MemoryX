"""Memory structure models: Page Table Entry and TLB Entry."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class PageTableEntry:
    """Represents one row in the Page Table."""

    page_number: int
    frame_number: Optional[int] = None
    valid: bool = False
    referenced: bool = False
    modified: bool = False
    loaded_at_step: int = 0
    last_used_step: int = 0


@dataclass
class TLBEntry:
    """Represents one cached translation in the TLB."""

    page_number: int
    frame_number: int
    loaded_at_step: int = 0
    last_used_step: int = 0
