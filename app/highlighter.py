from PyQt6.QtCore import QRegularExpression
from PyQt6.QtGui import QColor, QFont, QTextCharFormat, QSyntaxHighlighter


class PythonHighlighter(QSyntaxHighlighter):
    def __init__(self, parent) -> None:
        super().__init__(parent)
        self.rules = []
        self._init_rules()

    def _init_rules(self) -> None:
        keyword_format = QTextCharFormat()
        keyword_format.setForeground(QColor("#B24A70"))
        keyword_format.setFontWeight(QFont.Weight.Bold)
        keywords = [
            "and",
            "as",
            "assert",
            "break",
            "class",
            "continue",
            "def",
            "del",
            "elif",
            "else",
            "except",
            "False",
            "finally",
            "for",
            "from",
            "global",
            "if",
            "import",
            "in",
            "is",
            "lambda",
            "None",
            "nonlocal",
            "not",
            "or",
            "pass",
            "raise",
            "return",
            "True",
            "try",
            "while",
            "with",
            "yield",
        ]
        self.rules.extend([(QRegularExpression(rf"\b{kw}\b"), keyword_format) for kw in keywords])

        string_format = QTextCharFormat()
        string_format.setForeground(QColor("#8C5A8D"))
        self.rules.append((QRegularExpression(r"\".*?\""), string_format))
        self.rules.append((QRegularExpression(r"\'.*?\'"), string_format))

        comment_format = QTextCharFormat()
        comment_format.setForeground(QColor("#9D8DA3"))
        self.rules.append((QRegularExpression(r"#[^\n]*"), comment_format))

        number_format = QTextCharFormat()
        number_format.setForeground(QColor("#D7797B"))
        self.rules.append((QRegularExpression(r"\b\d+\b"), number_format))

        func_format = QTextCharFormat()
        func_format.setForeground(QColor("#7F5BA5"))
        self.rules.append((QRegularExpression(r"\b[A-Za-z_][A-Za-z0-9_]*(?=\()"), func_format))

    def highlightBlock(self, text: str) -> None:
        for pattern, text_format in self.rules:
            iterator = pattern.globalMatch(text)
            while iterator.hasNext():
                match = iterator.next()
                self.setFormat(match.capturedStart(), match.capturedLength(), text_format)
