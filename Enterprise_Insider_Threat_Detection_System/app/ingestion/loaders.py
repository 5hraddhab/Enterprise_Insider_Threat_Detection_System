from __future__ import annotations

from pathlib import Path
from zipfile import BadZipFile

import pandas as pd


REQUIRED_COLUMNS = {
    "user_id", "timestamp", "login_time", "logout_time", "file_access_count",
    "file_size", "file_type", "usb_usage", "failed_logins", "location_ip",
    "restricted_access_flag",
}


class ActivityLoader:
    def load(self, path: str | Path) -> pd.DataFrame:
        path = Path(path)
        suffix = path.suffix.lower()
        if suffix == ".csv":
            frame = self._read_csv(path)
        elif suffix == ".xlsx":
            frame = self._read_xlsx(path)
        elif suffix == ".xls":
            frame = self._read_xls(path)
        else:
            frame = self._read_by_content(path)
        missing = REQUIRED_COLUMNS - set(frame.columns)
        if missing:
            raise ValueError(f"Missing required columns: {sorted(missing)}")
        return frame

    def _read_csv(self, path: Path) -> pd.DataFrame:
        return pd.read_csv(path)

    def _read_xlsx(self, path: Path) -> pd.DataFrame:
        try:
            return pd.read_excel(path, engine="openpyxl")
        except (BadZipFile, ValueError) as exc:
            if "Excel file format cannot be determined" in str(exc):
                return self._read_csv(path)
            if isinstance(exc, BadZipFile):
                return self._read_csv(path)
            raise

    def _read_xls(self, path: Path) -> pd.DataFrame:
        try:
            return pd.read_excel(path, engine="xlrd")
        except ImportError as exc:
            raise ValueError("Legacy .xls upload requires the xlrd package. Prefer .xlsx or .csv.") from exc
        except ValueError as exc:
            if "Excel file format cannot be determined" in str(exc):
                return self._read_csv(path)
            raise

    def _read_by_content(self, path: Path) -> pd.DataFrame:
        try:
            return self._read_csv(path)
        except Exception:
            try:
                return self._read_xlsx(path)
            except Exception as exc:
                raise ValueError("Only valid CSV or XLSX activity log files are supported.") from exc
