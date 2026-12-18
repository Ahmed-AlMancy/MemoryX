"""Translation trace and step snapshot models."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from core.memory.models import PageTableEntry, TLBEntry


@dataclass
class TranslationStep:
    """A single visualizable step in the logical-to-physical translation."""

    step_index: int
    stage_id: str
    title: str
    description: str
    formula: str = ""
    status: str = "info"  # "info", "success", "warning", "error"
    active_components: List[str] = field(default_factory=list)
    active_arrows: List[str] = field(default_factory=list)
    logical_address: Optional[int] = None
    page_number: Optional[int] = None
    offset: Optional[int] = None
    tlb_hit: Optional[bool] = None
    page_fault: bool = False
    evicted_page: Optional[int] = None
    frame_number: Optional[int] = None
    physical_address: Optional[int] = None
    frames_snapshot: Optional[List[Optional[int]]] = None
    tlb_snapshot: Optional[List[TLBEntry]] = None
    page_table_snapshot: Optional[Dict[int, PageTableEntry]] = None
    queue_snapshot: Optional[List[int]] = None
    os_action: str = ""
    added_page: Optional[int] = None


@dataclass
class TranslationRecord:
    """Summary of a completed address translation for statistics."""

    translation_id: int
    logical_address: int
    page_number: int
    offset: int
    frame_number: Optional[int]
    physical_address: Optional[int]
    tlb_hit: Optional[bool]
    page_fault: bool
    evicted_page: Optional[int]
    replacement_policy: str
    success: bool
    error_message: str = ""


@dataclass
class SimulationTrace:
    """Complete step-by-step trace of a single address translation."""

    logical_address: int
    valid_request: bool
    error_message: str = ""
    steps: List[TranslationStep] = field(default_factory=list)
    record: Optional[TranslationRecord] = None
    final_frames: List[Optional[int]] = field(default_factory=list)
    final_tlb: List[TLBEntry] = field(default_factory=list)
    final_page_table: Dict[int, PageTableEntry] = field(default_factory=dict)
