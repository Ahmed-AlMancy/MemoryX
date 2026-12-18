"""MMUSimulator: coordinates CPU, MMU, TLB, Page Table, and Page Fault handling."""

from copy import deepcopy
from typing import Dict, List, Optional

from core.address.parser import format_binary, parse_logical_address
from core.config.memory_config import MemoryConfig
from core.memory.manager import MemoryManager
from core.memory.models import PageTableEntry, TLBEntry
from core.memory.tlb import TLBCache
from core.translation.statistics import StatisticsTracker
from core.translation.trace import SimulationTrace, TranslationRecord, TranslationStep


class MMUSimulator:
    """Orchestrates logical-to-physical address translation using Paging."""

    def __init__(self, config: Optional[MemoryConfig] = None) -> None:
        self.config: MemoryConfig = config or MemoryConfig()
        self.config.validate()
        self.step_clock: int = 0
        self.memory = MemoryManager(self.config)
        self.tlb_cache = TLBCache(self.config.tlb_size, self.config.tlb_enabled)
        self.stats = StatisticsTracker()
        self._init_memory(load_defaults=True)

    @property
    def page_table(self) -> Dict[int, PageTableEntry]:
        return self.memory.page_table

    @property
    def frames(self) -> List[Optional[int]]:
        return self.memory.frames

    @property
    def fifo_queue(self):
        return self.memory.fifo_queue

    @property
    def tlb(self) -> List[TLBEntry]:
        return self.tlb_cache.entries

    def _init_memory(self, load_defaults: bool = True) -> None:
        self.memory.config = self.config
        self.tlb_cache.capacity = self.config.tlb_size
        self.tlb_cache.enabled = self.config.tlb_enabled
        self.tlb_cache.clear()
        self.step_clock = self.memory.initialize(load_defaults=load_defaults)

    def reconfigure(self, new_config: MemoryConfig, load_defaults: bool = True) -> None:
        new_config.validate()
        self.config = new_config
        self.stats.reset()
        self._init_memory(load_defaults=load_defaults)

    def reset_simulation(self, load_defaults: bool = True) -> None:
        self.stats.reset()
        self._init_memory(load_defaults=load_defaults)

    def clear_all_mappings(self) -> None:
        self._init_memory(load_defaults=False)

    def set_page_mapping(self, page_number: int, frame_number: int) -> None:
        if not (0 <= page_number < self.config.num_logical_pages):
            raise ValueError(f"Page {page_number} is out of range.")
        if not (0 <= frame_number < self.config.num_physical_frames):
            raise ValueError(f"Frame {frame_number} is out of range.")

        occupant = self.frames[frame_number]
        if occupant is not None and occupant != page_number:
            self.unmap_page(occupant)

        old = self.page_table[page_number]
        if old.valid and old.frame_number is not None and old.frame_number != frame_number:
            self.frames[old.frame_number] = None
            if page_number in self.fifo_queue:
                self.fifo_queue.remove(page_number)

        self.step_clock += 1
        self.memory.load_page(page_number, frame_number, self.step_clock)
        self.tlb_cache.invalidate(page_number)

    def unmap_page(self, page_number: int) -> None:
        if not (0 <= page_number < self.config.num_logical_pages):
            raise ValueError(f"Page {page_number} is out of range.")
        self.memory.unmap_page(page_number)
        self.tlb_cache.invalidate(page_number)

    def translate(self, raw_address: str | int) -> SimulationTrace:
        """Translate a logical address and return a step-by-step SimulationTrace."""
        try:
            logical_addr = parse_logical_address(str(raw_address)) if isinstance(raw_address, str) else int(raw_address)
        except ValueError as exc:
            return self._error_trace(-1, -1, -1, str(exc), with_step=False)

        if logical_addr < 0 or logical_addr > self.config.max_logical_address:
            err = (
                f"Address {logical_addr} (0x{logical_addr:X}) is out of bounds! "
                f"Valid range is 0 to {self.config.max_logical_address} (0x0 to 0x{self.config.max_logical_address:X})."
            )
            return self._error_trace(
                logical_addr,
                logical_addr // self.config.page_size,
                logical_addr % self.config.page_size,
                err,
                with_step=True,
            )

        self.step_clock += 1
        self.tlb_cache.enabled = self.config.tlb_enabled
        psize = self.config.page_size
        page_num = logical_addr >> self.config.offset_bits
        offset = logical_addr & (psize - 1)
        steps: List[TranslationStep] = []

        def add_step(**kwargs) -> None:
            kwargs.setdefault("frames_snapshot", list(self.frames))
            kwargs.setdefault("tlb_snapshot", deepcopy(self.tlb))
            kwargs.setdefault("page_table_snapshot", deepcopy(self.page_table))
            kwargs.setdefault("queue_snapshot", self.memory.replacement_order())
            steps.append(TranslationStep(step_index=len(steps) + 1, **kwargs))

        add_step(
            stage_id="CPU_GEN", title="CPU Generates Logical Address",
            description=f"The CPU issues a memory request for Logical Address {logical_addr} (0x{logical_addr:04X}).",
            formula=f"Logical = {logical_addr} = 0x{logical_addr:04X} = {format_binary(logical_addr, self.config.logical_address_bits)}",
            status="info", active_components=["CPU"], active_arrows=[], logical_address=logical_addr,
            os_action="CPU User Mode: Issuing memory request (OS idle).",
        )
        add_step(
            stage_id="MMU_RECV", title="MMU Receives Logical Address",
            description="The MMU intercepts the logical address on the address bus before it reaches physical RAM.",
            formula=f"Address Space = {self.config.num_logical_pages} pages × {psize} B ({self.config.logical_address_bits}-bit)",
            status="info", active_components=["CPU", "MMU"], active_arrows=["CPU_MMU"], logical_address=logical_addr,
            os_action="MMU Hardware: Intercepts logical address before RAM.",
        )
        add_step(
            stage_id="ADDR_SPLIT", title="Split Address into Page Number & Offset",
            description=f"With Page Size = {psize} B (2^{self.config.offset_bits}), lower {self.config.offset_bits} bits = Offset (d), upper {self.config.page_bits} bits = Page (p).",
            formula=f"p = {logical_addr} ÷ {psize} = {page_num} ({format_binary(page_num, self.config.page_bits)})  |  d = {offset} ({format_binary(offset, self.config.offset_bits)})",
            status="info", active_components=["MMU"], active_arrows=[], logical_address=logical_addr,
            page_number=page_num, offset=offset, os_action=f"MMU Hardware: Bit-slicing into Page {page_num} & Offset {offset}.",
        )

        tlb_hit: Optional[bool] = None
        frame_num: Optional[int] = None
        page_fault = False
        evicted_page: Optional[int] = None

        if self.config.tlb_enabled:
            entry = self.tlb_cache.lookup(page_num)
            if entry is not None:
                tlb_hit = True
                frame_num = entry.frame_number
                entry.last_used_step = self.step_clock
                self.page_table[page_num].referenced = True
                self.page_table[page_num].last_used_step = self.step_clock
                add_step(
                    stage_id="TLB_LOOKUP", title=f"TLB Hit! Page {page_num} Found in Cache",
                    description=f"Page {page_num} is cached in the TLB → Frame {frame_num}. Page Table lookup is bypassed!",
                    formula=f"TLB[{page_num}] → Frame {frame_num} (Fast-path hit)",
                    status="success", active_components=["MMU", "TLB"], active_arrows=["MMU_TLB"],
                    logical_address=logical_addr, page_number=page_num, offset=offset, tlb_hit=True, frame_number=frame_num,
                    os_action=f"Hardware Fast-Path: TLB hit! {'LRU stack promotes Page ' + str(page_num) + '.' if self.config.replacement_policy == 'LRU' else 'OS not needed.'}",
                )
            else:
                tlb_hit = False
                add_step(
                    stage_id="TLB_LOOKUP", title=f"TLB Miss for Page {page_num}",
                    description=f"Page {page_num} is not in the TLB cache. The MMU must consult the Page Table.",
                    formula=f"TLB Lookup(Page {page_num}) → MISS",
                    status="warning", active_components=["MMU", "TLB"], active_arrows=["MMU_TLB"],
                    logical_address=logical_addr, page_number=page_num, offset=offset, tlb_hit=False,
                    os_action="TLB Miss: Hardware falls back to Page Table in RAM.",
                )

        if frame_num is None:
            pt_entry = self.page_table[page_num]
            if pt_entry.valid and pt_entry.frame_number is not None:
                frame_num = pt_entry.frame_number
                pt_entry.referenced = True
                pt_entry.last_used_step = self.step_clock
                self.tlb_cache.insert(page_num, frame_num, self.step_clock)
                add_step(
                    stage_id="PAGE_TABLE_SEARCH", title=f"Page Table Hit: Page {page_num} → Frame {frame_num}",
                    description=f"PageTable[{page_num}] has Valid = 1, mapping Page {page_num} to Physical Frame {frame_num}.",
                    formula=f"PageTable[{page_num}] = (Valid=1, Frame={frame_num})",
                    status="success", active_components=["MMU", "PAGE_TABLE"] + (["TLB"] if self.config.tlb_enabled else []),
                    active_arrows=["MMU_PT"], logical_address=logical_addr, page_number=page_num, offset=offset,
                    tlb_hit=tlb_hit, frame_number=frame_num,
                    os_action=f"Page Table Hit: Valid=1. {'LRU stack promotes Page ' + str(page_num) + '.' if self.config.replacement_policy == 'LRU' else 'Mapping cached in TLB.'}",
                )
            else:
                page_fault = True
                add_step(
                    stage_id="PAGE_TABLE_SEARCH", title=f"Search Page Table for Page {page_num}",
                    description=f"The MMU sends Page {page_num} to the Page Table in memory to inspect PageTable[{page_num}].",
                    formula=f"Lookup PageTable[{page_num}] → Checking Valid bit...",
                    status="info", active_components=["MMU", "PAGE_TABLE"], active_arrows=["MMU_PT"],
                    logical_address=logical_addr, page_number=page_num, offset=offset, tlb_hit=tlb_hit,
                    os_action=f"MMU Hardware: Reading PageTable[{page_num}] entry...",
                )
                add_step(
                    stage_id="PAGE_FAULT_DETECT", title=f"Page Fault! Page {page_num} Not in Physical Memory",
                    description=f"PageTable[{page_num}] has Valid = 0 (Absent). The CPU raises a Page Fault trap to the OS.",
                    formula=f"PageTable[{page_num}].Valid == 0 → PAGE FAULT TRAP",
                    status="error", active_components=["MMU", "PAGE_TABLE"], active_arrows=["MMU_PT"],
                    logical_address=logical_addr, page_number=page_num, offset=offset, tlb_hit=tlb_hit, page_fault=True,
                    os_action=f"OS TRAP! Page Fault raised. OS Kernel pauses CPU & locates Page {page_num} on Disk.",
                )

                frame_num = self.memory.find_free_frame()
                if frame_num is None:
                    evicted_page, frame_num, reason = self.memory.select_victim()
                    self.memory.unmap_page(evicted_page)
                    self.tlb_cache.invalidate(evicted_page)
                    add_step(
                        stage_id="PAGE_REPLACE",
                        title=f"Memory Full! {self.config.replacement_policy} Evicts Page {evicted_page} from Frame {frame_num}",
                        description=f"All {self.config.num_physical_frames} frames are full. {reason}",
                        formula=f"Evict(Page {evicted_page}, Frame {frame_num}) via {self.config.replacement_policy}",
                        status="error", active_components=["RAM", "PAGE_TABLE", "DISK"], active_arrows=["MMU_PT"],
                        logical_address=logical_addr, page_number=page_num, offset=offset, tlb_hit=tlb_hit,
                        page_fault=True, evicted_page=evicted_page, frame_number=frame_num,
                        os_action=f"OS Kernel ({self.config.replacement_policy}): Pops Page {evicted_page} from RAM & invalidates Page Table/TLB.",
                    )

                self.memory.load_page(page_num, frame_num, self.step_clock)
                self.tlb_cache.insert(page_num, frame_num, self.step_clock)
                add_step(
                    stage_id="PAGE_LOAD", title=f"Load Page {page_num} into Frame {frame_num}",
                    description=f"The OS loads Page {page_num} from Disk into Frame {frame_num}, sets Valid=1 in Page Table, and updates TLB.",
                    formula=f"Disk[Page {page_num}] → RAM[Frame {frame_num}]  |  PageTable[{page_num}] = (Valid=1, Frame={frame_num})",
                    status="warning", active_components=["DISK", "RAM", "PAGE_TABLE"], active_arrows=["DISK_RAM", "MMU_PT"],
                    logical_address=logical_addr, page_number=page_num, offset=offset, tlb_hit=tlb_hit,
                    page_fault=True, evicted_page=evicted_page, frame_number=frame_num, added_page=page_num,
                    os_action=f"OS Kernel: Loads Page {page_num} into Frame {frame_num}, pushes to {self.config.replacement_policy} order & resumes CPU.",
                )

        assert frame_num is not None
        phys_addr = (frame_num * psize) + offset
        phys_bits = max(1, (self.config.num_physical_frames - 1).bit_length()) + self.config.offset_bits

        add_step(
            stage_id="FRAME_IDENTIFY", title=f"Physical Frame {frame_num} Identified",
            description=f"The MMU combines Physical Frame f = {frame_num} with unchanged Offset d = {offset}.",
            formula=f"Frame f = {frame_num}  |  Offset d = {offset}",
            status="info", active_components=["MMU", "RAM"], active_arrows=["MMU_RAM"],
            logical_address=logical_addr, page_number=page_num, offset=offset, tlb_hit=tlb_hit,
            page_fault=page_fault, evicted_page=evicted_page, frame_number=frame_num,
            os_action="MMU Hardware: Combining Frame f with Offset d.",
        )
        add_step(
            stage_id="PHYS_CALC", title="Calculate Final Physical Address",
            description="Physical Address = (Frame Number × Page Size) + Offset.",
            formula=f"({frame_num} × {psize}) + {offset} = {phys_addr} (0x{phys_addr:04X}) = {format_binary(phys_addr, phys_bits)}",
            status="success", active_components=["MMU", "RAM"], active_arrows=["MMU_RAM"],
            logical_address=logical_addr, page_number=page_num, offset=offset, tlb_hit=tlb_hit,
            page_fault=page_fault, evicted_page=evicted_page, frame_number=frame_num, physical_address=phys_addr,
            os_action="MMU Hardware: Physical address ready on memory bus.",
        )
        add_step(
            stage_id="RESULT", title=f"Translation Complete → Physical Address {phys_addr} (0x{phys_addr:04X})",
            description=f"RAM accesses Physical Address {phys_addr} (Frame {frame_num}, Offset {offset}) and returns data to CPU.",
            formula=f"Logical {logical_addr} (0x{logical_addr:04X})  ⟹  Physical {phys_addr} (0x{phys_addr:04X})",
            status="success", active_components=["CPU", "MMU", "RAM"], active_arrows=["MMU_RAM", "CPU_MMU"],
            logical_address=logical_addr, page_number=page_num, offset=offset, tlb_hit=tlb_hit,
            page_fault=page_fault, evicted_page=evicted_page, frame_number=frame_num, physical_address=phys_addr,
            os_action="Memory Access Complete: Data returned to CPU.",
        )

        rec = TranslationRecord(
            translation_id=self.stats.total_translations + 1,
            logical_address=logical_addr, page_number=page_num, offset=offset,
            frame_number=frame_num, physical_address=phys_addr, tlb_hit=tlb_hit,
            page_fault=page_fault, evicted_page=evicted_page,
            replacement_policy=self.config.replacement_policy, success=True,
        )
        self.stats.record(rec)
        return SimulationTrace(
            logical_address=logical_addr, valid_request=True, steps=steps, record=rec,
            final_frames=list(self.frames), final_tlb=deepcopy(self.tlb), final_page_table=deepcopy(self.page_table),
        )

    def _error_trace(self, logical_addr: int, page_num: int, offset: int, err: str, with_step: bool) -> SimulationTrace:
        rec = TranslationRecord(
            translation_id=self.stats.total_translations + 1,
            logical_address=logical_addr, page_number=page_num, offset=offset,
            frame_number=None, physical_address=None, tlb_hit=None, page_fault=False,
            evicted_page=None, replacement_policy=self.config.replacement_policy,
            success=False, error_message=err,
        )
        self.stats.record(rec)
        steps = []
        if with_step:
            steps.append(TranslationStep(
                step_index=1, stage_id="OUT_OF_RANGE", title="Address Out of Bounds", description=err,
                formula=f"Max Logical = ({self.config.num_logical_pages} × {self.config.page_size}) - 1 = {self.config.max_logical_address}",
                status="error", active_components=["CPU", "MMU"], active_arrows=["CPU_MMU"],
                logical_address=logical_addr, os_action="MMU Protection Trap: Address out of bounds!",
            ))
        return SimulationTrace(
            logical_address=logical_addr, valid_request=False, error_message=err, steps=steps, record=rec,
            final_frames=list(self.frames), final_tlb=deepcopy(self.tlb), final_page_table=deepcopy(self.page_table),
        )
