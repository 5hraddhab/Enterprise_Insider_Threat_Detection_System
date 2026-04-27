from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from PIL import Image, ImageTk

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.auth.user_store import AuthenticatedUser
from app.backend import InsiderThreatBackend
from app.config import settings


LOGIN_BACKGROUND_PATH = Path(__file__).resolve().parent / "assets" / "login_background.jpg"

COLORS = {
    "bg": "#eef6f8",
    "bg_soft": "#f8fbfc",
    "panel": "#ffffff",
    "panel_alt": "#e8f4f7",
    "panel_glow": "#d8edf2",
    "border": "#c9dde4",
    "heading": "#0f172a",
    "text": "#243447",
    "muted": "#64748b",
    "accent": "#0891b2",
    "accent_dark": "#0e7490",
    "purple": "#7c3aed",
    "low": "#16a34a",
    "medium": "#ca8a04",
    "high": "#ea580c",
    "critical": "#dc2626",
    "critical_soft": "#fee2e2",
    "high_soft": "#ffedd5",
    "medium_soft": "#fef3c7",
    "low_soft": "#dcfce7",
}

RISK_COLORS = {
    "Low": COLORS["low"],
    "Medium": COLORS["medium"],
    "High": COLORS["high"],
    "Critical": COLORS["critical"],
}


class InsiderThreatTkApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(settings.app_title)
        self.geometry("1440x900")
        self.minsize(1180, 760)
        try:
            self.state("zoomed")
        except tk.TclError:
            pass
        self.configure(bg=COLORS["bg"])
        self.backend = InsiderThreatBackend()
        self.current_user: AuthenticatedUser | None = None
        self.frame: pd.DataFrame | None = None
        self.data_path: Path | None = None
        self.login_background_photo: ImageTk.PhotoImage | None = None
        self.active_page = "Overview"
        self.default_data_path = self._resolve_path(settings.sample_data_path)
        self.upload_status_var = tk.StringVar(value="Waiting for dataset upload")
        self._setup_styles()
        self._show_login()

    def _setup_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Treeview", background=COLORS["panel"], fieldbackground=COLORS["panel"], foreground=COLORS["text"], rowheight=30, borderwidth=0)
        style.configure("Treeview.Heading", background=COLORS["panel_alt"], foreground=COLORS["heading"], font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", COLORS["accent"])], foreground=[("selected", "#ffffff")])
        style.configure("TCombobox", fieldbackground=COLORS["panel"], background=COLORS["panel"], foreground=COLORS["text"])

    def _clear(self) -> None:
        for child in self.winfo_children():
            child.destroy()

    def _show_login(self) -> None:
        self._clear()
        shell = tk.Frame(self, bg="#06111f")
        shell.pack(fill="both", expand=True)

        left = tk.Frame(shell, bg="#f8fbfc", width=610)
        left.pack(side="left", fill="both")
        left.pack_propagate(False)
        right = tk.Frame(shell, bg="#06111f")
        right.pack(side="right", fill="both", expand=True)

        brand = tk.Frame(left, bg="#f8fbfc")
        brand.pack(fill="both", expand=True, padx=64, pady=58)

        top = tk.Frame(brand, bg="#f8fbfc")
        top.pack(fill="x")
        tk.Label(top, text=settings.organization_name.upper(), fg=COLORS["accent"], bg="#f8fbfc", font=("Segoe UI", 12, "bold")).pack(side="left")
        tk.Label(top, text=settings.app_version, fg=COLORS["muted"], bg="#f8fbfc", font=("Segoe UI", 10, "bold")).pack(side="right")

        tk.Label(
            brand,
            text="Enterprise Insider\nThreat Detection",
            fg=COLORS["heading"],
            bg="#f8fbfc",
            justify="left",
            font=("Segoe UI", 32, "bold"),
        ).pack(anchor="w", pady=(72, 8))
        tk.Label(
            brand,
            text="System",
            fg=COLORS["accent"],
            bg="#f8fbfc",
            font=("Segoe UI", 32, "bold"),
        ).pack(anchor="w")
        tk.Label(
            brand,
            text=settings.dashboard_subtitle,
            fg=COLORS["muted"],
            bg="#f8fbfc",
            justify="left",
            wraplength=410,
            font=("Segoe UI", 13),
        ).pack(anchor="w", pady=(22, 52))

        for index, text in enumerate(settings.login_features):
            row = tk.Frame(brand, bg="#f8fbfc")
            row.pack(anchor="w", fill="x", pady=10)
            tk.Label(row, text="*", fg=COLORS["accent"], bg="#f8fbfc", font=("Segoe UI", 14, "bold")).pack(side="left")
            tk.Label(row, text=text, fg=COLORS["heading"], bg="#f8fbfc", font=("Segoe UI", 12, "bold")).pack(side="left", padx=(14, 0))

        tk.Label(
            brand,
            text="SOC-ready behavioral analytics, anomaly scoring, alert triage, and evidence reporting.",
            fg=COLORS["muted"],
            bg="#f8fbfc",
            justify="left",
            wraplength=410,
            font=("Segoe UI", 10),
        ).pack(side="bottom", anchor="w")

        hero_canvas = tk.Canvas(right, bg="#06111f", highlightthickness=0)
        hero_canvas.pack(fill="both", expand=True)

        card = tk.Frame(hero_canvas, bg=COLORS["panel"], highlightbackground="#d7e4eb", highlightthickness=1)
        card_window = hero_canvas.create_window(0, 0, window=card, width=470, height=430)

        def layout_login_panel(event) -> None:
            self._draw_login_background(hero_canvas, event.width, event.height)
            hero_canvas.coords(card_window, max(285, int(event.width * 0.43)), max(300, int(event.height * 0.50)))

        hero_canvas.bind("<Configure>", layout_login_panel)
        tk.Label(card, text=f"{settings.analyst_role_label} Login", fg=COLORS["heading"], bg=COLORS["panel"], font=("Segoe UI", 24, "bold")).pack(anchor="w", padx=34, pady=(34, 4))
        tk.Label(card, text=f"{settings.organization_name} workstation access", fg=COLORS["muted"], bg=COLORS["panel"], font=("Segoe UI", 11)).pack(anchor="w", padx=34, pady=(0, 24))

        self.username_var = tk.StringVar(value=settings.admin_username if settings.app_env == "development" else "")
        self.password_var = tk.StringVar(value=settings.admin_password if settings.app_env == "development" else "")
        self._entry(card, "Username", self.username_var)
        self._entry(card, "Password", self.password_var, show="*")
        self._button(card, f"Sign in to {settings.console_title}", self._authenticate).pack(fill="x", padx=34, pady=(26, 0), ipady=10)
        tk.Label(card, text="Authorized SOC analyst access only", fg=COLORS["muted"], bg=COLORS["panel"], font=("Segoe UI", 9)).pack(anchor="w", padx=34, pady=(14, 0))

    def _draw_login_background(self, canvas: tk.Canvas, width: int = 980, height: int = 900) -> None:
        canvas.delete("login_bg")
        width = max(width, 1)
        height = max(height, 1)
        if not LOGIN_BACKGROUND_PATH.exists():
            canvas.create_rectangle(0, 0, width, height, fill="#06111f", outline="", tags="login_bg")
            canvas.tag_lower("login_bg")
            return
        image = Image.open(LOGIN_BACKGROUND_PATH).convert("RGB")
        scale = max(width / image.width, height / image.height)
        resized = image.resize((int(image.width * scale), int(image.height * scale)), Image.Resampling.LANCZOS)
        left = max((resized.width - width) // 2, 0)
        top = max((resized.height - height) // 2, 0)
        background = resized.crop((left, top, left + width, top + height))
        overlay = Image.new("RGB", (width, height), "#06111f")
        background = Image.blend(background, overlay, 0.34)
        self.login_background_photo = ImageTk.PhotoImage(background)
        canvas.create_image(0, 0, image=self.login_background_photo, anchor="nw", tags="login_bg")
        canvas.create_rectangle(0, 0, width, height, fill="#06111f", stipple="gray25", outline="", tags="login_bg")
        canvas.tag_lower("login_bg")

    def _entry(self, parent: tk.Widget, label: str, variable: tk.StringVar, show: str | None = None) -> None:
        tk.Label(parent, text=label, fg=COLORS["muted"], bg=COLORS["panel"], font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=34, pady=(10, 6))
        entry = tk.Entry(parent, textvariable=variable, show=show, bg=COLORS["bg_soft"], fg=COLORS["text"], insertbackground=COLORS["text"], relief="flat", font=("Segoe UI", 12), highlightbackground=COLORS["border"], highlightthickness=1)
        entry.pack(fill="x", padx=34, ipady=9)

    def _button(self, parent: tk.Widget, text: str, command) -> tk.Button:
        return tk.Button(parent, text=text, command=command, bg=COLORS["accent"], fg="#ffffff", activebackground=COLORS["accent_dark"], activeforeground="#ffffff", relief="flat", font=("Segoe UI", 10, "bold"), cursor="hand2")

    def _ghost_button(self, parent: tk.Widget, text: str, command) -> tk.Button:
        return tk.Button(parent, text=text, command=command, bg=COLORS["panel_alt"], fg=COLORS["text"], activebackground=COLORS["panel_glow"], activeforeground=COLORS["heading"], relief="flat", font=("Segoe UI", 10, "bold"), cursor="hand2")

    def _authenticate(self) -> None:
        user = self.backend.authenticate(self.username_var.get(), self.password_var.get())
        if user:
            self.current_user = user
            self._show_upload()
            return
        messagebox.showerror("Access denied", "Invalid SOC analyst credentials.")

    def _show_upload(self) -> None:
        self._clear()
        shell = tk.Frame(self, bg=COLORS["bg"])
        shell.pack(fill="both", expand=True)

        sidebar = tk.Frame(shell, bg=COLORS["panel"], width=320)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        content = tk.Frame(shell, bg=COLORS["bg"])
        content.pack(side="right", fill="both", expand=True)

        tk.Label(sidebar, text=settings.app_short_name, fg=COLORS["accent"], bg=COLORS["panel"], font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=28, pady=(34, 6))
        tk.Label(sidebar, text=settings.app_version, fg=COLORS["muted"], bg=COLORS["panel"], font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=28)
        tk.Label(sidebar, text="Data Intake", fg=COLORS["heading"], bg=COLORS["panel"], font=("Segoe UI", 28, "bold")).pack(anchor="w", padx=28)
        tk.Label(sidebar, text="Upload activity evidence before analytics are generated.", fg=COLORS["muted"], bg=COLORS["panel"], wraplength=245, justify="left", font=("Segoe UI", 11)).pack(anchor="w", padx=28, pady=(10, 26))
        self._sidebar_stat(sidebar, "Analyst", self.current_user.display_name if self.current_user else settings.analyst_role_label)
        self._sidebar_stat(sidebar, "Accepted formats", "CSV, XLSX, XLS")
        self._sidebar_stat(sidebar, "Status", self.upload_status_var.get())

        footer = tk.Frame(sidebar, bg=COLORS["panel_alt"], highlightbackground=COLORS["border"], highlightthickness=1)
        footer.pack(side="bottom", fill="x", padx=28, pady=26, ipady=10)
        tk.Label(footer, text="No dashboard is generated until a dataset is uploaded.", fg=COLORS["text"], bg=COLORS["panel_alt"], wraplength=230, justify="left", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=12)

        center = tk.Frame(content, bg=COLORS["bg"])
        center.place(relx=0.5, rely=0.5, anchor="center")
        steps = tk.Frame(center, bg=COLORS["bg"])
        steps.pack(fill="x", pady=(0, 18))
        for label, active in [("Login", False), ("Upload", True), ("Dashboard", False)]:
            self._step_chip(steps, label, active).pack(side="left", padx=8)
        tk.Label(center, text="Upload Activity Dataset", fg=COLORS["heading"], bg=COLORS["bg"], font=("Segoe UI", 32, "bold")).pack()
        tk.Label(center, text="Select employee activity logs to run behavioral analytics, anomaly detection, risk scoring, and alert generation.", fg=COLORS["muted"], bg=COLORS["bg"], wraplength=720, justify="center", font=("Segoe UI", 13)).pack(pady=(10, 28))

        card = tk.Frame(center, bg=COLORS["panel"], highlightbackground=COLORS["border"], highlightthickness=1)
        card.pack(fill="x", ipadx=42, ipady=34)
        tk.Label(card, text="Dataset not loaded", fg=COLORS["accent"], bg=COLORS["panel"], font=("Segoe UI", 11, "bold")).pack()
        tk.Label(card, text="Choose a CSV/XLSX file. The dashboard will be generated after validation and scoring complete.", fg=COLORS["text"], bg=COLORS["panel"], wraplength=620, justify="center", font=("Segoe UI", 12)).pack(pady=(8, 24))
        self._button(card, "Upload Dataset and Generate Dashboard", self._upload_and_generate).pack(ipadx=32, ipady=10)
        if self.default_data_path.exists():
            self._ghost_button(card, f"Use Sample Dataset ({self.default_data_path.name})", self._use_sample_dataset).pack(pady=(14, 0), ipadx=28, ipady=9)

        requirements = tk.Frame(center, bg=COLORS["bg"])
        requirements.pack(fill="x", pady=(22, 0))
        self._mini_card(requirements, "Identity", "user_id, timestamp, location_ip").pack(side="left", fill="x", expand=True, padx=6)
        self._mini_card(requirements, "Session", "login_time, logout_time, failed_logins").pack(side="left", fill="x", expand=True, padx=6)
        self._mini_card(requirements, "Activity", "file count, size, type, USB, restricted flag").pack(side="left", fill="x", expand=True, padx=6)

    def _show_dashboard(self) -> None:
        self._clear()

        shell = tk.Frame(self, bg=COLORS["bg"])
        shell.pack(fill="both", expand=True)
        sidebar = tk.Frame(shell, bg=COLORS["panel"], width=280)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        content = self._scrollable_content(shell)

        self._build_sidebar(sidebar)
        self._build_content(content)

    def _scrollable_content(self, parent: tk.Frame) -> tk.Frame:
        container = tk.Frame(parent, bg=COLORS["bg"])
        container.pack(side="right", fill="both", expand=True)

        canvas = tk.Canvas(container, bg=COLORS["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        content = tk.Frame(canvas, bg=COLORS["bg"])
        window_id = canvas.create_window((0, 0), window=content, anchor="nw")

        def update_scroll_region(_event=None) -> None:
            canvas.configure(scrollregion=canvas.bbox("all"))

        def resize_content(event) -> None:
            canvas.itemconfigure(window_id, width=event.width)

        def on_mousewheel(event) -> None:
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        content.bind("<Configure>", update_scroll_region)
        canvas.bind("<Configure>", resize_content)
        canvas.bind_all("<MouseWheel>", on_mousewheel)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        return content

    def _build_sidebar(self, parent: tk.Frame) -> None:
        brand = tk.Frame(parent, bg=COLORS["panel"])
        brand.pack(fill="x", padx=22, pady=(28, 20))
        tk.Label(brand, text=settings.app_short_name, fg=COLORS["accent"], bg=COLORS["panel"], font=("Segoe UI", 12, "bold")).pack(anchor="w")
        tk.Label(brand, text=settings.app_version, fg=COLORS["muted"], bg=COLORS["panel"], font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(2, 0))
        tk.Label(brand, text=settings.console_title, fg=COLORS["heading"], bg=COLORS["panel"], font=("Segoe UI", 22, "bold")).pack(anchor="w", pady=(4, 0))
        tk.Label(brand, text=settings.console_subtitle, fg=COLORS["muted"], bg=COLORS["panel"], font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 0))

        self._sidebar_chip(parent, settings.monitoring_status_label.upper(), COLORS["low"])
        for page in ["Overview", "Employee Database", "Graph Analysis", "Behavior Analysis", "Employee Spotlight", "Alert Log", "Final Summary"]:
            self._nav_item(parent, page, self.active_page == page)

        tk.Label(parent, text="ACTIONS", fg=COLORS["muted"], bg=COLORS["panel"], font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=22, pady=(18, 8))
        self._button(parent, settings.upload_action_label, self._show_upload).pack(fill="x", padx=22, pady=6, ipady=8)
        self._ghost_button(parent, settings.refresh_action_label, self._refresh_dashboard).pack(fill="x", padx=22, pady=6, ipady=8)
        self._ghost_button(parent, settings.report_action_label, self._generate_report).pack(fill="x", padx=22, pady=6, ipady=8)

        footer = tk.Frame(parent, bg=COLORS["panel_alt"], highlightbackground=COLORS["border"], highlightthickness=1)
        footer.pack(side="bottom", fill="x", padx=22, pady=24, ipady=10)
        frame = self._require_frame()
        critical = int((frame["risk_level"] == "Critical").sum())
        high = int((frame["risk_level"] == "High").sum())
        tk.Label(footer, text="THREAT SUMMARY", fg=COLORS["muted"], bg=COLORS["panel_alt"], font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12)
        tk.Label(footer, text=f"{critical} Critical\n{high} High Risk", fg=COLORS["text"], bg=COLORS["panel_alt"], justify="left", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=12, pady=(4, 0))

    def _sidebar_chip(self, parent: tk.Frame, text: str, color: str) -> None:
        chip = tk.Frame(parent, bg=COLORS["panel"])
        chip.pack(fill="x", padx=22, pady=(4, 18))
        tk.Label(chip, text="*", fg=color, bg=COLORS["panel"], font=("Segoe UI", 12, "bold")).pack(side="left")
        tk.Label(chip, text=text, fg=COLORS["text"], bg=COLORS["panel"], font=("Segoe UI", 9, "bold")).pack(side="left", padx=(6, 0))

    def _nav_item(self, parent: tk.Frame, text: str, active: bool) -> None:
        bg = COLORS["panel_alt"] if active else COLORS["panel"]
        fg = COLORS["heading"] if active else COLORS["text"]
        marker = COLORS["critical"] if active else COLORS["border"]
        row = tk.Frame(parent, bg=bg)
        row.pack(fill="x", padx=18, pady=3, ipady=7)
        tk.Label(row, text="*", fg=marker, bg=bg, font=("Segoe UI", 9, "bold")).pack(side="left", padx=(10, 8))
        label = tk.Label(row, text=text, fg=fg, bg=bg, font=("Segoe UI", 10, "bold"), cursor="hand2")
        label.pack(side="left")
        row.configure(cursor="hand2")
        row.bind("<Button-1>", lambda _event, page=text: self._switch_page(page))
        label.bind("<Button-1>", lambda _event, page=text: self._switch_page(page))
        for child in row.winfo_children():
            child.bind("<Button-1>", lambda _event, page=text: self._switch_page(page))

    def _sidebar_stat(self, parent: tk.Frame, label: str, value: str) -> None:
        box = tk.Frame(parent, bg=COLORS["bg_soft"], highlightbackground=COLORS["border"], highlightthickness=1)
        box.pack(fill="x", padx=22, pady=5, ipady=8)
        tk.Label(box, text=label.upper(), fg=COLORS["muted"], bg=COLORS["bg_soft"], font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=12)
        tk.Label(box, text=value, fg=COLORS["text"], bg=COLORS["bg_soft"], wraplength=205, justify="left", font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(2, 0))

    def _switch_page(self, page: str) -> None:
        if self.frame is None:
            return
        self.active_page = page
        self._show_dashboard()

    def _build_content(self, parent: tk.Frame) -> None:
        if self.active_page != "Overview":
            self._render_secondary_page(parent)
            return

        header = tk.Frame(parent, bg=COLORS["bg"])
        header.pack(fill="x", padx=28, pady=(24, 10))
        title_area = tk.Frame(header, bg=COLORS["bg"])
        title_area.pack(side="left", fill="x", expand=True)
        title_line = tk.Frame(title_area, bg=COLORS["bg"])
        title_line.pack(anchor="w")
        tk.Label(title_line, text="Threat Overview", fg=COLORS["heading"], bg=COLORS["bg"], font=("Segoe UI", 24, "bold")).pack(side="left")
        tk.Label(title_line, text="LIVE MONITORING", fg=COLORS["accent"], bg=COLORS["panel_alt"], font=("Segoe UI", 9, "bold"), padx=12, pady=5).pack(side="left", padx=(14, 0))
        tk.Label(title_area, text=settings.dashboard_subtitle, fg=COLORS["muted"], bg=COLORS["bg"], font=("Segoe UI", 11)).pack(anchor="w", pady=(4, 0))
        self.alert_pill = tk.Label(header, text="", fg="#ffffff", bg=COLORS["critical"], font=("Segoe UI", 11, "bold"), padx=18, pady=10)
        self.alert_pill.pack(side="right", padx=(20, 0))

        self._section_header(parent, "1. Executive Summary", "Key risk indicators generated from uploaded employee activity logs.")
        self.kpi_frame = tk.Frame(parent, bg=COLORS["bg"])
        self.kpi_frame.pack(fill="x", padx=28, pady=(6, 14))
        self.insight_frame = tk.Frame(parent, bg=COLORS["bg"])
        self.insight_frame.pack(fill="x", padx=28, pady=(0, 12))

        self._section_header(parent, "2. Threat Queue", "Highest priority alerts for analyst review.")
        self.alert_list_frame = tk.Frame(parent, bg=COLORS["bg"])
        self.alert_list_frame.pack(fill="x", padx=28, pady=(0, 14))

        self._section_header(parent, "3. Detection Signals", "Counts of the main signals used by the risk scoring engine.")
        self.summary_frame = tk.Frame(parent, bg=COLORS["bg"])
        self.summary_frame.pack(fill="x", padx=28, pady=(0, 14))

        self._section_header(parent, "4. Structured Output", "Sorted tabular output for high-risk users and recent SOC alerts.")
        self.table_frame = tk.Frame(parent, bg=COLORS["bg"])
        self.table_frame.pack(fill="both", expand=True, padx=28, pady=(0, 24))

        self._render_kpis()
        self._render_insight_banner()
        self._render_active_alerts()
        self._render_analyst_summary()
        self._render_tables()

    def _render_secondary_page(self, parent: tk.Frame) -> None:
        self._page_header(parent, self.active_page)
        page = tk.Frame(parent, bg=COLORS["bg"])
        page.pack(fill="both", expand=True, padx=28, pady=(8, 24))
        if self.active_page == "Employee Database":
            self._render_employee_database(page)
        elif self.active_page == "Graph Analysis":
            self._render_graph_analysis_page(page)
        elif self.active_page == "Behavior Analysis":
            self._render_behavior_analysis_page(page)
        elif self.active_page == "Employee Spotlight":
            self._render_employee_spotlight_page(page)
        elif self.active_page == "Alert Log":
            self._render_alert_log_page(page)
        elif self.active_page == "Final Summary":
            self._render_final_summary_page(page)

    def _page_header(self, parent: tk.Frame, title: str) -> None:
        header = tk.Frame(parent, bg=COLORS["bg"])
        header.pack(fill="x", padx=28, pady=(24, 10))
        tk.Label(header, text=title, fg=COLORS["heading"], bg=COLORS["bg"], font=("Segoe UI", 24, "bold")).pack(anchor="w")
        tk.Label(header, text=f"Dataset: {self.data_path.name if self.data_path else 'Not loaded'}", fg=COLORS["muted"], bg=COLORS["bg"], font=("Segoe UI", 11)).pack(anchor="w", pady=(4, 0))

    def _section_header(self, parent: tk.Frame, title: str, caption: str) -> None:
        section = tk.Frame(parent, bg=COLORS["bg"])
        section.pack(fill="x", padx=28, pady=(10, 4))
        tk.Label(section, text=title.upper(), fg=COLORS["heading"], bg=COLORS["bg"], font=("Segoe UI", 11, "bold")).pack(anchor="w")
        tk.Label(section, text=caption, fg=COLORS["muted"], bg=COLORS["bg"], font=("Segoe UI", 9)).pack(anchor="w", pady=(2, 0))

    def _render_employee_database(self, parent: tk.Frame) -> None:
        frame = self._require_frame()
        users = frame.groupby("user_id").agg(
            events=("user_id", "size"),
            avg_risk=("risk_score", "mean"),
            max_risk=("risk_score", "max"),
            critical_events=("risk_level", lambda s: int((s == "Critical").sum())),
            usb_events=("usb_usage", "sum"),
            last_seen=("timestamp", "max"),
        ).reset_index()
        users["avg_risk"] = users["avg_risk"].round(1)
        users = users.sort_values(["max_risk", "critical_events"], ascending=False).head(80)
        self._table_panel(parent, "Employee Database", users, side="left")

    def _render_graph_analysis_page(self, parent: tk.Frame) -> None:
        frame = self._require_frame()
        self._section_header(parent, "Graph Workspace", "All visual outputs are grouped here so the dashboard stays readable.")

        row_one = tk.Frame(parent, bg=COLORS["bg"])
        row_one.pack(fill="both", expand=True, padx=28, pady=(4, 12))
        row_two = tk.Frame(parent, bg=COLORS["bg"])
        row_two.pack(fill="both", expand=True, padx=28, pady=(0, 12))
        row_three = tk.Frame(parent, bg=COLORS["bg"])
        row_three.pack(fill="both", expand=True, padx=28, pady=(0, 12))

        trend = frame.groupby(pd.Grouper(key="timestamp", freq="D")).size()
        panel = self._chart_panel(row_one, "Graph 01 - Activity Trend Over Time", "Number of employee activity logs processed per day.")
        panel.pack(side="left", fill="both", expand=True, padx=(0, 12))
        fig = Figure(figsize=(4.9, 3.2), dpi=100, facecolor=COLORS["panel"])
        axis = fig.add_subplot(111)
        axis.set_facecolor(COLORS["panel"])
        axis.plot(trend.index, trend.values, color=COLORS["accent"], marker="o", linewidth=2.4)
        self._style_axis(axis, "Activity Trend Over Time")
        self._embed_chart(panel, fig)

        risk_counts = frame["risk_level"].value_counts().reindex(["Low", "Medium", "High", "Critical"]).fillna(0)
        panel = self._chart_panel(row_one, "Graph 02 - Risk Level Distribution", "Count of events by Low, Medium, High, and Critical risk.")
        panel.pack(side="left", fill="both", expand=True, padx=(0, 12))
        fig = Figure(figsize=(4.9, 3.2), dpi=100, facecolor=COLORS["panel"])
        axis = fig.add_subplot(111)
        axis.set_facecolor(COLORS["panel"])
        axis.bar(risk_counts.index, risk_counts.values, color=[COLORS["low"], COLORS["medium"], COLORS["high"], COLORS["critical"]])
        self._style_axis(axis, "Risk Level Distribution")
        self._embed_chart(panel, fig)

        timeline = frame.groupby(pd.Grouper(key="timestamp", freq="D")).agg(max_risk=("risk_score", "max")).reset_index()
        panel = self._chart_panel(row_one, "Graph 03 - Daily Maximum Risk Score", "Highest risk score observed on each day.")
        panel.pack(side="left", fill="both", expand=True)
        fig = Figure(figsize=(4.9, 3.2), dpi=100, facecolor=COLORS["panel"])
        axis = fig.add_subplot(111)
        axis.set_facecolor(COLORS["panel"])
        axis.fill_between(timeline["timestamp"], timeline["max_risk"], color=COLORS["critical"], alpha=0.18)
        axis.plot(timeline["timestamp"], timeline["max_risk"], color=COLORS["critical"], linewidth=2.2)
        self._style_axis(axis, "Daily Maximum Risk Score")
        self._embed_chart(panel, fig)

        top_users = frame.groupby("user_id").agg(max_risk=("risk_score", "max")).reset_index().sort_values("max_risk", ascending=False).head(15)
        panel = self._chart_panel(row_two, "Graph 04 - Top Users By Maximum Risk", "Highest observed risk score per employee.")
        panel.pack(side="left", fill="both", expand=True, padx=(0, 12))
        fig = Figure(figsize=(7.4, 3.3), dpi=100, facecolor=COLORS["panel"])
        axis = fig.add_subplot(111)
        axis.set_facecolor(COLORS["panel"])
        axis.bar(top_users["user_id"], top_users["max_risk"], color=COLORS["critical"])
        axis.tick_params(axis="x", rotation=35)
        self._style_axis(axis, "Top Users By Maximum Risk")
        self._embed_chart(panel, fig)

        daily = frame.groupby(pd.Grouper(key="timestamp", freq="D")).agg(
            file_access=("file_access_count", "sum"),
            data_moved=("file_size", "sum"),
            usb=("usb_usage", "sum"),
        ).reset_index()
        panel = self._chart_panel(row_two, "Graph 05 - Behavior Trend Comparison", "Daily file access volume compared with USB events.")
        panel.pack(side="left", fill="both", expand=True)
        fig = Figure(figsize=(7.4, 3.3), dpi=100, facecolor=COLORS["panel"])
        axis = fig.add_subplot(111)
        axis.set_facecolor(COLORS["panel"])
        axis.plot(daily["timestamp"], daily["file_access"], color=COLORS["accent"], label="File access")
        axis.plot(daily["timestamp"], daily["usb"], color=COLORS["purple"], label="USB events")
        axis.legend()
        self._style_axis(axis, "Behavior Trend Comparison")
        self._embed_chart(panel, fig)

        signal_counts = pd.Series(
            {
                "After Hours": int(frame["after_hours"].sum()),
                "USB Usage": int(frame["usb_usage"].sum()),
                "Restricted": int(frame["restricted_access_flag"].sum()),
                "Unusual Location": int(frame["unusual_location"].sum()) if "unusual_location" in frame else 0,
                "ML Anomaly": int(frame["ml_anomaly"].sum()) if "ml_anomaly" in frame else 0,
            }
        )
        panel = self._chart_panel(row_three, "Graph 06 - Detection Signal Breakdown", "Total count of major signals contributing to insider-threat scoring.")
        panel.pack(side="left", fill="both", expand=True)
        fig = Figure(figsize=(12, 3.4), dpi=100, facecolor=COLORS["panel"])
        axis = fig.add_subplot(111)
        axis.set_facecolor(COLORS["panel"])
        axis.bar(signal_counts.index, signal_counts.values, color=[COLORS["high"], COLORS["purple"], COLORS["critical"], COLORS["accent"], COLORS["medium"]])
        axis.tick_params(axis="x", rotation=12)
        self._style_axis(axis, "Detection Signal Breakdown")
        self._embed_chart(panel, fig)

        high_risk = frame[frame["risk_level"].isin(["High", "Critical"])][["timestamp", "user_id", "risk_level", "risk_score", "risk_reasons"]].sort_values("risk_score", ascending=False).head(30)
        self._table_panel(parent, "Table 03 - High And Critical Risk Events", high_risk, side="top", caption="Structured output connected to the graph analysis page.")

    def _render_behavior_analysis_page(self, parent: tk.Frame) -> None:
        frame = self._require_frame()
        self._section_header(parent, "Behavior Output", "Recent raw behavior signals used by the analytics engine.")
        summary = pd.DataFrame(
            [
                {"signal": "After-hours events", "count": int(frame["after_hours"].sum())},
                {"signal": "USB events", "count": int(frame["usb_usage"].sum())},
                {"signal": "Restricted file hits", "count": int(frame["restricted_access_flag"].sum())},
                {"signal": "Unusual locations", "count": int(frame["unusual_location"].sum()) if "unusual_location" in frame else 0},
            ]
        )
        self._table_panel(parent, "Table 04 - Behavior Signal Summary", summary, side="top", caption="Aggregated signal counts from the uploaded dataset.")
        behavior = frame[["timestamp", "user_id", "file_access_count", "file_size", "usb_usage", "failed_logins", "location_ip"]].sort_values("timestamp", ascending=False).head(40)
        self._table_panel(parent, "Table 05 - Recent Behavior Events", behavior, side="top", caption="Latest activity records sorted by timestamp.")

    def _render_employee_spotlight_page(self, parent: tk.Frame) -> None:
        frame = self._require_frame()
        top_user = str(frame.sort_values("risk_score", ascending=False).iloc[0]["user_id"])
        user_rows = frame[frame["user_id"] == top_user].sort_values("timestamp")
        summary = tk.Frame(parent, bg=COLORS["panel"], highlightbackground=COLORS["border"], highlightthickness=1)
        summary.pack(fill="x", pady=(0, 12), ipady=14)
        tk.Label(summary, text=f"Employee Spotlight: {top_user}", fg=COLORS["heading"], bg=COLORS["panel"], font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=16)
        tk.Label(summary, text=f"Events: {len(user_rows):,} | Max risk: {int(user_rows['risk_score'].max())} | Critical events: {int((user_rows['risk_level'] == 'Critical').sum())}", fg=COLORS["muted"], bg=COLORS["panel"], font=("Segoe UI", 11)).pack(anchor="w", padx=16, pady=(4, 0))
        self._table_panel(parent, f"{top_user} Timeline", user_rows[["timestamp", "risk_level", "risk_score", "file_access_count", "file_size", "risk_reasons"]].tail(40), side="left")

    def _render_alert_log_page(self, parent: tk.Frame) -> None:
        frame = self._require_frame()
        alerts = frame[frame["risk_level"].isin(["Medium", "High", "Critical"])][
            ["timestamp", "user_id", "risk_level", "risk_score", "location_ip", "risk_reasons"]
        ].sort_values("timestamp", ascending=False).head(100)
        self._table_panel(parent, "Alert Log", alerts, side="left")

    def _render_final_summary_page(self, parent: tk.Frame) -> None:
        frame = self._require_frame()
        total_logs = len(frame)
        total_users = frame["user_id"].nunique()
        risk_counts = frame["risk_level"].value_counts()
        critical = int(risk_counts.get("Critical", 0))
        high = int(risk_counts.get("High", 0))
        medium = int(risk_counts.get("Medium", 0))
        low = int(risk_counts.get("Low", 0))
        top = frame.sort_values("risk_score", ascending=False).iloc[0]
        reasons = top["risk_reasons"] if isinstance(top["risk_reasons"], list) else [str(top["risk_reasons"])]

        self._section_header(parent, "Final SOC Summary", "Human-readable conclusion generated after behavioral analytics, anomaly detection, and risk scoring.")

        summary_grid = tk.Frame(parent, bg=COLORS["bg"])
        summary_grid.pack(fill="x", padx=28, pady=(4, 12))
        cards = [
            ("Dataset Processed", self.data_path.name if self.data_path else "Uploaded dataset", COLORS["accent"]),
            ("Logs Analyzed", f"{total_logs:,}", COLORS["purple"]),
            ("Users Monitored", f"{total_users:,}", COLORS["low"]),
            ("Critical / High", f"{critical} / {high}", COLORS["critical"]),
        ]
        for title, value, color in cards:
            card = tk.Frame(summary_grid, bg=COLORS["panel"], highlightbackground=COLORS["border"], highlightthickness=1)
            card.pack(side="left", fill="x", expand=True, padx=(0, 12), ipady=12)
            tk.Label(card, text=title.upper(), fg=COLORS["muted"], bg=COLORS["panel"], font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=14)
            tk.Label(card, text=value, fg=color, bg=COLORS["panel"], font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=14, pady=(4, 0))

        body = tk.Frame(parent, bg=COLORS["bg"])
        body.pack(fill="both", expand=True, padx=28, pady=(0, 12))

        narrative = tk.Frame(body, bg=COLORS["panel"], highlightbackground=COLORS["border"], highlightthickness=1)
        narrative.pack(side="left", fill="both", expand=True, padx=(0, 12))
        tk.Label(narrative, text="Executive Conclusion", fg=COLORS["heading"], bg=COLORS["panel"], font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=16, pady=(14, 4))
        conclusion = self._build_final_summary_text(frame, top, reasons, critical, high, medium, low)
        tk.Label(
            narrative,
            text=conclusion,
            fg=COLORS["text"],
            bg=COLORS["panel"],
            justify="left",
            anchor="nw",
            wraplength=690,
            font=("Segoe UI", 10),
        ).pack(fill="both", expand=True, padx=16, pady=(4, 16))

        recommendation = tk.Frame(body, bg=COLORS["panel"], highlightbackground=COLORS["border"], highlightthickness=1, width=360)
        recommendation.pack(side="right", fill="both")
        recommendation.pack_propagate(False)
        tk.Label(recommendation, text="SOC Recommendation", fg=COLORS["heading"], bg=COLORS["panel"], font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=16, pady=(14, 4))
        severity = "Immediate escalation required" if critical else "Monitor and review"
        recommendation_lines = [
            severity,
            "",
            "1. Review the top-risk user's activity timeline.",
            "2. Validate business justification for file access.",
            "3. Confirm USB usage and unusual IP/location activity.",
            "4. Escalate critical cases to incident response.",
            "5. Preserve this report as audit evidence.",
        ]
        tk.Label(
            recommendation,
            text="\n".join(recommendation_lines),
            fg=COLORS["text"],
            bg=COLORS["panel"],
            justify="left",
            anchor="nw",
            wraplength=310,
            font=("Segoe UI", 10, "bold"),
        ).pack(fill="both", expand=True, padx=16, pady=(4, 16))

        finding_rows = pd.DataFrame(
            [
                {"Finding": "After-hours events", "Count": int(frame["after_hours"].sum())},
                {"Finding": "USB usage events", "Count": int(frame["usb_usage"].sum())},
                {"Finding": "Restricted file events", "Count": int(frame["restricted_access_flag"].sum())},
                {"Finding": "Unusual locations", "Count": int(frame["unusual_location"].sum()) if "unusual_location" in frame else 0},
                {"Finding": "Failed login attempts", "Count": int(frame["failed_logins"].sum())},
            ]
        )
        self._table_panel(parent, "Table 06 - Final Detection Findings", finding_rows, side="top", caption="Aggregated findings used in the final SOC summary.")

    def _build_final_summary_text(
        self,
        frame: pd.DataFrame,
        top: pd.Series,
        reasons: list[str],
        critical: int,
        high: int,
        medium: int,
        low: int,
    ) -> str:
        reason_lines = "\n".join(f"- {reason}" for reason in reasons[:6]) or "- No explicit reason recorded"
        risk_posture = "Critical" if critical else "Elevated" if high or medium else "Low"
        return (
            f"Overall risk posture: {risk_posture}\n\n"
            f"The system analyzed {len(frame):,} employee activity logs across {frame['user_id'].nunique():,} users. "
            f"The detection engine classified {critical} events as Critical, {high} as High, {medium} as Medium, "
            f"and {low} as Low risk.\n\n"
            f"Top-risk user: {top['user_id']}\n"
            f"Risk score: {top['risk_score']} ({top['risk_level']})\n"
            f"Timestamp: {top['timestamp'].strftime('%Y-%m-%d %H:%M') if isinstance(top['timestamp'], pd.Timestamp) else top['timestamp']}\n\n"
            "Primary risk reasons:\n"
            f"{reason_lines}\n\n"
            "Final interpretation:\n"
            "The detected activity pattern indicates potential insider-threat behavior when high file volume, "
            "after-hours access, restricted file access, USB usage, unusual location, or repeated failed logins "
            "appear together. Critical and high alerts should be reviewed first by the SOC analyst."
        )

    def _load_data(self) -> None:
        if self.data_path is None:
            raise RuntimeError("Upload a dataset before generating the dashboard.")
        self.frame = self.backend.analyze_dataset(self.data_path)

    def _render_kpis(self) -> None:
        self._clear_frame(self.kpi_frame)
        frame = self._require_frame()
        critical = int((frame["risk_level"] == "Critical").sum())
        high = int((frame["risk_level"] == "High").sum())
        self.alert_pill.configure(text=f"{critical} Critical / {high} High")
        metrics = [
            ("KPI 01", "Total Data Moved", f"{int(frame['file_size'].sum()):,} MB", "Across all employees", COLORS["accent"]),
            ("KPI 02", "Critical Threats", str(critical), "Events with risk score >= 85", COLORS["critical"]),
            ("KPI 03", "High-Risk Events", str(high), "Events with risk score >= 60", COLORS["medium"]),
            ("KPI 04", "Restricted File Events", str(int(frame["restricted_access_flag"].sum())), "Accesses flagged", COLORS["critical"]),
        ]
        for code, label, value, caption, color in metrics:
            card = tk.Frame(self.kpi_frame, bg=COLORS["panel"], highlightbackground=COLORS["border"], highlightthickness=1)
            card.pack(side="left", fill="x", expand=True, padx=(0, 14), ipady=16)
            top = tk.Frame(card, bg=COLORS["panel"])
            top.pack(fill="x", padx=18)
            tk.Label(top, text=code, fg=COLORS["accent"], bg=COLORS["panel"], font=("Segoe UI", 8, "bold")).pack(side="left")
            tk.Label(top, text="*", fg=color, bg=COLORS["panel"], font=("Segoe UI", 12, "bold")).pack(side="right")
            tk.Label(card, text=label, fg=COLORS["muted"], bg=COLORS["panel"], font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=18, pady=(4, 0))
            tk.Label(card, text=value, fg=color, bg=COLORS["panel"], font=("Segoe UI", 30, "bold")).pack(anchor="w", padx=18, pady=(5, 0))
            tk.Label(card, text=caption, fg=COLORS["muted"], bg=COLORS["panel"], font=("Segoe UI", 8)).pack(anchor="w", padx=18, pady=(0, 2))

    def _render_insight_banner(self) -> None:
        self._clear_frame(self.insight_frame)
        frame = self._require_frame()
        top = frame.sort_values("risk_score", ascending=False).iloc[0]
        reasons = "; ".join(top["risk_reasons"][:3])
        banner = tk.Frame(self.insight_frame, bg=COLORS["panel_alt"], highlightbackground=COLORS["border"], highlightthickness=1)
        banner.pack(fill="x", ipady=10)
        tk.Label(banner, text="TOP ALERT", fg=COLORS["low"], bg=COLORS["panel_alt"], font=("Segoe UI", 9, "bold")).pack(side="left", padx=(16, 12))
        tk.Label(banner, text=f"{top['user_id']} requires review | Risk {top['risk_score']} | {reasons}", fg=COLORS["text"], bg=COLORS["panel_alt"], font=("Segoe UI", 10, "bold")).pack(side="left", fill="x", expand=True)
        tk.Label(banner, text=str(top["timestamp"].strftime("%Y-%m-%d %H:%M")), fg=COLORS["muted"], bg=COLORS["panel_alt"], font=("Segoe UI", 9)).pack(side="right", padx=16)

    def _render_active_alerts(self) -> None:
        self._clear_frame(self.alert_list_frame)
        frame = self._require_frame()
        alerts = frame[frame["risk_level"].isin(["High", "Critical"])].sort_values("risk_score", ascending=False).head(6)
        panel = tk.Frame(self.alert_list_frame, bg=COLORS["panel"], highlightbackground=COLORS["border"], highlightthickness=1)
        panel.pack(fill="x", ipady=8)
        tk.Label(panel, text="Active Threat Alerts", fg=COLORS["heading"], bg=COLORS["panel"], font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=16, pady=(4, 2))
        tk.Label(panel, text="Sorted by risk score. Each row shows user, severity, score, and primary reason.", fg=COLORS["muted"], bg=COLORS["panel"], font=("Segoe UI", 9)).pack(anchor="w", padx=16, pady=(0, 8))
        if alerts.empty:
            tk.Label(panel, text="No high or critical alerts in this dataset.", fg=COLORS["muted"], bg=COLORS["panel"], font=("Segoe UI", 10)).pack(anchor="w", padx=16, pady=(0, 8))
            return
        for _, row in alerts.iterrows():
            level = str(row["risk_level"])
            bg = COLORS["critical_soft"] if level == "Critical" else COLORS["high_soft"]
            fg = "#7f1d1d" if level == "Critical" else "#9a3412"
            reason = "; ".join(row["risk_reasons"][:2])
            item = tk.Frame(panel, bg=bg, highlightbackground=COLORS["border"], highlightthickness=1)
            item.pack(fill="x", padx=14, pady=4, ipady=8)
            tk.Label(item, text=str(row["user_id"]), fg=fg, bg=bg, font=("Segoe UI", 10, "bold"), width=12, anchor="w").pack(side="left", padx=(12, 6))
            tk.Label(item, text=f"{level} | Risk {row['risk_score']}", fg=fg, bg=bg, font=("Segoe UI", 10, "bold"), width=18, anchor="w").pack(side="left")
            tk.Label(item, text=reason, fg=COLORS["text"], bg=bg, font=("Segoe UI", 10), anchor="w").pack(side="left", fill="x", expand=True)

    def _render_analyst_summary(self) -> None:
        self._clear_frame(self.summary_frame)
        frame = self._require_frame()
        after_hours = int(frame["after_hours"].sum())
        usb = int(frame["usb_usage"].sum())
        restricted = int(frame["restricted_access_flag"].sum())
        unusual = int(frame["unusual_location"].sum()) if "unusual_location" in frame else 0
        items = [
            ("After-hours events", f"{after_hours:,}", COLORS["high"]),
            ("USB events", f"{usb:,}", COLORS["purple"]),
            ("Restricted hits", f"{restricted:,}", COLORS["critical"]),
            ("Unusual locations", f"{unusual:,}", COLORS["accent"]),
        ]
        for title, value, color in items:
            card = tk.Frame(self.summary_frame, bg=COLORS["bg_soft"], highlightbackground=COLORS["border"], highlightthickness=1)
            card.pack(side="left", fill="x", expand=True, padx=(0, 12), ipady=8)
            tk.Label(card, text=title, fg=COLORS["muted"], bg=COLORS["bg_soft"], font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=14)
            tk.Label(card, text=value, fg=color, bg=COLORS["bg_soft"], font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=14)

    def _render_charts(self) -> None:
        self._clear_frame(self.chart_frame)
        frame = self._require_frame()
        left = self._chart_panel(self.chart_frame, "Graph 01 - Activity Trend Over Time", "Number of employee activity logs processed per day.")
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))
        middle = self._chart_panel(self.chart_frame, "Graph 02 - Risk Level Distribution", "Count of events by Low, Medium, High, and Critical risk.")
        middle.pack(side="left", fill="both", expand=True, padx=(0, 12))
        right = self._chart_panel(self.chart_frame, "Graph 03 - Daily Maximum Risk Score", "Highest risk score observed on each day.")
        right.pack(side="right", fill="both", expand=True)

        trend = frame.groupby(pd.Grouper(key="timestamp", freq="D")).size()
        fig1 = Figure(figsize=(4.7, 3.0), dpi=100, facecolor=COLORS["panel"])
        ax1 = fig1.add_subplot(111)
        ax1.set_facecolor(COLORS["panel"])
        ax1.plot(trend.index, trend.values, color=COLORS["accent"], marker="o", linewidth=2.4)
        self._style_axis(ax1, "Activity Trend Over Time")
        self._embed_chart(left, fig1)

        risk_counts = frame["risk_level"].value_counts().reindex(["Low", "Medium", "High", "Critical"]).fillna(0)
        fig2 = Figure(figsize=(4.7, 3.0), dpi=100, facecolor=COLORS["panel"])
        ax2 = fig2.add_subplot(111)
        ax2.set_facecolor(COLORS["panel"])
        ax2.bar(risk_counts.index, risk_counts.values, color=[COLORS["low"], COLORS["medium"], COLORS["high"], COLORS["critical"]])
        self._style_axis(ax2, "Risk Level Distribution")
        self._embed_chart(middle, fig2)

        timeline = frame.groupby(pd.Grouper(key="timestamp", freq="D")).agg(max_risk=("risk_score", "max")).reset_index()
        fig3 = Figure(figsize=(4.7, 3.0), dpi=100, facecolor=COLORS["panel"])
        ax3 = fig3.add_subplot(111)
        ax3.set_facecolor(COLORS["panel"])
        ax3.fill_between(timeline["timestamp"], timeline["max_risk"], color=COLORS["critical"], alpha=0.18)
        ax3.plot(timeline["timestamp"], timeline["max_risk"], color=COLORS["critical"], linewidth=2.2)
        self._style_axis(ax3, "Daily Maximum Risk Score")
        self._embed_chart(right, fig3)

    def _render_tables(self) -> None:
        self._clear_frame(self.table_frame)
        frame = self._require_frame()
        high_risk = frame[frame["risk_level"].isin(["High", "Critical"])].sort_values("risk_score", ascending=False)
        recent = high_risk[["timestamp", "user_id", "risk_level", "risk_score", "location_ip", "risk_reasons"]].head(12)
        users = high_risk[["user_id", "risk_score", "risk_level", "risk_reasons"]].head(12)
        self._table_panel(self.table_frame, "Table 01 - High-Risk Users", users, side="left", caption="Employees/events sorted by highest risk score.")
        self._table_panel(self.table_frame, "Table 02 - Recent Alerts", recent, side="right", caption="Recent high and critical alerts for SOC triage.")

    def _table_panel(self, parent: tk.Frame, title: str, data: pd.DataFrame, side: str, caption: str | None = None) -> None:
        panel = tk.Frame(parent, bg=COLORS["panel"], highlightbackground=COLORS["border"], highlightthickness=1)
        panel.pack(side=side, fill="both", expand=True, padx=(0, 14) if side == "left" else (0, 0))
        tk.Label(panel, text=title, fg=COLORS["heading"], bg=COLORS["panel"], font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=14, pady=(12, 2))
        if caption:
            tk.Label(panel, text=caption, fg=COLORS["muted"], bg=COLORS["panel"], font=("Segoe UI", 9)).pack(anchor="w", padx=14, pady=(0, 8))
        else:
            tk.Frame(panel, bg=COLORS["panel"], height=4).pack(fill="x")
        columns = list(data.columns)
        tree = ttk.Treeview(panel, columns=columns, show="headings", height=9)
        for column in columns:
            tree.heading(column, text=column.replace("_", " ").title())
            tree.column(column, width=130, anchor="w")
        for _, row in data.iterrows():
            values = [self._format_cell(row[col]) for col in columns]
            risk_level = str(row["risk_level"]) if "risk_level" in row else ""
            tree.insert("", "end", values=values, tags=(risk_level,))
        tree.tag_configure("Critical", foreground="#7f1d1d", background=COLORS["critical_soft"])
        tree.tag_configure("High", foreground="#9a3412", background=COLORS["high_soft"])
        tree.tag_configure("Medium", foreground="#854d0e", background=COLORS["medium_soft"])
        tree.tag_configure("Low", foreground="#166534", background=COLORS["low_soft"])
        tree.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    def _chart_panel(self, parent: tk.Frame, title: str, caption: str) -> tk.Frame:
        panel = tk.Frame(parent, bg=COLORS["panel"], highlightbackground=COLORS["border"], highlightthickness=1)
        header = tk.Frame(panel, bg=COLORS["panel"])
        header.pack(fill="x", padx=12, pady=(12, 0))
        tk.Label(header, text=title, fg=COLORS["heading"], bg=COLORS["panel"], font=("Segoe UI", 12, "bold")).pack(anchor="w")
        tk.Label(header, text=caption, fg=COLORS["muted"], bg=COLORS["panel"], font=("Segoe UI", 8)).pack(anchor="w", pady=(2, 0))
        return panel

    def _select_file(self) -> Path | None:
        selected = filedialog.askopenfilename(
            title="Select activity logs",
            filetypes=[
                ("Activity logs", ("*.csv", "*.xlsx", "*.xls")),
                ("CSV files", "*.csv"),
                ("Excel workbooks", "*.xlsx"),
                ("Legacy Excel files", "*.xls"),
            ],
        )
        return Path(selected) if selected else None

    def _upload_and_generate(self) -> None:
        selected = self._select_file()
        if selected:
            self._generate_dashboard_from_path(selected)

    def _use_sample_dataset(self) -> None:
        self._generate_dashboard_from_path(self.default_data_path)

    def _generate_dashboard_from_path(self, path: Path) -> None:
        previous_path = self.data_path
        previous_frame = self.frame
        self.data_path = path
        self.upload_status_var.set(f"Processing {path.name}")
        self.update_idletasks()
        try:
            self._load_data()
            self.upload_status_var.set(f"Loaded {path.name}")
            self.active_page = "Overview"
            self._show_dashboard()
        except Exception as exc:
            self.data_path = previous_path
            self.frame = previous_frame
            self.upload_status_var.set("Upload failed")
            messagebox.showerror("Dataset upload failed", str(exc))

    def _refresh_dashboard(self) -> None:
        try:
            self._load_data()
            self._show_dashboard()
        except Exception as exc:
            messagebox.showerror("Pipeline error", str(exc))
            raise

    def _generate_report(self) -> None:
        frame = self._require_frame()
        path = self.backend.generate_top_risk_report(frame)
        messagebox.showinfo("Report generated", f"Security report generated:\n{path.resolve()}")

    def _require_frame(self) -> pd.DataFrame:
        if self.frame is None:
            raise RuntimeError("No activity data loaded.")
        return self.frame

    def _clear_frame(self, frame: tk.Frame) -> None:
        for child in frame.winfo_children():
            child.destroy()

    def _embed_chart(self, parent: tk.Frame, figure: Figure) -> None:
        canvas = FigureCanvasTkAgg(figure, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=12, pady=12)

    def _style_axis(self, axis, title: str) -> None:
        axis.set_title(title, color=COLORS["heading"], fontsize=13, fontweight="bold")
        axis.tick_params(colors=COLORS["muted"], labelsize=8)
        axis.title.set_position((0.5, 1.02))
        for spine in axis.spines.values():
            spine.set_color(COLORS["border"])
        axis.grid(color=COLORS["border"], alpha=0.45)
        axis.figure.tight_layout(pad=1.8)

    def _format_cell(self, value) -> str:
        if isinstance(value, list):
            return "; ".join(value)
        if isinstance(value, pd.Timestamp):
            return value.strftime("%Y-%m-%d %H:%M")
        return str(value)

    def _resolve_path(self, path: str) -> Path:
        candidate = Path(path)
        return candidate if candidate.is_absolute() else PROJECT_ROOT / candidate

    def _wrap_title(self, title: str) -> str:
        words = title.split()
        if len(words) <= 3:
            return title
        midpoint = max(2, len(words) // 2)
        return f"{' '.join(words[:midpoint])}\n{' '.join(words[midpoint:])}"

    def _step_chip(self, parent: tk.Widget, label: str, active: bool) -> tk.Frame:
        bg = COLORS["accent"] if active else COLORS["panel_alt"]
        fg = "#06121f" if active else COLORS["text"]
        chip = tk.Frame(parent, bg=bg, highlightbackground=COLORS["border"], highlightthickness=1)
        tk.Label(chip, text=label, fg=fg, bg=bg, font=("Segoe UI", 10, "bold"), padx=18, pady=8).pack()
        return chip

    def _mini_card(self, parent: tk.Widget, title: str, body: str) -> tk.Frame:
        card = tk.Frame(parent, bg=COLORS["panel_alt"], highlightbackground=COLORS["border"], highlightthickness=1)
        tk.Label(card, text=title, fg=COLORS["accent"], bg=COLORS["panel_alt"], font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(10, 2))
        tk.Label(card, text=body, fg=COLORS["text"], bg=COLORS["panel_alt"], wraplength=190, justify="left", font=("Segoe UI", 9)).pack(anchor="w", padx=12, pady=(0, 10))
        return card


def main() -> None:
    app = InsiderThreatTkApp()
    app.mainloop()


if __name__ == "__main__":
    main()

