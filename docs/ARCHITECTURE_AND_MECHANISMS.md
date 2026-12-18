# MEMORYX – Architecture & Implemented Mechanisms

## 1. Separation of Concerns
MEMORYX strictly separates the simulation engine (`core/`) from the user interface (`gui/`):
- **`core/models.py`**: Defines immutable/structured data models (`MemoryConfig`, `PageTableEntry`, `TLBEntry`, `TranslationStep`, `TranslationRecord`, `SimulationTrace`).
- **`core/simulator.py`**: Implements `MMUSimulator`, `StatisticsTracker`, `parse_logical_address`, and `format_binary`. Every translation returns a complete `SimulationTrace` containing ordered `TranslationStep` snapshots so the GUI can step forward, backward, pause, or replay deterministically without mutating state during playback.

---

## 2. Address Splitting & Mathematical Translation
Given a power-of-2 `page_size` ($2^m$ bytes) and `num_logical_pages` ($2^k$ pages):
- **Offset bits**: $m = \log_2(\text{page\_size})$
- **Page number bits**: $k = \log_2(\text{num\_logical\_pages})$
- **Logical address bits**: $k + m$

For any valid logical address $L \in [0, (\text{num\_logical\_pages} \times \text{page\_size}) - 1]$:
$$p = L \gg m = \lfloor L / \text{page\_size} \rfloor$$
$$d = L \ \& \ (\text{page\_size} - 1) = L \bmod \text{page\_size}$$

Once the physical frame $f$ is resolved (via TLB, Page Table, or OS Page Fault handler), the final physical address $P$ is:
$$P = (f \times \text{page\_size}) + d$$

---

## 3. TLB & Cache Coherency
When `tlb_enabled` is `True`:
1. `MMUSimulator` checks `self.tlb` for `page_number == p`.
2. **TLB Hit**: Frame $f$ is returned immediately; `last_used_step` is updated for both the TLB entry and the corresponding `PageTableEntry` (crucial for accurate LRU tracking).
3. **TLB Miss**: The MMU falls back to `self.page_table[p]`. Upon resolution, `(p, f)` is inserted into the TLB (evicting the least-recently-used TLB entry if full).
4. **Coherency**: Whenever a page is unmapped manually or evicted from RAM during a page fault, `_invalidate_tlb_page(p)` removes any stale entry from the TLB.

---

## 4. Page Fault Handling & Replacement Policies
If `page_table[p].valid` is `False`:
1. A **Page Fault** is recorded.
2. If any frame in `self.frames` is `None` (free), the page is loaded directly into that free frame.
3. If all physical frames are occupied:
   - **FIFO**: Selects the oldest page in `self.fifo_queue` (earliest `loaded_at_step`).
   - **LRU**: Selects the valid page with the smallest `last_used_step` (tie-broken by `loaded_at_step`).
4. The victim page's `valid` bit is reset to `False`, its TLB entry is invalidated, and the requested page is loaded into the reclaimed frame.
