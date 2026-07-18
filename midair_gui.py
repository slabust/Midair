"""
Midair — Minecraft 1v1 midair calculator (English GUI).
Finds power/tick values that land near .5 block edges for midair timing.
"""

from __future__ import annotations

import math
import tkinter as tk
from tkinter import messagebox, ttk
from dataclasses import dataclass


MC_DRAG = 0.9800000190734863
EDGE_MIN = 0.49
EDGE_MAX = 0.51


@dataclass
class Hit:
    power: int
    tick: int
    position: float
    kind: str = "midair"  # midair | hammer


def parse_float(raw: str, label: str) -> float:
    try:
        return float(raw.strip())
    except ValueError as exc:
        raise ValueError(f"{label} must be a number.") from exc


def parse_int(raw: str, label: str) -> int:
    try:
        value = int(raw.strip())
    except ValueError as exc:
        raise ValueError(f"{label} must be a whole number.") from exc
    if value < 0:
        raise ValueError(f"{label} cannot be negative.")
    return value


def calculate_midair(
    power_x: float,
    power_y: float,
    power_z: float,
    proj_x: float,
    proj_y: float,
    proj_z: float,
    axis: str,
    power_limit: int,
    tick_limit: int,
    include_hammer: bool,
) -> list[Hit]:
    delta_x = proj_x - power_x
    delta_y = proj_y - power_y
    delta_z = proj_z - power_z
    distance = math.sqrt(delta_x * delta_x + delta_y * delta_y + delta_z * delta_z)

    if distance <= 1e-9:
        raise ValueError("Power and projectile positions are the same (distance = 0).")

    distance_efficiency = 1.0 - distance / 8.0
    if axis == "x":
        efficiency = delta_x / distance
        proj = proj_x
    else:
        efficiency = delta_z / distance
        proj = proj_z

    hits: list[Hit] = []
    recent: list[tuple[int, int, float]] = []

    for power in range(power_limit + 1):
        range_value = efficiency * distance_efficiency * power
        range_total = range_value + proj

        for tick in range(tick_limit):
            if tick > 0:
                range_value *= MC_DRAG
                range_total += range_value

            recent.append((power, tick + 1, range_total))
            if len(recent) > 5:
                recent.pop(0)

            frac = range_total % 1
            if EDGE_MIN <= frac <= EDGE_MAX:
                hits.append(Hit(power, tick + 1, range_total, "midair"))

                if include_hammer:
                    current_power, current_tick, current_pos = recent[-1]
                    for prev_power, prev_tick, _prev_pos in recent[:-1]:
                        adjusted_power = prev_power
                        adjusted_position = efficiency * distance_efficiency * adjusted_power + proj
                        sim_value = efficiency * distance_efficiency * adjusted_power

                        # Advance until we meet/pass the hit position (same idea as original script)
                        guard = 0
                        while adjusted_position <= current_pos and guard < 10_000:
                            adjusted_power += 1
                            sim_value = efficiency * distance_efficiency * adjusted_power
                            adjusted_position = sim_value + proj
                            for _ in range(prev_tick):
                                sim_value *= MC_DRAG
                                adjusted_position += sim_value
                            guard += 1

                        if current_tick >= prev_tick:
                            hits.append(
                                Hit(
                                    adjusted_power,
                                    prev_tick,
                                    adjusted_position,
                                    "hammer",
                                )
                            )

    return hits


class MidairApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Midair — 1v1 Calculator")
        self.minsize(720, 560)
        self.configure(bg="#12151a")

        self.style = ttk.Style(self)
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass

        self.style.configure("TFrame", background="#12151a")
        self.style.configure("Card.TFrame", background="#1b2129")
        self.style.configure(
            "TLabel",
            background="#12151a",
            foreground="#e8eef5",
            font=("Segoe UI", 10),
        )
        self.style.configure(
            "Card.TLabel",
            background="#1b2129",
            foreground="#e8eef5",
            font=("Segoe UI", 10),
        )
        self.style.configure(
            "Title.TLabel",
            background="#12151a",
            foreground="#7dd3fc",
            font=("Segoe UI Semibold", 18),
        )
        self.style.configure(
            "Muted.TLabel",
            background="#12151a",
            foreground="#93a4b5",
            font=("Segoe UI", 9),
        )
        self.style.configure(
            "TButton",
            font=("Segoe UI Semibold", 10),
            padding=8,
        )
        self.style.configure(
            "TCheckbutton",
            background="#1b2129",
            foreground="#e8eef5",
            font=("Segoe UI", 10),
        )
        self.style.map("TCheckbutton", background=[("active", "#1b2129")])
        self.style.configure(
            "Treeview",
            background="#0f1318",
            fieldbackground="#0f1318",
            foreground="#e8eef5",
            rowheight=26,
            font=("Consolas", 10),
        )
        self.style.configure(
            "Treeview.Heading",
            background="#243040",
            foreground="#e8eef5",
            font=("Segoe UI Semibold", 10),
        )

        self.vars = {
            "power_x": tk.StringVar(value="0"),
            "power_y": tk.StringVar(value="0"),
            "power_z": tk.StringVar(value="0"),
            "proj_x": tk.StringVar(value="0"),
            "proj_y": tk.StringVar(value="0"),
            "proj_z": tk.StringVar(value="0"),
            "axis": tk.StringVar(value="z"),
            "power_limit": tk.StringVar(value="40"),
            "tick_limit": tk.StringVar(value="40"),
            "hammer": tk.BooleanVar(value=True),
        }

        self._build()

    def _build(self) -> None:
        root = ttk.Frame(self, padding=16)
        root.pack(fill="both", expand=True)

        ttk.Label(root, text="Midair", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            root,
            text="Minecraft 1v1 midair calculator — find power/tick landings near .5 edges.",
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(0, 12))

        card = ttk.Frame(root, style="Card.TFrame", padding=14)
        card.pack(fill="x")

        grid = ttk.Frame(card, style="Card.TFrame")
        grid.pack(fill="x")

        self._labeled_entry(grid, "Power X", self.vars["power_x"], 0, 0)
        self._labeled_entry(grid, "Power Y", self.vars["power_y"], 0, 1)
        self._labeled_entry(grid, "Power Z", self.vars["power_z"], 0, 2)

        self._labeled_entry(grid, "Projectile X", self.vars["proj_x"], 1, 0)
        self._labeled_entry(grid, "Projectile Y", self.vars["proj_y"], 1, 1)
        self._labeled_entry(grid, "Projectile Z", self.vars["proj_z"], 1, 2)

        opts = ttk.Frame(card, style="Card.TFrame")
        opts.pack(fill="x", pady=(12, 0))

        ttk.Label(opts, text="Axis", style="Card.TLabel").grid(row=0, column=0, sticky="w")
        axis_box = ttk.Combobox(
            opts,
            textvariable=self.vars["axis"],
            values=("x", "z"),
            state="readonly",
            width=8,
        )
        axis_box.grid(row=1, column=0, sticky="w", padx=(0, 16))

        self._labeled_entry(opts, "Power limit", self.vars["power_limit"], 0, 1, rowspan_label=True)
        self._labeled_entry(opts, "Gametick limit", self.vars["tick_limit"], 0, 2, rowspan_label=True)

        ttk.Checkbutton(
            opts,
            text="Include power-hammer suggestions",
            variable=self.vars["hammer"],
        ).grid(row=1, column=3, sticky="w", padx=(16, 0))

        actions = ttk.Frame(root)
        actions.pack(fill="x", pady=12)
        ttk.Button(actions, text="Calculate", command=self.on_calculate).pack(side="left")
        ttk.Button(actions, text="Clear results", command=self.clear_results).pack(
            side="left", padx=(8, 0)
        )

        self.status = ttk.Label(root, text="Ready.", style="Muted.TLabel")
        self.status.pack(anchor="w", pady=(0, 8))

        table_frame = ttk.Frame(root)
        table_frame.pack(fill="both", expand=True)

        columns = ("kind", "power", "tick", "position")
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
        )
        self.tree.heading("kind", text="Type")
        self.tree.heading("power", text="Power")
        self.tree.heading("tick", text="Gametick")
        self.tree.heading("position", text="Position")
        self.tree.column("kind", width=90, anchor="center")
        self.tree.column("power", width=90, anchor="center")
        self.tree.column("tick", width=90, anchor="center")
        self.tree.column("position", width=220, anchor="e")

        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.tree.tag_configure("midair", foreground="#86efac")
        self.tree.tag_configure("hammer", foreground="#7dd3fc")

        self.bind("<Return>", lambda _e: self.on_calculate())

    def _labeled_entry(
        self,
        parent: ttk.Frame,
        label: str,
        variable: tk.StringVar,
        row: int,
        column: int,
        rowspan_label: bool = False,
    ) -> None:
        style = "Card.TLabel" if str(parent.cget("style")).startswith("Card") else "TLabel"
        label_row = row if rowspan_label else row * 2
        entry_row = row + 1 if rowspan_label else row * 2 + 1
        ttk.Label(parent, text=label, style=style).grid(
            row=label_row, column=column, sticky="w", padx=(0, 12), pady=(0, 2)
        )
        entry = ttk.Entry(parent, textvariable=variable, width=14)
        entry.grid(row=entry_row, column=column, sticky="w", padx=(0, 12), pady=(0, 8))

    def clear_results(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.status.configure(text="Results cleared.")

    def on_calculate(self) -> None:
        try:
            hits = calculate_midair(
                power_x=parse_float(self.vars["power_x"].get(), "Power X"),
                power_y=parse_float(self.vars["power_y"].get(), "Power Y"),
                power_z=parse_float(self.vars["power_z"].get(), "Power Z"),
                proj_x=parse_float(self.vars["proj_x"].get(), "Projectile X"),
                proj_y=parse_float(self.vars["proj_y"].get(), "Projectile Y"),
                proj_z=parse_float(self.vars["proj_z"].get(), "Projectile Z"),
                axis=self.vars["axis"].get().lower(),
                power_limit=parse_int(self.vars["power_limit"].get(), "Power limit"),
                tick_limit=parse_int(self.vars["tick_limit"].get(), "Gametick limit"),
                include_hammer=bool(self.vars["hammer"].get()),
            )
        except ValueError as err:
            messagebox.showerror("Invalid input", str(err))
            return

        self.clear_results()
        if not hits:
            self.status.configure(text="No midair hits found for those limits.")
            return

        midair_count = 0
        for hit in hits:
            if hit.kind == "midair":
                midair_count += 1
            self.tree.insert(
                "",
                "end",
                values=(
                    "Midair" if hit.kind == "midair" else "Hammer",
                    hit.power,
                    hit.tick,
                    f"{hit.position:.10f}",
                ),
                tags=(hit.kind,),
            )

        self.status.configure(
            text=f"Found {midair_count} midair hit(s), {len(hits) - midair_count} hammer suggestion(s)."
        )


def main() -> None:
    app = MidairApp()
    app.mainloop()


if __name__ == "__main__":
    main()
