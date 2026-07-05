#!/usr/bin/env python3
# main.py

import sys
import logging

from PyQt5.QtWidgets import QApplication
from settings import AppSettings
from ui.main_window import MainWindow

def main():
    # -----------------------------
    # 1. Configure logging
    # -----------------------------
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        datefmt="%H:%M:%S"
    )
    logger = logging.getLogger("B-rob")

    # -----------------------------
    # 2. Create Qt Application
    # -----------------------------
    app = QApplication(sys.argv)
    app.setApplicationName("B-rob AI Assistant")

    # -----------------------------
    # 3. Load & apply persistent settings
    # -----------------------------
    settings = AppSettings()
    # (AppSettings is used inside MainWindow to restore theme/voice/volume)

    # -----------------------------
    # 4. Instantiate Main Window
    # -----------------------------
    window = MainWindow()
    window.resize(600, 800)
    window.show()

    logger.info("B-rob AI Assistant started")
    
    # -----------------------------
    # 5. Enter Qt event loop
    # -----------------------------
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
