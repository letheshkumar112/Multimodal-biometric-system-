# Multimodal-biometric-system-
# 🛡️ Multimodal Behavioral Biometric Defense System

A real-time **Security Operations Center (SOC) HUD** built in Python (`Tkinter`) backed by **MySQL** that continuously authenticates users through behavioral biometrics and blocks automated bots or session hijacking attempts before they reach the database.

---

## 🚀 Key Features

- **Three Behavioral Biometric Modalities:**
  1. **Visual Reaction Latency:** Measures human visual-motor response speed in milliseconds.
  2. **Keystroke Dynamics:** Tracks inter-key flight time rhythm while typing a verification passphrase.
  3. **Mouse Trajectory Radar:** Analyzes cursor path curvature and natural biological hand tremors.
- **Zero-Trust Threat Detection Engine:**
  - **Bot Reaction Shield:** Blocks sub-human responses (`< 100 ms`).
  - **Keystroke Macro Guard:** Blocks automated script typing (`< 20 ms` flight time).
  - **Linear Trajectory Filter:** Detects robotic straight-line cursor movements (`curvature ≈ 1.000`).
  - **3-Sigma Session Hijack Detection:** Flags inputs deviating by `> 3σ` (or `3x`) from the user's rolling baseline.
- **10-Slot FIFO Rolling Window (MySQL):** Automatically maintains a sliding 10-record behavioral baseline per user (`InnoDB`), purging the oldest verified entry when full while rejecting all flagged attacks.
- **Examiner Attack Simulator & Self-Test Suite:** Built-in SOC test triggers to simulate bot scripts, keystroke macros, linear mouse bots, and session hijacking in real time.

---

## 🛠️ Tech Stack

- **Language:** Python 3.x
- **GUI Framework:** Tkinter (`ttk` Cyber SOC Dark HUD)
- **Database:** MySQL (`mysql-connector-python`)
- **Detection Logic:** Statistical 3-Sigma (μ ± 3σ) & Behavioral Thresholding

---

## ⚙️ Installation & Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com
   cd multimodal-biometric-defense
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Ensure MySQL Server is running locally**
   - Default connection settings: `host="localhost"`, `port=3306`, `user="root"`, `database="biometric_reaction_db"`.
   - The database and `reaction_logs` table are created automatically upon connection.

4. **Run the application**
   ```bash
   python main.py
   ```
   *(Enter your local MySQL password in the startup connection popup if prompted.)*

---

## 🧠 Detection Pipeline Architecture

```text
[User Input: Reaction + Keystroke + Mouse]
                   │
                   ▼
   ┌───────────────────────────────┐
   │  Biometric Security Engine    │
   │  • Reaction >= 100ms          │
   │  • Key Flight >= 20ms         │
   │  • Curvature != 1.000         │
   │  • Within 3σ of User Baseline │
   └───────────────────────────────┘
          │                 │
     [FLAGGED]          [VERIFIED]
          │                 │
          ▼                 ▼
  Blocked & Logged   FIFO 10-Slot MySQL
   (Never Stored)     Baseline Updated
```
