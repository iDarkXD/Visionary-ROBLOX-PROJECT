"""
Reads the *_Data.lua files of the VisionaryMontaje kit (plain Lua tables) into Python values.

Vector3.new(x, y, z) becomes a tuple ("V", x, y, z) and Color3.fromRGB(r, g, b) one ("C", r, g, b).
Tables with keys become dicts; tables with only values become lists.
"""

import re

_TOKEN = re.compile(
    r"""\s*(?:
        (?P<comment>--[^\n]*)
      | (?P<string>"(?:[^"\\]|\\.)*")
      | (?P<number>-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)
      | (?P<name>[A-Za-z_][A-Za-z_0-9.]*)
      | (?P<symbol>[{}\[\]=,()])
    )""",
    re.VERBOSE,
)


def _tokens(text):
    position = 0
    while position < len(text):
        match = _TOKEN.match(text, position)
        if not match:
            if text[position:].strip() == "":
                return
            raise ValueError("Cannot read: " + text[position:position + 40])
        position = match.end()
        kind = match.lastgroup
        if kind != "comment":
            yield kind, match.group(kind)


class _Reader:
    def __init__(self, text):
        self.tokens = list(_tokens(text))
        self.at = 0

    def peek(self, ahead=0):
        index = self.at + ahead
        return self.tokens[index] if index < len(self.tokens) else (None, None)

    def take(self, expected=None):
        token = self.tokens[self.at]
        self.at += 1
        if expected is not None and token[1] != expected:
            raise ValueError("Expected %s, found %s" % (expected, token[1]))
        return token

    def value(self):
        kind, text = self.take()
        if kind == "string":
            return bytes(text[1:-1], "utf-8").decode("unicode_escape").encode("latin-1").decode("utf-8")
        if kind == "number":
            return float(text) if any(c in text for c in ".eE") else int(text)
        if kind == "name":
            if text == "true":
                return True
            if text == "false":
                return False
            if text == "nil":
                return None
            if text in ("Vector3.new", "Color3.fromRGB", "Color3.new"):
                self.take("(")
                numbers = []
                while self.peek()[1] != ")":
                    numbers.append(self.value())
                    if self.peek()[1] == ",":
                        self.take(",")
                self.take(")")
                return ("V" if text == "Vector3.new" else "C",) + tuple(numbers)
            raise ValueError("Unknown name " + text)
        if text == "{":
            return self.table()
        raise ValueError("Unexpected " + text)

    def table(self):
        keyed, listed = {}, []
        while self.peek()[1] != "}":
            kind, text = self.peek()
            if text == "[":
                self.take("[")
                key = self.value()
                self.take("]")
                self.take("=")
                keyed[key] = self.value()
            elif kind == "name" and self.peek(1)[1] == "=":
                self.take()
                self.take("=")
                keyed[text] = self.value()
            else:
                listed.append(self.value())
            if self.peek()[1] in (",", ";"):
                self.take()
        self.take("}")
        if keyed and listed:
            keyed["_list"] = listed
            return keyed
        return keyed if keyed or not listed else listed


def read(path):
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    start = text.index("return")
    reader = _Reader(text[start + len("return"):])
    return reader.value()
