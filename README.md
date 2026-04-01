# MFC Monitoring System

Real-time monitoring and control system for **Microbial Fuel Cells (MFC)**, developed as a
university project for the Software Engineering & Human-Computer Interaction course (9 CFU)
at the University of Naples Parthenope.

**Grade: 30/30 cum laude**

---

## Overview

Microbial Fuel Cells are promising devices for generating electricity from wastewater treatment,
but their biological nature makes them inherently unstable. Manual management of a 10-cell
series array is impractical: it requires constant human presence and cannot guarantee fast enough
reaction times to prevent voltage reversal, which can permanently damage the bacterial biofilm.

This system automates the entire monitoring and control pipeline, acting as an interface between
the operator and the hardware.

---

## Features

- Real-time acquisition of voltage, current and power across 10 MFC cells (configurable sampling rate, default 1s)
- Automated anomaly detection with **debounce logic** (5 consecutive cycles before triggering) to filter electrical noise false positives
- Automatic safety recovery: relay isolation of critical cells to prevent voltage reversal
- Manual override: operator can force any cell ON/OFF with priority over automatic logic
- Color-coded dashboard: Green (NORMAL) / Yellow (WARNING) / Red (CRITICAL) / Grey (MANUAL_OFF)
- Continuous background CSV logging for fault tolerance (data safe even on unexpected shutdown)
- On-demand CSV export with ITALIAN locale formatting (comma decimals, semicolon separator) for direct Excel compatibility
- MQTT-ready IoT telemetry (JSON) for remote monitoring infrastructure

---

## Architecture

The project follows the **Entity-Control-Boundary (ECB)** pattern for strict separation of concerns:

| Layer | Class | Responsibility |
|---|---|---|
| Entity | `Cell` | Data model for a single MFC cell (V, I, P, State, Relay) |
| Control | `Controller` | Core logic: monitoring loop, threshold algorithm, state machine |
| Control | `main` | Entry point, dependency injection |
| Boundary | `MFC_GUI` | Tkinter dashboard, thread-safe updates via `root.after()` |
| Boundary | `AcquisitionManager` | Hardware abstraction layer (Adapter pattern), simulation mode |
| Boundary | `Logger` | CSV persistence, Italian locale formatting |
| Boundary | `IoTAdapter` | MQTT broker connection, JSON telemetry |

### Cell State Machine

Each cell is modelled as a finite state machine with 4 states:
```
NORMAL → (P < P_min) → WARNING → (persists N cycles) → CRITICAL
  ↑                                                          |
  └──────────── recovery (P >= P_min) ──────────────────────┘
        
Any state → (manual button) → MANUAL_OFF → (manual button) → NORMAL
```

---

## Tech Stack

- **Language:** Python 3
- **GUI:** Tkinter (thread-safe via `root.after()`)
- **Concurrency:** `threading` module (Worker Thread + GUI Main Thread)
- **Telemetry:** MQTT (`paho-mqtt`)
- **Data export:** CSV with Italian locale support

---

## How to Run

1. Clone the repository:
```bash
   git clone https://github.com/eliadisarno/mfc-monitoring-system
```
2. Install dependencies:
```bash
   pip install paho-mqtt
```
3. Run:
```bash
   python main.py
```

> The system starts in **SIMULATION MODE** by default — no physical hardware required.

---

## University Course

Software Engineering & Human-Computer Interaction (9 CFU)
A.A. 2025/2026 — University of Naples Parthenope
