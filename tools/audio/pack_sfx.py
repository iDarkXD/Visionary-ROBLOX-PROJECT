"""Build category WAVs and a sample-accurate index for Roblox PlaybackRegion."""
import json
import sys
from pathlib import Path
import numpy as np
from prepare_sfx import RATE, MS, read, save


def pack(root):
    clips = json.loads((root / "Audio.json").read_text())["clips"]
    folder = root / "Roblox"
    gap = np.zeros((150 * MS, 2), dtype="<i2")
    banks = {}
    for key, item in sorted(clips.items()):
        path = Path(item["file"])
        banks.setdefault(path.parts[1], []).append((key, root / path))
    shots = banks.pop("Disparos")
    for i in range(0, len(shots), 40):
        banks[f"Disparos{i // 40 + 1}"] = shots[i:i + 40]
    index = {}
    for name, entries in banks.items():
        pieces = [gap]
        cursor = len(gap)
        regions = {}
        for key, path in entries:
            audio = read(path)
            end = cursor + len(audio)
            regions[key] = [cursor / RATE, end / RATE]
            pieces.extend([audio, gap])
            cursor = end + len(gap)
        dest = folder / (name + ".wav")
        save(dest, np.concatenate(pieces))
        assert dest.stat().st_size < 20_000_000
        data = read(dest)
        for key, path in entries:
            start, end = (round(t * RATE) for t in regions[key])
            assert np.array_equal(data[start:end], read(path))
        index[name] = regions
        print(name, len(entries), cursor / RATE)
    (folder / "Regions.json").write_text(json.dumps(index, indent=2))


if __name__ == "__main__":
    pack(Path(sys.argv[1]))

