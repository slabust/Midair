# Midair

Minecraft **1v1 midair calculator** with an English desktop GUI.

Finds **power / gametick** values that land near `.5` block edges for midair timing, with optional power-hammer suggestions.

## Credits

Original midair calculator concept and scripts by **[PhaKouille](https://github.com/PhaKouille)**  
Source: [PhaKouille/Midair](https://github.com/PhaKouille/Midair)

This repo adds an English **tkinter GUI** and docs. The core midair math comes from the original project.

## Requirements

- Python **3.10+**
- `tkinter` (included with most Python installs on Windows)

No pip packages required for the GUI.

## How to use

### 1) Run the app

```bash
cd Midair
python midair_gui.py
```

On Windows you can also double-click `midair_gui.py` if `.py` files open with Python.

### 2) Enter values

| Field | Meaning |
| --- | --- |
| **Power X / Y / Z** | Where the hit / knockback comes from |
| **Projectile X / Y / Z** | Pearl / projectile position |
| **Axis** | `x` or `z` — which horizontal axis to calculate on |
| **Power limit** | Max power strength to search |
| **Gametick limit** | Max ticks to simulate |
| **Include power-hammer suggestions** | Also show alternate hammer power ideas |

Use real F3 coordinates when you can.

### 3) Calculate

Click **Calculate** (or press Enter).

- **Green / Midair** rows = edge hits near `.5`
- **Blue / Hammer** rows = hammer-style suggestions (not a second projectile)

This tool models **one power + one projectile**. It does not simulate two separate shots.

### Example (about 100 blocks out on Z)

| Field | Example |
| --- | --- |
| Power X Y Z | `0` `64` `0` |
| Projectile X Y Z | `0` `64` `100` |
| Axis | `z` |
| Power limit | `100`–`200` |
| Gametick limit | `100`–`200` |

Then look for midair rows with a position near `100.5`.

## Files

| File | Description |
| --- | --- |
| `midair_gui.py` | English GUI (main app) |
| `midair.py` | Original French CLI (legacy) |
| `NewMidairScriptUwU.py` | Original French CLI with hammer ideas (legacy) |

## License / attribution

Please keep credit to **PhaKouille** if you share or modify this project.
