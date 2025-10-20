import re
from typing import Iterator, List, Tuple


Token = Tuple[str, str]


TOKEN_SPEC = [
    ("NUMBER", r"\d+(?:\.\d+)?"),
    ("STRING", r'"[^"\\]*(?:\\.[^"\\]*)*"'),
    ("ID", r"[A-Za-z_][A-Za-z0-9_]*"),
    ("OP", r"[+\-*/^=(),{}\[\]]"),
    ("NEWLINE", r"\n"),
    ("SKIP", r"[ \t\r]+"),
    ("COMMENT", r"//.*?$"),
]

MASTER_RE = re.compile(
    "|".join(f"(?P<{name}>{pattern})" for name, pattern in TOKEN_SPEC),
    re.MULTILINE,
)


KEYWORDS = {
    "model",
    "simulate",
    "over",
    "years",
    "plot",
    "vs",
    "time",
    "import",
    "from",
    "generate_report",
}


def tokenize(text: str) -> List[Token]:
    tokens: List[Token] = []
    for m in MASTER_RE.finditer(text):
        kind = m.lastgroup or ""
        value = m.group()
        if kind == "SKIP" or kind == "COMMENT":
            continue
        if kind == "ID" and value in KEYWORDS:
            tokens.append((value.upper(), value))
        elif kind == "ID":
            tokens.append(("ID", value))
        elif kind == "NUMBER":
            tokens.append(("NUMBER", value))
        elif kind == "STRING":
            tokens.append(("STRING", value[1:-1]))
        elif kind == "OP":
            tokens.append((value, value))
        elif kind == "NEWLINE":
            tokens.append(("NEWLINE", value))
    tokens.append(("EOF", "EOF"))
    return tokens


