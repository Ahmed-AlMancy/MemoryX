"""Left sidebar: Logical address input, playback controls, and system configuration."""

from typing import Callable
import customtkinter as ctk

from gui.styles import theme


class ControlPanel(ctk.CTkScrollableFrame):
    """Left control panel for address entry, simulation playback, and memory config."""

    def __init__(
        self,
        master,
        on_translate: Callable[[bool], None],
        on_sample_hit: Callable[[], None],
        on_sample_fault: Callable[[], None],
        on_random_addr: Callable[[], None],
        on_step_back: Callable[[], None],
        on_toggle_play: Callable[[], None],
        on_step_next: Callable[[], None],
        on_reset_view: Callable[[], None],
        on_apply_config: Callable[[], None],
        **kwargs,
    ) -> None:
        super().__init__(
            master,
            width=300,
            fg_color=theme.BG_SURFACE,
            corner_radius=10,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            **kwargs,
        )
        self._build_address_card(on_translate, on_sample_hit, on_sample_fault, on_random_addr)
        self._build_playback_card(on_step_back, on_toggle_play, on_step_next, on_reset_view)
        self._build_config_card(on_apply_config)

    def _build_address_card(self, on_translate, on_sample_hit, on_sample_fault, on_random_addr) -> None:
        card = ctk.CTkFrame(self, fg_color=theme.BG_CARD, corner_radius=8, border_width=1, border_color=theme.BORDER_SUBTLE)
        card.pack(fill="x", padx=8, pady=(8, 8))

        ctk.CTkLabel(card, text="Logical Address Input", font=theme.FONT_SUBHEAD, text_color=theme.ACCENT_CYAN).pack(anchor="w", padx=12, pady=(10, 2))
        self.range_hint_lbl = ctk.CTkLabel(card, text="", font=theme.FONT_SMALL, text_color=theme.TEXT_SECONDARY)
        self.range_hint_lbl.pack(anchor="w", padx=12, pady=(0, 6))

        self.addr_entry = ctk.CTkEntry(
            card,
            placeholder_text="e.g. 540 or 0x021C",
            font=theme.FONT_MONO_MD,
            fg_color=theme.BG_INPUT,
            border_color=theme.BORDER_SUBTLE,
            height=36,
        )
        self.addr_entry.pack(fill="x", padx=12, pady=(0, 8))
        self.addr_entry.insert(0, "42")
        self.addr_entry.bind("<Return>", lambda _e: on_translate(True))

        quick_row = ctk.CTkFrame(card, fg_color="transparent")
        quick_row.pack(fill="x", padx=12, pady=(0, 8))
        ctk.CTkButton(quick_row, text="Sample Hit", width=80, height=26, fg_color=theme.BG_INPUT, hover_color=theme.BORDER_SUBTLE, font=theme.FONT_SMALL, command=on_sample_hit).pack(side="left", padx=(0, 4))
        ctk.CTkButton(quick_row, text="Sample Fault", width=88, height=26, fg_color=theme.BG_INPUT, hover_color=theme.BORDER_SUBTLE, font=theme.FONT_SMALL, command=on_sample_fault).pack(side="left", padx=(0, 4))
        ctk.CTkButton(quick_row, text="Random", width=68, height=26, fg_color=theme.BG_INPUT, hover_color=theme.BORDER_SUBTLE, font=theme.FONT_SMALL, command=on_random_addr).pack(side="left")

        btn_row = ctk.CTkFrame(card, fg_color="transparent")
        btn_row.pack(fill="x", padx=12, pady=(0, 12))
        ctk.CTkButton(
            btn_row,
            text="Step-by-Step Translate",
            height=34,
            fg_color=theme.ACCENT_CYAN_HOVER,
            hover_color="#0369A1",
            font=theme.FONT_BODY_BOLD,
            command=lambda: on_translate(True),
        ).pack(fill="x", pady=(0, 5))
        ctk.CTkButton(
            btn_row,
            text="Instant Translate (Skip Animation)",
            height=28,
            fg_color=theme.BG_INPUT,
            hover_color=theme.BORDER_SUBTLE,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            text_color=theme.TEXT_SECONDARY,
            font=theme.FONT_SMALL,
            command=lambda: on_translate(False),
        ).pack(fill="x")

    def _build_playback_card(self, on_step_back, on_toggle_play, on_step_next, on_reset_view) -> None:
        card = ctk.CTkFrame(self, fg_color=theme.BG_CARD, corner_radius=8, border_width=1, border_color=theme.BORDER_SUBTLE)
        card.pack(fill="x", padx=8, pady=(0, 8))
        ctk.CTkLabel(card, text="Simulation Playback", font=theme.FONT_SUBHEAD, text_color=theme.TEXT_PRIMARY).pack(anchor="w", padx=12, pady=(10, 6))

        ctrl_row = ctk.CTkFrame(card, fg_color="transparent")
        ctrl_row.pack(fill="x", padx=10, pady=(0, 8))
        self.btn_back = ctk.CTkButton(ctrl_row, text="◀ Back", width=62, height=30, fg_color=theme.BG_INPUT, hover_color=theme.BORDER_SUBTLE, font=theme.FONT_SMALL, command=on_step_back)
        self.btn_back.pack(side="left", padx=2)
        self.btn_play = ctk.CTkButton(ctrl_row, text="▶ Play", width=68, height=30, fg_color=theme.ACCENT_EMERALD_BG, hover_color="#065F46", text_color=theme.ACCENT_EMERALD, font=theme.FONT_SMALL, command=on_toggle_play)
        self.btn_play.pack(side="left", padx=2)
        self.btn_next = ctk.CTkButton(ctrl_row, text="Next ▶", width=62, height=30, fg_color=theme.BG_INPUT, hover_color=theme.BORDER_SUBTLE, font=theme.FONT_SMALL, command=on_step_next)
        self.btn_next.pack(side="left", padx=2)
        self.btn_reset = ctk.CTkButton(ctrl_row, text="↺", width=36, height=30, fg_color=theme.BG_INPUT, hover_color=theme.ACCENT_RED_BG, font=theme.FONT_BODY_BOLD, command=on_reset_view)
        self.btn_reset.pack(side="left", padx=2)

        spd_row = ctk.CTkFrame(card, fg_color="transparent")
        spd_row.pack(fill="x", padx=12, pady=(0, 10))
        ctk.CTkLabel(spd_row, text="Speed:", font=theme.FONT_SMALL, text_color=theme.TEXT_SECONDARY).pack(side="left")
        self.speed_slider = ctk.CTkSlider(spd_row, from_=250, to=1800, number_of_steps=15)
        self.speed_slider.set(700)
        self.speed_slider.pack(side="right", fill="x", expand=True, padx=(8, 0))

    def _build_config_card(self, on_apply_config) -> None:
        card = ctk.CTkFrame(self, fg_color=theme.BG_CARD, corner_radius=8, border_width=1, border_color=theme.BORDER_SUBTLE)
        card.pack(fill="x", padx=8, pady=(0, 8))
        ctk.CTkLabel(card, text="System Configuration", font=theme.FONT_SUBHEAD, text_color=theme.ACCENT_INDIGO).pack(anchor="w", padx=12, pady=(10, 6))

        self.page_size_var = ctk.StringVar(value="256 B")
        self.num_pages_var = ctk.StringVar(value="16")
        self.num_frames_var = ctk.StringVar(value="8")
        self.tlb_enabled_var = ctk.BooleanVar(value=True)
        self.tlb_size_var = ctk.StringVar(value="4")
        self.policy_var = ctk.StringVar(value="FIFO")

        self._add_cfg_row(card, "Page Size:", self.page_size_var, ["64 B", "128 B", "256 B", "512 B", "1024 B", "4096 B"])
        self._add_cfg_row(card, "Logical Pages:", self.num_pages_var, ["8", "16", "32"])
        self._add_cfg_row(card, "Physical Frames:", self.num_frames_var, ["4", "8", "16"])
        self._add_cfg_row(card, "Replacement:", self.policy_var, ["FIFO", "LRU"])

        tlb_row = ctk.CTkFrame(card, fg_color="transparent")
        tlb_row.pack(fill="x", padx=12, pady=4)
        ctk.CTkCheckBox(tlb_row, text="Enable TLB", variable=self.tlb_enabled_var, font=theme.FONT_SMALL, checkbox_width=18, checkbox_height=18).pack(side="left")
        ctk.CTkOptionMenu(tlb_row, values=["2", "4", "8"], variable=self.tlb_size_var, width=64, height=26, fg_color=theme.BG_INPUT, button_color=theme.BORDER_SUBTLE, font=theme.FONT_SMALL).pack(side="right")

        ctk.CTkButton(
            card,
            text="Apply & Reset Memory",
            height=30,
            fg_color=theme.BG_INPUT,
            hover_color=theme.BORDER_SUBTLE,
            border_width=1,
            border_color=theme.ACCENT_INDIGO,
            text_color=theme.ACCENT_INDIGO,
            font=theme.FONT_BODY_BOLD,
            command=on_apply_config,
        ).pack(fill="x", padx=12, pady=(8, 12))

    def _add_cfg_row(self, parent, label: str, var: ctk.StringVar, values: list) -> None:
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=3)
        ctk.CTkLabel(row, text=label, font=theme.FONT_SMALL, text_color=theme.TEXT_SECONDARY).pack(side="left")
        ctk.CTkOptionMenu(
            row, values=values, variable=var, width=105, height=26,
            fg_color=theme.BG_INPUT, button_color=theme.BORDER_SUBTLE, font=theme.FONT_SMALL
        ).pack(side="right")
