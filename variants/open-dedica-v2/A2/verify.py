"""Independent arithmetic and artifact checks for the dry A2 r05 form study.

Run with Python 3.12 from any directory. No installation or external data needed.
When run inside Open Dedica, cross-check the six donor spans with the D12 record.
"""
from itertools import combinations
from json import loads
from math import hypot, isclose, pi
from pathlib import Path
from struct import unpack_from
from zlib import crc32

HERE = Path(__file__).resolve().parent
RECORD = HERE / "../../../opendedica_v1_KARDAG/assembly/checks/occurrences.json"
# Donor centre in A2 (x,p,h), envelope spans after reorienting the D12 axes,
# and the order of source axes. A sign change has no effect on a box span.
ENVELOPES = {
    "OD-H01": ((-34, 190, 60), (121.95, 54.05, 55.15), "XZY"),
    "OD-H11": ((60, 277, 162), (50.79, 86.109198, 106.888008), "ZXY"),
    "OD-H22": ((66, 198, 60), (39.875027, 41.753, 44.55297), "XZY"),
    "OD-H24": ((66, 270, 60), (57.069275, 40.719918, 43.53), "XZY"),
    "OD-E01": ((45.5, 192, 156), (26.824, 59.869, 100.164), "XYZ"),
    "OD-E02": ((58, 179, 255.917093), (53.6465, 76.7885, 48.165813), "ZYX"),
}


def interval_box(centre, spans):
    return [(v - w / 2, v + w / 2) for v, w in zip(centre, spans)]


def distance(a, b):
    return hypot(*(max(x - v, u - y, 0) for (x, y), (u, v) in zip(a, b)))


def donors():
    if RECORD.is_file():
        data = loads(RECORD.read_text(encoding="utf-8"))
        for name, (_, spans, axes) in ENVELOPES.items():
            box = data[name]["box"]
            original = dict(zip("XYZ", (hi-lo for lo, hi in zip(box, box[3:]))))
            assert all(abs(w-original[axis]) < 1e-6 for w, axis in zip(spans, axes)), name
        print("All six spans match the repository donor record within 0.000001 mm.")
    else:
        print("Standalone check. Donor spans use the six embedded values.")
    boxes = {name: interval_box(c, wh) for name, (c, wh, _) in ENVELOPES.items()}
    pairs = [(distance(boxes[i], boxes[j]), i, j) for i, j in combinations(boxes, 2)]
    nearest, a, b = min(pairs)
    assert len(pairs) == 15 and {a, b} == {"OD-E01", "OD-H11"}
    assert isclose(nearest, 12.010901, abs_tol=1e-6)
    loop = [(-60, 24), (31, 171), (228, 265)]
    board_gap = distance(boxes["OD-E02"], loop)
    assert isclose(board_gap, 7.17675, abs_tol=1e-6)
    print(f"15 donor box pairs. Closest pair {a} and {b} at {nearest:.6f} mm.")
    print(f"OD-E02 to provisional upper loop box {board_gap:.5f} mm.")
    return boxes["OD-H01"]


def study(pump):
    audit = loads((HERE / "checks.json").read_text(encoding="utf-8"))
    assert audit["body_xyz_mm"] == [238, 352, 280]
    assert audit["group_xp"] == [-18, 69]
    assert audit["button_xph_mm"] == [
        [63.898, 152.721, 276.768], [68.641, 179.333, 280], [63.416, 205.808, 276.780]
    ]
    assert audit["ortho_scale"] == 490 and audit["threads"] == 3
    assert audit["camera_location"] == [-715, -860, 498]
    assert audit["assumed_lift"] == 22 and audit["assumed_left_travel"] == 125
    assert audit["bridge_rear_p_mm"] == 229
    assert audit["moving_gap_mm"] == 293 - 57 - 229 == 7
    assert audit["dock_gap_mm"] == 293 - 58 - 229 == 6
    x0, (p0, p1) = pump[0][0], pump[1]
    front = 34 - hypot(x0 + 77, p0 - 180)
    rear = 24 - hypot(x0 + 87, p1 - 205)
    assert isclose(front, audit["pump_to_outline_arcs_mm"], abs_tol=5.1e-6)
    assert 0 < front - audit["pump_to_outline_mesh_mm"] < .003
    assert isclose(rear, 9.5708195, abs_tol=1e-6)
    print(f"Pump corner plan allowances, front {front:.5f}, rear {rear:.5f} mm.")
    print("Bridge to bottle 7 mm. Bridge to dock 6 mm.")


def water():
    def liquid(z):
        return (pi * 50**2 * z - 2 * pi * 11**2 * min(z, 22)) / 1000

    usable = [liquid(150) - liquid(z) for z in (8, 12)]
    assert [round(v, 1) for v in usable] == [1104.6, 1076.2]
    print(f"MAX {liquid(150):.3f} mL. Usable above MIN8 and MIN12 "
          f"{usable[0]:.3f} and {usable[1]:.3f} mL.")


def views():
    for name in ("hero.png", "front.png", "side.png"):
        raw = (HERE / name).read_bytes()
        assert raw[:8] == b"\x89PNG\r\n\x1a\n"
        assert unpack_from(">IIBB", raw, 16) == (1080, 1080, 8, 6)
        offset, kinds = 8, []
        while offset < len(raw):
            size, kind = unpack_from(">I4s", raw, offset)
            kinds.append(kind)
            end = offset + 8 + size
            assert crc32(raw[offset+4:end]) == unpack_from(">I", raw, end)[0]
            offset = end + 4
        assert offset == len(raw) and kinds[-1] == b"IEND" and b"IDAT" in kinds
        assert not {b"tEXt", b"iTXt", b"zTXt", b"eXIf", b"tIME"}.intersection(kinds)
    print("Three 1080 x 1080 RGBA PNGs. Chunk checksums and metadata checks passed.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions when running the checks.")
    study(donors())
    water()
    views()
