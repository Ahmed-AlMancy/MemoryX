"""Main CustomTkinter application window and simulation coordinator for MEMORYX."""

import random
from typing import Optional
import customtkinter as ctk
from tkinter import messagebox

from core import MMUSimulator, MemoryConfig, SimulationTrace, TranslationStep
from gui.diagram import ArchitectureCanvas
from gui.panels import ControlPanel, EducationView, StepBreakdownPanel, SystemMonitorPanel
from gui.styles import theme


class MemoryXApp(ctk.CTk):
    """MEMORYX – Interactive Logical-to-Physical Address Translation Simulator."""

    def __init__(self) -> None:
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("MEMORYX — Logical-to-Physical Address Translation Simulator")
        self.geometry("1360x830")
        self.minsize(1120, 700)
        self.configure(fg_color=theme.BG_APP)

        self.simulator = MMUSimulator(MemoryConfig())
        self.current_trace: Optional[SimulationTrace] = None
        self.current_step_idx: int = -1
        self.is_playing: bool = False
        self._after_id: Optional[str] = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_header()
        self._build_pages()
        self._switch_tab("Simulator")
        self._refresh_all_views()

    # Expose key control attributes cleanly for readability & testing
    @property
    def addr_entry(self):
        return self.left_panel.addr_entry

    @property
    def page_size_var(self):
        return self.left_panel.page_size_var

    @property
    def num_pages_var(self):
        return self.left_panel.num_pages_var

    @property
    def num_frames_var(self):
        return self.left_panel.num_frames_var

    @property
    def tlb_enabled_var(self):
        return self.left_panel.tlb_enabled_var

    @property
    def tlb_size_var(self):
        return self.left_panel.tlb_size_var

    @property
    def policy_var(self):
        return self.left_panel.policy_var

    # ------------------------------------------------------------------
    # Header & Navigation
    # ------------------------------------------------------------------
    def _build_header(self) -> None:
        header = ctk.CTkFrame(self, fg_color=theme.BG_SURFACE, height=62, corner_radius=0, border_width=1, border_color=theme.BORDER_SUBTLE)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(1, weight=1)

        brand = ctk.CTkFrame(header, fg_color="transparent")
        brand.grid(row=0, column=0, padx=18, pady=10, sticky="w")
        ctk.CTkLabel(brand, text="MEMORYX", font=theme.FONT_TITLE, text_color=theme.ACCENT_CYAN).pack(side="left")
        ctk.CTkLabel(brand, text="  |  Paging & Address Translation Simulator", font=theme.FONT_BODY, text_color=theme.TEXT_SECONDARY).pack(side="left", pady=(2, 0))

        self.nav_var = ctk.StringVar(value="Simulator")
        self.nav_seg = ctk.CTkSegmentedButton(
            header,
            values=["Simulator", "Learn Paging"],
            variable=self.nav_var,
            command=self._switch_tab,
            font=theme.FONT_BODY_BOLD,
            fg_color=theme.BG_INPUT,
            selected_color=theme.ACCENT_CYAN_HOVER,
            selected_hover_color=theme.ACCENT_CYAN_HOVER,
            unselected_color=theme.BG_INPUT,
            unselected_hover_color=theme.BG_CARD,
            height=34,
        )
        self.nav_seg.grid(row=0, column=1, padx=12, pady=12)

        self.demo_var = ctk.StringVar(value="Quick Demos...")
        self.demo_menu = ctk.CTkOptionMenu(
            header,
            values=[
                "Quick Demos...",
                "1. Page Table Hit",
                "2. TLB Fast Hit",
                "3. Page Fault (Free Frame)",
                "4. Full RAM & Replacement",
            ],
            variable=self.demo_var,
            width=190,
            height=32,
            fg_color=theme.BG_CARD,
            button_color=theme.BORDER_SUBTLE,
            font=theme.FONT_SMALL,
            command=self._run_demo_scenario,
        )
        self.demo_menu.grid(row=0, column=2, padx=(6, 18), pady=12, sticky="e")

    def _build_pages(self) -> None:
        self.container = ctk.CTkFrame(self, fg_color=theme.BG_APP, corner_radius=0)
        self.container.grid(row=1, column=0, sticky="nsew")
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.sim_page = ctk.CTkFrame(self.container, fg_color=theme.BG_APP)
        self._build_simulator_page()

        self.edu_page = EducationView(self.container)
        self.pages = {"Simulator": self.sim_page, "Learn Paging": self.edu_page}

    def _build_simulator_page(self) -> None:
        self.sim_page.grid_columnconfigure(0, weight=0)
        self.sim_page.grid_columnconfigure(1, weight=1)
        self.sim_page.grid_columnconfigure(2, weight=0)
        self.sim_page.grid_rowconfigure(0, weight=1)

        self.left_panel = ControlPanel(
            self.sim_page,
            on_translate=self._start_translation,
            on_sample_hit=self._fill_sample_hit,
            on_sample_fault=self._fill_sample_fault,
            on_random_addr=self._fill_random_addr,
            on_step_back=self._step_back,
            on_toggle_play=self._toggle_play,
            on_step_next=self._step_next,
            on_reset_view=self._reset_trace_view,
            on_apply_config=self._apply_config,
        )
        self.left_panel.grid(row=0, column=0, sticky="ns", padx=(12, 6), pady=12)

        center = ctk.CTkFrame(self.sim_page, fg_color="transparent")
        center.grid(row=0, column=1, sticky="nsew", padx=6, pady=12)
        center.grid_columnconfigure(0, weight=1)
        center.grid_rowconfigure(0, weight=3)
        center.grid_rowconfigure(1, weight=2)

        self.arch_canvas = ArchitectureCanvas(center, height=300)
        self.arch_canvas.grid(row=0, column=0, sticky="nsew", pady=(0, 8))

        self.step_panel = StepBreakdownPanel(center, on_jump_step=self._jump_to_step)
        self.step_panel.grid(row=1, column=0, sticky="nsew")

        self.right_panel = SystemMonitorPanel(self.sim_page, simulator=self.simulator)
        self.right_panel.grid(row=0, column=2, sticky="ns", padx=(6, 12), pady=12)

    def _switch_tab(self, tab_name: str) -> None:
        for name, frame in self.pages.items():
            if name == tab_name:
                frame.grid(row=0, column=0, sticky="nsew")
            else:
                frame.grid_forget()
        if tab_name == "Simulator":
            self._refresh_all_views()

    # ------------------------------------------------------------------
    # Playback & Lifecycle
    # ------------------------------------------------------------------
    def destroy(self) -> None:
        self._cancel_timer()
        super().destroy()

    def _cancel_timer(self) -> None:
        if self._after_id is not None:
            self.after_cancel(self._after_id)
            self._after_id = None
        self.step_panel.cancel_animation()

    def _start_translation(self, auto_play: bool = True) -> None:
        self._cancel_timer()
        self.is_playing = False
        trace = self.simulator.translate(self.addr_entry.get().strip())
        self.current_trace = trace

        if not trace.valid_request and not trace.steps:
            messagebox.showerror("Invalid Logical Address", trace.error_message)
            self.right_panel.refresh_stats()
            return

        self.current_step_idx = 0 if auto_play else len(trace.steps) - 1
        self._render_current_step()
        self.right_panel.refresh_stats()

        if auto_play and len(trace.steps) > 1:
            self.is_playing = True
            self.left_panel.btn_play.configure(text="⏸ Pause")
            self._schedule_next_step()
        else:
            self.left_panel.btn_play.configure(text="▶ Play")

    def _schedule_next_step(self) -> None:
        if not self.is_playing or self.current_trace is None:
            return
        if self.current_step_idx >= len(self.current_trace.steps) - 1:
            self.is_playing = False
            self.left_panel.btn_play.configure(text="▶ Play")
            return
        delay_ms = int(2050 - self.left_panel.speed_slider.get())
        self._after_id = self.after(delay_ms, self._advance_auto)

    def _advance_auto(self) -> None:
        if not self.is_playing or self.current_trace is None:
            return
        if self.current_step_idx < len(self.current_trace.steps) - 1:
            self.current_step_idx += 1
            self._render_current_step()
            self._schedule_next_step()
        else:
            self.is_playing = False
            self.left_panel.btn_play.configure(text="▶ Play")

    def _toggle_play(self) -> None:
        if self.current_trace is None or not self.current_trace.steps:
            return
        if self.is_playing:
            self.is_playing = False
            self._cancel_timer()
            self.arch_canvas.stop_packet_animation()
            self.left_panel.btn_play.configure(text="▶ Play")
        else:
            if self.current_step_idx >= len(self.current_trace.steps) - 1:
                self.current_step_idx = 0
                self._render_current_step()
            self.is_playing = True
            self.left_panel.btn_play.configure(text="⏸ Pause")
            self._schedule_next_step()

    def _step_next(self) -> None:
        if self.current_trace is None or not self.current_trace.steps:
            return
        self.is_playing = False
        self._cancel_timer()
        self.left_panel.btn_play.configure(text="▶ Play")
        if self.current_step_idx < len(self.current_trace.steps) - 1:
            self.current_step_idx += 1
            self._render_current_step()

    def _step_back(self) -> None:
        if self.current_trace is None or not self.current_trace.steps:
            return
        self.is_playing = False
        self._cancel_timer()
        self.left_panel.btn_play.configure(text="▶ Play")
        if self.current_step_idx > 0:
            self.current_step_idx -= 1
            self._render_current_step(reverse=True)

    def _jump_to_step(self, index: int) -> None:
        if self.current_trace is None or not (0 <= index < len(self.current_trace.steps)):
            return
        self.is_playing = False
        self._cancel_timer()
        self.left_panel.btn_play.configure(text="▶ Play")
        reverse = index < self.current_step_idx
        self.current_step_idx = index
        self._render_current_step(reverse=reverse)

    def _reset_trace_view(self) -> None:
        self.is_playing = False
        self._cancel_timer()
        self.arch_canvas.stop_packet_animation()
        self.left_panel.btn_play.configure(text="▶ Play")
        self.current_trace = None
        self.current_step_idx = -1
        self.arch_canvas.update_state(self.simulator.config, None)
        self.step_panel.reset()
        self.right_panel.refresh_memory(None)

    def _active_step(self) -> Optional[TranslationStep]:
        if self.current_trace and 0 <= self.current_step_idx < len(self.current_trace.steps):
            return self.current_trace.steps[self.current_step_idx]
        return None

    def _render_current_step(self, reverse: bool = False) -> None:
        step = self._active_step()
        if step is None or self.current_trace is None:
            return
        self.step_panel.render_step(self.current_trace, self.current_step_idx, self.simulator.config)
        self.arch_canvas.update_state(self.simulator.config, step, reverse=reverse)
        self.right_panel.refresh_memory(step)

    # ------------------------------------------------------------------
    # Configuration & Quick Demo Helpers
    # ------------------------------------------------------------------
    def _apply_config(self) -> None:
        self._cancel_timer()
        self.is_playing = False
        try:
            cfg = MemoryConfig(
                page_size=int(self.page_size_var.get().split()[0]),
                num_logical_pages=int(self.num_pages_var.get()),
                num_physical_frames=int(self.num_frames_var.get()),
                tlb_enabled=bool(self.tlb_enabled_var.get()),
                tlb_size=int(self.tlb_size_var.get()),
                replacement_policy=self.policy_var.get(),
            )
            self.simulator.reconfigure(cfg, load_defaults=True)
            self._reset_trace_view()
            self._refresh_all_views()
        except ValueError as exc:
            messagebox.showerror("Configuration Error", str(exc))

    def _fill_sample_hit(self) -> None:
        psize = self.simulator.config.page_size
        valid_pages = [p for p, e in self.simulator.page_table.items() if e.valid]
        page = valid_pages[0] if valid_pages else 0
        self.addr_entry.delete(0, "end")
        self.addr_entry.insert(0, str(page * psize + min(42, psize - 1)))

    def _fill_sample_fault(self) -> None:
        psize = self.simulator.config.page_size
        absent_pages = [p for p, e in self.simulator.page_table.items() if not e.valid]
        page = absent_pages[0] if absent_pages else (self.simulator.config.num_logical_pages - 1)
        self.addr_entry.delete(0, "end")
        self.addr_entry.insert(0, str(page * psize + min(19, psize - 1)))

    def _fill_random_addr(self) -> None:
        self.addr_entry.delete(0, "end")
        self.addr_entry.insert(0, str(random.randint(0, self.simulator.config.max_logical_address)))

    def _run_demo_scenario(self, choice: str) -> None:
        if choice.startswith("Quick"):
            return
        self._switch_tab("Simulator")
        self.nav_var.set("Simulator")
        psize = self.simulator.config.page_size

        if choice.startswith("1."):
            self._fill_sample_hit()
            self._start_translation(auto_play=True)
        elif choice.startswith("2."):
            if not self.simulator.config.tlb_enabled:
                self.simulator.config.tlb_enabled = True
                self.tlb_enabled_var.set(True)
            valid_pages = [p for p, e in self.simulator.page_table.items() if e.valid]
            p = valid_pages[0] if valid_pages else 0
            self.simulator.translate(p * psize + 5)
            self.addr_entry.delete(0, "end")
            self.addr_entry.insert(0, str(p * psize + min(77, psize - 1)))
            self._start_translation(auto_play=True)
        elif choice.startswith("3."):
            self._fill_sample_fault()
            self._start_translation(auto_play=True)
        elif choice.startswith("4."):
            for p in range(self.simulator.config.num_logical_pages):
                if all(f is not None for f in self.simulator.frames):
                    break
                if not self.simulator.page_table[p].valid:
                    self.simulator.translate(p * psize + 1)
            absent = [p for p, e in self.simulator.page_table.items() if not e.valid]
            target_p = absent[0] if absent else 0
            self.addr_entry.delete(0, "end")
            self.addr_entry.insert(0, str(target_p * psize + min(33, psize - 1)))
            self._start_translation(auto_play=True)

        self.demo_var.set("Quick Demos...")

    def _refresh_all_views(self) -> None:
        cfg = self.simulator.config
        self.left_panel.range_hint_lbl.configure(
            text=f"Range: 0 – {cfg.max_logical_address} (0x0 – 0x{cfg.max_logical_address:X}) | {cfg.logical_address_bits}-bit"
        )
        step = self._active_step()
        self.right_panel.refresh_all(step)
        self.arch_canvas.update_state(cfg, step)
