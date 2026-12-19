Multimodal Biometric Defense HUD

Desktop security monitor in Python and MySQL that validates live user behavior and blocks automated scripts or hijacked sessions.

Features

• Triple-Signal Verification: Tracks visual reaction speed, keystroke intervals, and cursor path curves.
• Real-Time Threat Rules: Flags responses under 100 ms, key bursts under 20 ms, straight-line cursor moves, and 3-sigma anomalies.
• Sliding MySQL History: Stores the newest 10 verified sessions per user and discards older or flagged entries.
• Attack Simulator: Built-in controls to demonstrate macro scripts, cursor bots, and session hijacks live.

Stack

• Python 3
• Tkinter GUI
• MySQL
• 3-Sigma Anomaly Detection

Setup

1. Clone this repository:
bash
git clone https://github.com
cd Multimodal-biometric-system-
Use code with caution.
2. Install dependencies:
bash
pip install -r requirements.txt
Use code with caution.
3. Start local MySQL on port 3306 and run the app:
bash
python main.py
