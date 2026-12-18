# MEMORYX — Interactive Logical-to-Physical Address Translation Simulator

![Python](https://img.shields.io/badge/Python-3.10%2B-38BDF8?style=for-the-badge&logo=python&logoColor=white)
![GUI](https://img.shields.io/badge/GUI-CustomTkinter-818CF8?style=for-the-badge)
![Tests](https://img.shields.io/badge/Tests-15%2F15%20Passing-34D399?style=for-the-badge)

**MEMORYX** is an interactive educational desktop simulator built for **Computer Architecture and Organization**. It visually demonstrates how a computer translates **Logical Addresses** into **Physical Addresses** using **Paging**—bringing the CPU, MMU, TLB, Page Table, Physical RAM, Secondary Storage (Disk), and OS Kernel to life in real time.

---

## Live Application Screenshots

### 1. Step-by-Step Address Translation & 3D Hardware Architecture
> Shows the 3D-extruded hardware diagram, bit-level pill breakdown, full 12-bit/11-bit binary representation, clickable step timeline, OS Kernel activity, and live Replacement Queue.

![MEMORYX Simulator Translation Result](docs/screenshots/simulator_result.png)

### 2. Page Fault Detection & OS Kernel Trap
> Highlights the missing page (`P=1 (MISS)`), displays `Valid = 0 (FAULT)` in the Page Table, and shows the OS Kernel trapping to locate the page on Disk before loading it into RAM.

![MEMORYX Page Fault Visualization](docs/screenshots/page_fault_visual.png)

### 3. Built-In Educational Guide (`Learn Paging`)
> Explains paging, bit slicing, TLB caching, page faults, FIFO vs. LRU replacement, and a worked numerical example in simple language.

![MEMORYX Learn Paging Tab](docs/screenshots/learn_paging.png)

---

## Key Features

- **3D Hardware Architecture Diagram**: Interactive vector diagram of `CPU`, `MMU`, `TLB`, `PAGE TABLE`, `RAM`, and `DISK` with smooth 60fps cubic-eased data-packet animations.
- **Step-by-Step Playback**: Move **Forward**, **Backward**, **Play / Pause**, **Reset**, adjust playback **Speed**, or click any stage pill (`1.CPU` → `10.Done`) to jump directly to a step.
- **Bit-Level & Binary Breakdown**: Displays Decimal, Hexadecimal (`0x...`), `[ Page p | Offset d ] ⟹ [ Frame f | Offset d ]`, `Frame + Offset`, and full binary representations.
- **TLB & Cache Coherency**: Simulates TLB Hits, TLB Misses, LRU TLB eviction, and automatic TLB invalidation when a page is evicted from RAM.
- **Page Faults & Replacement (FIFO / LRU)**: Demonstrates Page Fault traps, Disk swap-in, Page Table updates (`Valid: 0 → 1`), and **FIFO / LRU** replacement with a live **Replacement Queue/Stack** (`+ ADDED` / `− REMOVED`).
- **OS Kernel (Behind the Scenes)**: Shows what the hardware vs. OS Kernel is doing at every step, with atomic per-step state synchronization.
- **Quick Demo Scenarios**: One-click presets for *Page Table Hit*, *TLB Fast Hit*, *Page Fault (Free Frame)*, and *Full RAM & Replacement*.

---

## How Paging Translation Works in MEMORYX

1. **Split Logical Address** (for power-of-2 `Page Size = 2^m` bytes):
   - `Page Number (p) = Logical Address >> m = Logical Address ÷ Page Size`
   - `Offset (d) = Logical Address & (2^m - 1) = Logical Address mod Page Size`
2. **Resolve Physical Frame (`f`)**:
   - Check **TLB** (if enabled) → **TLB Hit** bypasses Page Table.
   - On TLB Miss, search **Page Table[p]**:
     - If `Valid == 1` → **Page Table Hit** (`Frame f`).
     - If `Valid == 0` → **Page Fault** → OS loads page from Disk into a free frame (or evicts a victim via **FIFO** / **LRU**).
3. **Compute Physical Address**:
   - `Physical Address = (Frame Number × Page Size) + Offset`

---

## Project Architecture

```text
MemoryX/
├── main.py                              # Application entry point
├── requirements.txt                     # Python dependencies
├── core/                                # Pure Python simulation engine (zero GUI imports)
│   ├── config/                          # MemoryConfig & bit-width validation
│   ├── address/                         # Decimal/Hex parser & binary formatter
│   ├── memory/                          # PageTableEntry, TLBCache, MemoryManager (FIFO/LRU)
│   └── translation/                     # MMUSimulator, SimulationTrace, StatisticsTracker
├── gui/                                 # CustomTkinter desktop interface
│   ├── styles/                          # Dark theme & typography
│   ├── diagram/                         # 3D ArchitectureCanvas & 60fps packet animation
│   ├── panels/                          # ControlPanel, StepBreakdownPanel, SystemMonitorPanel, EducationView
│   └── app.py                           # Main MemoryXApp coordinator
├── tests/                               # 15 automated unit & GUI integration tests
└── docs/                                # Architecture docs, Q&A guide, 15-slide PDF & screenshots
```

---

## Installation & Usage

### 1. Clone the Repository
```bash
git clone https://github.com/Ahmed-AlMancy/MemoryX.git
cd MemoryX
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Simulator
```bash
python main.py
```

### 4. Run Automated Tests
```bash
python -m unittest discover -s tests -v
```

---

## Documentation & Presentation
- [Architecture & Implemented Mechanisms](docs/ARCHITECTURE_AND_MECHANISMS.md)
- [Live Demo & Professor Q&A Guide](docs/PRESENTATION_GUIDE.md)
- [15-Slide Presentation Deck (PDF)](docs/MEMORYX_Presentation.pdf)
