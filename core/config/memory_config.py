"""Memory system configuration model."""

from dataclasses import dataclass


@dataclass
class MemoryConfig:
    """Configuration parameters for the simulated memory system."""

    page_size: int = 256          # Bytes per page/frame (must be power of 2)
    num_logical_pages: int = 16   # Total pages in logical address space
    num_physical_frames: int = 8  # Total frames in physical RAM
    tlb_enabled: bool = True
    tlb_size: int = 4             # Max entries in TLB
    replacement_policy: str = "FIFO"  # "FIFO" or "LRU"

    def validate(self) -> None:
        if self.page_size <= 0 or (self.page_size & (self.page_size - 1)) != 0:
            raise ValueError("Page size must be a positive power of 2.")
        if self.num_logical_pages < 2 or (self.num_logical_pages & (self.num_logical_pages - 1)) != 0:
            raise ValueError("Number of logical pages must be a power of 2 (>= 2).")
        if self.num_physical_frames < 1:
            raise ValueError("Number of physical frames must be at least 1.")
        if self.tlb_size < 1:
            raise ValueError("TLB size must be at least 1.")
        if self.replacement_policy not in ("FIFO", "LRU"):
            raise ValueError("Replacement policy must be 'FIFO' or 'LRU'.")

    @property
    def offset_bits(self) -> int:
        return self.page_size.bit_length() - 1

    @property
    def page_bits(self) -> int:
        return self.num_logical_pages.bit_length() - 1

    @property
    def logical_address_bits(self) -> int:
        return self.page_bits + self.offset_bits

    @property
    def max_logical_address(self) -> int:
        return (self.num_logical_pages * self.page_size) - 1

    @property
    def logical_memory_size(self) -> int:
        return self.num_logical_pages * self.page_size

    @property
    def physical_memory_size(self) -> int:
        return self.num_physical_frames * self.page_size
