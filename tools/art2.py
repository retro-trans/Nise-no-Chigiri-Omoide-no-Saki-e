"""ART2 image (8-bit paletted, PSP) reader/writer.
Header 0x20: "ART2", palette/pixel info u32, width u32, height u32, name[16] | linear 8-bit pixels | 256 RGBA colours in interleaved order (alpha 0x80 = opaque on some sheets)."""
import struct
import numpy as np
from PIL import Image

CSM = np.array([(i & ~0x18) | ((i & 8) << 1) | ((i & 16) >> 1) for i in range(256)])     # palette rows 1 and 2 of every 32 are swapped


def info(d, o=0):
    if d[o:o + 4] != b'ART2': raise ValueError('not ART2')
    k, w, h = struct.unpack_from('<3I', d, o + 4)
    return k, w, h, d[o + 16:o + 32].split(b'\0')[0].decode('cp932', 'replace')


def decode(d, o=0):
    k, w, h, n = info(d, o)
    px = np.frombuffer(d, np.uint8, w * h, o + 32)
    pal = np.frombuffer(d, np.uint8, 1024, o + 32 + w * h).reshape(256, 4)[CSM]
    return px.reshape(h, w), pal.copy()


def image(d, o=0):
    px, pal = decode(d, o)
    return Image.fromarray(pal[px], 'RGBA')


def encode(d, px, pal=None, o=0):
    """bytes of the same ART2 with new indices (and optional palette)"""
    k, w, h, n = info(d, o); b = bytearray(d)
    b[o + 32:o + 32 + w * h] = px.astype(np.uint8).tobytes()
    if pal is not None: b[o + 32 + w * h:o + 32 + w * h + 1024] = pal[CSM].astype(np.uint8).tobytes()
    return bytes(b)
