"""A small Luau, to run the modules of the tools without Studio: it turns their source into Python. It knows what those modules use, and
stops with an error at what it does not know. The types are read and thrown away. See engine.py for the pieces of Roblox."""

import math
import re

WORDS = {"and", "break", "do", "else", "elseif", "end", "false", "for", "function", "if", "in", "local", "nil", "not", "or", "repeat", "return", "then", "true", "until", "while"}
TOKEN = re.compile(r"""
    (?P<space>\s+) | (?P<comment>--\[(?P<c>=*)\[.*?\](?P=c)\] | --[^\n]*) | (?P<long>\[(?P<l>=*)\[.*?\](?P=l)\]) |
    (?P<number>0[xX][0-9a-fA-F_]+ | (?:\d[\d_]*\.?\d*|\.\d+)(?:[eE][+-]?\d+)?) | (?P<name>[A-Za-z_]\w*) | (?P<string>"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*') |
    (?P<op>\.\.\.|\.\.=|//=|::|->|\.\.|//|[+\-*/%^]=|==|~=|<=|>=|[-+*/%^\#<>=(){}\[\];:,.?|&])
""", re.X | re.S)


class Table:
    __slots__ = ("arr", "h")

    def __init__(self, arr=(), h=None):
        self.arr, self.h = [None, *arr], h or {}

    def get(self, k):
        if type(k) is float and k.is_integer():
            k = int(k)
        if type(k) is int and 0 < k < len(self.arr):
            return self.arr[k]
        return self.h.get(k)

    def set(self, k, v):
        assert k is not None, "the key of a table is nil"
        if type(k) is float and k.is_integer():
            k = int(k)
        if type(k) is int:
            n = len(self.arr)
            if 0 < k < n:
                self.arr[k] = v
                while len(self.arr) > 1 and self.arr[-1] is None:
                    self.arr.pop()
                return
            if k == n and v is not None:
                self.arr.append(v)
                while self.h and len(self.arr) in self.h:
                    self.arr.append(self.h.pop(len(self.arr)))
                return
        if v is None:
            self.h.pop(k, None)
        else:
            self.h[k] = v

    def pairs(self):
        for i in range(1, len(self.arr)):
            if self.arr[i] is not None:
                yield i, self.arr[i]
        yield from list(self.h.items())


class Multi(tuple):
    pass


class LuaError(Exception):
    pass


# ------------------------------------------------------------------------------- What the Python that comes out uses


def one(v):
    return (v[0] if v else None) if type(v) is Multi else v


def many(*values):
    """The last one opens."""
    if values and type(values[-1]) is Multi:
        return Multi((*values[:-1], *values[-1]))
    return Multi(values)


def true(v):
    return v is not None and v is not False


def index(o, k):
    if type(o) is Table:
        return o.get(k)
    if o is None:
        raise LuaError(f"attempt to index nil with {k!r}")
    if type(o) is str:
        return getattr(STRING, k)
    return o.lua_get(k) if hasattr(o, "lua_get") else getattr(o, k)


def put(o, k, v):
    if type(o) is Table:
        o.set(k, v)
    elif o is None:
        raise LuaError(f"attempt to index nil with {k!r}")
    else:
        o.lua_set(k, v)


def method(o, k, *args):
    if type(o) is Table:
        return o.get(k)(o, *args)
    if type(o) is str:
        return getattr(STRING, k)(o, *args)
    if o is None:
        raise LuaError(f"attempt to call the method {k} of nil")
    return getattr(o, k)(*args)


def text(v):
    if type(v) is float and v.is_integer() and abs(v) < 1e15:
        return str(int(v))
    return "nil" if v is None else "true" if v is True else "false" if v is False else str(v)


def concat(a, b):
    assert isinstance(a, (str, int, float)) and isinstance(b, (str, int, float)), (a, b)
    return text(a) + text(b)


def length(v):
    return len(v.arr) - 1 if type(v) is Table else len(v)


def steps(a, b, c=1):
    while a <= b if c > 0 else a >= b:
        yield a
        a += c


def each(v):
    if type(v) is Table:
        return v.pairs()
    assert not isinstance(v, Multi), "iterators by function are not done"
    return iter(v)


def _find(s, what, start=1, plain=None):
    assert plain or not re.search(r"[%^$().\[\]*+?-]", what), "patterns are not done"
    i = s.find(what, start - 1)
    return Multi((i + 1, i + len(what))) if i >= 0 else None


class STRING:
    sub = staticmethod(lambda s, a, b=-1: s[(a - 1 if a > 0 else max(0, len(s) + a) if a else 0) : (b if b >= 0 else len(s) + b + 1)])
    byte = staticmethod(lambda s, i=1: ord(s[int(i) - 1]) if 0 < i <= len(s) else None)
    find, len = staticmethod(_find), staticmethod(len)


def _sort(t, less=None):
    import functools

    some = t.arr[1:]
    if less:
        some.sort(key=functools.cmp_to_key(lambda a, b: -1 if true(one(less(a, b))) else 1 if true(one(less(b, a))) else 0))
    else:
        some.sort()
    t.arr[1:] = some


def _insert(t, *a):
    t.arr.append(a[0]) if len(a) == 1 else t.arr.insert(int(a[0]), a[1])


def _pcall(f, *a):
    try:
        return many(True, f(*a))
    except (LuaError, AssertionError, AttributeError, TypeError, KeyError, ValueError) as e:
        return Multi((False, str(e)))


def _error(what, level=1):
    raise LuaError(text(what))


def _assert(v=None, what="assertion failed!", *more):
    if not true(v):
        raise LuaError(what)
    return Multi((v, what, *more))


def _type(v):
    return "nil" if v is None else "boolean" if type(v) is bool else "number" if isinstance(v, (int, float)) else "string" if type(v) is str else "table" if type(v) is Table else "function" if callable(v) else "userdata"


class Library:
    def __init__(self, **some):
        self.__dict__.update(some)


LIBRARY = {
    "math": Library(huge=math.inf, pi=math.pi, max=max, min=min, abs=abs, sqrt=math.sqrt, floor=math.floor, ceil=math.ceil, round=lambda v: int(math.floor(abs(v) + 0.5) * (1 if v >= 0 else -1)), clamp=lambda v, a, b: a if v < a else b if v > b else v),
    "string": STRING, "table": Library(insert=_insert, sort=_sort, concat=lambda t, by="": by.join(text(v) for v in t.arr[1:]), create=lambda n, v=None: Table([v] * n if v is not None else ())),
    "pcall": _pcall, "error": _error, "assert": _assert, "type": _type, "tostring": text, "print": lambda *a: print("   >", *[text(v) for v in a]),
}


# ------------------------------------------------------------------------------- From one to the other


class Function:
    """A function of Python that is being written."""

    def __init__(self, up=None, turn=False):
        self.up, self.turn, self.loops, self.lines, self.outer = up, turn, 0, [], set()


class Compiler:
    def __init__(self, source, name):
        self.name, self.tokens = name, []
        at = line = 0
        while at < len(source):
            m = TOKEN.match(source, at)
            if not m:
                raise SyntaxError(f"{name}:{source.count(chr(10), 0, at) + 1}: {source[at:at + 20]!r}")
            kind = m.lastgroup if m.lastgroup not in ("c", "l") else ("comment" if m.group("comment") else "long")
            line = source.count("\n", 0, at) + 1 if kind not in ("space",) else line
            if kind not in ("space", "comment"):
                value = m.group()
                self.tokens.append(("word" if kind == "name" and value in WORDS else kind, value, line))
            at = m.end()
        self.tokens.append(("end", "<end>", line))
        self.i = self.n = self.made = 0
        self.f, self.scopes, self.depth = Function(), [{}], 1
        self.globals = set()

    # ---------------------------------------------------------------- Words

    def fail(self, what):
        raise SyntaxError(f"{self.name}:{self.tokens[self.i][2]}: {what}, and there is {self.tokens[self.i][1]!r}")

    def peek(self, *values, ahead=0):
        t = self.tokens[min(self.i + ahead, len(self.tokens) - 1)]
        return t[1] in values and t[0] in ("op", "word")

    def take(self, *values):
        if self.peek(*values):
            self.i += 1
            return self.tokens[self.i - 1][1]
        return None

    def need(self, value):
        if not self.take(value):
            self.fail(f"{value!r} was expected")

    def word(self):
        kind, value, _ = self.tokens[self.i]
        if kind != "name":
            self.fail("a name was expected")
        self.i += 1
        return value

    def fresh(self, base="t"):
        self.n += 1
        return f"{base}_{self.n}"

    def emit(self, line):
        self.f.lines.append("    " * self.depth + line)

    def declare(self, name):
        new = self.fresh(re.sub(r"\W", "", name) or "v")
        self.scopes[-1][name] = (new, self.f)
        return new

    def look(self, name, write=False):
        for scope in reversed(self.scopes):
            if name in scope:
                new, f = scope[name]
                if write and f is not self.f:
                    g = self.f
                    while g is not f:
                        g.outer.add(new)
                        g = g.up
                return new
        self.globals.add(name)
        if write:
            self.fail(f"writes the global {name}")
        return f"G[{name!r}]"

    # ---------------------------------------------------------------- Types, that are thrown away

    def type(self):
        self.take("|", "&")
        while True:
            kind, value, _ = self.tokens[self.i]
            if self.peek("{", "("):
                close, depth = {"{": "}", "(": ")"}, 0
                while True:
                    if self.peek("{", "("):
                        depth += 1
                    elif self.peek("}", ")"):
                        depth -= 1
                    elif self.tokens[self.i][0] == "end":
                        self.fail("a type does not end")
                    self.i += 1
                    if not depth:
                        break
                if self.take("->"):
                    self.type()
            elif kind in ("name", "string") or value in ("nil", "true", "false"):
                self.i += 1
                while self.take("."):
                    self.word()
                if self.take("<"):
                    self.type()
                    while self.take(","):
                        self.type()
                    self.need(">")
            else:
                self.fail("a type was expected")
            while self.take("?"):
                pass
            if not self.take("|", "&"):
                return

    # ---------------------------------------------------------------- Expressions. Each gives (Python, what it is)

    BINARY = [("or",), ("and",), ("<", ">", "<=", ">=", "~=", "=="), ("..",), ("+", "-"), ("*", "/", "//", "%")]

    def value(self, level=0):
        """One value."""
        code, kind = self.binary(level)
        return f"one({code})" if kind in ("call", "dots") else code

    def test(self, level=0):
        code, kind = self.binary(level)
        return code if kind == "bool" else f"true({f'one({code})' if kind in ('call', 'dots') else code})"

    def single(self, pair):
        return f"one({pair[0]})" if pair[1] in ("call", "dots") else pair[0]

    def binary(self, level):
        if level == len(self.BINARY):
            return self.unary()
        left = self.binary(level + 1)
        while self.peek(*self.BINARY[level]):
            op = self.take(*self.BINARY[level])
            if op in ("and", "or"):
                a, before = self.single(left), len(self.f.lines)
                right = self.binary(level + 1)
                assert len(self.f.lines) == before, "a function at the right of and, or"
                b = self.single(right)
                if left[1] == "bool" and right[1] == "bool":
                    left = (f"({a} {op} {b})", "bool")
                else:
                    t = self.fresh()
                    left = (f"({b} if true({t} := {a}) else {t})" if op == "and" else f"({t} if true({t} := {a}) else {b})", "value")
                continue
            a, b = self.single(left), self.single(self.binary(level if op == ".." else level + 1))
            if op == "..":
                left = (f"concat({a}, {b})", "value")
            elif level == 2:
                left = (f"({a} {'!=' if op == '~=' else op} {b})", "bool")
            else:
                left = (f"({a} {op} {b})", "value")
        return left

    def unary(self):
        op = self.take("not", "-", "#")
        if op:
            kind = self.unary()
            v = self.single(kind)
            if op == "not":
                return (f"(not {v})" if kind[1] == "bool" else f"(not true({v}))"), "bool"
            return (f"(-{v})" if op == "-" else f"length({v})"), "value"
        left = self.cast(self.simple())
        if self.take("^"):
            return f"({self.single(left)} ** {self.single(self.unary())})", "value"
        return left

    def cast(self, pair):
        while self.take("::"):
            self.type()
            pair = (self.single(pair), "value")
        return pair

    def simple(self):
        kind, value, _ = self.tokens[self.i]
        if kind == "number":
            self.i += 1
            return value.replace("_", ""), "value"
        if kind == "string":
            self.i += 1
            return value, "value"
        if kind == "long":
            self.i += 1
            return repr(value[value.index("[", 1) + 1 : -(value.index("[", 1) + 1)].removeprefix("\n")), "value"
        if self.take("nil"):
            return "None", "value"
        if self.take("true"):
            return "True", "bool"
        if self.take("false"):
            return "False", "bool"
        if self.take("..."):
            return "dots", "dots"
        if self.peek("{"):
            return self.table(), "value"
        if self.take("function"):
            return self.body(), "value"
        if self.take("if"):
            before = len(self.f.lines)
            code = self.choice()
            assert len(self.f.lines) == before, "a function inside an if of a value"
            return code, "value"
        return self.suffixed()

    def choice(self):
        a = self.test()
        self.need("then")
        b = self.value()
        if self.take("elseif"):
            return f"({b} if {a} else {self.choice()})"
        self.need("else")
        return f"({b} if {a} else {self.value()})"

    def suffixed(self):
        if self.take("("):
            pair = (self.value(), "value")
            self.need(")")
        else:
            pair = (self.look(self.word()), "name")
        while True:
            if self.take("."):
                pair = (f"index({self.single(pair)}, {self.word()!r})", "field")
            elif self.take("["):
                key = self.value()
                self.need("]")
                pair = (f"index({self.single(pair)}, {key})", "field")
            elif self.peek(":") and self.tokens[self.i + 1][0] == "name":
                self.i += 1
                name = self.word()
                args = self.arguments()
                pair = (f"method({', '.join([self.single(pair), repr(name), *args])})", "call")
            elif self.peek("(", "{") or self.tokens[self.i][0] == "string":
                pair = (f"{self.single(pair)}({', '.join(self.arguments())})", "call")
            else:
                return pair

    def arguments(self):
        if self.tokens[self.i][0] == "string" or self.peek("{"):
            return [self.simple()[0]]
        self.need("(")
        out = self.list(")")
        self.need(")")
        return out

    def list(self, close=None):
        """Values, the last of them open."""
        out = []
        if close and self.peek(close):
            return out
        while True:
            pair = self.binary(0)
            if self.take(","):
                out.append(self.single(pair))
            else:
                out.append(f"*many({pair[0]})" if pair[1] in ("call", "dots") else pair[0])
                return out

    def table(self):
        self.need("{")
        arr, h = [], []
        while not self.take("}"):
            if self.tokens[self.i][0] == "name" and self.peek("=", ahead=1):
                k = repr(self.word())
                self.need("=")
                h.append(f"{k}: {self.value()}")
            elif self.take("["):
                k = self.value()
                self.need("]")
                self.need("=")
                h.append(f"{k}: {self.value()}")
            else:
                pair = self.binary(0)
                last = self.peek("}") or self.peek(",", ";") and self.peek("}", ahead=1)
                arr.append(f"*many({pair[0]})" if last and pair[1] in ("call", "dots") else self.single(pair))
            if not self.take(",", ";") and not self.peek("}"):
                self.fail("a table does not end")
        return f"Table([{', '.join(arr)}], {{{', '.join(h)}}})"

    def body(self, own=False):
        """From its parameters to its end. The function is written before the line that it is in."""
        self.made += 1
        name, f = self.fresh("f"), Function(self.f)
        outside, self.f, depth, self.depth = self.f, f, self.depth, self.depth + 1
        self.scopes.append({})
        params = [self.declare("self")] if own else []
        if self.take("<"):
            self.fail("generics are not done")
        self.need("(")
        while not self.take(")"):
            if self.take("..."):
                params.append("*dots")
            else:
                params.append(self.declare(self.word()))
            if self.take(":"):
                self.type()
            self.take(",")
        if self.take(":"):
            self.type()
        self.block("end")
        self.need("end")
        self.scopes.pop()
        self.f, self.depth = outside, depth
        self.emit(f"def {name}({', '.join(p if p[0] == '*' else p + '=None' for p in params)}{', ' if params else ''}{'' if '*dots' in params else '*_'}):")
        if f.outer:
            self.emit(f"    nonlocal {', '.join(sorted(f.outer))}")
        if "*dots" in params:
            self.emit("    dots = Multi(dots)")
        self.f.lines += f.lines or ["    " * (self.depth + 1) + "pass"]
        return name

    # ---------------------------------------------------------------- Statements

    def block(self, *ends):
        self.scopes.append({})
        start = len(self.f.lines)
        while not self.peek(*ends) and self.tokens[self.i][0] != "end":
            self.statement()
            self.take(";")
        if len(self.f.lines) == start:
            self.emit("pass")
        self.scopes.pop()

    def inner(self, *ends):
        self.depth += 1
        self.block(*ends)
        self.depth -= 1

    def loop(self, names):
        """The body of a loop. If it makes functions, each turn has its own variables: it goes in a function of its own, that says how it ended."""
        start, lines, made = self.i, len(self.f.lines), self.made
        self.scopes.append({})
        self.f.loops += 1
        new = [self.declare(n) for n in names]
        self.inner("end")
        self.f.loops -= 1
        self.scopes.pop()
        if self.made == made:
            self.need("end")
            return new
        del self.f.lines[lines:]
        self.i = start
        self.scopes.append({})
        outside, turn, passed = self.f, self.fresh("turn"), [self.fresh("p") for _ in names]
        f = self.f = Function(outside, True)
        new = [self.declare(n) for n in names]
        self.depth += 2
        self.block("end")
        self.depth -= 2
        self.scopes.pop()
        self.need("end")
        self.f = outside
        self.emit(f"    def {turn}({', '.join(new)}):")
        if f.outer:
            self.emit(f"        nonlocal {', '.join(sorted(f.outer))}")
        self.f.lines += f.lines
        end = self.fresh("end")
        self.emit(f"    {end} = {turn}({', '.join(passed)})")
        self.emit(f"    if {end} is BREAK: break")
        self.emit(f"    if {end} is not None: return {end}" + ("" if outside.turn else "[0]"))
        return passed

    def statement(self):
        start = self.i
        line = self.tokens[self.i][2]
        if self.take("local"):
            if self.take("function"):
                name = self.word()
                new = self.declare(name)
                self.emit(f"{new} = None")
                made = self.body()
                self.emit(f"{new} = {made}")
                return
            names = []
            while True:
                names.append(self.word())
                if self.take(":"):
                    self.type()
                if not self.take(","):
                    break
            values = self.list() if self.take("=") else []
            new = [self.declare(n) for n in names]
            self.assign(new, values)
        elif self.take("function"):
            path, own = self.look(self.word()), False
            keys = []
            while self.peek(".", ":"):
                own = self.take(".", ":") == ":"
                keys.append(self.word())
            made = self.body(own)
            for k in keys[:-1]:
                path = f"index({path}, {k!r})"
            self.emit(f"put({path}, {keys[-1]!r}, {made})" if keys else f"{path} = {made}")
        elif self.take("if"):
            self.emit(f"if {self.test()}:")
            self.need("then")
            self.inner("elseif", "else", "end")
            closes = 0
            while self.take("elseif"):
                self.emit("else:")
                self.depth += 1
                closes += 1
                self.emit(f"if {self.test()}:")
                self.need("then")
                self.inner("elseif", "else", "end")
            if self.take("else"):
                self.emit("else:")
                self.inner("end")
            self.depth -= closes
            self.need("end")
        elif self.take("while"):
            self.emit("while True:")
            self.depth += 1
            self.emit(f"if not {self.test()}: break")
            self.depth -= 1
            self.need("do")
            self.loop([])
        elif self.take("for"):
            names = [self.word()]
            if self.take(":"):
                self.type()
            if self.take("="):
                bounds = self.list()
                head = f"steps({', '.join(bounds)})"
            else:
                while self.take(","):
                    names.append(self.word())
                self.need("in")
                head = f"each({self.value()})"
                if len(names) == 1:
                    names.append("_")
            self.need("do")
            at = len(self.f.lines)
            new = self.loop(names)
            self.f.lines.insert(at, "    " * self.depth + f"for {', '.join(new)} in {head}:")
        elif self.take("do"):
            self.emit("if True:")
            self.inner("end")
            self.need("end")
        elif self.take("return"):
            values = [] if self.peek("end", "else", "elseif", "until") or self.tokens[self.i][0] == "end" else self.list()
            out = "None" if not values else values[0] if len(values) == 1 and values[0][0] != "*" else f"Multi(({', '.join(values)},))"
            self.emit(f"return ({out},)" if self.f.turn else f"return {out}")
        elif self.take("break"):
            self.emit("return BREAK" if self.f.turn and not self.f.loops else "break")
        elif self.tokens[self.i][1] == "continue" and self.tokens[self.i + 1][1] not in ("=", ".", "(", ":", "["):
            self.i += 1
            self.emit("return None" if self.f.turn and not self.f.loops else "continue")
        else:
            pair = self.suffixed()
            if pair[1] == "call":
                self.emit(pair[0])
                return
            targets = [self.target(start)]
            while self.take(","):
                at = self.i
                self.suffixed()
                targets.append(self.target(at))
            op = self.take("+=", "-=", "*=", "/=", "%=", "//=", "..=", "^=")
            if op:
                v = self.value()
                now = targets[0][1]
                self.store(targets[0], f"concat({now}, {v})" if op == "..=" else f"({now} {'**' if op == '^=' else op[:-1]} {v})")
                return
            self.need("=")
            values = self.list()
            if len(targets) == 1 and len(values) == 1 and values[0][0] != "*":
                self.store(targets[0], values[0])
            else:
                some = [self.fresh() for _ in targets]
                self.assign(some, values)
                for t, v in zip(targets, some):
                    self.store(t, v)
        assert self.i > start, line

    def target(self, start):
        """The place that was just read, to write in it: (what kind, how it is read, ...)."""
        end, self.i = self.i, start
        lines = len(self.f.lines)
        pair = self.suffixed()
        del self.f.lines[lines:]
        assert self.i == end
        if pair[1] == "name":
            name = self.tokens[start][1]
            return ("name", self.look(name, True))
        assert pair[1] == "field", pair
        return ("field", pair[0])

    def store(self, target, value):
        if target[0] == "name":
            self.emit(f"{target[1]} = {value}")
        else:
            self.emit(f"put({target[1][6:-1]}, {value})")

    def assign(self, names, values):
        if not values:
            for n in names:
                self.emit(f"{n} = None")
        elif len(names) == 1 and len(values) == 1 and values[0][0] != "*":
            self.emit(f"{names[0]} = {values[0]}")
        elif len(names) == len(values) and values[-1][0] != "*":
            self.emit(f"{', '.join(names)} = {', '.join(values)}")
        else:
            self.emit(f"{', '.join(names)}, *_ = ({', '.join(values)}, {', '.join(['None'] * len(names))})")

    def python(self):
        self.block()
        if self.tokens[self.i][0] != "end":
            self.fail("the end was expected")
        return "\n".join(["def main(G):", *self.f.lines])


BREAK = object()


def load(source, name, world):
    """Runs a module, and gives what it returns. world: the globals of the engine."""
    code = Compiler(source, name)
    code_ = code.python()
    space = {k: globals()[k] for k in ("one", "many", "true", "index", "put", "method", "concat", "length", "steps", "each", "Table", "Multi", "BREAK")}
    known = {**LIBRARY, **world}
    unknown = sorted(code.globals - set(known))
    assert not unknown, f"{name} uses globals that nobody made: {unknown}"
    exec(compile(code_, name + " (Python)", "exec"), space)
    return space["main"](known)
