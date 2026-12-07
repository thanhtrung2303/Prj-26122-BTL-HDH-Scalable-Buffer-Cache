#!/usr/bin/env python3
"""Capture the saved QEMU transcript in a read-only Qt text view (python3-pyqt5)."""
import argparse
import html
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


def excerpt(path):
    lines = path.read_text(errors="replace").splitlines()
    patterns = (
        r"^\[host .*?\] (?:source=|qemu-system-|phase=|RESULT |PASS elapsed_ns=|"
        r"policy:|grind window=|bounded grind|verified 5 files)",
        r"^(?:xv6 kernel is booting|hart \d+ starting|init: starting sh|"
        r"\$ echo |B01-shell-ready$|selftest-shell-ready$|\$ usertests$|ALL TESTS PASSED$|"
        r"\$ stressfs$|stressfs starting$|stressfs[0-4] +2 +|"
        r"\$ grind$|\$ d03test$|D03 PASS|PASS K0[139]|BCACHE SELFTEST PASSED$|"
        r"W6 (?:LOCK|PASS|FAIL)|panic:)",
    )
    # Show original line numbers so every visible excerpt can be located in the raw file.
    rx = re.compile("|".join(patterns))
    picked = [(i, line) for i, line in enumerate(lines, 1) if rx.search(line)]
    if not picked or not any("RESULT " in line for _, line in picked):
        raise ValueError(f"missing result in {path}")
    return "\n".join(f"{i:>3}  {line}" for i, line in picked)


def capture_browser(path, target):
    # Ubuntu desktops often have Firefox without the optional Qt Python bindings.
    browser = next((b for b in ("firefox", "chromium", "google-chrome")
                    if shutil.which(b)), None)
    if not browser:
        raise SystemExit("Cần Firefox, Chromium hoặc gói python3-pyqt5 để chụp ảnh log.")
    source = excerpt(path)
    height = 120 + 22 * sum(max(1, math.ceil(len(line) / 128)) for line in source.splitlines())
    with tempfile.TemporaryDirectory(prefix=".quang-view-", dir=target.parent) as td:
        work = Path(td).resolve()
        shot = work / "capture.png"
        profile = work / "profile"
        profile.mkdir()
        page = work / "log.html"
        page.write_text('<!doctype html><meta charset="utf-8"><style>'
                        'body{background:#14232b;color:#ebf2f3;margin:24px;font:16px monospace}'
                        'h1{color:#9eddd1;font:bold 18px sans-serif}pre{white-space:pre-wrap;'
                        'overflow-wrap:anywhere;line-height:22px}</style><h1>Trích log QEMU / ' +
                        html.escape(path.name) + '</h1><pre>' + html.escape(source) + '</pre>')
        if browser == "firefox":
            cmd = [browser, "--headless", "--no-remote", "--profile", str(profile),
                   "--window-size", f"1480,{height}", "--screenshot", str(shot), page.as_uri()]
        else:
            cmd = [browser, "--headless", "--disable-gpu", "--disable-dev-shm-usage",
                   "--user-data-dir=" + str(profile), f"--window-size=1480,{height}",
                   "--screenshot=" + str(shot), page.as_uri()]
        subprocess.run(cmd, check=True, timeout=90, stdout=subprocess.DEVNULL)
        if not shot.read_bytes().startswith(b"\x89PNG"):
            raise ValueError(f"Ảnh trình duyệt không hợp lệ: {shot}")
        with shot.open("rb") as src, target.open("xb") as dst:
            shutil.copyfileobj(src, dst)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("logs", type=Path, nargs="+")
    args = p.parse_args()
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    try:
        from PyQt5.QtCore import Qt
    except ImportError:
        for path in args.logs:
            capture_browser(path, path.with_suffix(".png"))
        return
    from PyQt5.QtGui import QFont
    from PyQt5.QtWidgets import QApplication, QLabel, QPlainTextEdit, QVBoxLayout, QWidget

    app = QApplication([])
    for path in args.logs:
        target = path.with_suffix(".png")
        if target.exists():
            p.error(f"Ảnh đã tồn tại: {target}")
        content = excerpt(path)
        window = QWidget()
        window.setStyleSheet("QWidget{background:#14232b;color:#ebf2f3} QLabel{padding:2px}")
        layout = QVBoxLayout(window)
        layout.setContentsMargins(26, 18, 26, 24)
        heading = QLabel("TRÍCH LOG QEMU  /  " + path.name)
        heading.setStyleSheet("font: bold 15px 'DejaVu Sans'; color:#9eddd1;")
        layout.addWidget(heading)
        view = QPlainTextEdit()
        font = QFont("DejaVu Sans Mono")
        font.setPixelSize(16)
        view.setFont(font)
        view.setStyleSheet("QPlainTextEdit{background:#14232b;border:0;padding:5px}")
        view.setReadOnly(True)
        view.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        view.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        view.setPlainText(content)
        layout.addWidget(view)
        window.resize(1390, 680)
        window.show()
        app.processEvents()
        block = view.document().firstBlock()
        text_height = 0
        while block.isValid():
            text_height += block.layout().boundingRect().height()
            block = block.next()
        window.resize(window.width(), max(350, int(text_height) + 120))
        app.processEvents()
        if not window.grab().save(str(target)):
            raise OSError(f"Không lưu được {target}")
        window.close()


if __name__ == "__main__":
    main()
