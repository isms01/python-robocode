# Python Robocode

Robocode-inspired, tick-based 2D tank battle simulator written in Python. Independent implementation; not compatible with the original Java Robocode API.

## Quick start

Requires Python 3.10+. The engine uses only the standard library.

```sh
python -m robocode --seed 42
python -m robocode --gui --seed 42
python -m unittest discover -s tests -v
```

GUI requires Tkinter and a graphical desktop (Ubuntu: `sudo apt install python3-tk`). Headless simulation needs neither. Optional editable install: `python -m pip install -e .`.

## Architecture

```mermaid
flowchart TD
    A[Bot strategies] -->|Command| B[Arena engine]
    B -->|Observation and scans| A
    B --> C[Movement and collision]
    B --> D[Bullets and damage]
    B --> E[Winner and state]
    E --> F[Tkinter viewer]
    E --> G[Headless CLI]
```

## Write a bot

```python
from robocode import Arena, Command
from robocode.bots import Spinner

class MyBot:
    def step(self, obs):
        return Command(move=4, turn=5, gun_turn=15,
                       radar_turn=45, fire=1 if obs.scans else 0)

arena = Arena({'MyBot': MyBot(), 'Spinner': Spinner()}, seed=42)
print(arena.run())
```

Each tick, every living bot receives an immutable observation of the same pre-action state. It returns a command. The engine applies bounded movement, independent gun and radar rotations, firing and damage, then updates scans and checks the outcome. Bots are trusted Python code, not sandboxed; never load unknown bot code.

| Command | Units / bounds |
|---|---|
| move | pixels per tick, -8 to 8 |
| turn | body degrees per tick, -10 to 10 |
| gun_turn | absolute-world gun heading delta, -20 to 20 |
| radar_turn | absolute-world radar heading delta, -45 to 45 |
| fire | power 0 (none), or 0.1 to 3; consumes energy |

Coordinates: +x right, +y down, angles in degrees clockwise from +x. Radar observes living targets within 25 degrees of its current heading. Bullet collisions use segment-to-circle checks; movement overlap is rejected. Walls cost energy. A battle ends when at most one tank survives or the tick limit is reached; at the limit the highest remaining energy wins, ties are draws. The seed controls initial positions and headings, not arbitrary user bot randomness.

## Project layout

```
robocode/engine.py       Simulation, bot protocol, commands, observations
robocode/bots.py         Tracker and Spinner example bots
robocode/__main__.py     CLI and Tkinter viewer
tests/test_engine.py    Engine unit tests
.github/workflows/ci.yml  GitHub Actions tests (Python 3.10 / 3.12)
```

## Scope / next steps

- v0.1: basic battle mechanics, headless simulation, optional viewer.
- Future: separate viewer module, dynamic bot discovery, multi-round tournament, event API, replay export, acceleration/inertia, richer radar and more realistic collision physics, isolated bot processes and per-tick execution limits.
- Current viewer is not automatically tested in headless CI. This is a simplified simulator, not a faithful recreation of Robocode physics or rules.
