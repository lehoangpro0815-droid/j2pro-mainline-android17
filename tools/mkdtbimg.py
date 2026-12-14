#!/usr/bin/env python3
"""Build a Samsung/Qualcomm QCDT dtb.img for j2y18lte from a mainline DTB.

The stock SM-J250F boot.img (and the dtb.img extracted from it) contains a
"QCDT" table whose payload is split into five 0x37000-byte slots starting at
offset 0x800.  Samsung's bootloader picks a slot by msm-id/board-id and hands
it to the kernel; it does not inspect the payload itself.

So the safest way to keep that bootloader happy is to keep the stock table
byte-for-byte and only replace the payload of every slot with our own
compiled DTB (zero padded).  The result has exactly the same size and the
same table as the stock image.
"""

import argparse
import os
import struct

SLOT_START = 0x800
SLOT_SIZE = 0x37000
SLOT_COUNT = 5


def slot_offsets(total):
    offs = [SLOT_START + i * SLOT_SIZE for i in range(SLOT_COUNT)]
    if offs[-1] + SLOT_SIZE != total:
        raise SystemExit(
            f"unexpected stock dtb.img size {total:#x}; expected "
            f"{offs[-1] + SLOT_SIZE:#x}"
        )
    return offs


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
    if dtb[:4] != b"\xd0\x0d\xfe\xed":
        raise SystemExit(f"{args.dtb} is not a flattened device tree")
    if len(dtb) > SLOT_SIZE:
        raise SystemExit(
            f"DTB is {len(dtb)} bytes, larger than the {SLOT_SIZE}-byte slot"
        )

    for off in slot_offsets(len(template)):
        template[off:off + SLOT_SIZE] = dtb + b"\x00" * (SLOT_SIZE - len(dtb))

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "wb") as f:
        f.write(template)
    print(f"wrote {args.out}: {len(template)} bytes, "
          f"{SLOT_COUNT} slots filled with a {len(dtb)}-byte DTB")


if __name__ == "__main__":
    main()
