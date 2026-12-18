"""Center-bottom panel: Bit-level breakdown pills, clickable step flow, and explanation card."""

from typing import Callable, List, Optional
import customtkinter as ctk

from core import MemoryConfig, SimulationTrace, TranslationStep, format_binary
from gui.styles import theme


SHORT_STAGE_NAMES = {
    "CPU_GEN": "CPU",
    "MMU_RECV": "MMU",
    "ADDR_SPLIT": "Split",
    "TLB_LOOKUP": "TLB",
    "PAGE_TABLE_SEARCH": "PageTable",
    "PAGE_FAULT_DETECT": "Fault!",
    "PAGE_REPLACE": "Evict",
    "PAGE_LOAD": "Load",
    "FRAME_IDENTIFY": "Frame",
    "PHYS_CALC": "Calc",
    "RESULT": "Done",
    "OUT_OF_RANGE": "Error",
}

STATUS_COLORS = {
    "info": theme.ACCENT_CYAN,
    "success": theme.ACCENT_EMERALD,
    "warning": theme.ACCENT_AMBER,
    "error": theme.ACCENT_RED,
}


class StepBreakdownPanel(ctk.CTkFrame):
    """Displays the bit-field pill strip and step-by-step explanation card."""

    def __init__(self, master, on_jump_step: Callable[[int], None], **kwargs) -> None:
        super().__init__(master, fg_color="transparent", **kwargs)
        self.on_jump_step = on_jump_step
        self._progress_after_id: Optional[str] = None
        self._flow_pills_trace_id: Optional[int] = None
        self._flow_pill_buttons: List[ctk.CTkButton] = []

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_bit_strip()
        self._build_step_card()

    def _build_bit_strip(self) -> None:
        bit_card = ctk.CTkFrame(self, fg_color=theme.BG_SURFACE, corner_radius=10, border_width=1, border_color=theme.BORDER_SUBTLE)
        bit_card.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        bit_card.grid_columnconfigure(0, weight=1)
        bit_card.grid_columnconfigure(2, weight=1)

        log_box = ctk.CTkFrame(bit_card, fg_color="transparent")
        log_box.grid(row=0, column=0, padx=10, pady=8, sticky="w")
        ctk.CTkLabel(log_box, text="LOGICAL", font=(theme.FONT_FAMILY, 9, "bold"), text_color=theme.TEXT_MUTED).pack(side="left", padx=(2, 6))
        self.pill_page = ctk.CTkLabel(log_box, text="Page p", font=theme.FONT_MONO_SM, text_color=theme.ACCENT_CYAN, fg_color="#0F2942", corner_radius=6, padx=10, pady=4)
        self.pill_page.pack(side="left", padx=2)
        self.pill_log_off = ctk.CTkLabel(log_box, text="Offset d", font=theme.FONT_MONO_SM, text_color=theme.ACCENT_INDIGO, fg_color="#1E1B4B", corner_radius=6, padx=10, pady=4)
        self.pill_log_off.pack(side="left", padx=2)

        ctk.CTkLabel(bit_card, text="⟹", font=theme.FONT_HEADING, text_color=theme.ACCENT_CYAN).grid(row=0, column=1, padx=4)

        phys_box = ctk.CTkFrame(bit_card, fg_color="transparent")
        phys_box.grid(row=0, column=2, padx=10, pady=8, sticky="e")
        ctk.CTkLabel(phys_box, text="PHYSICAL", font=(theme.FONT_FAMILY, 9, "bold"), text_color=theme.TEXT_MUTED).pack(side="left", padx=(2, 6))
        self.pill_frame = ctk.CTkLabel(phys_box, text="Frame f", font=theme.FONT_MONO_SM, text_color=theme.ACCENT_EMERALD, fg_color="#064E3B", corner_radius=6, padx=10, pady=4)
        self.pill_frame.pack(side="left", padx=2)
        self.pill_phys_off = ctk.CTkLabel(phys_box, text="Offset d", font=theme.FONT_MONO_SM, text_color=theme.ACCENT_INDIGO, fg_color="#1E1B4B", corner_radius=6, padx=10, pady=4)
        self.pill_phys_off.pack(side="left", padx=2)
        self.pill_phys_total = ctk.CTkLabel(phys_box, text="= --", font=theme.FONT_MONO_SM, text_color=theme.TEXT_PRIMARY, fg_color=theme.BG_CARD, corner_radius=6, padx=10, pady=4)
        self.pill_phys_total.pack(side="left", padx=(4, 0))

        # Full Binary & Frame + Offset Breakdown Row
        self.binary_log_lbl = ctk.CTkLabel(
            bit_card, text="Binary Logical: --", font=theme.FONT_MONO_SM, text_color=theme.TEXT_SECONDARY, anchor="w"
        )
        self.binary_log_lbl.grid(row=1, column=0, padx=12, pady=(0, 8), sticky="w")

        self.binary_phys_lbl = ctk.CTkLabel(
            bit_card, text="Binary Physical: --  |  Frame + Offset", font=theme.FONT_MONO_SM, text_color=theme.TEXT_SECONDARY, anchor="e"
        )
        self.binary_phys_lbl.grid(row=1, column=2, padx=12, pady=(0, 8), sticky="e")

    def _build_step_card(self) -> None:
        step_card = ctk.CTkFrame(self, fg_color=theme.BG_SURFACE, corner_radius=10, border_width=1, border_color=theme.BORDER_SUBTLE)
        step_card.grid(row=1, column=0, sticky="nsew")
        step_card.grid_columnconfigure(0, weight=1)

        step_top = ctk.CTkFrame(step_card, fg_color="transparent")
        step_top.grid(row=0, column=0, sticky="ew", padx=14, pady=(10, 4))
        self.step_badge_lbl = ctk.CTkLabel(step_top, text="READY", font=theme.FONT_SMALL, text_color=theme.ACCENT_CYAN, fg_color=theme.BG_INPUT, corner_radius=6, padx=10, pady=2)
        self.step_badge_lbl.pack(side="left")
        self.step_counter_lbl = ctk.CTkLabel(step_top, text="Step 0 / 0", font=theme.FONT_MONO_SM, text_color=theme.TEXT_SECONDARY)
        self.step_counter_lbl.pack(side="right")

        self.step_progress = ctk.CTkProgressBar(step_card, height=6, progress_color=theme.BG_INPUT, fg_color=theme.BG_INPUT)
        self.step_progress.grid(row=1, column=0, sticky="ew", padx=14, pady=(2, 6))
        self.step_progress.set(0)

        self.step_flow_frame = ctk.CTkFrame(step_card, fg_color="transparent")
        self.step_flow_frame.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 6))

        self.step_title_lbl = ctk.CTkLabel(step_card, text="Enter a logical address and click Translate to begin.", font=theme.FONT_HEADING, text_color=theme.TEXT_PRIMARY, anchor="w")
        self.step_title_lbl.grid(row=3, column=0, sticky="ew", padx=14, pady=(0, 4))

        self.step_desc_lbl = ctk.CTkLabel(
            step_card,
            text="MEMORYX will break down the logical address into Page Number & Offset, check the TLB and Page Table, handle any Page Faults, and compute the exact Physical Address.",
            font=theme.FONT_BODY,
            text_color=theme.TEXT_SECONDARY,
            justify="left",
            anchor="w",
            wraplength=620,
        )
        self.step_desc_lbl.grid(row=4, column=0, sticky="ew", padx=14, pady=(0, 8))
        self.step_desc_lbl.bind("<Configure>", lambda e: self.step_desc_lbl.configure(wraplength=max(320, e.width - 16)))

        self.step_formula_lbl = ctk.CTkLabel(step_card, text="Formula will appear here during simulation", font=theme.FONT_MONO_MD, text_color=theme.ACCENT_AMBER, fg_color=theme.BG_INPUT, corner_radius=6, padx=12, pady=8, anchor="w")
        self.step_formula_lbl.grid(row=5, column=0, sticky="ew", padx=14, pady=(0, 12))

    def cancel_animation(self) -> None:
        if self._progress_after_id is not None:
            self.after_cancel(self._progress_after_id)
            self._progress_after_id = None

    def reset(self) -> None:
        self.cancel_animation()
        self.step_badge_lbl.configure(text="READY", text_color=theme.ACCENT_CYAN)
        self.step_counter_lbl.configure(text="Step 0 / 0")
        self.step_progress.configure(progress_color=theme.BG_INPUT)
        self.step_progress.set(0)
        for child in self.step_flow_frame.winfo_children():
            child.destroy()
        self._flow_pills_trace_id = None
        self._flow_pill_buttons = []
        self.step_title_lbl.configure(text="Simulation view reset. Enter a logical address to translate.")
        self.step_desc_lbl.configure(text="Memory mappings and statistics are preserved. Use 'Apply & Reset Memory' to reset RAM.")
        self.step_formula_lbl.configure(text="Formula will appear here during simulation", text_color=theme.ACCENT_AMBER)
        self.pill_page.configure(text="Page p")
        self.pill_log_off.configure(text="Offset d")
        self.pill_frame.configure(text="Frame f")
        self.pill_phys_off.configure(text="Offset d")
        self.pill_phys_total.configure(text="= --", text_color=theme.TEXT_MUTED)
        self.binary_log_lbl.configure(text="Binary Logical: --", text_color=theme.TEXT_SECONDARY)
        self.binary_phys_lbl.configure(text="Binary Physical: --  |  Frame + Offset", text_color=theme.TEXT_SECONDARY)

    def render_step(self, trace: SimulationTrace, step_idx: int, config: MemoryConfig) -> None:
        step: TranslationStep = trace.steps[step_idx]
        total = len(trace.steps)

        self.step_counter_lbl.configure(text=f"Step {step.step_index} / {total}")
        self.step_progress.configure(progress_color=theme.ACCENT_CYAN)
        self._animate_progress_to(step.step_index / max(1, total))
        self._render_flow_pills(trace, step_idx)

        col = STATUS_COLORS.get(step.status, theme.ACCENT_CYAN)
        self.step_badge_lbl.configure(text=step.stage_id.replace("_", " "), text_color=col)
        self.step_title_lbl.configure(text=step.title)
        self.step_desc_lbl.configure(text=step.description)
        self.step_formula_lbl.configure(text=step.formula or "--", text_color=col)

        if step.page_number is not None and step.offset is not None:
            self.pill_page.configure(text=f"P={step.page_number} ({format_binary(step.page_number, config.page_bits)})")
            self.pill_log_off.configure(text=f"d={step.offset} ({format_binary(step.offset, config.offset_bits)})")
        elif step.logical_address is not None:
            self.pill_page.configure(text=f"Addr {step.logical_address}")
            self.pill_log_off.configure(text=f"0x{step.logical_address:04X}")

        if step.logical_address is not None and step.logical_address >= 0:
            full_log_bin = format_binary(step.logical_address, config.logical_address_bits)
            self.binary_log_lbl.configure(
                text=f"Binary ({config.logical_address_bits}-bit): {full_log_bin}",
                text_color=theme.ACCENT_CYAN,
            )
        else:
            self.binary_log_lbl.configure(text="Binary Logical: --", text_color=theme.TEXT_SECONDARY)

        if step.frame_number is not None and step.offset is not None:
            f_bits = max(1, (config.num_physical_frames - 1).bit_length())
            phys_bits = f_bits + config.offset_bits
            self.pill_frame.configure(text=f"F={step.frame_number} ({format_binary(step.frame_number, f_bits)})")
            self.pill_phys_off.configure(text=f"d={step.offset} ({format_binary(step.offset, config.offset_bits)})")
            if step.physical_address is not None:
                self.pill_phys_total.configure(text=f"= {step.physical_address} (0x{step.physical_address:04X})", text_color=theme.ACCENT_EMERALD)
                full_phys_bin = format_binary(step.physical_address, phys_bits)
                self.binary_phys_lbl.configure(
                    text=f"Frame {step.frame_number} + Offset {step.offset}  |  Binary ({phys_bits}-bit): {full_phys_bin}",
                    text_color=theme.ACCENT_EMERALD,
                )
            else:
                self.pill_phys_total.configure(text="= ...", text_color=theme.TEXT_SECONDARY)
                self.binary_phys_lbl.configure(
                    text=f"Frame {step.frame_number} + Offset {step.offset}  |  Calculating...",
                    text_color=theme.ACCENT_AMBER,
                )
        else:
            self.pill_frame.configure(text="Frame f")
            self.pill_phys_off.configure(text="Offset d")
            self.pill_phys_total.configure(text="= --", text_color=theme.TEXT_MUTED)
            self.binary_phys_lbl.configure(text="Binary Physical: --  |  Frame + Offset", text_color=theme.TEXT_SECONDARY)

    def _render_flow_pills(self, trace: SimulationTrace, current_idx: int) -> None:
        trace_id = id(trace)
        if self._flow_pills_trace_id != trace_id or len(self._flow_pill_buttons) != len(trace.steps):
            for child in self.step_flow_frame.winfo_children():
                child.destroy()
            self._flow_pill_buttons = []
            self._flow_pills_trace_id = trace_id
            for i, st in enumerate(trace.steps):
                label = f"{st.step_index}.{SHORT_STAGE_NAMES.get(st.stage_id, st.stage_id)}"
                btn = ctk.CTkButton(
                    self.step_flow_frame,
                    text=label,
                    height=24,
                    width=52,
                    corner_radius=6,
                    hover_color=theme.BORDER_SUBTLE,
                    command=lambda idx=i: self.on_jump_step(idx),
                )
                btn.pack(side="left", padx=(0, 4))
                self._flow_pill_buttons.append(btn)

        for i, (st, btn) in enumerate(zip(trace.steps, self._flow_pill_buttons)):
            is_curr = i == current_idx
            is_past = i < current_idx
            col = STATUS_COLORS.get(st.status, theme.ACCENT_CYAN)
            btn.configure(
                fg_color=col if is_curr else (theme.BG_CARD if is_past else theme.BG_INPUT),
                text_color="#0B1120" if is_curr else (col if is_past else theme.TEXT_MUTED),
                font=(theme.FONT_FAMILY, 10, "bold" if is_curr else "normal"),
            )

    def _animate_progress_to(self, target: float, steps_left: int = 8) -> None:
        self.cancel_animation()
        current = float(self.step_progress.get())
        if steps_left <= 1 or abs(target - current) < 0.01:
            self.step_progress.set(target)
            return
        self.step_progress.set(current + (target - current) * 0.35)
        self._progress_after_id = self.after(18, lambda: self._animate_progress_to(target, steps_left - 1))
