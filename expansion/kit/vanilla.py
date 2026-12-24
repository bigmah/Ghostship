"""Reads textures out of the player's own sm64.o2r, for previews and for their size and format.
Nothing decoded here may be committed: it's Nintendo's."""
import functools
import pathlib
import struct
import zipfile

import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[2]
FORMATS = {1: "rgba32", 2: "rgba16", 5: "i4", 6: "i8", 7: "ia4", 8: "ia8", 9: "ia16"}


@functools.lru_cache(None)
def archive():
    return zipfile.ZipFile(REPO / "build-cmake" / "sm64.o2r")


def texture_names(prefix="textures/"):
    return [n for n in archive().namelist() if n.startswith(prefix)]


@functools.lru_cache(None)
def vanilla_texture(path):
    """-> (float image (h, w, 4) in 0..1, format)"""
    try:
        data = archive().read(path)
    except KeyError:
        raise KeyError(f"no texture {path!r} in sm64.o2r; the catalogue is in expansion/kit/TEXTURES.md") from None
    if data[4:8] != b"XETO":
        raise ValueError(f"{path} isn't a texture")
    kind, w, h, _ = struct.unpack("<4I", data[64:80])
    fmt = FORMATS.get(kind)
    if fmt is None:
        raise ValueError(f"{path}: palette textures can't be used directly")
    d = np.frombuffer(data[80:], np.uint8)
    n = w * h
    if fmt == "rgba32":
        px = d[:n * 4].reshape(h, w, 4) / 255
    elif fmt == "rgba16":
        v = d[:n * 2].reshape(-1, 2).astype(np.uint16)
        v = (v[:, 0] << 8) | v[:, 1]
        px = np.stack([(v >> 11 & 31) / 31, (v >> 6 & 31) / 31, (v >> 1 & 31) / 31, (v & 1) * 1.0], 1).reshape(h, w, 4)
    else:
        if fmt == "ia16":
            i, a = d[:n * 2:2] / 255, d[1:n * 2:2] / 255
        elif fmt == "ia8":
            i, a = (d[:n] >> 4) / 15, (d[:n] & 15) / 15
        elif fmt == "i8":
            i = a = d[:n] / 255
        else:
            nibbles = np.stack([d >> 4, d & 15], 1).reshape(-1)[:n]
            i, a = ((nibbles >> 1) / 7, (nibbles & 1) * 1.0) if fmt == "ia4" else (nibbles / 15, nibbles / 15)
        px = np.stack([i, i, i, a], 1).reshape(h, w, 4)
    return px.astype(np.float32), fmt
