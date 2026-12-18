# MEMORYX – Interactive Logical-to-Physical Address Translation Simulator

**MEMORYX** is an interactive educational desktop application built in Python with CustomTkinter for **Computer Architecture and Organization** courses. It visually demonstrates how a CPU, Memory Management Unit (MMU), Translation Lookaside Buffer (TLB), Page Table, Physical Memory (RAM), and Secondary Storage (Disk) collaborate to translate **Logical Addresses** into **Physical Addresses** using **Paging**.

---

## Key Features

- **Step-by-Step Address Translation**: Watch every stage (`CPU_GEN` → `MMU_RECV` → `ADDR_SPLIT` → `TLB_LOOKUP` → `PAGE_TABLE_SEARCH` → `PAGE_FAULT_DETECT` / `PAGE_REPLACE` / `PAGE_LOAD` → `FRAME_IDENTIFY` → `PHYS_CALC` → `RESULT`) with Play, Pause, Step Back, Step Forward, Reset, and adjustable speed.
- **Interactive Hardware Architecture Diagram**: Live vector diagram highlighting active components (`CPU`, `MMU`, `TLB`, `PAGE TABLE`, `RAM`, `DISK`) and buses in real time.
- **Bit-Level Address Breakdown**: Displays exact Decimal, Hexadecimal, and Binary representations of `[ Page Number (p) | Offset (d) ]` and `[ Frame Number (f) | Offset (d) ]`.
- **Configurable Memory System**: Customize Page Size (`64 B` – `4096 B`), Logical Pages (`8`, `16`, `32`), Physical Frames (`4`, `8`, `16`), TLB enabled/size (`2`, `4`, `8`), and Page Replacement Policy (`FIFO` / `LRU`).
- **Interactive Page Table & Memory Map**: Inspect Logical Pages and Physical Frames side-by-side, manually map pages to frames, or unmap pages to test Page Faults.
- **TLB & Page Replacement**: Real-time TLB Hit/Miss simulation with cache coherency invalidation upon eviction, plus FIFO and LRU page replacement when RAM is full.
- **Statistics Dashboard & Log**: Tracks total translations, page hit rate, page fault count, TLB hit rate, evictions, and a full translation history table.
- **Built-in Educational Guide**: Clear, student-friendly explanations and worked numerical examples inside the **Learn Paging** tab.

---

## Project Structure

```text
MemoryX/
├── main.py                              # Application entry point
├── requirements.txt                     # Python dependencies
├── README.md                            # Installation & usage guide
├── core/
│   ├── __init__.py
│   ├── models.py                        # Dataclasses (MemoryConfig, PageTableEntry, TranslationStep, etc.)
│   └── simulator.py                     # MMUSimulator, TLB, Page Table, FIFO/LRU, StatisticsTracker
├── gui/
│   ├── __init__.py
│   ├── theme.py                         # Dark slate/navy color palette & typography
│   ├── architecture_canvas.py           # 3D animated hardware diagram canvas
│   ├── sidebar_left.py                  # Address input, playback controls & system config
│   ├── step_panel.py                    # Bit-field pills, clickable step flow & explanation
│   ├── sidebar_right.py                 # OS Kernel activity, Replacement Stack, RAM, TLB & Stats
│   ├── education_view.py                # Learn Paging educational guide tab
│   └── app.py                           # Main MemoryXApp coordinator
├── tests/
│   └── test_simulator.py                # Automated unit tests (11 test cases)
└── docs/
    ├── ARCHITECTURE_AND_MECHANISMS.md   # Technical explanation of implemented algorithms
    └── PRESENTATION_GUIDE.md            # Live demo script & Professor Q&A prep
```

---

## Installation & Execution

### 1. Prerequisites
- Python 3.10 or higher (with Tkinter support included in standard Python installers on Windows/macOS).

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Application
```bash
python main.py
```

### 4. Run Automated Tests
```bash
python -m unittest discover -s tests -v
```
