#!/usr/bin/env python3
"""Build a Samsung/Qualcomm QCDT dtb.img for j2y18lte from a mainline DTB.

The stock SM-J250F boot.img (and the dtb.img extracted from it) starts with a
"QCDT" table, followed by five separately page-aligned FDT blobs (the stock
device trees for the different board/SoC revisions).  Samsung's bootloader
picks the entry matching the handset and hands that blob to the kernel; the
table itself is not checksummed against the payload.

The safest way to keep that bootloader happy is therefore to keep the stock
table byte-for-byte and only replace the payload of each FDT region with our
own compiled DTB (zero padded).  The offsets and sizes stay exactly as the
stock image had them, and the resulting file has the same size as stock.
"""

import argparse
import os
import struct

FDT_MAGIC = b"\xd0\x0d\xfe\xed"


def fdt_regions(buf):
    """Return [(start, end), ...] for every FDT blob in the QCDT payload."""
    starts = []
    i = 0
    while True:
        i = buf.find(FDT_MAGIC, i)
        if i < 0:
            break
        if i % 4 == 0:
            totalsize = struct.unpack(">I", buf[i + 4:i + 8])[0]
            if 0 < totalsize <= len(buf) - i:
                starts.append(i)
        i += 4
    if not starts:
        raise SystemExit("no FDT blobs found in the template")
    bounds = starts + [len(buf)]
    return list(zip(starts, bounds[1:]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--template", required=True,
                    help="stock dtb.img extracted from the factory boot.img")
    ap.add_argument("--dtb", required=True, help="new .dtb to put in every slot")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    template = bytearray(open(args.template, "rb").read())
    if template[:4] != b"QCDT":
        raise SystemExit(f"{args.template} is not a QCDT image")

    dtb = open(args.dtb, "rb").read()
    if dtb[:4] != FDT_MAGIC:
        raise SystemExit(f"{args.dtb} is not a flattened device tree")

    regions = fdt_regions(bytes(template))
    print("stock FDT regions:",
          ", ".join(f"{s:#x}..{e:#x} ({e - s:#x})" for s, e in regions))
    for start, end in regions:
        if len(dtb) > end - start:
            raise SystemExit(
                f"DTB is {len(dtb)} bytes, larger than region {start:#x}..{end:#x}"
            )
        template[start:end] = dtb + b"\x00" * (end - start - len(dtb))

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "wb") as f:
        f.write(template)
    print(f"wrote {args.out}: {len(template)} bytes, "
          f"{len(regions)} regions filled with a {len(dtb)}-byte DTB")


if __name__ == "__main__":
    main()
