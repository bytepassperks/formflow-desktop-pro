"""
Troubleshooting Bundle Generator — packages all debug artifacts into a zip.

Exports:
  - logs/debug_session.json
  - logs/errors.log
  - logs/network_snapshot.json
  - logs/screenshots/*
  - config/session_config.json

Output: bundles/debug_bundle.zip
"""

import os
import zipfile
from typing import Optional

from config.settings import BUNDLES_DIR, CONFIG_DIR, LOGS_DIR, SCREENSHOTS_DIR, SESSION_CONFIG_PATH
from utils.helpers import timestamp_filename


class BundleExporter:
    def __init__(
        self,
        bundles_dir: Optional[str] = None,
        logs_dir: Optional[str] = None,
    ) -> None:
        self._bundles_dir = bundles_dir or BUNDLES_DIR
        self._logs_dir = logs_dir or LOGS_DIR
        os.makedirs(self._bundles_dir, exist_ok=True)

    def export(self, filename: Optional[str] = None) -> str:
        if filename is None:
            filename = f"debug_bundle_{timestamp_filename()}.zip"
        zip_path = os.path.join(self._bundles_dir, filename)

        files_to_include = []

        log_files = ["debug_session.json", "errors.log", "network_snapshot.json"]
        for lf in log_files:
            p = os.path.join(self._logs_dir, lf)
            if os.path.exists(p):
                files_to_include.append((p, f"logs/{lf}"))

        screenshots_dir = os.path.join(self._logs_dir, "screenshots")
        if os.path.exists(screenshots_dir):
            for sf in os.listdir(screenshots_dir):
                sp = os.path.join(screenshots_dir, sf)
                if os.path.isfile(sp):
                    files_to_include.append((sp, f"logs/screenshots/{sf}"))

        if os.path.exists(SESSION_CONFIG_PATH):
            files_to_include.append(
                (SESSION_CONFIG_PATH, "config/session_config.json")
            )

        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for abs_path, arc_name in files_to_include:
                zf.write(abs_path, arc_name)

        return zip_path

    def get_bundles(self) -> list:
        if not os.path.exists(self._bundles_dir):
            return []
        return [
            os.path.join(self._bundles_dir, f)
            for f in sorted(os.listdir(self._bundles_dir))
            if f.endswith(".zip")
        ]
