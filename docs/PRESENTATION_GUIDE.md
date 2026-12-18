# MEMORYX – Live Presentation & Professor Q&A Guide

## 1. Suggested 3-Minute Live Demo Flow
1. **Launch `python main.py`** and point out the clean dark UI, the 4 navigation tabs, and the live hardware diagram (`CPU → MMU → TLB / Page Table → RAM / Disk`).
2. **Demo 1 — Page Table Hit**:
   - Use **Quick Demos... → 1. Page Table Hit** (or click `Sample Hit` → `Step-by-Step Translate`).
   - Pause mid-way to show how the logical address is split into `Page p` and `Offset d` in binary/decimal/hex, and how `Offset d` stays unchanged in the final Physical Address.
3. **Demo 2 — TLB Fast Hit**:
   - Run **Quick Demos... → 2. TLB Fast Hit** on the same page with a different offset.
   - Show that the TLB lights up green and bypasses the Page Table lookup.
4. **Demo 3 — Page Fault & Replacement**:
   - Open **Memory & Page Table** tab to show present vs. absent pages.
   - Run **Quick Demos... → 4. Full RAM & Replacement**, showing RAM filling up, `FIFO` or `LRU` evicting a victim page, and the TLB/Page Table updating coherently.
5. **Demo 4 — Statistics & Learn Paging**:
   - Show the **Statistics & History** tab (Page Hit Rate, TLB Hit Rate, full log) and briefly show the **Learn Paging** tab.

---

## 2. Anticipated Professor Questions & Strong Answers

**Q1: Why must Page Size be a power of 2 in real hardware and in MEMORYX?**
- *Answer*: Because a power-of-2 page size ($2^m$) allows the MMU to split the logical address using simple bit slicing—the lower $m$ bits are the offset $d$, and the upper bits are the page number $p$—avoiding expensive integer division/modulo hardware circuits.

**Q2: Does the Offset change during address translation?**
- *Answer*: Never. A logical page and a physical frame have the exact same size, so the byte offset within the page is identical to the byte offset within the physical frame.

**Q3: What happens to the TLB when a page is evicted from RAM?**
- *Answer*: The TLB entry for the evicted page must be invalidated immediately (which MEMORYX does in `_invalidate_tlb_page`). Otherwise, a future access to that evicted page would get a false TLB hit pointing to a frame that now belongs to another page.

**Q4: How does LRU differ from FIFO in your simulator?**
- *Answer*: FIFO tracks `loaded_at_step` using a queue—re-accessing a page does not change its eviction order. LRU updates `last_used_step` on every hit (including TLB hits!), so frequently/recently accessed pages stay in RAM while the least recently used page is evicted.

**Q5: How did you verify the mathematical correctness of your simulator?**
- *Answer*: The simulation engine (`core/`) is decoupled from the GUI and covered by 11 automated unit tests in `tests/test_simulator.py` testing decimal/hex parsing, multiple page sizes (64 B to 4096 B), TLB hits/misses, page faults, FIFO vs. LRU eviction, and out-of-bounds error handling.
