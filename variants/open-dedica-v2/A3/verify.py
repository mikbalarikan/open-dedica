"""Offline arithmetic and artifact checks for the A3 dry form study.

Run python -B verify.py [path/to/viewer-data.js] with Python 3.12.
The base repository includes the viewer file. Standalone copies may supply it.
"""
from base64 import b64decode
from hashlib import sha256
from json import JSONDecoder
from math import cos, hypot, pi, radians, sin
from pathlib import Path
from struct import iter_unpack, unpack_from
import subprocess
import sys
from zlib import crc32

HERE = Path(__file__).resolve().parent
VIEWER = HERE / "../../../opendedica_v1_KARDAG/assembly/viewer-data.js"
DONOR_HASH = "571b8187358f3530beab22c051d358858ed3bced879997846b9885c9244f6196"


def station():
    assert 232 * 365 / 100 == 846.8
    assert 244 + 16 + 35 == 295
    assert 272 + 35 == 307
    assert 365 + 145 == 510 and 145 - 136 == 9
    assert abs(150.296 - 50 - 100.296) < 1e-8
    assert abs(232 + 112 + 114.640 - 21 + 35 + 1.537 - 116 - 358.177) < 1e-8
    area = 82 * 94 - (4 - pi) * 16**2

    def water(h):
        return (area * h - 2 * pi * 11**2 * min(h, 22)) / 1000

    levels = [water(163), water(151), water(151) - water(8), water(151) - water(12)]
    assert [round(n, 1) for n in levels] == [1203.9, 1114.0, 1060.2, 1033.3]
    print("Tank mL, net total, MAX and draw with MIN 8 and 12", [round(n, 3) for n in levels])
    for degrees, expected in [(60, -1.85), (65, 2.12), (75, 7.81)]:
        a = radians(degrees)
        x = 105 + 4 * cos(a) + 106.4 * sin(a)
        p = 130 + 4 * sin(a) - 106.4 * cos(a)
        hand = x - 116 - 50 - 35
        width = 112 + 116 + x + 50 + 35
        assert round(hand, 2) == expected
        print(f"Steam {degrees} deg. Tip ({x:.2f}, {p:.2f}), hand {hand:.2f}, station {width:.2f} mm.")


def views():
    for name in ("hero.png", "front.png", "side.png"):
        data = (HERE / name).read_bytes()
        assert data[:8] == b"\x89PNG\r\n\x1a\n"
        assert unpack_from(">IIBB", data, 16) == (1080, 1080, 8, 6)
        offset, tags = 8, []
        while offset < len(data):
            size, tag = unpack_from(">I4s", data, offset)
            tags.append(tag)
            stop = offset + 8 + size
            assert crc32(data[offset+4:stop]) == unpack_from(">I", data, stop)[0]
            offset = stop + 4
        assert offset == len(data) and tags[-1] == b"IEND" and b"IDAT" in tags
        assert not {b"tEXt", b"zTXt", b"iTXt", b"eXIf", b"tIME"}.intersection(tags)
    print("Three transparent 1080 x 1080 RGBA files. Checksums and metadata passed.")


def donor(path):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == DONOR_HASH, "Viewer data differs from the reference revision."
    data = raw.decode("utf-8")
    record = JSONDecoder().raw_decode(data, data.index('{"id":"OD-G10"'))[0]
    vertices = [tuple(u + .01 * v for u, v in zip(record["center"], point))
                for point in iter_unpack("<hhh", b64decode(record["v"]))]
    assert len(vertices) == 28397

    def rotate(angle):
        c, s = cos(radians(angle)), sin(radians(angle))
        return max((z - 32) * c - x * s for x, _, z in vertices)

    # The 0.01 mm cross-check threshold concerns the display mesh only.
    # Manufacturing limits and dimensional uncertainty require separate measurements.
    samples = [(rotate(deg), deg) for deg in range(-55, 11)]
    reach, angle = max(samples)
    assert angle == -33 and len(samples) == 66
    values = [291 + rotate(0), 291 + reach, 291 + rotate(-50) + 150,
              min(y for _, y, _ in vertices) + 18 - 50]
    assert all(abs(x - y) < .01 for x, y in zip(values, [441.083, 457.264, 600.446, 100.296]))
    print("Mesh depth, turn, removal and cup gap in mm", [round(n, 4) for n in values], flush=True)
    subprocess.run([sys.executable, "-B", str(HERE / "concept.py"), "--screen", str(path)], check=True)


def tray():
    # Arc centres from concept.py, assessed along the outward tray stroke.
    # A positive edge separation applies to these particular plan profiles only.
    values = []
    for cx, cp, r in [(-21, 60, 76), (-21, 60.5, 75.5), (-21, 60, 74)]:
        values.append(min(hypot(48 - cx, 130 - cp + step) - r - 17 for step in range(146)))
    assert [round(v, 3) for v in values] == [5.29, 5.435, 7.29]
    assert (14.5 - 45 / 2) - (-61 + 100 / 2) == 3
    print("Pan, hem and grate plan gaps to right support in mm", [round(v, 3) for v in values])


if __name__ == "__main__":
    station()
    tray()
    views()
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else VIEWER
    if path.is_file():
        donor(path)
    elif len(sys.argv) > 1:
        raise FileNotFoundError(path)
    else:
        print("Donor tests skipped. Supply the original viewer-data.js as the first argument.")
