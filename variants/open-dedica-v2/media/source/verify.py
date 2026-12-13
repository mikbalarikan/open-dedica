"""Verify release files and their recorded evidence. Run with Python 3.12."""
from hashlib import file_digest
from pathlib import Path
import json

MEDIA = Path(__file__).resolve().parents[1]


def sha(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def verify(code):
    directory = MEDIA / code
    title = directory / ("Open-Dedica-" + code)
    data = json.loads((directory / "audit.json").read_text(encoding="utf8"))
    scene, video = data["blender"], data["film"]
    master = MEDIA.parent / "nx" / code / (code + "_MASTER.step")
    track = directory / "motion.json"
    assert data["code"] == code and data["revision"] == "v04"
    assert sha(master) == data["master_sha256"]
    assert sha(track) == data["tracks_sha256"]
    assert sha(title.with_suffix(".blend")) == scene["portable_sha256"]
    assert sha(title.with_suffix(".mp4")) == video["sha256"]
    assert video["pixels"] == [3840, 2160] and video["fps"] == 30
    assert video["frames"] == scene["frames"] == 300 and video["duration_s"] == 10
    assert video["all_frames_decoded"] and video["pts_exact"]
    assert scene["source_meshes_bit_identical"] and scene["all_matrices_bit_identical"]
    assert scene["max_world_error_mm"] < 0.001
    sound = scene["packed_audio"]
    assert sound["external_dependencies"] == 0
    assert sound["source_wav_sha256"] == sound["packed_wav_sha256"]
    tracks = json.loads(track.read_bytes())
    count = len(tracks)
    assert scene["components"] == count
    for name, poses in tracks.items():
        assert len(poses) == 300 and all(len(pose) == 4 for pose in poses), name
        assert all(not any(pose) for pose in poses[-60:]), name
    total = count * (count - 1) // 2 * 300
    assert total == data["assembly_pair_frame_total"] == sum(data["per_frame_pair_counts"].values())
    assert data["positive_intersections"] == data["open_geometry_queries"] == 0
    for filename in ("assembly.gif", "layers.jpg", "poster.jpg"):
        assert (directory / filename).stat().st_size > 0
    print(code, count, "parts,", total, "pair observations,", scene["vertices_checked"], "vertices")
    return total


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions.")
    assert sum(verify(code) for code in ("B1", "A2", "A3")) == 391800
