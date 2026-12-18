"""
================================================================================
CLASS 12 CS PROJECT: MULTIMODAL BIOMETRIC DEFENSE SYSTEM (MYSQL MANDATORY)
================================================================================
Front-End : Modern Cyber SOC HUD (Python Tkinter)
Back-End  : MySQL Database (mysql-connector-python) [MANDATORY - NO FALLBACK]
Features  : Visual Reaction Latency, Keystroke Dynamics, Mouse Trajectory Radar,
            FIFO 10-Slot Rolling Window, Inhuman Bot & Session Hijacking Threat Detection.
================================================================================
"""
import math, os, random, sys, time
from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk

if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    try: sys.stdout.reconfigure(encoding="utf-8")
    except Exception: pass

try:
    import mysql.connector
except ImportError:
    print("\n[CRITICAL ERROR] mysql-connector-python is required!")
    print("Please install it via terminal: pip install mysql-connector-python\n")
    sys.exit(1)

DEFAULT_DB = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "MySQLpassword",  # Set your local MySQL password or enter it in the connection popup
    "database": "biometric_reaction_db"
}

# ==============================================================================
# 1. MANDATORY MYSQL BACKEND MANAGER (FIFO 10-SLOT ROLLING BUFFER)
# ==============================================================================
class DatabaseManager:
    """Manages mandatory MySQL connectivity, database auto-creation, and 10-slot FIFO window."""
    def __init__(self, config=None):
        self.config = (config or DEFAULT_DB).copy()
        self.conn = None

    def connect(self, **kwargs):
        self.config.update({k: v for k, v in kwargs.items() if v is not None})
        # 1. Connect to MySQL server to verify credentials and ensure database exists
        srv = mysql.connector.connect(
            host=self.config["host"], port=int(self.config["port"]),
            user=self.config["user"], password=self.config["password"],
            autocommit=True
        )
        cur = srv.cursor()
        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{self.config['database']}`")
        cur.close()
        srv.close()

        # 2. Connect directly to target database
        self.conn = mysql.connector.connect(
            host=self.config["host"], port=int(self.config["port"]),
            user=self.config["user"], password=self.config["password"],
            database=self.config["database"], autocommit=True
        )
        self._init_table()
        return True

    def _init_table(self):
        cur = self.conn.cursor()
        cur.execute("""
        CREATE TABLE IF NOT EXISTS reaction_logs (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id VARCHAR(50) NOT NULL,
            reaction_time_ms FLOAT NOT NULL,
            keystroke_flight_ms FLOAT DEFAULT 0.0,
            mouse_curvature FLOAT DEFAULT 1.0,
            confidence_score FLOAT DEFAULT 100.0,
            recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)
        cur.close()

    def get_records(self, user_id):
        if not self.conn: return []
        cur = self.conn.cursor()
        cur.execute("""
            SELECT id, reaction_time_ms, keystroke_flight_ms, mouse_curvature, confidence_score, recorded_at 
            FROM reaction_logs WHERE user_id = %s ORDER BY id ASC
        """, (user_id,))
        rows = cur.fetchall()
        cur.close()
        return [{"id": r[0], "reaction_time_ms": float(r[1]), "keystroke_flight_ms": float(r[2] or 0),
                 "mouse_curvature": float(r[3] or 1.0), "confidence_score": float(r[4] or 100),
                 "recorded_at": str(r[5])} for r in rows]

    def append_record(self, user_id, reaction_ms, key_flight_ms=0.0, mouse_curv=1.2, conf=98.5):
        """Appends biometric reading with strict 10-slot FIFO window rotation in MySQL."""
        cur = self.conn.cursor()
        cur.execute("SELECT id FROM reaction_logs WHERE user_id = %s ORDER BY id ASC", (user_id,))
        ids = [r[0] for r in cur.fetchall()]
        purged = None

        # FIFO 10-slot enforcement: Delete oldest if at capacity
        if len(ids) >= 10:
            purged = ids[0]
            cur.execute("DELETE FROM reaction_logs WHERE id = %s", (purged,))

        cur.execute("""
            INSERT INTO reaction_logs (user_id, reaction_time_ms, keystroke_flight_ms, mouse_curvature, confidence_score) 
            VALUES (%s, %s, %s, %s, %s)
        """, (user_id, reaction_ms, key_flight_ms, mouse_curv, conf))
        self.conn.commit()
        cur.close()

        if purged:
            return True, f"FIFO Rotated: Deleted oldest ID #{purged}, appended {reaction_ms:.1f}ms. Total remains 10."
        return True, f"Appended record ({reaction_ms:.1f}ms). Current slots: {len(ids)+1}/10."

    def clear_user(self, user_id):
        cur = self.conn.cursor()
        cur.execute("DELETE FROM reaction_logs WHERE user_id = %s", (user_id,))
        self.conn.commit()
        cur.close()

# ==============================================================================
# 2. BIOMETRIC THREAT DETECTION ENGINE
# ==============================================================================
class BiometricSecurityEngine:
    BOT_REACTION_MS = 100.0   # Human biological minimum response limit
    BOT_KEY_FLIGHT_MS = 20.0  # Automated script/macro typing limit

    @staticmethod
    def get_stats(records):
        times = [r["reaction_time_ms"] for r in records]
        n = len(times)
        if not n: return {"count": 0, "mean": 0.0, "std": 0.0}
        mean = sum(times) / n
        std = math.sqrt(sum((x - mean) ** 2 for x in times) / (n - 1)) if n > 1 else 0.0
        return {"count": n, "mean": mean, "std": std}

    @classmethod
    def evaluate(cls, reaction_ms, key_flight_ms, mouse_curv, records):
        """Evaluates multimodal inputs. Flagged attacks are blocked and NEVER written to MySQL."""
        r, k, m = float(reaction_ms), float(key_flight_ms), float(mouse_curv)

        # Threat 1: Bot Reaction (<100 ms)
        if r < cls.BOT_REACTION_MS:
            return False, "BOT_REACTION", f"🚨 HACK DETECTED: Automated Bot Script!\nReaction {r:.1f}ms is below human physiological limit (100ms). Blocked!", 10.0

        # Threat 2: Keystroke Macro Injection (<20 ms)
        if 0 < k < cls.BOT_KEY_FLIGHT_MS:
            return False, "BOT_KEYSTROKE", f"🚨 HACK DETECTED: Automated Keystroke Macro!\nFlight time {k:.1f}ms exceeds human typing speed capability. Blocked!", 15.0

        # Threat 3: Robotic Linear Mouse (Curvature = 1.000)
        if 0.999 <= m <= 1.005:
            return False, "BOT_MOUSE", f"🚨 HACK DETECTED: Robotic Mouse Trajectory!\nCurvature {m:.3f} has zero biological tremor (straight line). Blocked!", 18.0

        # Threat 4: Session Hijacking (>3x baseline deviation or 3-Sigma)
        st = cls.get_stats(records)
        if st["count"] >= 2:
            dev = abs(r - st["mean"])
            limit = 3.0 * max(st["std"], 0.15 * st["mean"])
            if dev > limit or r > 3.0 * st["mean"] or r < st["mean"] / 3.0:
                return False, "SESSION_HIJACK", f"🚨 HACK DETECTED: Session Hijacking!\nInput {r:.1f}ms deviates by >3x from baseline {st['mean']:.1f}ms. Blocked!", 12.0

        return True, None, "✅ Biometrics Verified", min(99.4, 88.0 + random.uniform(5.0, 11.0))

# ==============================================================================
# 3. HIGH-TECH CYBER HUD GUI (MYSQL MANDATORY)
# ==============================================================================
class BiometricHUDApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SOC Terminal: Multimodal Behavioral Biometric Defense [MySQL Backend]")
        self.geometry("1180x760")
        self.configure(bg="#070b13")
        self.db = DatabaseManager()
        self.sec = BiometricSecurityEngine()

        # State Variables
        self.stim_state, self.stim_time, self.timer_job = "IDLE", 0.0, None
        self.curr_r, self.curr_k, self.curr_m = 245.0, 115.0, 1.28
        self.last_key_t, self.key_flights, self.mouse_pts, self.trail_pts = None, [], [], []

        self._init_theme()
        self._build_ui()

        # Enforce Mandatory MySQL Connection
        if not self._try_auto_connect():
            self.withdraw()  # Hide main window until MySQL is connected
            self.open_mandatory_mysql_dialog()

        if self.db.conn:
            self.deiconify()
            self.refresh_table()

    def _init_theme(self):
        st = ttk.Style(self)
        st.theme_use("clam")
        st.configure("Treeview", background="#0d1527", foreground="#e2e8f0", fieldbackground="#0d1527", rowheight=24, font=("Consolas", 9))
        st.configure("Treeview.Heading", background="#1e293b", foreground="#38bdf8", font=("Segoe UI", 9, "bold"))
        st.configure("TNotebook", background="#070b13", borderwidth=0)
        st.configure("TNotebook.Tab", background="#0f172a", foreground="#94a3b8", padding=[12, 5], font=("Segoe UI", 9, "bold"))
        st.map("TNotebook.Tab", background=[("selected", "#1e293b")], foreground=[("selected", "#38bdf8")])

    def _build_ui(self):
        # Header
        top = tk.Frame(self, bg="#0d1527", padx=16, pady=8)
        top.pack(fill=tk.X)
        tk.Label(top, text="⚡ MULTIMODAL BEHAVIORAL BIOMETRIC DEFENSE SYSTEM", font=("Segoe UI", 13, "bold"), fg="#38bdf8", bg="#0d1527").pack(side=tk.LEFT)
        tk.Label(top, text="[Backend: MySQL Mandatory]", font=("Segoe UI", 8, "italic"), fg="#10b981", bg="#0d1527").pack(side=tk.LEFT, padx=10)
        tk.Button(top, text="⚙️ MySQL Config", font=("Segoe UI", 8, "bold"), bg="#1e293b", fg="#38bdf8", relief=tk.FLAT, cursor="hand2", padx=8, pady=3, command=self.open_mandatory_mysql_dialog).pack(side=tk.RIGHT, padx=3)
        tk.Button(top, text="🧪 Run Self-Tests", font=("Segoe UI", 8, "bold"), bg="#0f766e", fg="#5eead4", relief=tk.FLAT, cursor="hand2", padx=8, pady=3, command=lambda: [run_self_tests(self.db), self.refresh_table()]).pack(side=tk.RIGHT, padx=3)

        # Body
        body = tk.Frame(self, bg="#070b13", padx=10, pady=8)
        body.pack(fill=tk.BOTH, expand=True)
        left = tk.Frame(body, bg="#070b13", width=580); left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))
        right = tk.Frame(body, bg="#070b13", width=580); right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(6, 0))

        # LEFT: User profile + Modalities Notebook + Attack Simulator
        u_bar = tk.Frame(left, bg="#0f172a", padx=10, pady=6, highlightbackground="#1e293b", highlightthickness=1)
        u_bar.pack(fill=tk.X, pady=(0, 6))
        tk.Label(u_bar, text="PROFILE:", font=("Segoe UI", 8, "bold"), fg="#94a3b8", bg="#0f172a").pack(side=tk.LEFT)
        self.u_ent = tk.Entry(u_bar, font=("Segoe UI", 9, "bold"), bg="#070b13", fg="#38bdf8", bd=1, relief=tk.FLAT, width=14)
        self.u_ent.insert(0, "Student_01"); self.u_ent.pack(side=tk.LEFT, padx=6)
        tk.Button(u_bar, text="Switch", font=("Segoe UI", 8), bg="#0284c7", fg="#fff", relief=tk.FLAT, padx=6, command=self.refresh_table).pack(side=tk.LEFT)
        tk.Button(u_bar, text="Reset Data", font=("Segoe UI", 8), bg="#dc2626", fg="#fff", relief=tk.FLAT, padx=6, command=self.reset_user).pack(side=tk.RIGHT)

        nb = ttk.Notebook(left); nb.pack(fill=tk.BOTH, expand=True, pady=(0, 6))
        t1, t2, t3 = [tk.Frame(nb, bg="#0d1527", padx=8, pady=8) for _ in range(3)]
        nb.add(t1, text=" 🎯 1. Visual Reaction "); nb.add(t2, text=" ⌨️ 2. Keystroke Dynamics "); nb.add(t3, text=" 🖱️ 3. Mouse Trajectory ")

        # 1. Reaction Tab
        tk.Label(t1, text="CLICK TO ARM. WHEN NEON GREEN APPEARS, CLICK FAST!", font=("Segoe UI", 8, "bold"), fg="#94a3b8", bg="#0d1527").pack(pady=(0, 4))
        self.stim_box = tk.Label(t1, text="CLICK HERE TO START TEST\n(Wait for Green, then Click!)", font=("Segoe UI", 12, "bold"), bg="#1e3a8a", fg="#fff", relief=tk.RAISED, bd=2, cursor="hand2", height=5)
        self.stim_box.pack(fill=tk.BOTH, expand=True, pady=4); self.stim_box.bind("<Button-1>", self.on_stim_click)
        self.stim_lbl = tk.Label(t1, text="Latest Latency: 245.0 ms", font=("Consolas", 9, "bold"), fg="#38bdf8", bg="#0d1527"); self.stim_lbl.pack()

        # 2. Keystroke Tab
        tk.Label(t2, text="Type verification passphrase to measure flight rhythm:", font=("Segoe UI", 8, "bold"), fg="#94a3b8", bg="#0d1527").pack(pady=(0, 4))
        tk.Label(t2, text="Target: security.verify.biometrics", font=("Consolas", 9, "bold"), fg="#00f0ff", bg="#0d1527").pack(anchor="w")
        self.k_ent = tk.Entry(t2, font=("Consolas", 10), bg="#070b13", fg="#f8fafc", bd=2, relief=tk.FLAT); self.k_ent.pack(fill=tk.X, pady=4)
        self.k_ent.bind("<KeyPress>", self.on_key)
        self.k_canv = tk.Canvas(t2, height=45, bg="#070b13", highlightbackground="#1e293b", highlightthickness=1); self.k_canv.pack(fill=tk.X, pady=4)
        self.k_lbl = tk.Label(t2, text="Flight: 115.0 ms | Rhythm: Normal Human", font=("Consolas", 9), fg="#38bdf8", bg="#0d1527"); self.k_lbl.pack()

        # 3. Mouse Tab
        tk.Label(t3, text="Move cursor across canvas to capture biological curvature & tremors:", font=("Segoe UI", 8, "bold"), fg="#94a3b8", bg="#0d1527").pack(pady=(0, 2))
        self.m_canv = tk.Canvas(t3, bg="#040711", height=110, highlightbackground="#1e293b", highlightthickness=1); self.m_canv.pack(fill=tk.BOTH, expand=True, pady=4)
        self.m_canv.bind("<Motion>", self.on_mouse)
        self.m_canv.create_text(40, 20, text="START (A)", fill="#38bdf8", font=("Segoe UI", 7, "bold"))
        self.m_canv.create_text(350, 20, text="TARGET (B)", fill="#10b981", font=("Segoe UI", 7, "bold"))
        self.m_lbl = tk.Label(t3, text="Curvature: 1.280 (Natural Arc) | Tremors: Biological", font=("Consolas", 9), fg="#38bdf8", bg="#0d1527"); self.m_lbl.pack()

        # Simulator Panel
        sim = tk.LabelFrame(left, text=" 🛡️ Examiner Attack Simulator ", font=("Segoe UI", 8, "bold"), fg="#38bdf8", bg="#0f172a", padx=8, pady=6)
        sim.pack(fill=tk.X)
        b_row = tk.Frame(sim, bg="#0f172a"); b_row.pack(fill=tk.X)
        presets = [("⚡ Bot React (42ms)", 42.0, 110.0, 1.35, "#7f1d1d", "#fecaca"),
                   ("🤖 Key Macro (8ms)", 240.0, 8.0, 1.30, "#831843", "#fbcfe8"),
                   ("📐 Linear Mouse (1.0)", 250.0, 115.0, 1.000, "#78350f", "#fef3c7"),
                   ("🚨 Hijack (980ms)", 980.0, 130.0, 1.45, "#7c2d12", "#ffedd5"),
                   ("✅ Genuine (240ms)", 240.0, 115.0, 1.32, "#065f46", "#a7f3d0")]
        for title, r, k, m, bg_c, fg_c in presets:
            tk.Button(b_row, text=title, font=("Segoe UI", 7, "bold"), bg=bg_c, fg=fg_c, relief=tk.FLAT, cursor="hand2", padx=4, pady=2,
                      command=lambda r=r, k=k, m=m: self.evaluate_input(r, k, m)).pack(side=tk.LEFT, padx=2)

        # RIGHT: Metrics + FIFO Table + Audit Log
        m_frame = tk.LabelFrame(right, text=" 📊 Biometric Baseline & Threat Analytics ", font=("Segoe UI", 8, "bold"), fg="#38bdf8", bg="#0f172a", padx=8, pady=6)
        m_frame.pack(fill=tk.X, pady=(0, 6))
        grid = tk.Frame(m_frame, bg="#0f172a"); grid.pack(fill=tk.X)
        self.hud_slots = self._make_hud(grid, "Buffer (Max 10)", "0 / 10", 0)
        self.hud_mean = self._make_hud(grid, "Mean (μ)", "-- ms", 1)
        self.hud_std = self._make_hud(grid, "Std Dev (σ)", "-- ms", 2)
        self.hud_conf = self._make_hud(grid, "Confidence", "100%", 3)
        self.badge = tk.Label(m_frame, text="SECURITY: ACTIVE ZERO-TRUST MONITORING", font=("Segoe UI", 8, "bold"), bg="#1e293b", fg="#38bdf8", pady=3)
        self.badge.pack(fill=tk.X, pady=(6, 0))

        # FIFO 10-Slot Table
        t_frame = tk.LabelFrame(right, text=" 🗄️ MySQL Database Records (FIFO Window: Max 10) ", font=("Segoe UI", 8, "bold"), fg="#38bdf8", bg="#0f172a", padx=4, pady=4)
        t_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 6))
        self.tree = ttk.Treeview(t_frame, columns=("s", "id", "r", "k", "m", "c"), show="headings", height=5)
        for c, h, w in [("s", "Slot", 40), ("id", "MySQL ID", 65), ("r", "Reaction", 85), ("k", "Key Flight", 85), ("m", "Curvature", 80), ("c", "Confidence", 85)]:
            self.tree.heading(c, text=h); self.tree.column(c, width=w, anchor="center")
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb = ttk.Scrollbar(t_frame, command=self.tree.yview); sb.pack(side=tk.RIGHT, fill=tk.Y); self.tree.config(yscrollcommand=sb.set)

        # Audit Log
        l_frame = tk.LabelFrame(right, text=" 📜 Security & Transaction Log ", font=("Segoe UI", 8, "bold"), fg="#38bdf8", bg="#0f172a", padx=4, pady=4)
        l_frame.pack(fill=tk.BOTH, expand=True)
        self.log_txt = tk.Text(l_frame, height=4, font=("Consolas", 8), bg="#040711", fg="#a5f3fc", relief=tk.FLAT, wrap=tk.WORD)
        self.log_txt.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.status = tk.Label(self, text="Backend Status: Connecting...", font=("Consolas", 8), fg="#94a3b8", bg="#040711", anchor="w", padx=12, pady=2)
        self.status.pack(fill=tk.X, side=tk.BOTTOM)

    def _make_hud(self, parent, title, val, col):
        b = tk.Frame(parent, bg="#070b13", padx=4, pady=3, relief=tk.SOLID, bd=1)
        b.grid(row=0, column=col, sticky="nsew", padx=2); parent.grid_columnconfigure(col, weight=1)
        tk.Label(b, text=title, font=("Segoe UI", 7), fg="#94a3b8", bg="#070b13").pack()
        lbl = tk.Label(b, text=val, font=("Consolas", 9, "bold"), fg="#00f0ff", bg="#070b13"); lbl.pack()
        return lbl

    def log(self, tag, msg):
        self.log_txt.insert(tk.END, f"[{datetime.now().strftime('%H:%M:%S')}] [{tag}] {msg}\n")
        self.log_txt.see(tk.END)

    def _try_auto_connect(self):
        try:
            self.db.connect()
            self.status.config(text=f"🟢 MySQL Online: {self.db.config['database']}@{self.db.config['host']}", fg="#4ade80")
            self.log("DB_INIT", f"Connected to MySQL database '{self.db.config['database']}' successfully.")
            return True
        except Exception:
            return False

    def open_mandatory_mysql_dialog(self):
        """Mandatory connection popup. The application cannot proceed without MySQL."""
        d = tk.Toplevel(self)
        d.title("MySQL Connection Required")
        d.geometry("380x320")
        d.configure(bg="#0f172a")
        d.protocol("WM_DELETE_WINDOW", lambda: sys.exit(0))
        d.transient(self)
        d.grab_set()

        tk.Label(d, text="⚠️ MySQL Connection Required", font=("Segoe UI", 11, "bold"), fg="#ef4444", bg="#0f172a").pack(pady=(12, 4))
        tk.Label(d, text="MySQL backend is mandatory for this project.\nPlease verify host and password to connect:",
                 font=("Segoe UI", 8), fg="#94a3b8", bg="#0f172a").pack(pady=(0, 10))

        f = tk.Frame(d, bg="#0f172a", padx=20)
        f.pack(fill=tk.BOTH, expand=True)

        items = [("Host:", "host", self.db.config["host"]),
                 ("Port:", "port", str(self.db.config["port"])),
                 ("User:", "user", self.db.config["user"]),
                 ("Password:", "password", self.db.config["password"]),
                 ("Database:", "database", self.db.config["database"])]

        ents = {}
        for idx, (label, key, val) in enumerate(items):
            tk.Label(f, text=label, font=("Segoe UI", 8, "bold"), fg="#94a3b8", bg="#0f172a").grid(row=idx, column=0, sticky="w", pady=3)
            e = tk.Entry(f, font=("Segoe UI", 9), bg="#070b13", fg="#fff", bd=1, relief=tk.FLAT, width=22)
            if key == "password": e.config(show="*")
            e.insert(0, val); e.grid(row=idx, column=1, sticky="e", pady=3); ents[key] = e

        def attempt_connect():
            try:
                self.db.connect(**{k: ents[k].get().strip() for k in ents})
                self.status.config(text=f"🟢 MySQL Online: {self.db.config['database']}@{self.db.config['host']}", fg="#4ade80")
                self.log("DB_INIT", f"Connected to MySQL database '{self.db.config['database']}' successfully.")
                d.destroy()
                self.deiconify()
                self.refresh_table()
            except Exception as ex:
                messagebox.showerror("MySQL Connection Failed", f"Could not connect to MySQL:\n{str(ex)}\n\nPlease ensure MySQL is running and password is correct.")

        btn_row = tk.Frame(d, bg="#0f172a")
        btn_row.pack(pady=12)
        tk.Button(btn_row, text="Connect to MySQL", font=("Segoe UI", 9, "bold"), bg="#0284c7", fg="#fff", relief=tk.FLAT, cursor="hand2", padx=10, pady=4, command=attempt_connect).pack(side=tk.LEFT, padx=6)
        tk.Button(btn_row, text="Exit Application", font=("Segoe UI", 9), bg="#dc2626", fg="#fff", relief=tk.FLAT, cursor="hand2", padx=10, pady=4, command=lambda: sys.exit(0)).pack(side=tk.LEFT, padx=6)

    def refresh_table(self):
        u = self.u_ent.get().strip() or "Student_01"
        recs = self.db.get_records(u)
        self.tree.delete(*self.tree.get_children())
        for i, r in enumerate(recs, 1):
            self.tree.insert("", tk.END, values=(f"#{i}", r["id"], f"{r['reaction_time_ms']:.1f}ms", f"{r['keystroke_flight_ms']:.1f}ms", f"{r['mouse_curvature']:.3f}", f"{r['confidence_score']:.1f}%"))
        st = self.sec.get_stats(recs)
        self.hud_slots.config(text=f"{st['count']} / 10")
        self.hud_mean.config(text=f"{st['mean']:.1f} ms" if st["count"] else "-- ms")
        self.hud_std.config(text=f"{st['std']:.1f} ms" if st["count"] else "-- ms")
        return recs

    def reset_user(self):
        u = self.u_ent.get().strip()
        if messagebox.askyesno("Reset", f"Clear MySQL records for '{u}'?"):
            self.db.clear_user(u); self.refresh_table()
            self.badge.config(text="SECURITY: RECORDS CLEARED", bg="#1e293b", fg="#94a3b8")

    # Reaction test handlers
    def on_stim_click(self, e):
        if self.stim_state in ("IDLE", "FINISHED"):
            self.stim_state = "WAITING"
            self.stim_box.config(text="WAIT FOR GREEN...\nDO NOT CLICK!", bg="#991b1b")
            self.timer_job = self.after(random.randint(1500, 3600), self._trigger_green)
        elif self.stim_state == "WAITING":
            if self.timer_job: self.after_cancel(self.timer_job)
            self.stim_state = "FINISHED"
            self.stim_box.config(text="TOO EARLY!\n(Click to Retry)", bg="#854d0e")
        elif self.stim_state == "READY":
            lat = (time.perf_counter() - self.stim_time) * 1000.0
            self.stim_state = "FINISHED"
            self.stim_box.config(text=f"REACTION: {lat:.1f} ms\n(Click to test again)", bg="#0369a1")
            self.curr_r = lat
            self.stim_lbl.config(text=f"Measured: {lat:.1f} ms", fg="#4ade80")
            self.evaluate_input(lat, self.curr_k, self.curr_m)

    def _trigger_green(self):
        self.stim_state, self.stim_time = "READY", time.perf_counter()
        self.stim_box.config(text="CLICK NOW! CLICK NOW!", bg="#15803d")

    # Keystroke dynamics handlers
    def on_key(self, e):
        t = time.perf_counter()
        if self.last_key_t:
            flight = (t - self.last_key_t) * 1000.0
            if flight < 1500:
                self.key_flights.append(flight)
                if len(self.key_flights) > 8: self.key_flights.pop(0)
                avg_f = sum(self.key_flights) / len(self.key_flights)
                self.curr_k = avg_f
                self.k_lbl.config(text=f"Flight: {flight:.1f}ms | Avg: {avg_f:.1f}ms", fg="#4ade80" if avg_f >= 20 else "#ef4444")
                self._draw_key_bars()
        self.last_key_t = t

    def _draw_key_bars(self):
        self.k_canv.delete("all")
        w, h = self.k_canv.winfo_width() or 300, 45
        bw = max(8, (w - 20) // 8)
        for i, val in enumerate(self.key_flights[-8:]):
            bh = min(h - 8, int((val / 250.0) * (h - 8)))
            self.k_canv.create_rectangle(10 + i * (bw + 3), h - bh, 10 + i * (bw + 3) + bw, h, fill="#ef4444" if val < 20 else "#00f0ff", outline="")

    # Mouse tracking handlers
    def on_mouse(self, e):
        self.mouse_pts.append((e.x, e.y))
        if len(self.mouse_pts) > 20: self.mouse_pts.pop(0)
        p = self.m_canv.create_oval(e.x-2, e.y-2, e.x+2, e.y+2, fill="#00f0ff", outline="")
        self.trail_pts.append(p)
        if len(self.trail_pts) > 25: self.m_canv.delete(self.trail_pts.pop(0))
        if len(self.mouse_pts) >= 8:
            path = sum(math.hypot(self.mouse_pts[i+1][0]-self.mouse_pts[i][0], self.mouse_pts[i+1][1]-self.mouse_pts[i][1]) for i in range(len(self.mouse_pts)-1))
            disp = math.hypot(self.mouse_pts[-1][0]-self.mouse_pts[0][0], self.mouse_pts[-1][1]-self.mouse_pts[0][1])
            if disp > 25:
                crv = path / disp
                self.curr_m = crv
                is_bot = 0.999 <= crv <= 1.005
                self.m_lbl.config(text=f"Curvature: {crv:.3f} ({'LINEAR BOT' if is_bot else 'NATURAL ARC'})", fg="#ef4444" if is_bot else "#10b981")

    # Evaluation & commit pipeline
    def evaluate_input(self, reaction_ms, key_ms, mouse_crv):
        u = self.u_ent.get().strip() or "Student_01"
        ok, threat, msg, conf = self.sec.evaluate(reaction_ms, key_ms, mouse_crv, self.db.get_records(u))
        self.hud_conf.config(text=f"{conf:.1f}%")
        if not ok:
            cols = {"BOT_REACTION": ("#991b1b", "ALERT: BOT REACTION DETECTED"),
                    "BOT_KEYSTROKE": ("#9d174d", "ALERT: KEYSTROKE MACRO DETECTED"),
                    "BOT_MOUSE": ("#92400e", "ALERT: LINEAR MOUSE BOT DETECTED"),
                    "SESSION_HIJACK": ("#c2410c", "ALERT: SESSION HIJACKING DETECTED")}
            bg_c, text = cols.get(threat, ("#991b1b", "ALERT: THREAT DETECTED"))
            self.badge.config(text=f"🚨 {text}!", bg=bg_c, fg="#fff")
            self.log("BLOCKED", f"Attack: [{threat}] ({reaction_ms:.1f}ms, {key_ms:.1f}ms, {mouse_crv:.3f}) REJECTED.")
            messagebox.showwarning("Security Alert", msg)
            return

        ok_db, s_msg = self.db.append_record(u, reaction_ms, key_ms, mouse_crv, conf)
        if ok_db:
            self.badge.config(text="✅ AUTHENTICATED: Human Biometrics Verified", bg="#15803d", fg="#fff")
            self.log("DB_FIFO", s_msg)
            self.refresh_table()

# ==============================================================================
# 4. CLI & SELF-VERIFICATION SUITE (MYSQL MANDATORY)
# ==============================================================================
def run_self_tests(db_instance=None):
    print("\n" + "="*65 + "\nRUNNING MULTIMODAL BIOMETRIC & FIFO VERIFICATION SUITE [MYSQL]\n" + "="*65)
    db = db_instance or DatabaseManager()
    if not db.conn:
        try:
            db.connect()
        except Exception as e:
            print(f"[FATAL] MySQL connection required for self-tests: {e}")
            return False

    sec, u = BiometricSecurityEngine(), "Examiner_MySQL_Test"
    db.clear_user(u)

    # 1. Reaction bot (<100ms)
    ok, t, _, _ = sec.evaluate(42.0, 110.0, 1.35, [])
    assert not ok and t == "BOT_REACTION", "Failed Reaction Bot!"
    print("  [1] PASS: 42.0 ms blocked as Bot Reaction (Physiological limit).")

    # 2. Keystroke macro (<20ms)
    ok, t, _, _ = sec.evaluate(240.0, 8.0, 1.30, [])
    assert not ok and t == "BOT_KEYSTROKE", "Failed Keystroke Bot!"
    print("  [2] PASS: 8.0 ms keystroke flight time blocked as Macro.")

    # 3. Linear mouse bot (1.000)
    ok, t, _, _ = sec.evaluate(240.0, 115.0, 1.000, [])
    assert not ok and t == "BOT_MOUSE", "Failed Mouse Bot!"
    print("  [3] PASS: Linear straight-line mouse movement blocked.")

    # 4. Storing 10 genuine inputs in MySQL
    for i in range(1, 11): db.append_record(u, 230.0 + i * 2, 110.0, 1.32, 95.0)
    r10 = db.get_records(u)
    assert len(r10) == 10, "Failed to store 10 records in MySQL!"
    print(f"  [4] PASS: Exactly 10 records stored in MySQL (Oldest ID #{r10[0]['id']}).")

    # 5. FIFO 11th input rotation in MySQL
    old_id = r10[0]["id"]
    db.append_record(u, 260.0, 115.0, 1.30, 96.0)
    r11 = db.get_records(u)
    assert len(r11) == 10 and r11[0]["id"] != old_id, "MySQL FIFO Rotation Failed!"
    print(f"  [5] PASS: MySQL FIFO Rotated (Oldest #{old_id} purged; count preserved at 10).")

    # 6. Session hijacking (>3x deviation)
    ok, t, _, _ = sec.evaluate(950.0, 120.0, 1.35, r11)
    assert not ok and t == "SESSION_HIJACK", "Failed Session Hijacking!"
    print("  [6] PASS: 950.0 ms blocked as Session Hijacking.")
    print("="*65 + "\nALL 6 VERIFICATION TESTS PASSED IN MYSQL BACKEND!\n" + "="*65 + "\n")
    return True

def run_cli_mode():
    db, sec, u = DatabaseManager(), BiometricSecurityEngine(), "CLI_User"
    try:
        db.connect()
        print(f"[STATUS] Connected to MySQL database '{db.config['database']}'")
    except Exception as e:
        print(f"[FATAL] MySQL is required: {e}")
        p = input("Enter MySQL root password: ").strip()
        db.connect(password=p)

    while True:
        print(f"\nProfile: [{u}] | 1.Inject Reading  2.View MySQL Records  3.Self-Tests  4.GUI  5.Exit")
        c = input("Choice (1-5): ").strip()
        if c == "1":
            try:
                r, k, m = float(input("Reaction (ms): ")), float(input("Flight (ms): ")), float(input("Curvature: "))
                ok, t, msg, conf = sec.evaluate(r, k, m, db.get_records(u))
                if not ok: print(f"\n{msg}")
                else: _, m_s = db.append_record(u, r, k, m, conf); print(f"\n[OK] {m_s}")
            except Exception as ex: print(f"Error: {ex}")
        elif c == "2":
            for idx, r in enumerate(db.get_records(u), 1):
                print(f"#{idx} MySQL_ID:{r['id']} React:{r['reaction_time_ms']:.1f}ms Flight:{r['keystroke_flight_ms']:.1f}ms Curv:{r['mouse_curvature']:.3f} Conf:{r['confidence_score']:.1f}%")
        elif c == "3": run_self_tests(db)
        elif c == "4": BiometricHUDApp().mainloop()
        elif c == "5": break

def main():
    if "--test" in sys.argv: run_self_tests()
    elif "--cli" in sys.argv: run_cli_mode()
    else: BiometricHUDApp().mainloop()

if __name__ == "__main__":
    main()
