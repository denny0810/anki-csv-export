# -*- coding: utf-8 -*-
"""
Enhanced CSV Export Plugin for Anki 25.09.2
Self-contained version with bundled Excel libraries
"""

import json
import csv
import codecs
import os
import sys
from pathlib import Path
from typing import List, Optional, Dict, Any

# Add plugin's libraries directory to Python path for local dependencies
# This ensures the plugin uses its own bundled libraries instead of system ones
_current_dir = Path(__file__).parent
_libraries_dir = _current_dir / "libraries"
if _libraries_dir.exists():
    if str(_libraries_dir) not in sys.path:
        sys.path.insert(0, str(_libraries_dir))
        print(f"[DEBUG] Added plugin libraries directory to Python path: {_libraries_dir}")
else:
    print(f"[DEBUG] Warning: libraries directory not found: {_libraries_dir}")

# Excel support imports (always available in self-contained version)
import openpyxl
from openpyxl import Workbook
openpyxl_version = getattr(openpyxl, '__version__', 'unknown')
print(f"[DEBUG] ✓ openpyxl available, version: {openpyxl_version}")

import xlwt
xlwt_version = getattr(xlwt, '__version__', 'unknown')
print(f"[DEBUG] ✓ xlwt available, version: {xlwt_version}")

from aqt import mw, gui_hooks
from aqt.browser import Browser
from aqt.qt import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QCheckBox, 
    QComboBox, QLabel, QGroupBox, QGridLayout, QFileDialog,
    QMessageBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QSpinBox, QFrame, QApplication, QAction, QWidget, Qt
)
from aqt.utils import showInfo, askUser, tooltip
from anki.utils import ids2str, splitFields

try:
    from anki.lang import _
except ImportError:
    # Fallback for older Anki versions
    def _(text):
        return text


class CsvExportConfig:
    """Configuration management for CSV export settings."""
    
    def __init__(self):
        self.config_path = Path(mw.addonManager.addonsFolder()) / "1234567890" / "config.json"
        self.default_config = {
            "export_format": "csv",
            "csv_separator": ",",
            "include_header": True,
            "include_tags": True,
            "include_template_name": True,
            "include_note_id": False,
            "encoding": "utf-8",
            "last_export_path": ""
        }
        self.config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default."""
        try:
            if self.config_path.exists():
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                # Merge with defaults to handle new config keys
                for key, value in self.default_config.items():
                    if key not in config:
                        config[key] = value
                return config
            else:
                return self.default_config.copy()
        except Exception as e:
            print(f"Failed to load config: {e}")
            return self.default_config.copy()
    
    def save_config(self):
        """Save configuration to file."""
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Failed to save config: {e}")


class CsvExportDialog(QDialog):
    """Main dialog for CSV export configuration."""
    
    def __init__(self, browser: Browser):
        super().__init__(browser)
        self.browser = browser
        self.config = CsvExportConfig()
        self.field_names = []
        self.field_details = []
        self.field_checkboxes = []
        # Get selected note IDs from browser
        self.selected_note_ids = self.get_selected_note_ids()
        self.setup_ui()
        self.load_field_names()
        self.setup_field_table()
        self.load_settings()
    
    def get_selected_note_ids(self) -> List[int]:
        """Get note IDs from selected cards in browser."""
        try:
            # Get selected card IDs from browser
            if hasattr(self.browser, 'mw') and self.browser.mw:
                # In newer Anki versions, get selected notes directly
                if hasattr(self.browser, 'selected_notes'):
                    return self.browser.selected_notes()
                
            # Fallback: get card IDs from browser selection
            card_ids = []
            if hasattr(self.browser, 'selected_cards'):
                card_ids = self.browser.selected_cards()
            elif hasattr(self.browser, 'card_ids'):
                card_ids = self.browser.card_ids()
            
            # Convert card IDs to note IDs
            note_ids = []
            for card_id in card_ids:
                try:
                    card = mw.col.get_card(card_id)
                    if card and card.id:
                        note_ids.append(card.nid)
                except:
                    # Try alternative method
                    try:
                        note_id = card_id // 1000  # Approximate conversion
                        if note_id not in note_ids:
                            note_ids.append(note_id)
                    except:
                        continue
            
            return note_ids
        except Exception as e:
            print(f"Failed to get selected note IDs: {e}")
            return []
    
    def get_note_type_for_notes(self, note_ids: List[int]) -> Optional[Dict]:
        """Get the note type (model) for the given note IDs."""
        try:
            if not note_ids:
                return None
                
            # Get the first note to determine its type
            note = mw.col.get_note(note_ids[0])
            if not note:
                return None
                
            # Get the model for this note
            if hasattr(note, 'mid'):
                model_id = note.mid
            elif hasattr(note, 'model') and hasattr(note.model, 'id'):
                model_id = note.model.id
            else:
                return None
                
            # Get the model from collection
            model = mw.col.models.get(model_id)
            return model
            
        except Exception as e:
            print(f"Failed to get note type: {e}")
            return None
    
    def setup_ui(self):
        """Setup the export dialog UI."""
        self.setWindowTitle(_("Export Notes"))
        self.setMinimumSize(500, 400)
        
        layout = QVBoxLayout(self)
        
        # Export options group
        options_group = QGroupBox(_("Export Options"))
        options_layout = QGridLayout(options_group)
        
        # Export format (all formats available in self-contained version)
        options_layout.addWidget(QLabel(_("Export Format:")), 0, 0)
        self.format_combo = QComboBox()
        format_options = [".csv", ".xlsx", ".xls"]
        self.format_combo.addItems(format_options)
        self.format_combo.currentTextChanged.connect(self.on_format_changed)
        options_layout.addWidget(self.format_combo, 0, 1, 1, 2)
        
        # CSV settings (only show for CSV format)
        csv_label = QLabel(_("CSV Separator:"))
        options_layout.addWidget(csv_label, 1, 0)
        self.separator_combo = QComboBox()
        self.separator_combo.addItems([_("Comma (,)"), _("Tab (\\t)"), _("Semicolon (;)"), _("Custom")])
        self.separator_combo.currentTextChanged.connect(self.on_separator_changed)
        options_layout.addWidget(self.separator_combo, 1, 1)
        
        self.custom_separator_edit = QComboBox()
        self.custom_separator_edit.setEditable(True)
        self.custom_separator_edit.setEnabled(False)
        options_layout.addWidget(self.custom_separator_edit, 1, 2)
        
        # Encoding (only show for CSV format)
        encoding_label = QLabel(_("Encoding:"))
        options_layout.addWidget(encoding_label, 2, 0)
        self.encoding_combo = QComboBox()
        self.encoding_combo.addItems(["UTF-8", "UTF-8 with BOM", "ASCII"])
        options_layout.addWidget(self.encoding_combo, 2, 1)
        
        # Store references to CSV-specific widgets for showing/hiding
        self.csv_widgets = [csv_label, self.separator_combo, self.custom_separator_edit, encoding_label, self.encoding_combo]
        
        # Include options
        self.include_header = QCheckBox(_("Include column headers"))
        options_layout.addWidget(self.include_header, 3, 0, 1, 3)
        
        self.include_tags = QCheckBox(_("Include tags column"))
        options_layout.addWidget(self.include_tags, 4, 0, 1, 3)
        
        self.include_template_name = QCheckBox(_("Include template name column"))
        options_layout.addWidget(self.include_template_name, 5, 0, 1, 3)
        
        self.include_note_id = QCheckBox(_("Include note ID column"))
        options_layout.addWidget(self.include_note_id, 6, 0, 1, 3)
        
        layout.addWidget(options_group)
        
        # File output group
        file_group = QGroupBox(_("File Output"))
        file_layout = QVBoxLayout(file_group)
        
        file_path_layout = QHBoxLayout()
        self.file_path_label = QLabel(_("No file selected"))
        file_path_layout.addWidget(self.file_path_label)
        
        self.browse_btn = QPushButton(_("Browse..."))
        self.browse_btn.clicked.connect(self.browse_file)
        file_path_layout.addWidget(self.browse_btn)
        
        file_layout.addLayout(file_path_layout)
        layout.addWidget(file_group)
        
        # Field selection group
        field_group = QGroupBox(_("Field Selection"))
        field_layout = QVBoxLayout(field_group)
        
        # Field selection table
        self.field_table = QTableWidget()
        self.field_table.setColumnCount(3)
        self.field_table.setHorizontalHeaderLabels([_("Select"), _("Field Name"), _("Order")])
        self.field_table.horizontalHeader().setStretchLastSection(True)
        self.field_table.verticalHeader().setVisible(False)
        
        # Add move up/down buttons
        field_buttons = QHBoxLayout()
        self.move_up_btn = QPushButton(_("Move Up"))
        self.move_up_btn.clicked.connect(self.move_field_up)
        field_buttons.addWidget(self.move_up_btn)
        
        self.move_down_btn = QPushButton(_("Move Down"))
        self.move_down_btn.clicked.connect(self.move_field_down)
        field_buttons.addWidget(self.move_down_btn)
        
        field_buttons.addStretch()
        self.select_all_btn = QPushButton(_("Select All"))
        self.select_all_btn.clicked.connect(self.select_all_fields)
        field_buttons.addWidget(self.select_all_btn)
        
        self.select_none_btn = QPushButton(_("Select None"))
        self.select_none_btn.clicked.connect(self.select_no_fields)
        field_buttons.addWidget(self.select_none_btn)
        
        field_layout.addWidget(self.field_table)
        field_layout.addLayout(field_buttons)
        layout.addWidget(field_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.export_btn = QPushButton(_("Export"))
        self.export_btn.clicked.connect(self.do_export)
        button_layout.addWidget(self.export_btn)
        
        self.cancel_btn = QPushButton(_("Cancel"))
        self.cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_btn)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
    
    def on_format_changed(self, text: str):
        """Handle format selection change."""
        # Show/hide CSV-specific options
        is_csv = text == ".csv"
        for widget in self.csv_widgets:
            widget.setVisible(is_csv)
        
        # Update file browser if needed
        self.update_file_filter()
    
    def on_separator_changed(self, text: str):
        """Handle separator selection change."""
        self.custom_separator_edit.setEnabled(text == _("Custom"))
    
    def update_file_filter(self):
        """Update file filter based on selected format."""
        format_text = self.format_combo.currentText()
        if format_text == ".csv":
            file_filter = "CSV Files (*.csv);;All Files (*)"
        elif format_text == ".xlsx":
            file_filter = "Excel Files (*.xlsx);;All Files (*)"
        elif format_text == ".xls":
            file_filter = "Excel Files (*.xls);;All Files (*)"
        else:
            file_filter = "All Files (*)"
        
        return file_filter
    
    def browse_file(self):
        """Browse for output file."""
        file_filter = self.update_file_filter()
        
        filename, selected_filter = QFileDialog.getSaveFileName(
            self, 
            _("Save Export File"), 
            self.config.config.get("last_export_path", ""),
            file_filter
        )
        
        if filename:
            format_text = self.format_combo.currentText()
            # Add appropriate extension if not present
            if format_text == ".csv" and not filename.endswith('.csv'):
                filename += '.csv'
            elif format_text == ".xlsx" and not filename.endswith('.xlsx'):
                filename += '.xlsx'
            elif format_text == ".xls" and not filename.endswith('.xls'):
                filename += '.xls'
            
            self.file_path_label.setText(filename)
            self.config.config["last_export_path"] = str(Path(filename).parent)
    
    def setup_field_table(self):
        """Setup the field selection table."""
        self.field_table.setRowCount(len(self.field_names))
        
        for i, field_name in enumerate(self.field_names):
            # Checkbox for selection
            checkbox = QCheckBox()
            checkbox.setChecked(True)  # Default: all fields selected
            
            # Field name
            name_item = QTableWidgetItem(str(field_name))
            
            # Order indicator
            order_item = QTableWidgetItem(str(i + 1))
            order_item.setTextAlignment(1)  # Center alignment
            
            self.field_table.setItem(i, 0, None)  # Placeholder for checkbox
            self.field_table.setItem(i, 1, name_item)
            self.field_table.setItem(i, 2, order_item)
            
            # Store checkbox in a separate structure
            if not hasattr(self, 'field_checkboxes'):
                self.field_checkboxes = []
            self.field_checkboxes.append(checkbox)
            
            # Create a container widget for checkbox
            container = QWidget()
            layout = QHBoxLayout(container)
            layout.addWidget(checkbox)
            layout.setAlignment(Qt.AlignmentFlag.AlignCenter)  # Center alignment
            self.field_table.setCellWidget(i, 0, container)
    
    def move_field_up(self):
        """Move selected field up."""
        current_row = self.field_table.currentRow()
        if current_row > 0:
            self.swap_fields(current_row, current_row - 1)
            self.field_table.setCurrentCell(current_row - 1, 1)
    
    def move_field_down(self):
        """Move selected field down."""
        current_row = self.field_table.currentRow()
        if current_row < self.field_table.rowCount() - 1:
            self.swap_fields(current_row, current_row + 1)
            self.field_table.setCurrentCell(current_row + 1, 1)
    
    def swap_fields(self, row1, row2):
        """Swap two fields in the table."""
        if row1 == row2:
            return
            
        # Get current field data
        row1_checkbox = self.field_checkboxes[row1]
        row1_name = self.field_table.item(row1, 1).text()
        row1_order = self.field_table.item(row1, 2).text()
        
        row2_checkbox = self.field_checkboxes[row2]
        row2_name = self.field_table.item(row2, 1).text()
        row2_order = self.field_table.item(row2, 2).text()
        
        # Swap in UI
        # Update checkboxes
        temp_checked = row1_checkbox.isChecked()
        row1_checkbox.setChecked(row2_checkbox.isChecked())
        row2_checkbox.setChecked(temp_checked)
        
        # Update name items
        self.field_table.item(row1, 1).setText(row2_name)
        self.field_table.item(row2, 1).setText(row1_name)
        
        # Update order items
        self.field_table.item(row1, 2).setText(row2_order)
        self.field_table.item(row2, 2).setText(row1_order)
        
        # Update checkbox array
        self.field_checkboxes[row1], self.field_checkboxes[row2] = \
            self.field_checkboxes[row2], self.field_checkboxes[row1]
    
    def select_all_fields(self):
        """Select all fields."""
        for checkbox in self.field_checkboxes:
            checkbox.setChecked(True)
    
    def select_no_fields(self):
        """Deselect all fields."""
        for checkbox in self.field_checkboxes:
            checkbox.setChecked(False)
    
    def get_selected_fields(self):
        """Get list of selected field names in their current order."""
        selected_fields = []
        for i, checkbox in enumerate(self.field_checkboxes):
            if checkbox.isChecked():
                field_name = self.field_table.item(i, 1).text()
                selected_fields.append(field_name)
        return selected_fields
    
    def get_field_order(self):
        """Get the current order of all fields."""
        return [self.field_table.item(i, 1).text() for i in range(self.field_table.rowCount())]
    
    def load_field_names(self):
        """Load available field names from the selected notes."""
        try:
            # Get note type from selected notes first
            model = self.get_note_type_for_notes(self.selected_note_ids)
            
            if not model:
                # Fallback: get field names from the first available note type
                try:
                    if hasattr(mw.col, 'models') and mw.col.models:
                        model = mw.col.models.first()
                except:
                    pass
                
                if not model:
                    try:
                        models = mw.col.models.all()
                        if models:
                            model = models[0]
                    except:
                        pass
            
            if model:
                # Check if model is a dictionary (old API) or object (new API)
                if isinstance(model, dict):
                    # Old API format
                    if 'flds' in model:
                        # Keep original order from model definition
                        self.field_names = [f['name'] for f in model['flds']]
                        self.field_details = model.get('flds', [])
                    else:
                        # Fallback for model without flds
                        self.field_names = [_("Field 1"), _("Field 2"), _("Field 3")]
                        self.field_details = []
                else:
                    # New API format (object)
                    try:
                        if hasattr(model, 'fields') and model.fields:
                            self.field_names = [fld.name for fld in model.fields]
                            # Create field details for compatibility
                            self.field_details = [{'name': fld.name, 'ord': fld.ord} for fld in model.fields]
                        else:
                            # Fallback field names
                            self.field_names = [_("Field 1"), _("Field 2"), _("Field 3")]
                            self.field_details = []
                    except Exception as e:
                        print(f"Error accessing model fields: {e}")
                        self.field_names = [_("Field 1"), _("Field 2"), _("Field 3")]
                        self.field_details = []
            else:
                # Default field names if no model found
                self.field_names = [_("Field 1"), _("Field 2"), _("Field 3")]
                self.field_details = []
                
        except Exception as e:
            print(f"Failed to load field names: {e}")
            # Use default field names
            self.field_names = [_("Field 1"), _("Field 2"), _("Field 3")]
            self.field_details = []
    
    def load_settings(self):
        """Load saved settings into the dialog."""
        cfg = self.config.config
        
        # Export format
        format_option = cfg.get("export_format", "csv")
        available_formats = []
        for i in range(self.format_combo.count()):
            available_formats.append(self.format_combo.itemText(i))
        
        if format_option == "csv" and ".csv" in available_formats:
            self.format_combo.setCurrentText(".csv")
        elif format_option == "xlsx" and ".xlsx" in available_formats:
            self.format_combo.setCurrentText(".xlsx")
        elif format_option == "xls" and ".xls" in available_formats:
            self.format_combo.setCurrentText(".xls")
        else:
            # Fallback to first available format
            self.format_combo.setCurrentText(".csv")
        
        # CSV separator
        separator = cfg.get("csv_separator", ",")
        if separator == ",":
            self.separator_combo.setCurrentText(_("Comma (,)"))
        elif separator == "\t":
            self.separator_combo.setCurrentText(_("Tab (\\t)"))
        elif separator == ";":
            self.separator_combo.setCurrentText(_("Semicolon (;)"))
        else:
            self.separator_combo.setCurrentText(_("Custom"))
            self.custom_separator_edit.setCurrentText(separator)
        
        # Include options
        self.include_header.setChecked(cfg.get("include_header", True))
        self.include_tags.setChecked(cfg.get("include_tags", True))
        self.include_template_name.setChecked(cfg.get("include_template_name", True))
        self.include_note_id.setChecked(cfg.get("include_note_id", False))
        
        # File path
        if cfg.get("last_export_path"):
            self.file_path_label.setText(_("Using last path"))
        
        # Show/hide CSV options based on format
        self.on_format_changed(self.format_combo.currentText())
    
    def save_settings(self):
        """Save settings from the dialog."""
        cfg = self.config.config
        
        # Export format
        format_text = self.format_combo.currentText()
        if format_text == ".csv":
            cfg["export_format"] = "csv"
        elif format_text == ".xlsx":
            cfg["export_format"] = "xlsx"
        elif format_text == ".xls":
            cfg["export_format"] = "xls"
        
        # CSV separator
        separator_text = self.separator_combo.currentText()
        if separator_text == _("Comma (,)") or "Comma" in separator_text:
            cfg["csv_separator"] = ","
        elif separator_text == _("Tab (\\t)") or "Tab" in separator_text:
            cfg["csv_separator"] = "\t"
        elif separator_text == _("Semicolon (;)") or "Semicolon" in separator_text:
            cfg["csv_separator"] = ";"
        else:
            cfg["csv_separator"] = self.custom_separator_edit.currentText()
        
        # Include options
        cfg["include_header"] = self.include_header.isChecked()
        cfg["include_tags"] = self.include_tags.isChecked()
        cfg["include_template_name"] = self.include_template_name.isChecked()
        cfg["include_note_id"] = self.include_note_id.isChecked()
        
        self.config.save_config()
    
    def do_export(self):
        """Perform the export."""
        if not self.file_path_label.text() or self.file_path_label.text() == _("No file selected"):
            QMessageBox.warning(self, _("Warning"), _("Please select an output file."))
            return
        
        try:
            self.save_settings()
            self.export_notes()
            
            # Format-specific success message
            format_text = self.format_combo.currentText()
            if format_text == ".csv":
                showInfo(_("Successfully exported notes to CSV."))
            elif format_text == ".xlsx":
                showInfo(_("Successfully exported notes to Excel XLSX."))
            elif format_text == ".xls":
                showInfo(_("Successfully exported notes to Excel XLS."))
            else:
                showInfo(_("Successfully exported notes."))
            
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, _("Error"), _("Export failed: ") + str(e))
    
    def export_notes(self):
        """Export selected notes to file."""
        # Get selected card IDs
        card_ids = self.browser.table.get_selected_card_ids()
        if not card_ids:
            raise Exception(_("No cards selected."))
        
        # Get unique note IDs
        note_ids = set()
        for row in mw.col.db.execute(
            f"SELECT nid FROM cards WHERE id IN {ids2str(card_ids)}"
        ):
            note_ids.add(row[0])
        
        if not note_ids:
            raise Exception(_("No notes found."))
        
        # Prepare data
        notes_data = self.prepare_notes_data(note_ids)
        
        # Write to file in the selected format
        self.write_export(notes_data)
    
    def prepare_notes_data(self, note_ids: set) -> List[List[str]]:
        """Prepare notes data for CSV export."""
        data = []
        
        try:
            # Get note data with better error handling
            query = f"SELECT id, flds, tags, mid FROM notes WHERE id IN {ids2str(note_ids)}"
            notes_result = mw.col.db.execute(query)
            
            for row in notes_result:
                try:
                    nid, flds, tags, mid = row
                    did = None  # did no longer available in notes table in Anki 25.09.2
                    
                    # Split fields
                    fields = splitFields(flds)
                    
                    # Get template name
                    template_name = ""
                    if self.config.config.get("include_template_name") and mid:
                        try:
                            model = mw.col.models.get(mid)
                            if model and 'name' in model:
                                template_name = model['name']
                        except:
                            template_name = str(mid)
                    
                    # Prepare row
                    row_data = []
                    
                    # Optional note ID
                    if self.config.config.get("include_note_id"):
                        row_data.append(str(nid))
                    
                    # Add selected fields in user-defined order
                    selected_fields = self.get_selected_fields()
                    field_order = self.get_field_order()
                    
                    if selected_fields:
                        # Create mapping from field index to field name
                        field_name_to_index = {}
                        if len(self.field_names) > 0:
                            for i, name in enumerate(self.field_names):
                                field_name_to_index[name] = i
                        
                        # Add fields in the order specified by user
                        for field_name in selected_fields:
                            field_index = field_name_to_index.get(field_name, 0)
                            if field_index < len(fields):
                                field_content = str(fields[field_index])
                                # Replace Anki field separators
                                row_data.append(field_content.replace("\x1f", "\t").replace("\x1e", "\n"))
                            else:
                                # Field not found, add empty string
                                row_data.append("")
                    else:
                        # No fields selected, add all fields in original order
                        for field in fields:
                            field_content = str(field)
                            # Replace Anki field separators
                            row_data.append(field_content.replace("\x1f", "\t").replace("\x1e", "\n"))
                    
                    # Optional metadata
                    if self.config.config.get("include_template_name"):
                        row_data.append(template_name)
                    
                    if self.config.config.get("include_tags"):
                        row_data.append(str(tags).strip())
                    
                    data.append(row_data)
                    
                except Exception as e:
                    print(f"Error processing note {nid}: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error executing query: {e}")
            raise Exception(f"Failed to prepare notes data: {e}")
        
        return data
    
    def get_header(self) -> List[str]:
        """Create header row based on current settings."""
        include_header = self.config.config.get("include_header", True)
        
        if not include_header:
            return []
        
        header = []
        
        # Note ID
        if self.config.config.get("include_note_id"):
            header.append(_("Note ID"))
        
        # Fields - use selected field names in user-defined order
        selected_fields = self.get_selected_fields()
        if selected_fields:
            header.extend([str(name) for name in selected_fields])
        else:
            # No fields selected, use all field names
            header.extend([str(name) for name in self.field_names])
        
        # Metadata
        if self.config.config.get("include_template_name"):
            header.append(_("Template Name"))
        
        if self.config.config.get("include_tags"):
            header.append(_("Tags"))
        
        return header

    def write_export(self, data: List[List[str]]):
        """Write data to file in the selected format."""
        format_text = self.format_combo.currentText()
        
        if format_text == ".csv":
            self.write_csv(data)
        elif format_text == ".xlsx":
            self.write_xlsx(data)
        elif format_text == ".xls":
            self.write_xls(data)
        else:
            raise Exception(_("Unsupported export format: ") + format_text)

    def write_csv(self, data: List[List[str]]):
        """Write data to CSV file."""
        filename = self.file_path_label.text()
        separator = self.config.config.get("csv_separator", ",")
        encoding = self.config.config.get("encoding", "utf-8")
        
        # Determine encoding
        if encoding == "UTF-8 with BOM":
            encoding = "utf-8-sig"
        else:
            encoding = "utf-8"
        
        header = self.get_header()
        
        # Write file
        try:
            with codecs.open(filename, "w", encoding=encoding) as f:
                writer = csv.writer(f, lineterminator="\n", 
                                  delimiter=separator, quoting=csv.QUOTE_MINIMAL)
                
                if header:
                    writer.writerow(header)
                
                for row in data:
                    # Convert None to empty string
                    row = [str(cell) if cell is not None else "" for cell in row]
                    writer.writerow(row)
        except Exception as e:
            print(f"Error writing CSV file: {e}")
            raise Exception(f"Failed to write CSV file: {e}")

    def write_xlsx(self, data: List[List[str]]):
        """Write data to Excel XLSX file."""
        filename = self.file_path_label.text()
        header = self.get_header()
        
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = "Anki Export"
            
            # Add header
            if header:
                for col, cell_value in enumerate(header, 1):
                    ws.cell(row=1, column=col, value=cell_value)
            
            # Add data
            for row_idx, row in enumerate(data, 2):
                # Convert None to empty string
                row = [str(cell) if cell is not None else "" for cell in row]
                for col_idx, cell_value in enumerate(row, 1):
                    ws.cell(row=row_idx, column=col_idx, value=cell_value)
            
            wb.save(filename)
        except Exception as e:
            print(f"Error writing XLSX file: {e}")
            raise Exception(f"Failed to write XLSX file: {e}")

    def write_xls(self, data: List[List[str]]):
        """Write data to Excel XLS file."""
        filename = self.file_path_label.text()
        header = self.get_header()
        
        try:
            wb = xlwt.Workbook()
            ws = wb.add_sheet("Anki Export")
            
            # Add header
            if header:
                for col, cell_value in enumerate(header):
                    ws.write(0, col, cell_value)
            
            # Add data
            for row_idx, row in enumerate(data, 1):
                # Convert None to empty string
                row = [str(cell) if cell is not None else "" for cell in row]
                for col_idx, cell_value in enumerate(row):
                    ws.write(row_idx, col_idx, cell_value)
            
            wb.save(filename)
        except Exception as e:
            print(f"Error writing XLS file: {e}")
            raise Exception(f"Failed to write XLS file: {e}")


def on_csv_export(browser: Browser):
    """Handle CSV export action."""
    dialog = CsvExportDialog(browser)
    dialog.exec()


def setup_browser_menu(browser: Browser):
    """Setup the browser menu with CSV export option."""
    action = QAction(_("Export Notes to CSV..."), browser)
    action.triggered.connect(lambda: on_csv_export(browser))
    
    # Add to Edit menu (export area)
    browser.form.menuEdit.addAction(action)


def setup_export_menu():
    """Setup export menu integration."""
    # Add menu item to File > Export
    if hasattr(mw, "form") and hasattr(mw.form, "menuFile"):
        action = QAction(_("Export Notes to CSV (Enhanced)..."), mw)
        action.triggered.connect(lambda: csv_export_from_menu())
        mw.form.menuFile.addAction(action)


def csv_export_from_menu():
    """Export from main menu."""
    if not mw.col:
        return
    
    try:
        browser = Browser(mw)
        dialog = CsvExportDialog(browser)
        if dialog.exec():
            showInfo(_("Export completed successfully!"))
        browser.close()
    except Exception as e:
        showInfo(_("Export failed: ") + str(e))


def setup_hooks():
    """Setup all hooks and integrations."""
    # Browser menu
    gui_hooks.browser_menus_did_init.append(setup_browser_menu)
    
    # Export menu (experimental)
    try:
        gui_hooks.export_did_init.append(setup_export_menu)
    except:
        pass  # Hook might not exist in this version


# Initialize the plugin
if __name__ == "__main__":
    setup_hooks()
else:
    setup_hooks()