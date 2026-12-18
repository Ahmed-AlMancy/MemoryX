"""Educational Concepts & Paging Guide view for MEMORYX."""

import customtkinter as ctk
from gui.styles import theme


TOPICS = [
    (
        "1. What is Paging & Why Do Computers Use It?",
        theme.ACCENT_CYAN,
        "Imagine reading a 400-page book, but your desk only has space for 8 pages at a time. "
        "Instead of putting the whole book on your desk, you keep the book on a shelf (Disk) and "
        "bring only the pages you need onto your desk (Physical RAM).\n\n"
        "• Logical Memory is divided into fixed-size blocks called Pages.\n"
        "• Physical Memory (RAM) is divided into same-size blocks called Frames.\n"
        "• Any logical page can be placed into ANY available physical frame—avoiding external fragmentation!"
    ),
    (
        "2. Splitting a Logical Address: Page Number (p) & Offset (d)",
        theme.ACCENT_INDIGO,
        "When the CPU generates a Logical Address, the Memory Management Unit (MMU) splits it into two parts "
        "using the Page Size (2^m bytes):\n\n"
        "  • Page Number (p) = Logical Address ÷ Page Size   (upper bits)\n"
        "  • Offset (d)      = Logical Address mod Page Size (lower m bits)\n\n"
        "Key insight: The Offset (d) NEVER changes during translation! It tells us the exact byte position "
        "inside the page (and therefore inside the physical frame)."
    ),
    (
        "3. The Page Table & Final Physical Address Formula",
        theme.ACCENT_EMERALD,
        "The Page Table acts like a lookup directory owned by the OS. For each Page Number (p), it stores:\n"
        "  • Valid Bit (1 = In RAM, 0 = On Disk / Absent)\n"
        "  • Frame Number (f) = Which physical RAM frame currently holds this page\n\n"
        "Once Frame (f) is found, the MMU computes:\n"
        "  Physical Address = (Frame Number × Page Size) + Offset\n"
        "In binary, this is simply concatenating the bits of (f) with the bits of (d)."
    ),
    (
        "4. Translation Lookaside Buffer (TLB)",
        theme.ACCENT_AMBER,
        "Reading the Page Table in RAM takes an extra memory access, which slows down the CPU. "
        "The TLB is a small, ultra-fast hardware cache inside the MMU that remembers recent Page → Frame mappings.\n\n"
        "  • TLB Hit: The mapping is found immediately in the TLB! RAM Page Table lookup is skipped.\n"
        "  • TLB Miss: The MMU looks up the Page Table in RAM, then caches the result in the TLB for future accesses."
    ),
    (
        "5. Page Faults & Demand Paging",
        theme.ACCENT_RED,
        "What happens if the CPU requests a page whose Valid Bit is 0?\n"
        "The MMU triggers a Page Fault trap to the Operating System:\n"
        "  1. The OS pauses the instruction and locates the missing page on Secondary Storage (Disk).\n"
        "  2. If a free physical frame exists, the OS loads the page into that frame.\n"
        "  3. The Page Table is updated (Valid = 1, Frame = f) and the instruction resumes seamlessly."
    ),
    (
        "6. Page Replacement: FIFO vs. LRU",
        theme.ACCENT_PURPLE,
        "If Physical RAM is 100% full during a Page Fault, the OS must evict an existing page to make room:\n\n"
        "  • FIFO (First-In, First-Out): Evicts the page that was loaded into RAM earliest—simple queue order.\n"
        "  • LRU (Least Recently Used): Evicts the page that hasn't been accessed for the longest time.\n\n"
        "Whenever a page is evicted, its Page Table Valid Bit is set back to 0, and any matching TLB entry is invalidated!"
    ),
    (
        "7. Worked Numerical Example",
        theme.ACCENT_CYAN,
        "Suppose Page Size = 256 bytes, Logical Address = 554, and Page Table maps Page 2 → Frame 5:\n"
        "  Step 1: p = 554 ÷ 256 = 2   |   d = 554 mod 256 = 42\n"
        "  Step 2: Look up Page 2 in Page Table → Valid = 1, Frame f = 5\n"
        "  Step 3: Physical Address = (5 × 256) + 42 = 1280 + 42 = 1322 (0x052A)"
    ),
]


class EducationView(ctk.CTkScrollableFrame):
    """Scrollable educational guide explaining paging concepts clearly."""

    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, fg_color=theme.BG_APP, **kwargs)
        self.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self, fg_color=theme.BG_SURFACE, corner_radius=10, border_width=1, border_color=theme.BORDER_SUBTLE)
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(12, 10))
        ctk.CTkLabel(
            header,
            text="Learn Paging & Address Translation",
            font=theme.FONT_HEADING,
            text_color=theme.TEXT_PRIMARY,
        ).pack(anchor="w", padx=16, pady=(12, 2))
        ctk.CTkLabel(
            header,
            text="A concise, intuitive guide to every mechanism simulated in MEMORYX.",
            font=theme.FONT_SMALL,
            text_color=theme.TEXT_SECONDARY,
        ).pack(anchor="w", padx=16, pady=(0, 12))

        for idx, (title, accent, body) in enumerate(TOPICS, start=1):
            card = ctk.CTkFrame(self, fg_color=theme.BG_SURFACE, corner_radius=10, border_width=1, border_color=theme.BORDER_SUBTLE)
            card.grid(row=idx, column=0, sticky="ew", padx=16, pady=6)
            card.grid_columnconfigure(0, weight=1)

            bar = ctk.CTkFrame(card, fg_color=accent, height=3, corner_radius=2)
            bar.grid(row=0, column=0, sticky="ew", padx=14, pady=(10, 6))

            ctk.CTkLabel(card, text=title, font=theme.FONT_SUBHEAD, text_color=accent, anchor="w").grid(
                row=1, column=0, sticky="w", padx=16, pady=(0, 4)
            )
            ctk.CTkLabel(
                card,
                text=body,
                font=theme.FONT_BODY,
                text_color=theme.TEXT_PRIMARY,
                justify="left",
                anchor="w",
                wraplength=920,
            ).grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 14))
