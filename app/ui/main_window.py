from __future__ import annotations

from pathlib import Path
from typing import Optional

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, Qt
from PyQt6.QtGui import QAction, QCloseEvent, QFileSystemModel, QFont, QTextCursor
from PyQt6.QtWidgets import (
    QDockWidget,
    QFileDialog,
    QMainWindow,
    QMessageBox,
    QStatusBar,
    QTabWidget,
    QTreeView,
    QVBoxLayout,
    QWidget,
)

from app import file_ops
from app.theme import stylesheet
from app.ui.code_editor import CodeEditor
from app.ui.search_panel import SearchPanel


FILE_FILTER = "Supported Files (*.txt *.py *.md);;Text Files (*.txt);;Python Files (*.py);;Markdown Files (*.md);;All Files (*)"


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("BlushPad - Pink Text Editor")
        self.resize(1280, 840)
        self.setStyleSheet(stylesheet())
        self._setup_font()

        self.tabs = QTabWidget()
        self.tabs.setMovable(True)
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(lambda _: self.update_status())

        self.search_panel = SearchPanel(
            self.find_next_text, self.replace_one_text, self.replace_all_text
        )
        self.search_panel.setVisible(False)

        root = QWidget()
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(12, 12, 12, 12)
        root_layout.setSpacing(10)
        root_layout.addWidget(self.search_panel)
        root_layout.addWidget(self.tabs)
        self.setCentralWidget(root)

        self._create_status_bar()
        self._create_file_explorer()
        self._create_menus()
        self.new_tab()

    def _setup_font(self) -> None:
        font = QFont("Segoe UI")
        font.setPointSize(10)
        self.setFont(font)

    def _create_status_bar(self) -> None:
        status = QStatusBar(self)
        self.setStatusBar(status)
        self.update_status("Ready")

    def _create_file_explorer(self) -> None:
        self.file_model = QFileSystemModel(self)
        self.file_model.setRootPath(str(Path.home()))
        self.file_model.setNameFilters(["*.txt", "*.py", "*.md"])
        self.file_model.setNameFilterDisables(False)

        self.file_tree = QTreeView()
        self.file_tree.setModel(self.file_model)
        self.file_tree.setRootIndex(self.file_model.index(str(Path.home())))
        self.file_tree.setAlternatingRowColors(True)
        self.file_tree.setHeaderHidden(True)
        self.file_tree.doubleClicked.connect(self._open_from_tree)

        for i in range(1, self.file_model.columnCount()):
            self.file_tree.hideColumn(i)

        self.file_dock = QDockWidget("Files", self)
        self.file_dock.setWidget(self.file_tree)
        self.file_dock.setFeatures(
            QDockWidget.DockWidgetFeature.DockWidgetMovable
            | QDockWidget.DockWidgetFeature.DockWidgetFloatable
        )
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.file_dock)

    def _create_menus(self) -> None:
        menu = self.menuBar()
        file_menu = menu.addMenu("File")
        edit_menu = menu.addMenu("Edit")
        view_menu = menu.addMenu("View")
        help_menu = menu.addMenu("Help")

        file_menu.addAction(self._action("New", "Ctrl+N", self.new_tab))
        file_menu.addAction(self._action("Open...", "Ctrl+O", self.open_file_dialog))
        file_menu.addAction(self._action("Save", "Ctrl+S", self.save_current))
        file_menu.addAction(self._action("Save As...", "Ctrl+Shift+S", self.save_current_as))
        file_menu.addSeparator()
        file_menu.addAction(self._action("Close Tab", "Ctrl+W", self.close_current_tab))
        file_menu.addAction(self._action("Exit", "Alt+F4", self.close))

        edit_menu.addAction(self._action("Undo", "Ctrl+Z", lambda: self.with_editor(lambda e: e.undo())))
        edit_menu.addAction(self._action("Redo", "Ctrl+Y", lambda: self.with_editor(lambda e: e.redo())))
        edit_menu.addSeparator()
        edit_menu.addAction(self._action("Cut", "Ctrl+X", lambda: self.with_editor(lambda e: e.cut())))
        edit_menu.addAction(self._action("Copy", "Ctrl+C", lambda: self.with_editor(lambda e: e.copy())))
        edit_menu.addAction(self._action("Paste", "Ctrl+V", lambda: self.with_editor(lambda e: e.paste())))
        edit_menu.addSeparator()
        edit_menu.addAction(self._action("Search and Replace", "Ctrl+F", self.toggle_search_panel))

        wrap_action = self._action("Word Wrap", "Alt+Z", self.toggle_word_wrap, checkable=True)
        wrap_action.setChecked(False)
        view_menu.addAction(wrap_action)
        view_menu.addAction(self._action("Toggle File Explorer", "Ctrl+B", self.file_dock.setVisible, checkable=True, initial=True))

        help_menu.addAction(self._action("About", "", self.show_about))

    def _action(
        self,
        label: str,
        shortcut: str,
        callback,
        checkable: bool = False,
        initial: bool = False,
    ) -> QAction:
        action = QAction(label, self)
        if shortcut:
            action.setShortcut(shortcut)
        action.setCheckable(checkable)
        if checkable:
            action.setChecked(initial)
            action.triggered.connect(callback)
        else:
            action.triggered.connect(callback)
        return action

    def current_editor(self) -> Optional[CodeEditor]:
        widget = self.tabs.currentWidget()
        return widget if isinstance(widget, CodeEditor) else None

    def with_editor(self, fn) -> None:
        editor = self.current_editor()
        if editor:
            fn(editor)
            self.update_status()

    def new_tab(self, content: str = "", file_path: Optional[str] = None) -> None:
        editor = CodeEditor()
        editor.setPlainText(content)
        editor.configure_for_path(file_path)
        editor.cursorPositionChanged.connect(self.update_status)
        editor.document().modificationChanged.connect(lambda _: self._refresh_tab_title(editor))
        tab_name = Path(file_path).name if file_path else "Untitled"
        idx = self.tabs.addTab(editor, tab_name)
        self.tabs.setCurrentIndex(idx)
        editor.document().setModified(False)
        self._refresh_tab_title(editor)
        self.fade_in_widget(editor)
        self.update_status()

    def close_tab(self, index: int) -> None:
        widget = self.tabs.widget(index)
        if isinstance(widget, CodeEditor) and not self._confirm_discard(widget):
            return
        self.tabs.removeTab(index)
        if self.tabs.count() == 0:
            self.new_tab()
        self.update_status()

    def close_current_tab(self) -> None:
        self.close_tab(self.tabs.currentIndex())

    def open_file_dialog(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(self, "Open File", str(Path.home()), FILE_FILTER)
        if not file_path:
            return
        self.open_file(file_path)

    def _open_from_tree(self, index) -> None:
        file_path = self.file_model.filePath(index)
        if Path(file_path).is_file():
            self.open_file(file_path)

    def open_file(self, file_path: str) -> None:
        if not file_ops.is_supported(file_path):
            QMessageBox.warning(self, "Unsupported File", "Only .txt, .py, and .md files are supported.")
            return
        try:
            content = file_ops.read_text(file_path)
        except OSError as exc:
            QMessageBox.critical(self, "Open Failed", f"Could not open file:\n{exc}")
            return

        for i in range(self.tabs.count()):
            editor = self.tabs.widget(i)
            if isinstance(editor, CodeEditor) and editor.file_path == file_path:
                self.tabs.setCurrentIndex(i)
                return

        self.new_tab(content=content, file_path=file_path)

    def save_current(self) -> None:
        editor = self.current_editor()
        if not editor:
            return
        if editor.file_path is None:
            self.save_current_as()
            return
        self._save_editor_to_path(editor, editor.file_path)

    def save_current_as(self) -> None:
        editor = self.current_editor()
        if not editor:
            return
        default = editor.file_path or str(Path.home() / "untitled.txt")
        file_path, _ = QFileDialog.getSaveFileName(self, "Save File", default, FILE_FILTER)
        if not file_path:
            return
        if Path(file_path).suffix.lower() not in file_ops.SUPPORTED_EXTENSIONS:
            file_path += ".txt"
        self._save_editor_to_path(editor, file_path)

    def _save_editor_to_path(self, editor: CodeEditor, path: str) -> None:
        try:
            file_ops.write_text(path, editor.toPlainText())
        except OSError as exc:
            QMessageBox.critical(self, "Save Failed", f"Could not save file:\n{exc}")
            return

        editor.configure_for_path(path)
        editor.document().setModified(False)
        self._refresh_tab_title(editor)
        self.update_status("Saved")

    def toggle_word_wrap(self, enabled: bool) -> None:
        self.with_editor(lambda e: e.set_wrap_enabled(enabled))

    def toggle_search_panel(self) -> None:
        visible = not self.search_panel.isVisible()
        self.search_panel.setVisible(visible)
        self.fade_in_widget(self.search_panel)

    def find_next_text(self, needle: str) -> None:
        if not needle:
            return
        editor = self.current_editor()
        if not editor:
            return
        found = editor.find(needle)
        if not found:
            cursor = editor.textCursor()
            cursor.movePosition(QTextCursor.MoveOperation.Start)
            editor.setTextCursor(cursor)
            editor.find(needle)

    def replace_one_text(self, needle: str, replacement: str) -> None:
        if not needle:
            return
        editor = self.current_editor()
        if not editor:
            return
        cursor = editor.textCursor()
        if cursor.hasSelection() and cursor.selectedText() == needle:
            cursor.insertText(replacement)
        self.find_next_text(needle)

    def replace_all_text(self, needle: str, replacement: str) -> None:
        if not needle:
            return
        editor = self.current_editor()
        if not editor:
            return
        text = editor.toPlainText()
        editor.setPlainText(text.replace(needle, replacement))
        self.update_status("Replaced all")

    def fade_in_widget(self, widget: QWidget) -> None:
        animation = QPropertyAnimation(widget, b"windowOpacity", self)
        animation.setDuration(220)
        animation.setStartValue(0.88)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.Type.InOutQuad)
        animation.start()
        self._last_animation = animation

    def _refresh_tab_title(self, editor: CodeEditor) -> None:
        index = self.tabs.indexOf(editor)
        if index == -1:
            return
        name = Path(editor.file_path).name if editor.file_path else "Untitled"
        if editor.document().isModified():
            name = f"*{name}"
        self.tabs.setTabText(index, name)
        self.update_status()

    def _confirm_discard(self, editor: CodeEditor) -> bool:
        if not editor.document().isModified():
            return True
        name = Path(editor.file_path).name if editor.file_path else "Untitled"
        reply = QMessageBox.question(
            self,
            "Unsaved Changes",
            f"Save changes to {name}?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No
            | QMessageBox.StandardButton.Cancel,
        )
        if reply == QMessageBox.StandardButton.Cancel:
            return False
        if reply == QMessageBox.StandardButton.Yes:
            self._save_before_close(editor)
            return not editor.document().isModified()
        return True

    def _save_before_close(self, editor: CodeEditor) -> None:
        self.tabs.setCurrentWidget(editor)
        self.save_current()

    def update_status(self, message: str = "") -> None:
        editor = self.current_editor()
        if not editor:
            self.statusBar().showMessage("No file open")
            return
        cursor = editor.textCursor()
        line = cursor.blockNumber() + 1
        col = cursor.positionInBlock() + 1
        lines = editor.blockCount()
        file_name = Path(editor.file_path).name if editor.file_path else "Untitled"
        prefix = f"{message} | " if message else ""
        self.statusBar().showMessage(
            f"{prefix}File: {file_name} | Cursor: Ln {line}, Col {col} | Total Lines: {lines}"
        )

    def show_about(self) -> None:
        QMessageBox.information(
            self,
            "About BlushPad",
            "BlushPad is a modern pink-themed text editor built with PyQt6.\n"
            "Supports .txt, .py, .md files with tabs, line numbers, undo/redo, search, and syntax highlighting.",
        )

    def closeEvent(self, event: QCloseEvent) -> None:
        for i in range(self.tabs.count()):
            editor = self.tabs.widget(i)
            if isinstance(editor, CodeEditor) and not self._confirm_discard(editor):
                event.ignore()
                return
        event.accept()
