# Hospital Shift Planner

- **Project:** Hospital Shift Planner (Plánování směn v malé nemocnici)
- **Author:** Veronika Turcsányiová 
- **Contact:** vercatur@gmail.com
- **Date:** 1.1. 2027
- **School:** SPŠE Ječná
- **Type:** School project

The application searches for valid doctor shift schedules (12-hour day `D` or night `N` shifts) using real parallel processing (`multiprocessing`). It is universal: the hospital (doctors, qualifications, shifts and rules) is described in a JSON file, so no source code has to be changed for a new hospital.

---

## 1. Requirements

Source: the school assignment "Plánování směn v malé nemocnici".

- **F1:** Generate all valid schedules using truly parallel processes.
- **F2:** Three modes: `UNLIMITED` (all solutions), `LIMIT N` (first N solutions), `TIMEOUT X` (search for X seconds).
- **F3:** Universal input: doctors, qualifications, shifts and rules are entered before the computation, not hard-coded.
- **F4:** Nothing starts automatically; the user stays in control during the computation.
- **F5:** Runtime actions: start, status (including every worker), pause, resume, restart, immediate termination.
- **F6:** The work must not be done twice and the workers must not block each other.
- **F7:** The computation is logged to disk so it can be analysed after a crash.
- **F8:** Results are understandable to doctors; errors in input must not crash the program.
- **F9:** Extra features: automatic end of the computation with a summary, per-worker status, export to a text file.

Use cases: load the hospital file, configure mode and number of processes, start / pause / resume / restart / stop, show status, show and export results, reload the file after the assignment changes.

---

## 2. Architecture

### 2.1 Components

```mermaid
flowchart LR
    U[User] --> M["main.py: menu"]
    M --> C[Controller]
    F[("nemocnice.json")] --> P[Problem]
    P --> C
    S[Settings] --> C
    C -- "task_queue" --> W["Solution processes 0..N-1"]
    W -- "result_queue" --> C
    C -- "pause_event, stop_event" --> W
    W -- "found_counter, progress" --> C
    W --> L[("log.txt")]
    C --> L
    M --> E[("rozpisy.txt")]
```

Files and their responsibility:

- `main.py`: console menu, loading of the file, export of results.
- `Doctor.py` (`Doctor`): data about a doctor, i.e. name, surname and qualifications.
- `Problem.py` (`Problem`): loads and validates the hospital file, generates candidates, checks the rules (`is_valid`).
- `Settings.py` (`Settings`): run settings (mode, limit, timeout, number of processes) with validation.
- `Controller.py` (`Controller`): runs in the main process; creates the shared objects, splits the work, starts and controls the workers and watches for the end.
- `Solution.py` (`Solution`, inherits from `Process`): one worker process doing the backtracking search.

### 2.2 Class diagram

```mermaid
classDiagram
    class Doctor {
        +name
        +surname
        +qualifications
        +full_name()
        +has_qualification(q)
    }
    class Problem {
        +doctors
        +slots
        +rules
        +from_file(path)
        +doctor_names()
        +candidates(schedule, slot_index)
        +is_valid(schedule)
        +make_tools(schedule)
    }
    class Settings {
        +mode
        +limit_n
        +timeout_sec
        +n_solvers
        +set_mode()
        +set_limit()
        +set_timeout()
        +set_solvers()
        +describe()
    }
    class Controller {
        +solvers
        +solutions
        +start()
        +pause()
        +resume()
        +stop()
        +restart()
        +status()
        +summary()
        +is_finished()
        +collect_results()
    }
    class Solution {
        +solver_id
        +run()
        +search()
        +pick()
        +should_stop()
        +report()
    }
    class Process
    Process <|-- Solution
    Problem o-- Doctor
    Controller o-- Problem
    Controller o-- Settings
    Controller --> Solution : creates N
    Solution --> Problem : uses
```

### 2.3 Design decisions

- **Processes, not threads:** Python threads share the GIL, processes give real parallelism.
- **Work division:** the controller generates all valid occupations of the first shift; each one is a task in `task_queue`. A worker takes a task and completes the rest of the schedule by backtracking. Tasks do not overlap, so nothing is computed twice. One `None` per worker is added at the end as a "no more work" signal.
- **Synchronisation:** `Queue` (tasks, results), `Event` (`pause_event`: set = run, clear = pause; `stop_event`), `Value` with a lock (`found_counter`; the lock guarantees the LIMIT is never exceeded) and `Array` (`progress`; each worker writes only to its own cell).
- **Rules as expressions:** every rule is a Python expression stored as a string in the JSON file and evaluated with `eval` with restricted builtins. A new kind of rule therefore needs no code change.
- **Pruning:** `is_valid` is called on partial schedules, so "at most" rules cut off wrong branches early. "At least" rules are guarded with `not complete() or ...`.

---

## 3. Runtime behaviour

### 3.1 Sequence: start and finish of a computation

```mermaid
sequenceDiagram
    actor User
    participant Menu as main.py menu
    participant C as Controller
    participant W as Solution x N
    participant T as watch thread
    User->>Menu: 1 (start)
    Menu->>C: start()
    C->>C: make_tasks()
    C->>W: start() N processes
    C->>W: task_queue.put(tasks, None)
    C->>T: start thread
    loop for each task
        W->>W: search() + is_valid()
        W-->>C: result_queue.put(schedule)
    end
    T->>C: is_finished() every 0.5 s
    T->>C: stop()
    T-->>User: print summary
```

### 3.2 State diagram

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Running : start
    Running --> Paused : pause
    Paused --> Running : resume
    Running --> Finished : all tasks done / limit reached / timeout
    Running --> Idle : stop
    Paused --> Idle : stop
    Finished --> Running : restart
    Idle --> Running : restart
    Idle --> [*] : exit
    Finished --> [*] : exit
```

### 3.3 Activity of a worker (`Solution.run`)

```mermaid
flowchart TD
    A[Take task from task_queue] --> B{Task is None?}
    B -- yes --> Z[Finish process]
    B -- no --> C["Fill first shift, search from shift 1"]
    C --> D{"should_stop()? waits while paused"}
    D -- yes --> Z
    D -- no --> E{All shifts filled?}
    E -- yes --> F["report(): lock counter, send copy to result_queue"]
    E -- no --> G["pick candidates for the shift, check is_valid"]
    G --> H["Valid: go to next shift, then undo (backtrack)"]
    H --> D
    F --> I["Task done: increase own progress cell, log"]
    I --> A
```

---

## 4. Dependencies and interfaces

- **Python 3.10 or newer** (needed for `match/case`); developed and run on Python 3.13.
- **Standard library only:** `json`, `os`, `time`, `queue`, `threading`, `multiprocessing`.
- No third-party libraries, no database, no network communication and no external services. The application runs fully offline on one computer.
- Interfaces are the JSON input file, the text export file and the log file (see section 9). Communication between processes uses `multiprocessing` primitives and needs no ports or addresses.

---

## 5. Legal and licensing

- Educational (school) project written by the author; no third-party code is included.
- Python and its standard library are distributed under the PSF License.
- No open-source licence is granted; all rights remain with the author unless stated otherwise.
- The planning rules are models for the purpose of the project and do not correspond to real medical or labour-law regulations. The output must not be used for real scheduling without review.

---

## 6. Configuration

### 6.1 Run settings (changed in the menu)

- `mode`: `UNLIMITED` (all solutions), `LIMIT` (first N solutions) or `TIMEOUT` (search limited by time). Default `LIMIT`.
- `limit_n`: number of solutions in `LIMIT` mode, 1 to 100. Default 1.
- `timeout_sec`: time limit in seconds in `TIMEOUT` mode, 1 to 600. Default 60.
- `n_solvers`: number of parallel worker processes, 1 to 30. Default 4.

Changes apply from the next `start` or `restart`. The file paths are constants at the top of `main.py` (`PATH = "nemocnice.json"`, `EXPORT_PATH = "rozpisy.txt"`).

### 6.2 Hospital file `nemocnice.json`

```json
{
  "doctors": [
    {"name": "Adam", "surname": "Novak", "qualifications": ["chirurgie"]},
    {"name": "Barbora", "surname": "Svobodova"}
  ],
  "slots": [[0, "D", 1], [0, "N", 1], [1, "D", 1], [1, "N", 1]],
  "rules": [
    "# comment: nobody works more than one shift per day",
    "max_per_day(1)"
  ]
}
```

- `doctors` (required): list of objects with `name` and `surname` (both required; the full name `"Name Surname"` must be unique) and optional `qualifications` (list of text).
- `slots` (required): list of `[day, type, need]`. The day is numbered from 0 (0 = Monday), the type is `"D"` or `"N"` and the need is the number of doctors on the shift (greater than 0). Slots must be listed chronologically (D, N, D, N ...).
- `rules` (optional): list of strings, each an expression that must be true. Strings starting with `#` are comments and are ignored.

### 6.3 Rule language

Doctors are always referred to by their full name (`'Adam Novak'`). Inside a rule the following is available:

- **Data:** `schedule` (set of doctors on each slot), `slots`, `names` (all full names).
- `shifts(name, kind=None)`: number of shifts of a doctor, optionally only `'D'` or `'N'`.
- `never(name, days=None, kind=None)`: the doctor does not work on the given days or shift type.
- `only(name, kind)`: the doctor works only the given shift type.
- `not_together(a, b)`: two doctors are never on the same shift.
- `max_per_day(n)`: nobody has more than n shifts a day.
- `no_day_after_night()`: no day shift on the day after a night shift.
- `no_back_to_back()`: nobody works two consecutive slots.
- `max_nights_per_week(n)`: nobody has more than n nights a week.
- `works(name, day)`: the doctor works any shift on that day.
- `has(name, qualification)`: the doctor has the qualification.
- `complete()`: all slots are fully occupied. Use `not complete() or ...` for "at least" rules.
- **Python functions:** `len`, `all`, `any`, `sum`, `set`, `range`, `enumerate`, `min`, `max`.

Examples: `shifts('Eva Mala') <= 3`, `not complete() or shifts('David Cerny') >= 2`, `never('Adam Novak', days=[0, 2])`.

---

## 7. Installation and use

1. Install Python 3.10 or newer. No packages are needed.
2. Copy `main.py`, `Doctor.py`, `Problem.py`, `Settings.py`, `Controller.py`, `Solution.py` and `nemocnice.json` into one folder.
3. Run `python main.py` from that folder (no IDE is required). Edit `nemocnice.json` in any text editor and save it as UTF-8.

Menu options:

- **1** start the search with the current settings
- **2** pause, **3** resume all workers
- **4** status: state, found solutions, elapsed time, tasks done and the state of each worker
- **5** restart from the beginning (use after changing settings or the file)
- **6** print found schedules
- **7** reload `nemocnice.json` (the running computation is stopped only if the new file is valid)
- **8** change mode (and limit or timeout), **9** change number of processes
- **10** export schedules to `rozpisy.txt`
- **0** stop all processes immediately and exit

The computation ends automatically (all tasks done, limit reached or timeout) and a summary is printed, for example `Found all 4 valid schedule(s) (0.3 s)` or `No valid schedule exists`.

---

## 8. Errors and their solution

All errors below are reported by a message and the program continues.

- `File ... does not exist`: wrong path or name. Put `nemocnice.json` next to `main.py`.
- `Wrong JSON format: ...`: missing comma, quote or bracket. Fix the line shown in the message.
- `There are no doctors / slots in ...`: a required key is missing. Add `doctors` or `slots`.
- `A doctor does not have a name or a surname`: add both fields.
- `Doctor ... is listed more than once`: the full name must be unique.
- `Shift ... must have 3 values`, `type must be 'D' or 'N'`, `need must be positive`: use `[day, "D" or "N", need > 0]`.
- `Rule ... must be a string`: put the rule in quotes.
- `Rule '...' is wrong: ...`: typo, unknown function or bad syntax in a rule. The message contains the Python error.
- `Mode ... is not valid` or `... has to be between ...`: a value is out of range; use the allowed values from section 6.1.
- `invalid literal for int()`: text was entered instead of a whole number.
- `Computation is already running`: start was pressed twice; use restart.
- `Nothing is running`: pause or resume without a run; start first.
- `Nothing to export`: there are no solutions yet; run the search first.
- `Unknown option`: choose a listed menu number.

`No valid schedule exists` is a result, not an error: the rules cannot be satisfied together. Disable the rules one by one to find the conflicting one. A misspelled doctor name inside a rule is not detected (the rule simply never applies).

---

## 9. Import, export and logging

- **`nemocnice.json`** (input): see section 6.2, UTF-8.
- **`rozpisy.txt`** (output): plain text. The first line is `Found schedules: N`, then each schedule has a heading `Schedule k` and one line per shift in the form `Day-abbreviation day-number type: doctors`, e.g. `Po 1 D: Adam Novak`. The file is overwritten on every export and deleted when the program starts.
- **`log.txt`** (output): one line per event in the form `<unix time> controller|solver <id>: <text>`. It records start, pause, resume, stop, task started / done / interrupted and every found solution. The file is appended and closed after each line, so it survives a crash. It is never deleted automatically.

---

## 10. Testing and validation

Manual tests on prepared hospital files

- **T1:** VT2 (5 doctors, 1 week), `LIMIT 2`, 4 processes. Expected: 2 valid schedules respecting the rules. Result: passed, 2 schedules found in 4.5 s, rules checked manually, summary printed automatically.
- **T2:** VO1 (2 doctors, 2 days, `max_per_day(1)`), `UNLIMITED`. Expected: exactly 4 schedules and the summary "Found all 4". Result: 4 schedules and the summary "Found all 4"
- **T3:** R5X (6 doctors, 4 unavailable on Friday). Expected: `No valid schedule exists`. Result: No valid schedule exists
- **T4:** VU3 (qualifications), `LIMIT 10`. Expected: 10 schedules, every shift has a surgeon. Result: 10 schedules, every shift has a surgeon
- **T5:** pause, status and resume during a long run. Expected: workers stop and continue, status shows `paused`. Result: workers stop and continue, status shows `paused`
- **T6:** `TIMEOUT 5` on a large problem. Expected: the run ends by itself after about 5 s with "search was not complete". Result: search was not complete
- **T7:** broken JSON, unknown function in a rule, text instead of a number. Expected: an error message, no crash. Result: an error message
- **T8:** restart and exit during a run. Expected: no process remains running. Result: no process remains running

Evaluation: requirements F1 to F9 are implemented; the final confirmation depends on completing the tests above.

---

## 11. Versions and known issues

**Version 1.0:** parallel search, three modes, pause / resume / restart / stop, expression rules, automatic end with summary, per-worker status, text export and log.

Known issues and limitations:

- Time spent in pause counts towards `TIMEOUT`.
- The automatic summary is printed by a background thread, so it may appear after the menu prompt.
- Work is divided only by the first shift, so small problems produce few tasks and some workers stay idle.
- Changing settings does not affect a running computation (use restart).
- Rules are executed with `eval`; only files from a trusted source may be used.
- A misspelled doctor name in a rule is not detected.
- `no_back_to_back` and `max_nights_per_week` assume chronologically ordered slots and Monday as day 0.
- Preferences (non-binding wishes) are not supported.
- `log.txt` is written by several processes without a lock and is used only for analysis, not for automatic recovery after a crash.
- Two instances of the program can run at the same time and share `log.txt` and `rozpisy.txt`.
