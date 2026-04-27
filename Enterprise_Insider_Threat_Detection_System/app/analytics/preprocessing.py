from __future__ import annotations

import pandas as pd


class ActivityPreprocessor:
    numeric_columns = ["file_access_count", "file_size", "failed_logins"]

    def transform(self, frame: pd.DataFrame) -> pd.DataFrame:
        data = frame.copy()
        for column in ["timestamp", "login_time", "logout_time"]:
            data[column] = pd.to_datetime(data[column], errors="coerce")
        data["file_type"] = data["file_type"].fillna("unknown").astype(str).str.lower()
        data["location_ip"] = data["location_ip"].fillna("unknown")
        data["usb_usage"] = data["usb_usage"].fillna(False).astype(bool)
        data["restricted_access_flag"] = data["restricted_access_flag"].fillna(False).astype(bool)
        data[self.numeric_columns] = data[self.numeric_columns].fillna(data[self.numeric_columns].median())
        data = data.dropna(subset=["timestamp", "login_time", "logout_time"])
        data["login_hour"] = data["login_time"].dt.hour
        data["session_minutes"] = (data["logout_time"] - data["login_time"]).dt.total_seconds().div(60).clip(lower=0)
        data["after_hours"] = ~data["login_hour"].between(7, 19)
        data["normalized_file_access"] = self._minmax(data["file_access_count"])
        data["normalized_file_size"] = self._minmax(data["file_size"])
        return data

    def _minmax(self, series: pd.Series) -> pd.Series:
        minimum = series.min()
        maximum = series.max()
        if maximum == minimum:
            return pd.Series(0.0, index=series.index)
        return (series - minimum) / (maximum - minimum)
