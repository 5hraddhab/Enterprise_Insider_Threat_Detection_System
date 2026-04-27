from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    app_title: str = os.getenv("APP_TITLE", "Enterprise Insider Threat Detection System")
    app_short_name: str = os.getenv("APP_SHORT_NAME", "EITDS")
    app_version: str = os.getenv("APP_VERSION", "UI v2.1")
    organization_name: str = os.getenv("ORGANIZATION_NAME", "Enterprise SOC")
    console_title: str = os.getenv("CONSOLE_TITLE", "SOC Console")
    console_subtitle: str = os.getenv("CONSOLE_SUBTITLE", "Insider threat operations")
    analyst_role_label: str = os.getenv("ANALYST_ROLE_LABEL", "SOC Analyst")
    monitoring_status_label: str = os.getenv("MONITORING_STATUS_LABEL", "Live Monitoring")
    dashboard_subtitle: str = os.getenv(
        "DASHBOARD_SUBTITLE",
        "Behavioral analytics, anomaly detection, risk scoring, and alert triage",
    )
    upload_action_label: str = os.getenv("UPLOAD_ACTION_LABEL", "Upload Activity Logs")
    refresh_action_label: str = os.getenv("REFRESH_ACTION_LABEL", "Refresh Analytics")
    report_action_label: str = os.getenv("REPORT_ACTION_LABEL", "Generate Top-Risk Report")
    detection_stack_label: str = os.getenv("DETECTION_STACK_LABEL", "Detection Stack")
    detection_stack_text: str = os.getenv(
        "DETECTION_STACK_TEXT",
        "Pandas | NumPy | Isolation Forest | MySQL-ready",
    )
    top_threat_label: str = os.getenv("TOP_THREAT_LABEL", "Top Active Threat")
    report_output_dir: str = os.getenv("REPORT_OUTPUT_DIR", "reports")
    admin_username: str = os.getenv("ADMIN_USERNAME", "admin")
    admin_password: str = os.getenv("ADMIN_PASSWORD", "admin123")
    admin_password_hash: str = os.getenv("ADMIN_PASSWORD_HASH", "")
    app_env: str = os.getenv("APP_ENV", "development")
    db_host: str = os.getenv("DB_HOST", "127.0.0.1")
    db_port: int = int(os.getenv("DB_PORT", "3306"))
    db_user: str = os.getenv("DB_USER", "insider_soc")
    db_password: str = os.getenv("DB_PASSWORD", "change-me")
    db_name: str = os.getenv("DB_NAME", "insider_threat")
    session_secret: str = os.getenv("SESSION_SECRET", "dev-secret-change-me")
    sample_data_path: str = os.getenv("SAMPLE_DATA_PATH", "data/enterprise_activity_logs_large.csv")
    login_features: tuple[str, ...] = tuple(
        item.strip()
        for item in os.getenv(
            "LOGIN_FEATURES",
            "Behavior analytics,Risk scoring,Alert triage,Audit reporting",
        ).split(",")
        if item.strip()
    )


settings = Settings()
