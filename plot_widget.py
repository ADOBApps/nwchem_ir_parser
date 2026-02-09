"""
Author: Acxel Orozco
Date: 20/01/2026 (Started)
Last modification: 01/02/2026
plot widget file for visualization plugins - Quantum Analysis Helper (QHA)

QAH is a python software for plot and analyze Quantum Espresso DOS, 
PDOS and Bands structures with a friendly GUI and extensive plugins.

This file is part of QHA.
QHA is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

QHA is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <http://www.gnu.org/licenses/>.

Copyright (C) [2026] Acxel David Orozco Baldomero
"""

import sys
import re
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                              QPushButton, QLabel, QFileDialog, QStyle,
                              QTextEdit, QApplication, QMessageBox)
from PySide6.QtGui import QFont

class NWChemIRWidget(QWidget):
    def __init__(self, plugin_instance=None):
        super().__init__()
        self.plugin = plugin_instance
        self.raw_data = [] # To store parsed rows
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # Header Area
        header_layout = QHBoxLayout()
        self.file_label = QLabel("No NWChem output selected")
        
        select_btn = QPushButton("Open NWChem (.out)")
        select_btn.setIcon(QApplication.style().standardIcon(QStyle.SP_FileIcon))
        select_btn.clicked.connect(self.open_file)
        
        self.export_btn = QPushButton("Export to .dat")
        self.export_btn.setIcon(QApplication.style().standardIcon(QStyle.SP_DialogSaveButton))
        self.export_btn.setEnabled(False)
        self.export_btn.clicked.connect(self.export_data)

        header_layout.addWidget(select_btn)
        header_layout.addWidget(self.export_btn)
        header_layout.addWidget(self.file_label)
        header_layout.addStretch()
        layout.addLayout(header_layout)

        # Preview Area
        self.display = QTextEdit()
        self.display.setReadOnly(True)
        self.display.setFont(QFont("Courier New", 10))
        layout.addWidget(self.display)

    def open_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
             "Open NWChem Output",
            "",
            "Output Files (*.out *.log);;All Files (*)"
        )
        if file_path:
            self.file_label.setText(file_path.split('/')[-1])
            self.parse_nwchem_ir(file_path)

    def parse_nwchem_ir(self, file_path):
        """Searches for the IR intensity table in the NWChem output."""
        try:
            with open(file_path, 'r') as f:
                lines = f.readlines()

            captured_rows = []
            found_table = False
            start_parsing = False

            for line in lines:
                if "Projected Infra Red Intensities" in line:
                    found_table = True
                    continue
                
                # Look for the separator line to start capturing numeric data
                if found_table and "------" in line:
                    start_parsing = True
                    continue

                if start_parsing:
                    # If we hit a blank line or a different section, stop
                    if not line.strip() or "---" in line and len(captured_rows) > 0:
                        if len(captured_rows) > 0: break 
                    
                    # Regex to find: Mode, Freq, and the 4 intensity columns
                    # We handle the '||' separator by replacing it with space
                    clean_line = line.replace('||', ' ').strip()
                    parts = clean_line.split()
                    
                    # Ensure it's a data row (starts with an integer mode number)
                    if parts and parts[0].isdigit():
                        captured_rows.append(parts)

            if captured_rows:
                self.raw_data = captured_rows
                self.export_btn.setEnabled(True)
                
                # Format preview for the UI
                preview = "Mode;Freq[cm-1];AU;Debye;KM/mol;Arbitrary\n"
                preview += "\n".join([";".join(row) for row in captured_rows])
                self.display.setPlainText(preview)
            else:
                QMessageBox.warning(self, "Parse Error", "Could not find 'Projected Infra Red Intensities' table.")
                
        except Exception as e:
            self.display.setPlainText(f"Error reading file: {str(e)}")

    def export_data(self):
        if not self.raw_data:
            return

        save_path, _ = QFileDialog.getSaveFileName(self, "Save Data", "ir_intensities.dat", "Data Files (*.dat)")
        if save_path:
            try:
                with open(save_path, 'w') as f:
                    # Write Header
                    f.write("Mode;Freq;Intensity_AU;Intensity_Debye;Intensity_KMmol;Intensity_Arb\n")
                    for row in self.raw_data:
                        f.write(";".join(row) + "\n")
                QMessageBox.information(self, "Success", "File exported successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Could not save file: {e}")