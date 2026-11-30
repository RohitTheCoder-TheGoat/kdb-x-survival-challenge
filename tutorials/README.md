# 🛰️ KDB-X Code Challenge: Survival — Solutions & Setup Guide

Production-ready documentation for the **[KX Academy](https://kx.com/academy/) "KDB-X Code Challenge: Survival"** — a five-day challenge showcasing the core features of **KDB-X**.

> ✅ **Status:** 100% Complete — all 5 days solved & verified.
> 🐧 **Environment:** Ubuntu 24.04 (WSL2) · KDB-X 5.0 · PyKX 4.1.0 · VSCode

---

## 📑 Table of Contents
1. [Introduction](#-introduction)
2. [Legend — Where to Run Commands](#-legend--where-to-run-commands)
3. [Environment](#-environment)
4. [Installation & Setup](#-installation--setup)
5. [Project Structure](#-project-structure)
6. [Why PyKX (via Python)?](#-why-pykx-via-python)
7. [Daily Breakdown](#-daily-breakdown)
8. [How to Run Each Day](#-how-to-run-each-day)
9. [Final Answers Summary](#-final-answers-summary)
10. [Known Issue (Reported to KX)](#-known-issue-reported-to-kx)
11. [Troubleshooting](#-troubleshooting)
12. [Resources](#-resources)

---

## 📖 Introduction

The **Survival Code Challenge** is a five-step scenario that teaches key KDB-X skills.
Each day's solution is implemented as a Python script using **PyKX**, executing genuine q code.

| Day | Theme | KDB-X Concept Learned |
|-----|-------|------------------------|
| 1 | The Crash | Loading Parquet, time-series aggregation |
| 2 | Stocking Up | Text/CSV load, data cleaning, `upsert` |
| 3 | Vital Signs | **As-of join (`aj`)** |
| 4 | Data Cache | **Partitioned databases (`.Q.dpft`)** |
| 5 | The Rescue | **AI embeddings + vector similarity search** |

---

## 🧭 Legend — Where to Run Commands

| Tag | Location | Prompt |
|-----|----------|--------|
| 🐧 **BASH** | Linux terminal (WSL2 / VSCode terminal) | `(base) ubuntu@...:~$` |
| 🟣 **Q** | q console | `q)` |
| 🐍 **PY** | A `.py` file run via `python <file>.py` from BASH | — |

> ⚠️ **Rule:** We run q code **from Python via PyKX**, not in the q console. See [Why PyKX](#-why-pykx-via-python).

---

## 🖥️ Environment

| Component | Version | Location |
|-----------|---------|----------|
| OS | Ubuntu 24.04 (WSL2) | — |
| KDB-X (q) | 5.0 2026.10.15 | `/home/ubuntu/.kx/bin/q` |
| Python | 3.12 (miniforge/conda) | `/home/ubuntu/miniforge3` |
| PyKX | 4.1.0 | conda site-packages |
| pandas | 3.0.5 | conda site-packages |
| pyarrow | 21.0.0 | conda site-packages |
| sentence-transformers | latest | pip (Day 5) |

---

## ⚙️ Installation & Setup

### 1. 🐧 BASH — Verify KDB-X is installed
```bash
which q            # -> /home/ubuntu/.kx/bin/q
q --version        # -> KDB-X 5.0 ...
```
> Install KDB-X if needed: https://developer.kx.com/products/kdb-x/install
> **Important:** Intel-based macOS is not supported.

### 2. 🐧 BASH — Verify Python & pip
```bash
python --version   # Python 3.12.x
pip --version
```

### 3. 🐧 BASH — Install dependencies
```bash
pip install pykx pandas sentence-transformers
conda install -c conda-forge openssl pyarrow -y
```

### 4. 🐧 BASH — Verify the PyKX bridge & parquet engine
```bash
python -c "import pykx as kx; print(kx.q('1+1'))"             # -> 2
python -c "import pyarrow.parquet as pq; print('pyarrow OK')" # -> pyarrow OK
```

### 5. 🐧 BASH — Clone the tutorials repo (contains all data)
```bash
git clone https://github.com/KxSystems/tutorials.git
cd tutorials
```

---

## 📁 Project Structure

**Base directory:**
```
/home/ubuntu/KX-Automated/kdb_course/
```

**Layout:**
```
kdb_course/
├── README.md                                   <- this file
└── tutorials/                                  <- cloned KxSystems repo
    └── KDB-X/
        ├── Modules/                            <- KDB-X module framework
        ├── Python/                             <- Python time-series analysis
        ├── q/                                  <- q time-series scripts
        └── code-challenges/
            └── survival-code-challenge/
                ├── day01/   weather.parquet  + solve.py   (The Crash)
                ├── day02/   inventory.txt    + solve.py   (Stocking Up)
                ├── day03/   vitals.csv       + solve.py   (Vital Signs)
                ├── day04/   solve.py → weatherdb/         (Data Cache)
                └── day05/   logfile.csv      + solve.py   (The Rescue)
```

> Each `solve.py` is the committed solution for that day.

---

## 🧠 Why PyKX (via Python)?

> ⚠️ **Critical design decision.**

Loading `pykx.q` **inside the q console** crashes q with a fatal **SIGSEGV**
(library/OpenSSL incompatibility in this environment):

```
q)\l /home/ubuntu/.../pykx/pykx.q
SIGSEGV: Fault address 0x8 ... (core dumped)
```

**✅ Solution:** Run everything **from Python** using PyKX and `kx.q("...")`.
This is stable and lets us read Parquet/CSV via pandas/pyarrow.

| Approach | Where | Result |
|----------|-------|--------|
| `\l pykx.q` | 🟣 Q | ❌ SIGSEGV crash |
| `.pykx.eval[...]` | 🟣 Q | ❌ `'.pykx.eval` error |
| `import pykx; kx.q(...)` | 🐍 PY | ✅ Works |

**➡️ All solutions are `.py` files run with `python solve.py` from 🐧 BASH.**

---

## 📅 Daily Breakdown (Replace solve.py with proper name of file e.g. dataCache.py etc)

### 🌅 Day 1 — The Crash  *(`day01/solve.py`)*
- **Data:** `weather.parquet` — `time`, `sensorId`, `temperatureF`, `humidity` · 1M rows.
- **Tasks:** Load Parquet → convert F→C → compute hourly averages (simple + humidity-weighted) per date/hour/sensor.
- **Key concepts:** `` `date$time ``, `` `hh$time `` (extract date/hour) · `avg … by` (grouped mean) · `wavg` (weighted average).

### 📦 Day 2 — Stocking Up  *(`day02/solve.py`)*
- **Data:** `inventory.txt` — CSV content `name,quantity`.
- **Tasks:** Load → flag perishables → clean (remove qty ≤ 0, sum duplicates) → update stock (`banana +5`, `rice +10`, `chocolate +3`).
- **Key concepts:** `("SJ"; enlist ",") 0:` (CSV parse) · `in` (membership flag) · `sum … by` (dedupe) · `upsert` (add/update rows).

### ❤️ Day 3 — Vital Signs  *(`day03/solve.py`)*
- **Data:** `vitals.csv` — `time`, `heartRate`(int), `hydration`(real) + Day 1 weather.
- **Tasks:** As-of join vitals with the closest prior weather reading → find high-stress points (HR > 100 **and** tempF > 77).
- **Key concepts:** `aj[\`time; t1; t2]` (**as-of join** — nearest prior match by time; both tables must be time-sorted).

### 💾 Day 4 — Data Cache  *(`day04/solve.py`)*
- **Data:** Day 1 weather table (1M rows, multiple sensors/days).
- **Tasks:** Save as partitioned DB (`weatherdb/`, by date) → reload → add `temperatureC` → rename `sensorId` → `sensorTemp`.
- **Key concepts:** `.Q.dpft[dir; partition; col; table]` (**D**isk **P**artitioned **F**ixed **T**able, splayed + `p#` attribute) · `xcol` (rename) · materialise with `select` before `first/last` (avoids `nyi` on partitioned data).

### 🆘 Day 5 — The Rescue  *(`day05/solve.py`)*
- **Data:** `logfile.csv` — `signal`(number), `text`(sentence).
- **Tasks:** Embed each `text` with a Sentence Transformer (`paraphrase-MiniLM-L3-v2`) → flat L2 (Euclidean) search → 5 nearest neighbors to `"rescue search mission"`.
- **Key concepts:** **Embedding** (text → vector) · **L2 distance** (`sqrt(sum((a-b)²))`; smaller = more similar) · **flat search** (brute-force compare all rows).

---

## ▶️ How to Run Each Day

🐧 **BASH** — navigate into the day folder and run its script:
```bash
cd tutorials/KDB-X/code-challenges/survival-code-challenge/day01 && python solve.py
cd ../day02 && python solve.py
cd ../day03 && python solve.py
cd ../day04 && rm -rf weatherdb && python solve.py   # clean DB before rebuild
cd ../day05 && python solve.py
```

---

## 🎯 Final Answers Summary

| Day | Question | Answer |
|-----|----------|--------|
| 1 | Highest-avg sensor / temp (°C) | `25` / `24.54098` |
| 1 | Lowest weighted sensor / temp (°C) | `18` / `23.22762` |
| 2 | Unique food types / perishable qty | *21/226* |
| 3 | Sensor matched most in `aj` | `28` |
| 3 | High-stress points count | `10` |
| 3 | Peak stress hour | `13` ⚠️ (see below) |
| 4 | First / Last `sensorTemp` (2026.01.25) | *0/99* |
| 5 | Signal of nearest neighbor | *603* |

> Fill in day-specific values from your own script output.

---

## ⚠️ Known Issue (Reported to KX)

**Day 3, Q3 — "During which hour do high-stress points most frequently occur?"**

- The official **Code Solution** displays the answer as **`1pm`**.
- The provided code (`select count i by time.hh …`) actually returns **`13`** (24-hour integer).
- **Verified:** the quiz accepts **`13`** and rejects `1pm`.
- ✅ **Correct answer: `13`**

> Reported to KX via GitHub Issues (`https://github.com/KxSystems/tutorials/issues`) and/or Slack (`https://kx.com/slack`).

---

## 🛠️ Troubleshooting

| Error | Cause | Fix |
|-------|-------|-----|
| `'.pykx.eval` in q | pykx not loaded in q | Use Python `kx.q(...)` |
| `\l pykx.q` → SIGSEGV | lib/OpenSSL conflict | Run via Python, not q console |
| `Unable to find usable engine (pyarrow)` | pyarrow/OpenSSL mismatch | `conda install -c conda-forge openssl pyarrow -y` |
| `OPENSSL_3.3.0 not found` | conda vs system lib | `conda update openssl -y` |
| `type` on file load | wrong file handle | use `` `:file.csv `` or `hsym` |
| `nyi` (partitioned DB) | `first/last` on disk map | `select` into memory first |
| `Temporary failure in name resolution` | no internet in WSL | reconnect, retry |
| `can't open file 'solve.py'` | wrong folder | `cd` into the correct day folder |

---

## 📚 Resources

- **KDB-X Install:** https://developer.kx.com/products/kdb-x/install
- **Tutorials Repo:** https://github.com/KxSystems/tutorials
- **PyKX Docs:** https://github.com/KxSystems/pykx
- **KX Slack:** https://kx.com/slack
- **KX Forum:** https://forum.kx.com

---

**Author:** Rohit Bhujbal
**Challenge:** KDB-X Code Challenge: Survival — ✅ 100% Complete
**Last Updated:** All 5 days solved & verified