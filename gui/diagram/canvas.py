"""Interactive 3D-styled hardware architecture diagram canvas with live animations."""

import math
import tkinter as tk
from typing import Dict, List, Optional, Tuple

from core import MemoryConfig, TranslationStep
from gui.styles import theme
from gui.diagram.helpers import blend_color as _blend, draw_3d_block, point_along_polyline as _point_along_polyline


class ArchitectureCanvas(tk.Canvas):
    """Draws 3D-extruded CPU, MMU, TLB, Page Table, RAM, and Disk with live packet animations."""

    def __init__(self, master, **kwargs) -> None:
        kwargs.setdefault("bg", "#080E1C")
        kwargs.setdefault("highlightthickness", 1)
        kwargs.setdefault("highlightbackground", theme.BORDER_SUBTLE)
        super().__init__(master, **kwargs)

        self._step: Optional[TranslationStep] = None
        self._config: MemoryConfig = MemoryConfig()
        self._anim_phase: float = 0.0
        self._packet_progress: float = 0.0
        self._packet_running: bool = False
        self._reverse_anim: bool = False
        self._anim_job: Optional[str] = None
        self._box_coords: Dict[str, Tuple[float, float, float, float]] = {}
        self._active_bus_paths: List[Tuple[str, List[Tuple[float, float]], str, bool]] = []
        self._packet_items: List[Tuple[int, int, int, List[Tuple[float, float]], bool]] = []

        self.bind("<Configure>", self._on_resize)
        self.bind("<Destroy>", self._on_destroy)
        self._start_anim_loop()

    def _on_destroy(self, _event=None) -> None:
        if self._anim_job is not None:
            try:
                self.after_cancel(self._anim_job)
            except tk.TclError:
                pass
            self._anim_job = None

    def _start_anim_loop(self) -> None:
        if self._anim_job is None:
            self._tick_animation()

    def _tick_animation(self) -> None:
        try:
            if not self.winfo_exists():
                return
            self._anim_phase = (self._anim_phase + 0.12) % (2 * math.pi)
            if self._packet_running and self._step is not None and self._step.active_arrows:
                self._packet_progress += 0.022
                if self._packet_progress >= 1.0:
                    self._packet_progress = 1.0
                    self._packet_running = False
                    if self.winfo_ismapped():
                        self._update_packet_coords()
                        self.delete("anim_packet")
                        self._packet_items = []
                elif self.winfo_ismapped():
                    self._update_packet_coords()
            self._anim_job = self.after(16, self._tick_animation)
        except tk.TclError:
            self._anim_job = None

    def stop_packet_animation(self) -> None:
        """Immediately halt and clear any moving packet on pause/reset."""
        self._packet_running = False
        self._packet_progress = 0.0
        self._packet_items = []
        try:
            self.delete("anim_packet")
        except tk.TclError:
            pass

    def update_state(self, config: MemoryConfig, step: Optional[TranslationStep], reverse: bool = False) -> None:
        changed = step is not self._step
        self._config = config
        self._step = step
        self._reverse_anim = reverse
        if changed:
            self._packet_progress = 0.0
            self._packet_running = bool(step is not None and step.active_arrows)
        self.redraw()

    def _on_resize(self, _event=None) -> None:
        self.redraw()

    def _draw_3d_block(
        self, x1: float, y1: float, x2: float, y2: float, depth: float,
        top_fill: str, side_fill: str, bottom_fill: str, outline: str, outline_width: float, highlight_top: str,
    ) -> None:
        draw_3d_block(self, x1, y1, x2, y2, depth, top_fill, side_fill, bottom_fill, outline, outline_width, highlight_top)

    def _component_style(self, comp_id: str, base_accent: str) -> Dict[str, object]:
        active = self._step is not None and comp_id in self._step.active_components
        if not active:
            return {
                "active": False,
                "top_fill": "#162033",
                "side_fill": "#0D1526",
                "bottom_fill": "#0A101E",
                "outline": theme.BORDER_SUBTLE,
                "width": 1.5,
                "title_color": theme.TEXT_SECONDARY,
                "value_color": theme.TEXT_PRIMARY,
                "led_color": "#334155",
                "accent": base_accent,
            }

        status = self._step.status if self._step else "info"
        if status == "error" and comp_id in ("PAGE_TABLE", "DISK", "RAM", "MMU"):
            glow = theme.ACCENT_RED
        elif status == "warning" and comp_id in ("TLB", "DISK", "RAM"):
            glow = theme.ACCENT_AMBER
        elif status == "success":
            glow = theme.ACCENT_EMERALD
        else:
            glow = base_accent

        pulse = 0.65
        top_fill = _blend("#182640", glow, 0.18)
        outline = _blend(glow, "#FFFFFF", 0.25 * pulse)

        return {
            "active": True,
            "top_fill": top_fill,
            "side_fill": _blend("#0D1526", glow, 0.18),
            "bottom_fill": _blend("#0A101E", glow, 0.12),
            "outline": outline,
            "width": 2.6,
            "title_color": glow,
            "value_color": "#FFFFFF",
            "led_color": _blend(glow, "#FFFFFF", 0.5 * pulse),
            "accent": glow,
        }

    def _bus_path(self, arrow_id: str) -> Optional[Tuple[List[Tuple[float, float]], str, bool, str]]:
        """Return (polyline_points, default_color, bidirectional, short_label)."""
        b = self._box_coords
        if not all(k in b for k in ("CPU", "MMU", "TLB", "PAGE_TABLE", "RAM", "DISK")):
            return None
        cpu = b["CPU"]
        mmu = b["MMU"]
        tlb = b["TLB"]
        pt = b["PAGE_TABLE"]
        ram = b["RAM"]
        disk = b["DISK"]

        # Open horizontal corridor y between TLB bottom and Page Table top
        corridor_y = (tlb[3] + 8 + pt[1]) / 2
        right_gutter_x = (tlb[2] + 8 + ram[0]) / 2

        if arrow_id == "CPU_MMU":
            y = (cpu[1] + cpu[3]) / 2
            return ([(cpu[2] + 7, y), (mmu[0] - 2, y)], theme.ACCENT_CYAN, False, "Addr")
        if arrow_id == "MMU_TLB":
            return (
                [(mmu[2] + 7, (tlb[1] + tlb[3]) / 2), (tlb[0] - 2, (tlb[1] + tlb[3]) / 2)],
                theme.ACCENT_AMBER, True, "TLB",
            )
        if arrow_id == "MMU_PT":
            return (
                [(mmu[2] + 7, (pt[1] + pt[3]) / 2), (pt[0] - 2, (pt[1] + pt[3]) / 2)],
                theme.ACCENT_INDIGO, True, "PT",
            )
        if arrow_id == "MMU_RAM":
            # Clean orthogonal route through the open corridor between TLB and Page Table!
            ram_in_y = ram[1] + (ram[3] - ram[1]) * 0.65
            return (
                [
                    (mmu[2] + 7, corridor_y),
                    (right_gutter_x, corridor_y),
                    (right_gutter_x, ram_in_y),
                    (ram[0] - 2, ram_in_y),
                ],
                theme.ACCENT_EMERALD, False, "Phys Addr",
            )
        if arrow_id == "DISK_RAM":
            cx = (ram[0] + ram[2]) / 2
            return ([(cx, disk[1] - 2), (cx, ram[3] + 9)], theme.ACCENT_AMBER, False, "Swap")
        return None

    def _draw_bus_and_packet(self, arrow_id: str) -> None:
        info = self._bus_path(arrow_id)
        if info is None:
            return
        pts, default_color, bidir, lbl = info
        flat_coords = [c for p in pts for c in p]
        active = self._step is not None and arrow_id in self._step.active_arrows

        if not active:
            self.create_line(
                *flat_coords,
                fill="#27354D", width=2, dash=(5, 4),
                arrow=tk.BOTH if bidir else tk.LAST,
                joinstyle=tk.ROUND,
            )
            return

        status = self._step.status if self._step else "info"
        if status == "error":
            color = theme.ACCENT_RED
        elif status == "warning":
            color = theme.ACCENT_AMBER
        elif status == "success":
            color = theme.ACCENT_EMERALD
        else:
            color = default_color

        # Outer glow + crisp core bus
        self.create_line(*flat_coords, fill=_blend("#080E1C", color, 0.35), width=8, capstyle=tk.ROUND, joinstyle=tk.ROUND)
        self.create_line(
            *flat_coords,
            fill=color, width=3,
            arrow=tk.BOTH if bidir else tk.LAST,
            joinstyle=tk.ROUND,
        )

        # Store active bus path for lightweight 30fps packet-only updates
        self._active_bus_paths.append((arrow_id, pts, color, bidir))

        # Clean pill label positioned cleanly above the first segment
        lx = (pts[0][0] + pts[1][0]) / 2
        ly = (pts[0][1] + pts[1][1]) / 2 - 14
        if arrow_id == "DISK_RAM":
            lx = pts[0][0] + 28
            ly = (pts[0][1] + pts[1][1]) / 2
        pad = len(lbl) * 3.5 + 8
        self.create_rectangle(lx - pad, ly - 8, lx + pad, ly + 8, fill="#080E1C", outline=color, width=1)
        self.create_text(lx, ly, text=lbl, fill=color, font=(theme.FONT_FAMILY, 8, "bold"))

    def _init_packet_items(self) -> None:
        """Create packet canvas items once per step so animation only calls coords()."""
        self.delete("anim_packet")
        self._packet_items = []
        if not self._packet_running:
            return
        for _arrow_id, pts, color, bidir in self._active_bus_paths:
            trail_id = self.create_line(0, 0, 0, 0, fill="#FFFFFF", width=2.5, capstyle=tk.ROUND, tags="anim_packet")
            halo_id = self.create_oval(0, 0, 0, 0, fill=_blend("#080E1C", color, 0.45), outline="", tags="anim_packet")
            dot_id = self.create_oval(0, 0, 0, 0, fill="#FFFFFF", outline=color, width=1.5, tags="anim_packet")
            self._packet_items.append((trail_id, halo_id, dot_id, pts, bidir))
        self._update_packet_coords()

    def _update_packet_coords(self) -> None:
        """60fps zero-allocation update: moves existing packet items smoothly with easing."""
        p = max(0.0, min(1.0, self._packet_progress))
        # Smooth cubic ease-in-out
        eased = 3 * p * p - 2 * p * p * p
        for trail_id, halo_id, dot_id, pts, bidir in self._packet_items:
            if bidir:
                t = 1.0 - abs(2.0 * eased - 1.0)
                t_tail = max(0.0, t - 0.12) if eased <= 0.5 else min(1.0, t + 0.12)
            else:
                t = (1.0 - eased) if self._reverse_anim else eased
                t_tail = min(1.0, t + 0.12) if self._reverse_anim else max(0.0, t - 0.12)

            px, py = _point_along_polyline(pts, t)
            tx, ty = _point_along_polyline(pts, t_tail)
            self.coords(trail_id, tx, ty, px, py)
            self.coords(halo_id, px - 6, py - 6, px + 6, py + 6)
            self.coords(dot_id, px - 3.5, py - 3.5, px + 3.5, py + 3.5)

    def _draw_background_grid(self, w: int, h: int) -> None:
        step = 28
        for x in range(0, w, step):
            self.create_line(x, 0, x, h, fill="#0D1629", width=1)
        for y in range(0, h, step):
            self.create_line(0, y, w, y, fill="#0D1629", width=1)

    def redraw(self) -> None:
        self.delete("all")
        self._active_bus_paths = []
        w = max(self.winfo_width(), 580)
        h = max(self.winfo_height(), 280)

        self._draw_background_grid(w, h)

        pad_x = 20
        pad_y = 18
        usable_w = w - 2 * pad_x
        usable_h = h - 2 * pad_y

        # Well-spaced layout with a wide corridor (y=0.38..0.53) between TLB and Page Table
        self._box_coords = {
            "CPU": (pad_x, pad_y + usable_h * 0.22, pad_x + usable_w * 0.165, pad_y + usable_h * 0.72),
            "MMU": (pad_x + usable_w * 0.255, pad_y + usable_h * 0.14, pad_x + usable_w * 0.495, pad_y + usable_h * 0.80),
            "TLB": (pad_x + usable_w * 0.585, pad_y + usable_h * 0.02, pad_x + usable_w * 0.755, pad_y + usable_h * 0.37),
            "PAGE_TABLE": (pad_x + usable_w * 0.585, pad_y + usable_h * 0.53, pad_x + usable_w * 0.755, pad_y + usable_h * 0.91),
            "RAM": (pad_x + usable_w * 0.835, pad_y + usable_h * 0.03, pad_x + usable_w - 8, pad_y + usable_h * 0.47),
            "DISK": (pad_x + usable_w * 0.835, pad_y + usable_h * 0.59, pad_x + usable_w - 8, pad_y + usable_h * 0.93),
        }

        for arrow_id in ("CPU_MMU", "MMU_TLB", "MMU_PT", "MMU_RAM", "DISK_RAM"):
            self._draw_bus_and_packet(arrow_id)
        if self._packet_running and self._step is not None and self._step.active_arrows:
            self._init_packet_items()

        step = self._step
        la_txt = f"{step.logical_address}\n(0x{step.logical_address:04X})" if step and step.logical_address is not None else "Waiting..."
        self._draw_box("CPU", "CPU", "Logical Gen", la_txt, theme.ACCENT_CYAN)
        self._draw_mmu_box()

        # TLB box text synchronized with tlb_snapshot
        cached_tlb = None
        if step and step.tlb_snapshot is not None and step.page_number is not None:
            cached_tlb = next((e for e in step.tlb_snapshot if e.page_number == step.page_number), None)

        if not self._config.tlb_enabled:
            tlb_body = "DISABLED"
        elif step and step.stage_id == "TLB_LOOKUP":
            tlb_body = f"HIT → F{step.frame_number}" if step.tlb_hit else f"MISS (P{step.page_number})"
        elif cached_tlb is not None:
            tlb_body = f"Cached: P{cached_tlb.page_number} → F{cached_tlb.frame_number}"
        elif step and step.tlb_hit is False:
            tlb_body = f"MISS (P{step.page_number})"
        else:
            tlb_body = f"{self._config.tlb_size} Cache Slots"
        self._draw_box("TLB", "TLB", "Fast Cache", tlb_body, theme.ACCENT_AMBER)

        # PAGE TABLE box text synchronized with page_table_snapshot
        pt_entry = None
        if step and step.page_table_snapshot is not None and step.page_number is not None:
            pt_entry = step.page_table_snapshot.get(step.page_number)

        if step and step.stage_id in ("PAGE_FAULT_DETECT", "PAGE_REPLACE"):
            pt_body = f"P{step.page_number}: ABSENT\nValid = 0 (FAULT)"
        elif step and step.stage_id == "PAGE_TABLE_SEARCH" and not (pt_entry and pt_entry.valid):
            pt_body = f"Lookup P{step.page_number}..."
        elif step and step.stage_id == "PAGE_LOAD" and pt_entry is not None and pt_entry.valid:
            pt_body = f"Updated P{step.page_number} → F{pt_entry.frame_number}\nValid: 0 → 1"
        elif step and pt_entry is not None and pt_entry.valid and step.stage_id in (
            "PAGE_TABLE_SEARCH", "FRAME_IDENTIFY", "PHYS_CALC", "RESULT"
        ):
            pt_body = f"P{step.page_number} → F{pt_entry.frame_number} (V=1)"
        else:
            pt_body = f"{self._config.num_logical_pages} Page Entries"
        self._draw_box("PAGE_TABLE", "PAGE TABLE", "Page → Frame", pt_body, theme.ACCENT_INDIGO)

        # RAM box text synchronized with frames_snapshot & stage
        if step and step.stage_id == "PAGE_REPLACE" and step.frame_number is not None:
            ram_body = f"Evict P{step.evicted_page}\nFrame {step.frame_number} Free"
        elif step and step.stage_id == "PAGE_LOAD" and step.frame_number is not None:
            ram_body = f"Loading Page {step.page_number}\n→ Frame {step.frame_number}"
        elif step and step.frame_number is not None and step.stage_id in ("FRAME_IDENTIFY", "PHYS_CALC", "RESULT"):
            ram_body = f"Frame {step.frame_number}\nOffset {step.offset}"
        else:
            ram_body = f"{self._config.num_physical_frames} Frames\n({self._config.physical_memory_size} B)"
        self._draw_box("RAM", "RAM", "Physical Memory", ram_body, theme.ACCENT_EMERALD)

        # DISK box text synchronized with active swap/evict stages
        if step and step.stage_id == "PAGE_REPLACE" and step.evicted_page is not None:
            disk_body = f"Evict P{step.evicted_page}\nPrepare Swap"
        elif step and step.stage_id in ("PAGE_FAULT_DETECT", "PAGE_LOAD"):
            disk_body = f"Swap In P{step.page_number}"
        else:
            disk_body = "Backing Store"
        self._draw_box("DISK", "DISK", "Secondary Storage", disk_body, theme.ACCENT_PURPLE)

    def _draw_mmu_box(self) -> None:
        """Draw the MMU with internal 3D register cells for [ Page | Offset ] and Phys."""
        x1, y1, x2, y2 = self._box_coords["MMU"]
        st = self._component_style("MMU", theme.ACCENT_INDIGO)
        self._draw_3d_block(
            x1, y1, x2, y2, depth=8.0,
            top_fill=str(st["top_fill"]),
            side_fill=str(st["side_fill"]),
            bottom_fill=str(st["bottom_fill"]),
            outline=str(st["outline"]),
            outline_width=float(st["width"]),
            highlight_top=str(st["accent"]) if st["active"] else "#334155",
        )
        cx = (x1 + x2) / 2
        h = y2 - y1
        self.create_oval(x2 - 16, y1 + 8, x2 - 8, y1 + 16, fill=str(st["led_color"]), outline="")
        self.create_text(cx, y1 + 20, text="MMU", fill=str(st["title_color"]), font=(theme.FONT_FAMILY, 11, "bold"))
        self.create_text(cx, y1 + 35, text="Address Translator", fill=theme.TEXT_MUTED, font=(theme.FONT_FAMILY, 9))

        # Internal 2-part Address Register [ Page p | Offset d ]
        step = self._step
        reg_y1 = y1 + h * 0.34
        reg_y2 = y1 + h * 0.56
        pad = 12
        mid = cx
        is_missing_page = step is not None and step.stage_id in ("PAGE_FAULT_DETECT", "PAGE_REPLACE")
        p_txt = (
            f"P={step.page_number} (MISS)" if (is_missing_page and step.page_number is not None)
            else (f"P = {step.page_number}" if step and step.page_number is not None else "Page p")
        )
        d_txt = f"d = {step.offset}" if step and step.offset is not None else "Offset d"
        p_fill = theme.ACCENT_RED_BG if is_missing_page else "#0F2942"
        p_col = theme.ACCENT_RED if is_missing_page else theme.ACCENT_CYAN

        self.create_rectangle(x1 + pad, reg_y1, mid - 2, reg_y2, fill=p_fill, outline=p_col, width=1.5 if is_missing_page else 1)
        self.create_text((x1 + pad + mid - 2) / 2, (reg_y1 + reg_y2) / 2, text=p_txt, fill=p_col, font=(theme.FONT_MONO, 9, "bold"))

        self.create_rectangle(mid + 2, reg_y1, x2 - pad, reg_y2, fill="#1E1B4B", outline=theme.ACCENT_INDIGO, width=1)
        self.create_text((mid + 2 + x2 - pad) / 2, (reg_y1 + reg_y2) / 2, text=d_txt, fill=theme.ACCENT_INDIGO, font=(theme.FONT_MONO, 9, "bold"))

        # Internal Output Register (Physical Address)
        out_y1 = y1 + h * 0.66
        out_y2 = y1 + h * 0.87
        phys_txt = (
            f"Phys: {step.physical_address} (0x{step.physical_address:04X})"
            if step and step.physical_address is not None
            else (f"Frame {step.frame_number} + d" if step and step.frame_number is not None else "Phys: --")
        )
        out_col = theme.ACCENT_EMERALD if step and step.physical_address is not None else theme.TEXT_SECONDARY
        self.create_rectangle(x1 + pad, out_y1, x2 - pad, out_y2, fill="#0B1324", outline=out_col, width=1)
        self.create_text(cx, (out_y1 + out_y2) / 2, text=phys_txt, fill=out_col, font=(theme.FONT_MONO, 9, "bold"))

    def _draw_box(self, comp_id: str, title: str, subtitle: str, body: str, accent: str) -> None:
        x1, y1, x2, y2 = self._box_coords[comp_id]
        st = self._component_style(comp_id, accent)

        self._draw_3d_block(
            x1, y1, x2, y2, depth=8.0,
            top_fill=str(st["top_fill"]),
            side_fill=str(st["side_fill"]),
            bottom_fill=str(st["bottom_fill"]),
            outline=str(st["outline"]),
            outline_width=float(st["width"]),
            highlight_top=str(st["accent"]) if st["active"] else "#334155",
        )

        cx = (x1 + x2) / 2
        h = y2 - y1

        self.create_oval(x2 - 16, y1 + 8, x2 - 8, y1 + 16, fill=str(st["led_color"]), outline="")

        if comp_id == "RAM":
            bar_w = max(24, (x2 - x1) * 0.55)
            bx1 = cx - bar_w / 2
            for i in range(3):
                by = y2 - 10 - i * 5
                if by > y1 + h * 0.72:
                    self.create_line(bx1, by, bx1 + bar_w, by, fill=_blend("#1E293B", str(st["accent"]), 0.45), width=2)

        self.create_text(
            cx, y1 + min(20, h * 0.22),
            text=title, fill=str(st["title_color"]),
            font=(theme.FONT_FAMILY, 11, "bold"),
        )
        self.create_text(
            cx, y1 + min(36, h * 0.39),
            text=subtitle, fill=theme.TEXT_MUTED,
            font=(theme.FONT_FAMILY, 9),
        )
        self.create_text(
            cx, y1 + h * 0.67,
            text=body, fill=str(st["value_color"]),
            font=(theme.FONT_MONO, 10, "bold"),
            justify=tk.CENTER,
            width=max(60, (x2 - x1) - 14),
        )
