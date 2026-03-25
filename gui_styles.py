# ============================================================
#   GUI STYLES — 15-PUZZLE IDDFS
#   All colours, fonts, sizes, and layout constants live here.
#   Import this into gui.py — do NOT edit gui.py for styling.
# ============================================================

# ── Window ───────────────────────────────────────────────────
WINDOW_TITLE  = "15-Puzzle Solver  |  IDDFS  |  COS335"
WINDOW_WIDTH  = 900
WINDOW_HEIGHT = 680
WINDOW_BG     = "#0f0f1a"          # deep navy background

# ── Fonts (family, size, weight) ─────────────────────────────
FONT_TILE        = ("Segoe UI", 22, "bold")
FONT_TILE_SMALL  = ("Segoe UI", 14, "bold")   # used when tile number > 9
FONT_HEADER      = ("Segoe UI", 13, "bold")
FONT_LABEL       = ("Segoe UI", 10)
FONT_LABEL_BOLD  = ("Segoe UI", 10, "bold")
FONT_LOG         = ("Courier New", 9)
FONT_BTN         = ("Segoe UI", 10, "bold")
FONT_STATUS      = ("Segoe UI", 11, "bold")
FONT_MOVE_BADGE  = ("Segoe UI", 9, "bold")

# ── Tile colours ─────────────────────────────────────────────
TILE_BG          = "#1e3a5f"       # default tile — dark blue
TILE_BG_HOVER    = "#2a4f80"       # tile mouse-over
TILE_BG_BLANK    = "#0f0f1a"       # blank cell matches window bg
TILE_BG_SOLVED   = "#145214"       # tiles that are in correct position — dark green
TILE_BG_ACTIVE   = "#8B4513"       # tile being animated — warm brown
TILE_FG          = "#e8f4fd"       # tile text colour
TILE_BLANK_FG    = "#0f0f1a"       # blank tile text (invisible)
TILE_BORDER      = "#2d6a9f"       # tile border / relief colour
TILE_RADIUS      = 10              # corner radius (px) for rounded look

# ── Board ────────────────────────────────────────────────────
BOARD_BG         = "#111827"       # board panel background
BOARD_PAD        = 12              # padding around the grid
TILE_SIZE        = 88              # each tile is TILE_SIZE × TILE_SIZE px
TILE_GAP         = 8               # gap between tiles

# ── Panel colours ────────────────────────────────────────────
PANEL_BG         = "#111827"       # side panel background
PANEL_BORDER     = "#1e3a5f"       # panel border
SECTION_BG       = "#0d1520"       # inner section background
HEADER_FG        = "#60a5fa"       # section header text (light blue)
TEXT_FG          = "#cbd5e1"       # normal text
TEXT_MUTED       = "#64748b"       # muted / secondary text
TEXT_SUCCESS     = "#4ade80"       # success green
TEXT_ERROR       = "#f87171"       # error red
TEXT_WARNING     = "#fbbf24"       # warning amber

# ── Buttons ──────────────────────────────────────────────────
BTN_SOLVE_BG     = "#2563eb"       # Solve button
BTN_SOLVE_FG     = "#ffffff"
BTN_SOLVE_HOVER  = "#1d4ed8"

BTN_RESET_BG     = "#374151"       # Reset button
BTN_RESET_FG     = "#e5e7eb"
BTN_RESET_HOVER  = "#4b5563"

BTN_STEP_BG      = "#065f46"       # Step / Play buttons
BTN_STEP_FG      = "#d1fae5"
BTN_STEP_HOVER   = "#047857"

BTN_STOP_BG      = "#7f1d1d"       # Stop button
BTN_STOP_FG      = "#fecaca"
BTN_STOP_HOVER   = "#991b1b"

BTN_SHUFFLE_BG   = "#4c1d95"       # Shuffle button
BTN_SHUFFLE_FG   = "#ede9fe"
BTN_SHUFFLE_HOVER= "#5b21b6"

BTN_RADIUS       = 6               # button corner radius
BTN_PAD_X        = 16              # horizontal padding inside button
BTN_PAD_Y        = 7               # vertical padding inside button

# ── Log panel ────────────────────────────────────────────────
LOG_BG           = "#080d14"
LOG_FG           = "#94a3b8"
LOG_FG_DEPTH     = "#60a5fa"       # depth progress lines
LOG_FG_FOUND     = "#4ade80"       # solution-found line
LOG_FG_ERROR     = "#f87171"       # error lines
LOG_FG_INFO      = "#fbbf24"       # info / solvability lines
LOG_MAX_LINES    = 200

# ── Move badge colours (direction → colour) ──────────────────
MOVE_BADGE_COLORS = {
    "UP":    ("#1e40af", "#bfdbfe"),   # (bg, fg)
    "DOWN":  ("#14532d", "#bbf7d0"),
    "LEFT":  ("#713f12", "#fef08a"),
    "RIGHT": ("#4a1d96", "#ede9fe"),
}
MOVE_BADGE_DEFAULT = ("#374151", "#e5e7eb")

# ── Animation ────────────────────────────────────────────────
ANIM_DELAY_MS    = 420             # ms between auto-play steps
ANIM_FAST_MS     = 120            # ms when speed slider is at max

# ── Status bar ───────────────────────────────────────────────
STATUS_BG        = "#1e293b"
STATUS_FG        = "#94a3b8"
STATUS_READY     = "Ready — load a puzzle or shuffle to begin."
STATUS_SOLVING   = "Solving … please wait"
STATUS_SOLVED    = "Solution found!  Press Play or Step to replay."
STATUS_UNSOLVABLE= "This configuration is unsolvable."
STATUS_NO_SOL    = "No solution found within the depth limit."