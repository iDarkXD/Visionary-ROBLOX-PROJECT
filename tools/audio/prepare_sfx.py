"""Prepare original WAVs without altering the source. Requires numpy."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import wave
import numpy as np

RATE = 48000
MS = RATE // 1000


def read(path):
    with wave.open(str(path), "rb") as stream:
        if (stream.getframerate(), stream.getnchannels(), stream.getsampwidth()) != (RATE, 2, 2):
            raise ValueError(f"Expected stereo PCM16 at 48 kHz: {path}")
        data = stream.readframes(stream.getnframes())
        assert len(data) == stream.getnframes() * 4
        return np.frombuffer(data, dtype="<i2").reshape(-1, 2)


def save(path, data):
    path.parent.mkdir(exist_ok=True, parents=True)
    with wave.open(str(path), "wb") as out:
        out.setparams((2, 2, RATE, 0, "NONE", "not compressed"))
        out.writeframes(data.astype("<i2").tobytes())
    assert np.array_equal(data, read(path))


def trim(x):
    # Use a shared envelope for both channels. Some exports end with a
    # short, isolated click after the quiet tail. Ignore that edge in detection.
    hop = 5 * MS
    n = len(x)
    blocks = np.pad(x.astype(float), ((0, -n % hop), (0, 0))).reshape(-1, hop, 2)
    env = np.sqrt(np.mean(blocks ** 2, axis=1)).max(axis=1)
    threshold = max(12, env.max() * 10 ** (-47 / 20))
    active = np.flatnonzero(env > threshold)
    if not len(active):
        raise ValueError("No signal detected")
    if len(active) > 3:
        core = active[active < len(env) - 3]
        if len(core) and core[-1] < len(env) - 12:
            active = core
    start = max(0, active[0] * hop - 8 * MS)
    end = min(n, (active[-1] + 1) * hop + 38 * MS)
    y = x[start:end].astype(float)
    # Avoid a discontinuity without softening the initial transient.
    for edge, length in [(y, 12 if start == 0 else 2 * MS), (y[::-1], 8 * MS)]:
        length = min(length, len(y) // 3)
        edge[:length] *= np.sin(np.linspace(0, np.pi/2, length))[:, None] ** 2
    return np.rint(y).astype("<i2"), int(start), int(n - end)


def group(name):
    if name.startswith("FOOTSTEP-"):
        return "Pasos"
    if name.startswith(("KICK-", "STAB-", "PUNCHING-", "MELEE-")):
        return "Golpes"
    if "RELOAD" in name or name.startswith("LOAD-CARTRIDGES"):
        return "Recargas"
    if "DISTANT" in name or "LONG-RANGE" in name:
        return "Distancia"
    if any(tag in name for tag in ("FLYBY", "RICOCHET", "IMPACT")):
        return "Impactos"
    return "Pendientes" if name.startswith("NONAME") else "Disparos"


def process(source, target):
    if source.resolve() == target.resolve() or source.resolve() in target.resolve().parents:
        raise ValueError("Choose a separate output folder")
    files = sorted(source.glob("*.wav"))
    if not files:
        raise ValueError("No original WAVs found")
    index, cycles = {}, {}
    for path in files:
        key = path.stem.upper()
        assert key not in index
        folder = group(key)
        x = read(path)
        y, head, tail = trim(x)
        rel = Path("Clips", folder, path.name)
        save(target / rel, y)
        index[key] = dict(file=rel.as_posix(), original=len(x), frames=len(y),
                          head=head, tail=tail, sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        if folder in ("Pasos", "Golpes") and re.search(r"-[1-4]$", key):
            cycles.setdefault(key.rsplit("-", 1)[0], []).append(key)
    for name, keys in cycles.items():
        assert keys == [f"{name}-{i+1}" for i in range(len(keys))]
        # Two passes for audition only. Keep the clips separate in the game.
        sounds = [read(target / index[k]["file"]) for k in keys] * 2
        step = (330 if name.startswith("FOOTSTEP") else 550) * MS
        mix = np.zeros((max(i*step+len(x) for i,x in enumerate(sounds)), 2), dtype=float)
        for i, sound in enumerate(sounds):
            mix[i*step:i*step+len(sound)] += sound
        mix *= min(1, 28000 / np.abs(mix).max())
        save(target / "Pruebas" / (name + ".wav"), np.rint(mix).astype("<i2"))
    report = dict(rate=RATE, cycles=cycles, clips=index)
    (target / "Audio.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    print(len(index), len(cycles), "cycles")
    for k in ("original", "frames", "head", "tail"):
        print(k, sum(e[k] for e in index.values()) / RATE)
    print("Trimmed", sum(e["head"] + e["tail"] > 0 for e in index.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    process(args.source, args.target)

