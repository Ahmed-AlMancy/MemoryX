"""Right sidebar: OS Kernel activity, Replacement Stack/Queue, RAM Frames, TLB, and Stats."""

from typing import Optional
import customtkinter as ctk

from core import MMUSimulator, TranslationStep
from gui.styles import theme


class SystemMonitorPanel(ctk.CTkScrollableFrame):
    """Displays live OS Kernel actions, Replacement Stack/Queue, RAM, TLB, and Stats."""

    def __init__(self, master, simulator: MMUSimulator, **kwargs) -> None:
        super().__init__(
            master,
            width=285,
            fg_color=theme.BG_SURFACE,
            corner_radius=10,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            **kwargs,
        )
        self.simulator = simulator
        self._cached_ram_key = None
        self._cached_tlb_key = None
        self._cached_stack_key = None
        self._cached_delta_key = None

        self._build_sections()

    def _build_sections(self) -> None:
        ctk.CTkLabel(self, text="OS Kernel (Behind the Scenes)", font=theme.FONT_SUBHEAD, text_color=theme.ACCENT_PURPLE).pack(anchor="w", padx=10, pady=(10, 4))
        os_card = ctk.CTkFrame(self, fg_color=theme.BG_CARD_ALT, corner_radius=8, border_width=1, border_color=theme.BORDER_SUBTLE)
        os_card.pack(fill="x", padx=8, pady=(0, 8))

        self.os_action_lbl = ctk.CTkLabel(
            os_card,
            text="OS Idle — Waiting for CPU memory request.",
            font=theme.FONT_SMALL,
            text_color=theme.TEXT_SECONDARY,
            justify="left",
            anchor="w",
            wraplength=245,
        )
        self.os_action_lbl.pack(fill="x", padx=10, pady=(8, 4))
        self.os_delta_frame = ctk.CTkFrame(os_card, fg_color="transparent")
        self.os_delta_frame.pack(fill="x", padx=10, pady=(0, 8))

        self.stack_title_lbl = ctk.CTkLabel(self, text="Replacement Queue (FIFO)", font=theme.FONT_SUBHEAD, text_color=theme.ACCENT_INDIGO)
        self.stack_title_lbl.pack(anchor="w", padx=10, pady=(2, 4))
        self.stack_frame = ctk.CTkFrame(self, fg_color=theme.BG_CARD_ALT, corner_radius=8, border_width=1, border_color=theme.BORDER_SUBTLE)
        self.stack_frame.pack(fill="x", padx=8, pady=(0, 8))

        ctk.CTkLabel(self, text="Physical RAM Frames", font=theme.FONT_SUBHEAD, text_color=theme.ACCENT_EMERALD).pack(anchor="w", padx=10, pady=(2, 4))
        self.ram_frame = ctk.CTkFrame(self, fg_color=theme.BG_CARD_ALT, corner_radius=8)
        self.ram_frame.pack(fill="x", padx=8, pady=(0, 8))

        ctk.CTkLabel(self, text="TLB Cache", font=theme.FONT_SUBHEAD, text_color=theme.ACCENT_AMBER).pack(anchor="w", padx=10, pady=(2, 4))
        self.tlb_frame = ctk.CTkFrame(self, fg_color=theme.BG_CARD_ALT, corner_radius=8)
        self.tlb_frame.pack(fill="x", padx=8, pady=(0, 8))

        ctk.CTkLabel(self, text="Session Stats", font=theme.FONT_SUBHEAD, text_color=theme.ACCENT_CYAN).pack(anchor="w", padx=10, pady=(2, 4))
        self.stats_frame = ctk.CTkFrame(self, fg_color=theme.BG_CARD_ALT, corner_radius=8)
        self.stats_frame.pack(fill="x", padx=8, pady=(0, 10))

    def refresh_all(self, step: Optional[TranslationStep]) -> None:
        self.refresh_memory(step)
        self.refresh_stats()

    def refresh_memory(self, step: Optional[TranslationStep]) -> None:
        self._refresh_os_and_stack(step)

        active_f = step.frame_number if step else None
        frames_list = step.frames_snapshot if (step and step.frames_snapshot is not None) else self.simulator.frames
        tlb_list = step.tlb_snapshot if (step and step.tlb_snapshot is not None) else self.simulator.tlb

        ram_key = (tuple(frames_list), active_f)
        if ram_key != self._cached_ram_key:
            self._cached_ram_key = ram_key
            for child in self.ram_frame.winfo_children():
                child.destroy()
            for f_idx, occupant in enumerate(frames_list):
                is_act = f_idx == active_f
                row = ctk.CTkFrame(
                    self.ram_frame,
                    fg_color="#064E3B" if is_act else theme.BG_CARD,
                    corner_radius=6,
                    border_width=1,
                    border_color=theme.ACCENT_EMERALD if is_act else theme.BORDER_SUBTLE,
                )
                row.pack(fill="x", padx=4, pady=2)
                ctk.CTkLabel(row, text=f"F{f_idx}", font=theme.FONT_MONO_SM, text_color=theme.TEXT_SECONDARY, width=32).pack(side="left", padx=8, pady=4)
                occ_txt = f"Page {occupant}" if occupant is not None else "FREE"
                occ_col = theme.ACCENT_CYAN if occupant is not None else theme.TEXT_MUTED
                ctk.CTkLabel(row, text=occ_txt, font=theme.FONT_MONO_SM, text_color=occ_col).pack(side="right", padx=8)

        tlb_key = (self.simulator.config.tlb_enabled, tuple((e.page_number, e.frame_number, e.last_used_step) for e in tlb_list))
        if tlb_key != self._cached_tlb_key:
            self._cached_tlb_key = tlb_key
            for child in self.tlb_frame.winfo_children():
                child.destroy()
            if not self.simulator.config.tlb_enabled:
                ctk.CTkLabel(self.tlb_frame, text="TLB Disabled", font=theme.FONT_SMALL, text_color=theme.TEXT_MUTED).pack(pady=8)
            elif not tlb_list:
                ctk.CTkLabel(self.tlb_frame, text="Empty", font=theme.FONT_SMALL, text_color=theme.TEXT_MUTED).pack(pady=8)
            else:
                for item in tlb_list:
                    r = ctk.CTkFrame(self.tlb_frame, fg_color="transparent")
                    r.pack(fill="x", padx=8, pady=2)
                    ctk.CTkLabel(r, text=f"P{item.page_number} → F{item.frame_number}", font=theme.FONT_MONO_SM, text_color=theme.ACCENT_AMBER).pack(side="left")
                    ctk.CTkLabel(r, text=f"t={item.last_used_step}", font=theme.FONT_MONO_SM, text_color=theme.TEXT_MUTED).pack(side="right")

    def refresh_stats(self) -> None:
        for child in self.stats_frame.winfo_children():
            child.destroy()
        s = self.simulator.stats
        items = [
            ("Translations:", str(s.total_translations), theme.TEXT_PRIMARY),
            ("Page Faults:", str(s.total_page_faults), theme.ACCENT_RED),
            ("TLB Hits:", f"{s.tlb_hits} ({s.tlb_hit_rate:.0f}%)", theme.ACCENT_AMBER),
            ("Page Hit Rate:", f"{s.page_hit_rate:.1f}%", theme.ACCENT_EMERALD),
        ]
        for label, val, col in items:
            r = ctk.CTkFrame(self.stats_frame, fg_color="transparent")
            r.pack(fill="x", padx=10, pady=3)
            ctk.CTkLabel(r, text=label, font=theme.FONT_SMALL, text_color=theme.TEXT_SECONDARY).pack(side="left")
            ctk.CTkLabel(r, text=val, font=theme.FONT_MONO_SM, text_color=col).pack(side="right")

    def _refresh_os_and_stack(self, step: Optional[TranslationStep]) -> None:
        policy = self.simulator.config.replacement_policy
        self.stack_title_lbl.configure(
            text=f"Replacement {'Stack (LRU)' if policy == 'LRU' else 'Queue (FIFO)'}"
        )

        if step and step.os_action:
            act_col = theme.ACCENT_RED if step.status == "error" else (theme.ACCENT_AMBER if step.status == "warning" else theme.TEXT_PRIMARY)
            self.os_action_lbl.configure(text=step.os_action, text_color=act_col)
        else:
            self.os_action_lbl.configure(text="OS Idle — Waiting for CPU memory request.", text_color=theme.TEXT_SECONDARY)

        evicted = step.evicted_page if (step and step.stage_id == "PAGE_REPLACE") else None
        added = step.added_page if step else None
        delta_key = (evicted, added)
        if delta_key != self._cached_delta_key:
            self._cached_delta_key = delta_key
            for child in self.os_delta_frame.winfo_children():
                child.destroy()
            if evicted is not None:
                ctk.CTkLabel(
                    self.os_delta_frame, text=f"− REMOVED: Page {evicted}", font=theme.FONT_MONO_SM,
                    text_color=theme.ACCENT_RED, fg_color=theme.ACCENT_RED_BG, corner_radius=6, padx=8, pady=2,
                ).pack(side="left", padx=(0, 4))
            if added is not None:
                ctk.CTkLabel(
                    self.os_delta_frame, text=f"+ ADDED: Page {added}", font=theme.FONT_MONO_SM,
                    text_color=theme.ACCENT_EMERALD, fg_color=theme.ACCENT_EMERALD_BG, corner_radius=6, padx=8, pady=2,
                ).pack(side="left")

        if step and step.queue_snapshot is not None:
            order = list(step.queue_snapshot)
        elif policy == "FIFO":
            order = [p for p in self.simulator.fifo_queue if self.simulator.page_table[p].valid]
        else:
            valid_entries = [e for e in self.simulator.page_table.values() if e.valid and e.frame_number is not None]
            order = [e.page_number for e in sorted(valid_entries, key=lambda e: (e.last_used_step, e.loaded_at_step))]

        stack_key = (policy, tuple(order), added)
        if stack_key == self._cached_stack_key:
            return
        self._cached_stack_key = stack_key

        for child in self.stack_frame.winfo_children():
            child.destroy()

        if not order:
            ctk.CTkLabel(self.stack_frame, text="Stack Empty (No pages in RAM)", font=theme.FONT_SMALL, text_color=theme.TEXT_MUTED).pack(pady=8)
            return

        for idx, page_num in enumerate(reversed(order)):
            is_newest = idx == 0
            is_victim_next = idx == len(order) - 1
            is_just_added = added == page_num

            fg = "#064E3B" if is_just_added else (theme.BG_CARD if not is_victim_next else "#2A151B")
            border = theme.ACCENT_EMERALD if is_just_added else (theme.ACCENT_RED if is_victim_next else theme.BORDER_SUBTLE)
            row = ctk.CTkFrame(self.stack_frame, fg_color=fg, corner_radius=6, border_width=1, border_color=border)
            row.pack(fill="x", padx=6, pady=2)

            ctk.CTkLabel(row, text=f"Page {page_num}", font=theme.FONT_MONO_SM, text_color=theme.TEXT_PRIMARY).pack(side="left", padx=8, pady=3)
            if is_just_added:
                tag, tcol = "+ ADDED", theme.ACCENT_EMERALD
            elif is_victim_next:
                tag, tcol = "NEXT VICTIM", theme.ACCENT_RED
            elif is_newest:
                tag, tcol = ("MRU" if policy == "LRU" else "NEWEST"), theme.ACCENT_CYAN
            else:
                tag, tcol = "", theme.TEXT_MUTED
            if tag:
                ctk.CTkLabel(row, text=tag, font=(theme.FONT_FAMILY, 9, "bold"), text_color=tcol).pack(side="right", padx=8)
