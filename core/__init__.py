"""MEMORYX core simulation package."""

from core.address import format_binary, parse_logical_address
from core.config import MemoryConfig
from core.memory import MemoryManager, PageTableEntry, TLBCache, TLBEntry
from core.translation import (
    MMUSimulator,
    SimulationTrace,
    StatisticsTracker,
    TranslationRecord,
    TranslationStep,
)

__all__ = [
    "MMUSimulator",
    "MemoryConfig",
    "MemoryManager",
    "PageTableEntry",
    "SimulationTrace",
    "StatisticsTracker",
    "TLBCache",
    "TLBEntry",
    "TranslationRecord",
    "TranslationStep",
    "format_binary",
    "parse_logical_address",
]
