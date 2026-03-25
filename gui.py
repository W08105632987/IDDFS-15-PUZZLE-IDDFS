# ============================================================
#   GUI — 15-PUZZLE IDDFS SOLVER
#   NAME: Okechukwu Wisdom Chidera
#   REG NO: 2023/257039
#   DEPT: Computer Science
#   COURSE CODE: COS335
#
#   HOW TO RUN:
#       python gui.py
#
#   FILE STRUCTURE:
#       15_puzzle_iddfs.py  ← pure algorithm logic  (READ THIS to study)
#       gui_styles.py       ← all colours / fonts   (edit for theming)
#       gui.py              ← this file: wires logic into a Tkinter GUI
#
#   This file imports functions from 15_puzzle_iddfs.py without
#   modifying a single line of the original algorithm code.
# ============================================================

import tkinter as tk
from tkinter import messagebox
import threading
import time
import random
import sys
import os

# ── Import the pure algorithm (unchanged) ────────────────────
sys.path.insert(0, os.path.dirname(__file__))
from puzzle_logic import (        # rename 15_puzzle_iddfs.py → puzzle_logic.py
    is_solvable,
    get_successors,
    iddfs,
)

# ── Import all styling constants ─────────────────────────────
import gui_styles as S


# ════════════════════════════════════════════════════════════
#   ROUNDED BUTTON  (canvas-based, since tk.Button is ugly)
# ════════════════════════════════════════════════════════════
class RoundedButton(tk.Canvas):
    def __init__(self, parent, text, command, bg, fg, hover_bg,
                 width=120, height=34, radius=S.BTN_RADIUS, font=S.FONT_BTN, **kwargs):
        super().__init__(parent, width=width, height=height,
                         bg=parent["bg"], highlightthickness=0, **kwargs)
        self.command  = command
        self.bg       = bg
        self.hover_bg = hover_bg
        self.fg       = fg
        self.radius   = radius
        self.w        = width
        self.h        = height
        self._draw(text, bg)
        self.bind("<Enter>",    self._on_enter)
        self.bind("<Leave>",    self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _round_rect(self, x1, y1, x2, y2, r, **kw):
        return self.create_polygon(
            x1+r, y1,  x2-r, y1,
            x2, y1,    x2, y1+r,
            x2, y2-r,  x2, y2,
            x2-r, y2,  x1+r, y2,
            x1, y2,    x1, y2-r,
            x1, y1+r,  x1, y1,
            smooth=True, **kw
        )

    def _draw(self, text, bg):
        self.delete("all")
        self._rect = self._round_rect(1, 1, self.w-1, self.h-1,
                                      self.radius, fill=bg, outline="")
        self._label = self.create_text(self.w//2, self.h//2,
                                       text=text, fill=self.fg,
                                       font=S.FONT_BTN)

    def _on_enter(self, _):
        self.itemconfig(self._rect, fill=self.hover_bg)

    def _on_leave(self, _):
        self.itemconfig(self._rect, fill=self.bg)

    def _on_click(self, _):
        if self.command:
            self.command()

    def set_text(self, text):
        self.itemconfig(self._label, text=text)


# ════════════════════════════════════════════════════════════
#   TILE WIDGET  (one canvas per cell on the board)
# ════════════════════════════════════════════════════════════
class Tile(tk.Canvas):
    def __init__(self, parent, number, **kwargs):
        sz = S.TILE_SIZE
        super().__init__(parent, width=sz, height=sz,
                         bg=S.BOARD_BG, highlightthickness=0, **kwargs)
        self.number = number
        self._draw()

    def _round_rect(self, x1, y1, x2, y2, r, **kw):
        return self.create_polygon(
            x1+r, y1,  x2-r, y1,
            x2, y1,    x2, y1+r,
            x2, y2-r,  x2, y2,
            x2-r, y2,  x1+r, y2,
            x1, y2,    x1, y2-r,
            x1, y1+r,  x1, y1,
            smooth=True, **kw
        )

    def _draw(self, bg=None):
        self.delete("all")
        sz = S.TILE_SIZE
        if self.number == 0:
            fill = S.TILE_BG_BLANK
        else:
            fill = bg or S.TILE_BG
        self._bg_id = self._round_rect(3, 3, sz-3, sz-3,
                                       S.TILE_RADIUS, fill=fill, outline="")
        if self.number != 0:
            font = S.FONT_TILE if self.number < 10 else S.FONT_TILE_SMALL
            self.create_text(sz//2, sz//2, text=str(self.number),
                             fill=S.TILE_FG, font=font)

    def set_state(self, state="normal"):
        color_map = {
            "normal":  S.TILE_BG,
            "solved":  S.TILE_BG_SOLVED,
            "active":  S.TILE_BG_ACTIVE,
            "blank":   S.TILE_BG_BLANK,
        }
        if self.number == 0:
            self._draw(S.TILE_BG_BLANK)
        else:
            self._draw(color_map.get(state, S.TILE_BG))


# ════════════════════════════════════════════════════════════
#   MAIN APPLICATION
# ════════════════════════════════════════════════════════════
class PuzzleApp(tk.Tk):

    GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 0)

    START = (
         1,  2,  3,  4,
         5, 10,  6,  8,
         9,  7, 15, 11,
        13, 14,  0, 12
    )

    def __init__(self):
        super().__init__()
        self.title(S.WINDOW_TITLE)
        self.configure(bg=S.WINDOW_BG)
        self.resizable(False, False)

        # ── State ────────────────────────────────────────────
        self.current_state  = self.START
        self.solution_moves = []          # list of move strings from iddfs
        self.replay_index   = 0           # which step we're at in replay
        self.auto_playing   = False       # is auto-play timer running
        self.solving        = False       # is iddfs thread running
        self._after_id      = None        # tkinter after() handle

        # ── Build UI ─────────────────────────────────────────
        self._build_layout()
        self._draw_board(self.current_state)
        self._set_status(S.STATUS_READY)

    # ─────────────────────────────────────────────────────────
    #  LAYOUT CONSTRUCTION
    # ─────────────────────────────────────────────────────────
    def _build_layout(self):
        # Root: left board panel + right control panel
        self._left  = tk.Frame(self, bg=S.WINDOW_BG)
        self._right = tk.Frame(self, bg=S.WINDOW_BG)
        self._left.pack(side="left",  fill="both", padx=(18,8),  pady=18)
        self._right.pack(side="right", fill="both", padx=(8,18), pady=18)

        self._build_board_panel()
        self._build_control_panel()
        self._build_status_bar()

    def _build_board_panel(self):
        # Header
        tk.Label(self._left, text="15-PUZZLE  IDDFS  SOLVER",
                 bg=S.WINDOW_BG, fg=S.HEADER_FG,
                 font=S.FONT_HEADER).pack(anchor="w", pady=(0,4))
        tk.Label(self._left,
                 text="Okechukwu Wisdom Chidera  |  2023/257039  |  COS335",
                 bg=S.WINDOW_BG, fg=S.TEXT_MUTED,
                 font=S.FONT_LABEL).pack(anchor="w", pady=(0,10))

        # Board canvas
        board_size = S.TILE_SIZE * 4 + S.TILE_GAP * 5 + S.BOARD_PAD * 2
        self._board_frame = tk.Frame(self._left, bg=S.BOARD_BG,
                                     padx=S.BOARD_PAD, pady=S.BOARD_PAD)
        self._board_frame.pack()

        self._tiles = []   # flat list of 16 Tile widgets
        for i in range(16):
            row, col = divmod(i, 4)
            t = Tile(self._board_frame, number=0)
            t.grid(row=row, column=col,
                   padx=S.TILE_GAP//2, pady=S.TILE_GAP//2)
            self._tiles.append(t)

        # Step counter below board
        self._step_var = tk.StringVar(value="Step: — / —")
        tk.Label(self._left, textvariable=self._step_var,
                 bg=S.WINDOW_BG, fg=S.TEXT_MUTED,
                 font=S.FONT_LABEL_BOLD).pack(pady=(8, 0))

    def _build_control_panel(self):
        rp = self._right

        # ── Solve section ────────────────────────────────────
        self._section(rp, "ALGORITHM CONTROL")

        btn_row = tk.Frame(rp, bg=S.WINDOW_BG)
        btn_row.pack(fill="x", pady=(0, 6))

        self._btn_solve = RoundedButton(
            btn_row, "▶  Solve", self._on_solve,
            S.BTN_SOLVE_BG, S.BTN_SOLVE_FG, S.BTN_SOLVE_HOVER, width=130)
        self._btn_solve.pack(side="left", padx=(0,6))

        self._btn_shuffle = RoundedButton(
            btn_row, "⟳  Shuffle", self._on_shuffle,
            S.BTN_SHUFFLE_BG, S.BTN_SHUFFLE_FG, S.BTN_SHUFFLE_HOVER, width=130)
        self._btn_shuffle.pack(side="left", padx=(0,6))

        self._btn_reset = RoundedButton(
            btn_row, "↺  Reset", self._on_reset,
            S.BTN_RESET_BG, S.BTN_RESET_FG, S.BTN_RESET_HOVER, width=110)
        self._btn_reset.pack(side="left")

        # ── Playback section ─────────────────────────────────
        self._section(rp, "SOLUTION PLAYBACK")

        pb_row = tk.Frame(rp, bg=S.WINDOW_BG)
        pb_row.pack(fill="x", pady=(0, 6))

        self._btn_step_back = RoundedButton(
            pb_row, "◀ Back", self._on_step_back,
            S.BTN_STEP_BG, S.BTN_STEP_FG, S.BTN_STEP_HOVER, width=100)
        self._btn_step_back.pack(side="left", padx=(0,6))

        self._btn_step = RoundedButton(
            pb_row, "Step ▶", self._on_step,
            S.BTN_STEP_BG, S.BTN_STEP_FG, S.BTN_STEP_HOVER, width=100)
        self._btn_step.pack(side="left", padx=(0,6))

        self._btn_play = RoundedButton(
            pb_row, "▶▶ Play", self._on_play,
            S.BTN_STEP_BG, S.BTN_STEP_FG, S.BTN_STEP_HOVER, width=100)
        self._btn_play.pack(side="left", padx=(0,6))

        self._btn_stop = RoundedButton(
            pb_row, "■ Stop", self._on_stop,
            S.BTN_STOP_BG, S.BTN_STOP_FG, S.BTN_STOP_HOVER, width=100)
        self._btn_stop.pack(side="left")

        # Speed slider
        spd_row = tk.Frame(rp, bg=S.WINDOW_BG)
        spd_row.pack(fill="x", pady=(2,8))
        tk.Label(spd_row, text="Speed:", bg=S.WINDOW_BG,
                 fg=S.TEXT_MUTED, font=S.FONT_LABEL).pack(side="left")
        self._speed_var = tk.IntVar(value=50)
        tk.Scale(spd_row, from_=1, to=100,
                 orient="horizontal", variable=self._speed_var,
                 bg=S.WINDOW_BG, fg=S.TEXT_FG,
                 troughcolor=S.PANEL_BG, highlightthickness=0,
                 length=200, showvalue=False).pack(side="left", padx=6)

        # ── Solution info ────────────────────────────────────
        self._section(rp, "SOLUTION INFO")

        info_frame = tk.Frame(rp, bg=S.SECTION_BG,
                              padx=10, pady=8)
        info_frame.pack(fill="x", pady=(0,8))

        for label, var_name in [
            ("Depth found:",   "_info_depth"),
            ("Total moves:",   "_info_moves"),
            ("Solvable:",      "_info_solvable"),
        ]:
            row = tk.Frame(info_frame, bg=S.SECTION_BG)
            row.pack(fill="x", pady=1)
            tk.Label(row, text=label, bg=S.SECTION_BG,
                     fg=S.TEXT_MUTED, font=S.FONT_LABEL,
                     width=14, anchor="w").pack(side="left")
            var = tk.StringVar(value="—")
            setattr(self, var_name, var)
            tk.Label(row, textvariable=var, bg=S.SECTION_BG,
                     fg=S.TEXT_FG, font=S.FONT_LABEL_BOLD).pack(side="left")

        # Move sequence display
        self._section(rp, "MOVE SEQUENCE")
        self._moves_frame = tk.Frame(rp, bg=S.SECTION_BG,
                                     padx=6, pady=6)
        self._moves_frame.pack(fill="x", pady=(0,8))
        self._moves_inner = tk.Frame(self._moves_frame, bg=S.SECTION_BG)
        self._moves_inner.pack(fill="x")

        # ── IDDFS log ────────────────────────────────────────
        self._section(rp, "IDDFS DEPTH LOG")
        log_frame = tk.Frame(rp, bg=S.LOG_BG)
        log_frame.pack(fill="both", expand=True)

        self._log = tk.Text(log_frame, bg=S.LOG_BG, fg=S.LOG_FG,
                            font=S.FONT_LOG, state="disabled",
                            relief="flat", padx=8, pady=6,
                            height=10, width=38, wrap="word")
        scrollbar = tk.Scrollbar(log_frame, command=self._log.yview,
                                 bg=S.LOG_BG, troughcolor=S.LOG_BG)
        self._log.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self._log.pack(side="left", fill="both", expand=True)

        # colour tags for log
        self._log.tag_config("depth",   foreground=S.LOG_FG_DEPTH)
        self._log.tag_config("found",   foreground=S.LOG_FG_FOUND)
        self._log.tag_config("error",   foreground=S.LOG_FG_ERROR)
        self._log.tag_config("info",    foreground=S.LOG_FG_INFO)
        self._log.tag_config("default", foreground=S.LOG_FG)

    def _build_status_bar(self):
        self._status_var = tk.StringVar()
        tk.Label(self, textvariable=self._status_var,
                 bg=S.STATUS_BG, fg=S.STATUS_FG,
                 font=S.FONT_STATUS, anchor="w", padx=12, pady=5
                 ).pack(side="bottom", fill="x")

    def _section(self, parent, title):
        tk.Label(parent, text=title,
                 bg=S.WINDOW_BG, fg=S.HEADER_FG,
                 font=S.FONT_LABEL_BOLD).pack(anchor="w", pady=(8,2))

    # ─────────────────────────────────────────────────────────
    #  BOARD DRAWING
    # ─────────────────────────────────────────────────────────
    def _draw_board(self, state, highlight_idx=None):
        """Redraw all 16 tiles to reflect `state`."""
        for i, tile in enumerate(self._tiles):
            num = state[i]
            tile.number = num
            if num == 0:
                tile.set_state("blank")
            elif i == highlight_idx:
                tile.set_state("active")
            elif num == self.GOAL[i]:
                tile.set_state("solved")
            else:
                tile.set_state("normal")

    # ─────────────────────────────────────────────────────────
    #  LOGGING
    # ─────────────────────────────────────────────────────────
    def _log_write(self, text, tag="default"):
        self._log.configure(state="normal")
        self._log.insert("end", text + "\n", tag)
        # trim if too long
        lines = int(self._log.index("end").split(".")[0])
        if lines > S.LOG_MAX_LINES:
            self._log.delete("1.0", f"{lines - S.LOG_MAX_LINES}.0")
        self._log.configure(state="disabled")
        self._log.see("end")

    def _log_clear(self):
        self._log.configure(state="normal")
        self._log.delete("1.0", "end")
        self._log.configure(state="disabled")

    # ─────────────────────────────────────────────────────────
    #  STATUS BAR
    # ─────────────────────────────────────────────────────────
    def _set_status(self, msg, color=None):
        self._status_var.set("  " + msg)
        if color:
            for w in self.winfo_children():
                if isinstance(w, tk.Label) and w.cget("textvariable") == str(self._status_var):
                    w.configure(fg=color)

    # ─────────────────────────────────────────────────────────
    #  MOVE BADGES
    # ─────────────────────────────────────────────────────────
    def _render_move_badges(self, moves, current_index=-1):
        for w in self._moves_inner.winfo_children():
            w.destroy()
        for i, m in enumerate(moves):
            bg, fg = S.MOVE_BADGE_COLORS.get(m, S.MOVE_BADGE_DEFAULT)
            border = S.TEXT_SUCCESS if i == current_index else bg
            lbl = tk.Label(self._moves_inner, text=m,
                           bg=bg, fg=fg, font=S.FONT_MOVE_BADGE,
                           padx=5, pady=2,
                           relief="solid" if i == current_index else "flat",
                           bd=1 if i == current_index else 0)
            lbl.grid(row=i//8, column=i%8, padx=2, pady=2)

    # ─────────────────────────────────────────────────────────
    #  APPLY A SINGLE MOVE  (used by step / auto-play)
    # ─────────────────────────────────────────────────────────
    def _apply_move(self, state, move):
        """Return the new state after applying `move` to `state`."""
        delta = {
            'UP':    (-1, 0), 'DOWN':  (1, 0),
            'LEFT':  (0, -1), 'RIGHT': (0, 1),
        }
        idx = state.index(0)
        row, col = divmod(idx, 4)
        dr, dc = delta[move]
        new_idx = (row + dr) * 4 + (col + dc)
        s = list(state)
        s[idx], s[new_idx] = s[new_idx], s[idx]
        return tuple(s), new_idx   # return state + index that moved

    # ─────────────────────────────────────────────────────────
    #  BUTTON CALLBACKS
    # ─────────────────────────────────────────────────────────
    def _on_solve(self):
        if self.solving:
            return
        self._stop_autoplay()
        self.solution_moves = []
        self.replay_index   = 0
        self._log_clear()
        self._info_depth.set("—")
        self._info_moves.set("—")
        self._info_solvable.set("—")
        for w in self._moves_inner.winfo_children():
            w.destroy()

        # Solvability check (uses imported function)
        if not is_solvable(self.current_state):
            self._info_solvable.set("NO")
            self._log_write("Configuration is UNSOLVABLE.", "error")
            self._set_status(S.STATUS_UNSOLVABLE)
            messagebox.showerror("Unsolvable", S.STATUS_UNSOLVABLE)
            return
        self._info_solvable.set("YES")
        self._log_write("Solvability check passed.", "info")
        self._set_status(S.STATUS_SOLVING)
        self.solving = True

        # Run IDDFS in a background thread so the GUI stays responsive
        threading.Thread(target=self._run_iddfs, daemon=True).start()

    def _run_iddfs(self):
        """Called in background thread. Runs iddfs, then posts result to main thread."""
        start = self.current_state
        goal  = self.GOAL

        # We re-implement the loop here to pipe depth logs to the GUI.
        # The core dls() function is still the unchanged imported one.
        from puzzle_logic import dls   # import the unchanged algorithm

        solution = None
        depth_found = -1

        for depth in range(51):
            self.after(0, self._log_write,
                       f"  depth {depth:>2} …", "depth")
            visited = set()
            result = dls(start, goal, depth, [], visited)
            if result == "cutoff":
                continue
            elif result is None:
                self.after(0, self._log_write, "No solution exists.", "error")
                break
            else:
                solution    = result
                depth_found = depth
                self.after(0, self._log_write,
                           f"  SOLUTION at depth {depth}!", "found")
                break

        # Post results back to main (GUI) thread
        self.after(0, self._on_solve_done, solution, depth_found)

    def _on_solve_done(self, solution, depth_found):
        self.solving = False
        if solution:
            self.solution_moves = solution
            self.replay_index   = 0
            self.current_state  = self.START   # reset board to start for replay

            # Restore current_state to whatever it was before solving
            # (we saved it at the top of _on_solve via self.current_state)
            self._info_depth.set(str(depth_found))
            self._info_moves.set(str(len(solution)))
            self._render_move_badges(solution)
            self._draw_board(self.current_state)
            self._step_var.set(f"Step: 0 / {len(solution)}")
            self._set_status(S.STATUS_SOLVED)
            self._log_write(f"Moves: {' → '.join(solution)}", "found")
        else:
            self._set_status(S.STATUS_NO_SOL)

    def _on_step(self):
        if not self.solution_moves:
            return
        if self.replay_index >= len(self.solution_moves):
            return
        move = self.solution_moves[self.replay_index]
        self.current_state, moved_to = self._apply_move(self.current_state, move)
        self._draw_board(self.current_state, highlight_idx=moved_to)
        self.replay_index += 1
        self._step_var.set(f"Step: {self.replay_index} / {len(self.solution_moves)}")
        self._render_move_badges(self.solution_moves, self.replay_index - 1)

    def _on_step_back(self):
        if not self.solution_moves or self.replay_index == 0:
            return
        # Rebuild state from scratch up to replay_index-1
        self.replay_index -= 1
        state = self.START
        for i in range(self.replay_index):
            state, _ = self._apply_move(state, self.solution_moves[i])
        self.current_state = state
        self._draw_board(self.current_state)
        self._step_var.set(f"Step: {self.replay_index} / {len(self.solution_moves)}")
        self._render_move_badges(self.solution_moves,
                                 self.replay_index - 1 if self.replay_index > 0 else -1)

    def _on_play(self):
        if not self.solution_moves or self.auto_playing:
            return
        self.auto_playing = True
        self._autoplay_tick()

    def _autoplay_tick(self):
        if not self.auto_playing:
            return
        if self.replay_index >= len(self.solution_moves):
            self.auto_playing = False
            return
        self._on_step()
        speed  = self._speed_var.get()   # 1..100
        delay  = int(S.ANIM_DELAY_MS - (speed / 100) * (S.ANIM_DELAY_MS - S.ANIM_FAST_MS))
        self._after_id = self.after(delay, self._autoplay_tick)

    def _on_stop(self):
        self._stop_autoplay()

    def _stop_autoplay(self):
        self.auto_playing = False
        if self._after_id:
            self.after_cancel(self._after_id)
            self._after_id = None

    def _on_reset(self):
        self._stop_autoplay()
        self.solution_moves = []
        self.replay_index   = 0
        self.current_state  = self.START
        self._draw_board(self.current_state)
        self._step_var.set("Step: — / —")
        self._log_clear()
        self._info_depth.set("—")
        self._info_moves.set("—")
        self._info_solvable.set("—")
        for w in self._moves_inner.winfo_children():
            w.destroy()
        self._set_status(S.STATUS_READY)

    def _on_shuffle(self):
        """Generate a new random solvable puzzle by making random moves from GOAL."""
        self._stop_autoplay()
        state = list(self.GOAL)
        deltas = {
            'UP': (-1,0), 'DOWN': (1,0), 'LEFT': (0,-1), 'RIGHT': (0,1)
        }
        directions = list(deltas.keys())
        n_moves = random.randint(20, 60)
        for _ in range(n_moves):
            random.shuffle(directions)
            idx = state.index(0)
            row, col = divmod(idx, 4)
            for d in directions:
                dr, dc = deltas[d]
                nr, nc = row+dr, col+dc
                if 0 <= nr < 4 and 0 <= nc < 4:
                    ni = nr*4+nc
                    state[idx], state[ni] = state[ni], state[idx]
                    break

        self.START         = tuple(state)
        self.current_state = self.START
        self.solution_moves = []
        self.replay_index   = 0
        self._draw_board(self.current_state)
        self._step_var.set("Step: — / —")
        self._log_clear()
        self._log_write("Board shuffled. Press Solve to find a solution.", "info")
        self._info_depth.set("—")
        self._info_moves.set("—")
        self._info_solvable.set("—")
        for w in self._moves_inner.winfo_children():
            w.destroy()
        self._set_status(S.STATUS_READY)


# ════════════════════════════════════════════════════════════
#   ENTRY POINT
# ════════════════════════════════════════════════════════════
if __name__ == "__main__":
    app = PuzzleApp()
    app.mainloop()