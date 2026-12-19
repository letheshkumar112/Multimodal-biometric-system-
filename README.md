🛡 Behavioral Biometric Security Monitor

A real-time desktop defense dashboard built with Python and MySQL that checks user input patterns continuously and stops bots or hijacked sessions before invalid records reach storage.

🚀 Core Capabilities

• Multi-Signal Behavioral Checks: Evaluates visual reaction timing, typing cadence between keystrokes, and cursor movement curves.
• Automated Bot Filtering: Rejects unnaturally fast responses (under 100 ms), scripted key bursts (under 20 ms), straight-line cursor paths, and readings outside a 3-sigma user baseline.
• Rolling User Baseline: Keeps the latest 10 verified sessions per user in MySQL and drops older entries automatically while keeping rejected attempts out.
• Built-In Attack Testing: Includes test controls to trigger simulated macro scripts, linear cursor bots, and session anomalies during live demos.

🛠 Built With

• Python 3
• Tkinter Desktop Interface
• MySQL Database
• 3-Sigma Statistical Thresholding

⚙ Quick Setup

1. Download the projectbash
git clone https://github.com
cd Multimodal-biometric-system-
Use code with caution.
2. Install packagesbash
pip install -r requirements.txt
Use code with caution.
3. Start MySQL locally
	• Ensure MySQL is running on port 3306 (the app creates its schema and log table on first launch).
4. Launch the dashboardbash
python main.py
Use code with caution.

🧠 Verification Flow

