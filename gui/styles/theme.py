"""Visual theme, color palette, and typography constants for MEMORYX."""

# Background & Surface Hierarchy (Sophisticated Dark Slate/Navy)
BG_APP = "#0B1120"         # Deepest canvas background
BG_SURFACE = "#111827"     # Sidebar / header / panel background
BG_CARD = "#1E293B"        # Elevated card surface
BG_CARD_ALT = "#162032"    # Secondary nested card
BG_INPUT = "#0F172A"       # Input field background
BORDER_SUBTLE = "#334155"  # Crisp subtle borders
BORDER_FOCUS = "#38BDF8"   # Active focus border

# Text Hierarchy
TEXT_PRIMARY = "#F8FAFC"   # High-contrast headings & values
TEXT_SECONDARY = "#94A3B8" # Labels & descriptions
TEXT_MUTED = "#64748B"     # Subtle captions

# Semantic Accent Colors
ACCENT_CYAN = "#38BDF8"    # CPU / Logical Address / Primary Action
ACCENT_CYAN_HOVER = "#0284C7"
ACCENT_INDIGO = "#818CF8"  # MMU / Address Splitter
ACCENT_EMERALD = "#34D399" # Hit / Valid / RAM / Success
ACCENT_EMERALD_BG = "#064E3B"
ACCENT_AMBER = "#FBBF24"   # TLB / Warning / Page Load
ACCENT_AMBER_BG = "#451A03"
ACCENT_RED = "#F87171"     # Page Fault / Eviction / Error
ACCENT_RED_BG = "#450A0A"
ACCENT_PURPLE = "#C084FC"  # Disk / Secondary Storage

# Fonts
FONT_FAMILY = "Segoe UI"
FONT_MONO = "Consolas"

FONT_TITLE = (FONT_FAMILY, 20, "bold")
FONT_HEADING = (FONT_FAMILY, 15, "bold")
FONT_SUBHEAD = (FONT_FAMILY, 13, "bold")
FONT_BODY = (FONT_FAMILY, 12)
FONT_BODY_BOLD = (FONT_FAMILY, 12, "bold")
FONT_SMALL = (FONT_FAMILY, 11)
FONT_MONO_LG = (FONT_MONO, 14, "bold")
FONT_MONO_MD = (FONT_MONO, 12, "bold")
FONT_MONO_SM = (FONT_MONO, 11)
