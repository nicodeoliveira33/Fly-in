*This project has been created as part of the 42 curriculum by ndias-de.*

# 🚁 Fly-in

> *Every drone home, in the fewest turns, without a single traffic jam.* 🗺️⏱️

## 🎯 Description

Fly-in is a drone routing simulation written in Python. 🐍 A map file describes a network of **zones** (one start hub, one end hub and the hubs in between) joined by **connections**. All the drones start in the start zone and must reach the end zone. Each turn, a drone can:

`➡️ move to the next zone → 🛫 take off towards a restricted zone → ⏸️ wait where it is`

The rules that make it hard:

- 📦 every zone holds at most `max_drones` drones at the same time (default 1);
- 🔗 every connection lets at most `max_link_capacity` drones through per turn (default 1);
- 🏷️ zones have a type that changes the cost of entering them (`normal`, `priority`, `restricted`, `blocked`);
- 🏁 the start and end zones have no capacity limit.

The goal is to deliver every drone in **as few turns as possible**, without ever breaking a capacity rule.

### 🗂️ Project structure

| 📄 File | 🧱 Class | 🧩 Role |
|------|------|------|
| `fly_in.py` | (`main`) | Entry point: checks the arguments, creates the parser and the simulation, turns errors into messages |
| `parser.py` | `Parser`, `ParseError` | Reads and validates the map file, builds the graph |
| `zone.py` | `ZoneType`, `Zone` | Zone types, and one zone of the map (`entry_cost`) |
| `connection.py` | `Connection` | One connection between two zones (`other_end`) |
| `graph.py` | `Graph` | Zones by name, adjacency list of connections, start and end zones (`find_connection`) |
| `pathfinder.py` | `Pathfinder`, `NoPathError` | Dijkstra with a binary heap (`find_path`) |
| `drone.py` | `Drone` | One drone: id, path, position, in-flight flag (`is_delivered`) |
| `simulation.py` | `Simulation` | Gives each drone a path, then runs the turns (`run`) |
| `colors.py` | `ColorOutput` | ANSI color codes and output formatting (`colorize`, `format_move`) |

The project is fully object-oriented: apart from `main`, which is the entry point, every function is a method of a class. Each class has one job, and the data it needs lives in its attributes. For example, the `Pathfinder` checks once, when it is created, that the graph has a start and an end zone, and stores them; its searches can then use them without checking again.

---

## 🚀 Instructions

### 🔨 Installation

Python 3.10 or later is required.

```bash
make install    # creates .venv and installs flake8 and mypy (pinned versions)
```

### ▶️ Execution

```bash
make run                                          # runs the default map (easy/01)
make run MAP=maps/hard/03_ultimate_challenge.txt  # runs another map
python3 fly_in.py <map_file>                      # runs without make
```

### 🛠️ Other rules

```bash
make debug          # runs the default map under pdb
make clean          # removes __pycache__ and .mypy_cache
make lint           # flake8 + mypy with the flags required by the subject
make lint-strict    # flake8 + mypy --strict (optional rule of the subject)
```

### 🗺️ Map format

```
nb_drones: <positive_integer>
start_hub: <name> <x> <y> [metadata]
end_hub: <name> <x> <y> [metadata]
hub: <name> <x> <y> [metadata]
connection: <zone1>-<zone2> [max_link_capacity=<n>]
```

| 🏷️ Zone metadata | 📖 Meaning | 🔢 Default |
|----------|---------|------|
| `zone=` | `normal`, `priority`, `restricted` or `blocked` | `normal` |
| `color=` | any single word | none |
| `max_drones=` | positive integer (ignored on the start and end hubs) | 1 |

⚠️ Any invalid map stops the program with a message that gives the line and the cause, and exit code `1`. For example: `Error on map_file: line 9: invalid key: max_drones`.

### 📜 Output format

One line per turn, with the moves of that turn separated by spaces. Drones that do not move are not printed.

```
D<ID>-<zone>        a drone that entered <zone>
D<ID>-<a>-<b>       a drone in flight from <a> towards the restricted zone <b>
```

---

## 🧠 Algorithm

### 📖 Parsing

The file is read line by line inside a context manager. Empty lines and `#` comments are skipped; every other line is split on its first `:` into a prefix and a value, and each prefix has its own method. Metadata blocks (`[...]`) go through **one** generic method that receives the keys allowed for that line, so zones and connections share the same validation.

Every error raises a `ParseError` with the line number. Among others, the parser rejects:

- 🔢 a missing, repeated, non-integer or non-positive `nb_drones`;
- 🏷️ duplicate zone names, dashes in names, non-integer coordinates, unknown zone types, non-positive capacities;
- 🔗 connections to unknown zones, self-loops (`a-a`) and duplicate connections (`a-b` and `b-a` are the same connection);
- 📭 an empty file (or only comments), a missing start hub, a missing end hub.
- 🚫 a start or end hub with zone=blocked (no path could ever use it).

As the subject asks, `max_drones` on the start and end hubs is ignored (both take `nb_drones`), but their metadata block is still validated.

### 🧭 Pathfinding: Dijkstra

The graph is an **adjacency list**: for every zone, the list of its connections. Each connection is one object shared by its two ends, and `other_end(zone)` gives the neighbour.

A breadth-first search is not enough, because zones have different costs: a path through fewer zones can take more turns. The cost of a move depends only on the **destination** zone:

| 🏷️ Zone type | ⏱️ Cost |
|-----------|------|
| `normal` | 1 turn |
| `priority` | 1 turn, preferred on ties |
| `restricted` | 2 turns |
| `blocked` | never entered |

- 🥇 **Priority as a tie-break.** The cost is a tuple `(turns, non_priority_zones)`. Python compares tuples element by element, so the number of turns always decides first, and between equal paths the one with more priority zones wins. Giving priority zones a lower cost instead would make a long priority path look shorter than a short normal one.
- 🌳 **Binary heap.** Pending zones are kept in a `heapq` of `(turns, non_priority, name)`, so the cheapest one is always taken first.
- 🚫 **No "visited" set.** The cost of entering a zone depends only on that zone, and zones leave the heap in order of increasing cost, so the first time a zone is reached is already its best cost. The rule "only update when the new cost is lower" is enough.
- 🧱 **No path.** If the end zone cannot be reached, `Pathfinder.find_path` raises `NoPathError` and the program stops with a message.

### 🔀 Distributing drones across paths

When the `Simulation` is created, drones get their paths **one at a time**, in order of ID. A single `Pathfinder` runs Dijkstra once per drone on the same graph, but every zone also costs an **expected wait**, based on the drones already planned through it:

```
cost of entering a zone = entry cost + planned drones // max_drones
```

A zone with room for 2 drones only starts to cost a wait when 2 drones are already planned through it. On `easy/02` (a fork), the first drone takes one branch, the second sees that branch as busy and takes the other one: the map goes from 6 turns to 4.

ℹ️ **Known limitation:** the estimate counts every drone that will ever cross a zone, even drones that will never be there at the same time. On long maps this can send a drone on a longer path than needed: `hard/03` takes 28 turns, where a single shared path took 26 (still far below the target of 45).

### ⏱️ Simulation

`Simulation.run` repeats turns until every drone is delivered. Each turn, the drones are handled one at a time, in order of ID. A drone is in one of three states:

| 🚁 State | 🎬 What it does this turn |
|-------|---------------------|
| delivered | nothing |
| in flight towards a restricted zone | lands: it must, it cannot wait in the air |
| on the ground | moves to the next zone of its path if the zone **and** the connection have room, otherwise waits |

Two counters enforce the rules:

| 📊 Counter | 📖 Meaning | 🔁 Lifetime |
|---------|---------|----------|
| `occupancy` | drones in each zone | kept from turn to turn: drones **stay** in zones |
| `link_usage` | drones that crossed each connection this turn | reset every turn: drones only **pass through** connections |

The key of `link_usage` is built from the connection's own ends, so a drone going `a → b` and one going `b → a` share the same counter.

---

## 🛡️ Cases handled

### ✅ Capacity is never exceeded

All the checks (zone and connection) happen **before** any counter changes, and the two zone counters (`-1` on the origin, `+1` on the destination) are always updated together. A drone that has to wait leaves every counter untouched.

### 🔓 Freed space is used in the same turn

The subject says that drones leaving a zone free its capacity in the same turn. Drones are handled in order of ID, which on a shared path means **front to back**: the drone ahead leaves first, and the drone behind can take its place in the same turn. On a corridor, handling them back to front would move 1 drone per turn instead of 3.

### 🛫 Restricted zones

A drone heading to a restricted zone takes off on the first turn (`D1-A-R`) and lands on the next one (`D1-R`). It cannot wait in the air, so its place must be guaranteed:

- 🎫 **Reservation at take-off.** As soon as the drone leaves, it already counts in the restricted zone's occupancy. Drones are handled one at a time, so the next drone already sees the reservation: two drones from different zones can never fly towards the last free place.
- 🔗 **Connection capacity.** The connection counts on the take-off turn, while the drone is in transit. On the landing turn the drone is arriving in the zone.

### 🏁 Restricted end zone

A drone is delivered when it is on the last zone of its path **and** on the ground. Without the second condition, a drone flying towards a restricted end zone would be counted as delivered one turn too early and its landing would never be printed.

### ⏸️ Waiting, queues and deadlocks

A drone that cannot move waits in its zone. This creates queues, not deadlocks: a deadlock needs drones waiting for each other in a circle, while here every queue drains towards the end zone, which has no capacity limit.

### 💥 Robustness

The program never crashes with a traceback on a bad input: wrong number of arguments, missing file, a directory, a binary file, an invalid map or a map without a path all end with a message and exit code `1`.

---

## 🎨 Visual representation

The output keeps the subject's format and adds ANSI colors, so the simulation can be followed at a glance:

| 🧩 Element | 🎨 Color |
|---------|-------|
| zone names | the `color=` given in the map |
| drone in flight (`D1-A-R`) | sky blue |
| drone reaching the end zone | green |
| other drones | no color |
| connection names | no color (connections have no color in the map) |

- 🖍️ Colors use the **256-color** ANSI table: those codes do not depend on the terminal theme, so the map looks the same for everyone.
- ⚫ `black` is shown as dark gray, so it stays visible on dark backgrounds.
- 🌈 A word the terminal cannot show (such as `rainbow`) is printed without color instead of raising an error, since the subject accepts any word as a color.
- 🔵🟢 Only two drone colors are used, on purpose: blue always means "in the air" and green always means "delivered", whatever the colors of the zones around them.
- 📄 Colors are only added when the output is a terminal. When it is redirected to a file or piped to another program, the output is plain text in the exact subject format.

---

## 💡 Example

Input (`maps/easy/01_linear_path.txt`):

```
# Easy Level 1: Simple linear path
nb_drones: 2

start_hub: start 0 0 [color=green]
hub: waypoint1 1 0 [color=blue]
hub: waypoint2 2 0 [color=blue]
end_hub: goal 3 0 [color=red]

connection: start-waypoint1
connection: waypoint1-waypoint2
connection: waypoint2-goal
```

Output (4 turns; the zones hold 1 drone, so D2 waits one turn):

```
D1-waypoint1
D1-waypoint2 D2-waypoint1
D1-goal D2-waypoint2
D2-goal
```

A drone flying to a restricted zone (`medium/03`) shows the connection, then the zone on the next turn:

```
D3-start-slow_path1
D3-slow_path1
```

---

## 📈 Performance

| 🗺️ Map | 🚁 Drones | ⏱️ Turns | 🎯 Subject target |
|-----|--------|-------|----------------|
| easy/01 linear path | 2 | 4 | ≤ 6 |
| easy/02 simple fork | 4 | 4 | ≤ 8 |
| easy/03 basic capacity | 4 | 4 | ≤ 6 |
| medium/01 dead end trap | 5 | 8 | ≤ 12 |
| medium/02 circular loop | 6 | 15 | ≤ 15 |
| medium/03 priority puzzle | 5 | 7 | ≤ 12 |
| hard/01 maze nightmare | 8 | 13 | ≤ 30 |
| hard/02 capacity hell | 12 | 16 | ≤ 35 |
| hard/03 ultimate challenge | 15 | 28 | ≤ 45 |
| challenger (optional) | 25 | 50 | record 45 |

### ⚙️ Complexity

- 🧭 One Dijkstra: O((Z + C) log Z), with Z zones and C connections. It runs once per drone, so planning costs O(N · (Z + C) log Z) for N drones.
- ⏱️ Simulation: O(T · N) for T turns, plus a scan of the current zone's connections for each move.
- 💾 Paths are computed once, before the simulation, and never recomputed. Memory: one path per drone, four fields per drone, and two counters.

---

## 🧪 Testing

| 🔬 Test | ✅ Result |
|------|--------|
| `make lint` | flake8 and mypy: no issues |
| `mypy . --strict` (optional) | No issues |
| 37 invalid maps (`maps/invalid/`, one error each) | All rejected with the right line and cause, exit code 1 |
| Valid edge cases (`maps/valid/`): unreachable end, priority tie-break, restricted end zone, drones waiting mid-path, `max_drones` ignored on start/end, end hub defined after a connection | Expected output for each |
| No argument, missing file, directory, binary file | Message and exit code 1, no traceback |
| Turn counts of the 10 subject maps (`| wc -l`) | See the performance table |
| Every output checked turn by turn against the subject's rules (zone capacity, link capacity, landing after one turn in the air, moves only along existing connections) | 0 violations on the 10 maps |
| 1900 randomly generated maps (3 to 12 zones, 1 to 30 drones, random types, capacities and connections), with a 5-second limit each | No hang, no crash, 0 rule violations |
| 2000 drones on `hard/03` | 2013 turns in about 1.3 s |

---

## 📚 Resources

**📖 References**

- Dijkstra's algorithm: https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm
- Introduction to pathfinding (Red Blob Games): https://www.redblobgames.com/pathfinding/a-star/introduction.html
- `heapq`: https://docs.python.org/3/library/heapq.html
- `dataclasses`: https://docs.python.org/3/library/dataclasses.html
- `enum`: https://docs.python.org/3/library/enum.html
- ANSI escape codes: https://en.wikipedia.org/wiki/ANSI_escape_code
- PEP 8: https://peps.python.org/pep-0008/ and PEP 257: https://peps.python.org/pep-0257/
- Google Python Style Guide (docstrings): https://google.github.io/styleguide/pyguide.html
- mypy: https://mypy.readthedocs.io/

**🤖 Use of AI**

AI (Claude) was used as a mentor and reviewer, not as a code generator for the final solution. The code was written by me, piece by piece:

- 🧠 Explanation of concepts (Dijkstra, binary heaps, dataclasses, enums, exceptions, ANSI color codes), mostly through questions and worked examples on paper before writing code.
- 🐛 Code review after each piece: bugs and edge cases were pointed out (for example, a zone counter updated before a drone was allowed to move, or a drone flying to a restricted end zone counted as delivered too early), and I fixed them.
- 🧪 Testing: suggestions of test maps, a check of the outputs with an independent validator of the subject's rules, and a generator of random maps to stress-test the program (neither is part of the repository).
- 🏗️ Review of the object-oriented refactor: where each function belonged (for example, the connection lookup moved into `Graph` so the parser and the simulation share it).
- ✍️ Suggestions for docstring wording and commit messages, and a first draft of this README, which I reviewed and rewrote.
