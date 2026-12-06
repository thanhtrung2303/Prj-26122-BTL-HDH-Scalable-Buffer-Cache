#!/usr/bin/env python3
"""Capture the saved QEMU transcript in a read-only Qt text view (python3-pyqt5)."""
import argparse
import os
from pathlib import Path
import re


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


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("logs", type=Path, nargs="+")
    args = p.parse_args()
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PyQt5.QtCore import Qt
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
