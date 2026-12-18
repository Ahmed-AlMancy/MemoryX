"""Translation statistics and history tracker."""

from typing import List
from core.translation.trace import TranslationRecord


class StatisticsTracker:
    """Tracks translation metrics, hit/fault rates, and history."""

    def __init__(self) -> None:
        self.total_translations: int = 0
        self.successful_translations: int = 0
        self.direct_page_hits: int = 0
        self.total_page_faults: int = 0
        self.total_replacements: int = 0
        self.tlb_hits: int = 0
        self.tlb_misses: int = 0
        self.invalid_requests: int = 0
        self.history: List[TranslationRecord] = []

    def record(self, rec: TranslationRecord) -> None:
        self.total_translations += 1
        self.history.append(rec)
        if not rec.success:
            self.invalid_requests += 1
            return
        self.successful_translations += 1
        if rec.tlb_hit is True:
            self.tlb_hits += 1
        elif rec.tlb_hit is False:
            self.tlb_misses += 1

        if rec.page_fault:
            self.total_page_faults += 1
            if rec.evicted_page is not None:
                self.total_replacements += 1
        else:
            self.direct_page_hits += 1

    @property
    def page_hit_rate(self) -> float:
        if self.successful_translations == 0:
            return 0.0
        return (self.direct_page_hits / self.successful_translations) * 100.0

    @property
    def page_fault_rate(self) -> float:
        if self.successful_translations == 0:
            return 0.0
        return (self.total_page_faults / self.successful_translations) * 100.0

    @property
    def tlb_hit_rate(self) -> float:
        total_tlb = self.tlb_hits + self.tlb_misses
        if total_tlb == 0:
            return 0.0
        return (self.tlb_hits / total_tlb) * 100.0

    def reset(self) -> None:
        self.__init__()
