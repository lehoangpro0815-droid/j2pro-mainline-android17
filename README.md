# j2pro-mainline-android17

Mainline **Linux 7.1.3** kernel build for the **Samsung Galaxy J2 Pro 2018**
(`SM-J250F/G`, `j2y18lte`, Qualcomm MSM8917 / Snapdragon 425) with the kernel
options a modern **Android 17 / LineageOS 24** arm64 userspace expects.

The kernel tree itself (DTS `msm8917-samsung-j2y18lte`, SM5703 PMIC/charger/
fuelgauge/vibrator, A96T316AU touchkey, EA8061S/AMS498QV01 panel, msm8917
defconfig) is attached to the `source-7.1.3` release and is downloaded by the
workflow, because it is far too large for a git repository.

## What the workflow produces

| File | Contents |
|---|---|
| `Image.gz` | arm64 kernel (7.1.3-msm8917), gzip compressed |
| `dtb.img` | QCDT image for the Samsung bootloader: **stock table + mainline `msm8917-samsung-j2y18lte` DTB in all five slots** |
| `boot.img` | Android boot image v0 (`ANDROID!` + `SEANDROIDENFORCE`) built from `Image.gz`, the Rust `android16_boot` init and `dtb.img` |
| `boot-mainline-j2y18lte.zip` | TWRP-flashable zip that writes `boot.img` to the boot partition |
| `modules-*.tar.gz` | kernel modules (camera: CAMSS, CCI, hi846, s5k5e3yx) + modprobe blacklist |
| `build-kernel.config` | resulting `.config` (GPL source correspondence) |

## Kernel options added on top of `msm8917_defconfig`

See `config/android17.fragment`: binder + binderfs, dma-buf heaps (system/CMA),
sync files, PSI, memcg, cgroup device/freezer/cpusets, eBPF (netd), SELinux +
audit, overlayfs/FUSE/EROFS, dm-verity, zram+lz4, netfilter, USB functionfs
(adb), ftrace/perfetto, uclamp/schedutil.

`msm8917_defconfig` itself already brings the MSM8917 platform drivers (GCC,
pinctrl, RPM regulators, WCNSS wifi/bt, modem, CAMSS, mdss panel, touch, sensors).

## Flash order (TWRP)

1. `Wipe → Format Data` if you are switching from another ROM.
2. Install `boot-mainline-j2y18lte.zip` (or flash `boot.img` to *Boot*).
3. Install the system image (LineageOS 24 / Android 17 GSI) separately.
4. Vendor: the Android vendor partition is **built on your own machine from your
   own device** (`vendor.img`, proprietary Samsung/Qualcomm blobs — not part of
   this repo), e.g.

   ```sh
   mke2fs -t ext4 -b 4096 -L vendor -O ^has_journal -d vendor_root vendor.img 512M
   ```

## Reality check for LineageOS 24 (Android 17)

* This repository builds the **kernel + boot image** only. A LineageOS 24 tree is
  not part of it (a full `repo sync` needs ~250 GB and the device has no
  LineageOS device tree for MSM8917/mainline yet).
* LineageOS 24 is an Android 17 userspace. Android 17 assumes a much newer
  kernel than 3.18; this mainline 7.1.3 kernel is the right direction, but the
  Samsung Android vendor HALs (`libgralloc`, `hwcomposer`, `ION`, `kgsl`,
  `libqdutils`) are 32-bit Android 8 blobs and do **not** work on mainline
  (no ION, no kgsl, dma-buf heaps instead).
* Booting to a shell/framebuffer/ADB with the existing `android16_boot` init is
  realistic. A full UI needs a HAL set built for mainline (DRM/KMS + dma-buf
  heaps + tinyalsa), which is exactly the "Display/Audio: in progress" work of
  the Android 16 bring-up.

## Ghi công & tuân thủ GPL (quan trọng)

* Kernel trong `boot.img` là **GPL-2.0** và được build từ **cây kernel của người
  khác**, không phải viết trong repo này. Cây nguồn đó được phát hành nguyên vẹn
  (không sửa một file nguồn nào) ở release:

  `source-7.1.3` → `linux_j2y18lte-msm89x7-7.1.3.zip`
  `sha256 b287f35cea88ae575aa097a3a39d559107435d8df4d86cca33a5fcb364c26730`

  Workflow chỉ sinh `.config` từ `arch/arm64/configs/msm8917_defconfig` +
  `config/android17.fragment`, nên toàn bộ header bản quyền/SPDX của tác giả gốc
  còn nguyên.
* Khi chia sẻ `boot.img`/zip flash, **phải kèm nguồn tương ứng**: giữ file
  `GPL-SOURCE.txt` (workflow nhúng sẵn trong zip) trỏ về release trên, hoặc
  chính link release đó.
* Ghi công: Linux 7.1.3 (kernel.org), dự án **msm8916-mainline** (MSM8916/8917/
  8937), DTS j2y18lte © 2023 **Barnabas Czeman**, các driver SM5703/A96T316AU/
  EA8061S gốc Samsung (GPL-2.0), init Rust + packer từ
  `lehoangpro0815-droid/android16-j2pro`. Chi tiết ở [`CREDITS.md`](CREDITS.md).
* **Không** phát hành `vendor.img` (blob độc quyền Samsung/Qualcomm) và không
  phát hành system image AOSP/LineageOS trong repo này.

## License

* Kernel và các file phái sinh từ kernel: **GPL-2.0** (xem [`LICENSE`](LICENSE)).
* `tools/mkdtbimg.py`, workflow, tài liệu: GPL-2.0.
* Rust init / boot packer: MIT/Apache-2.0 theo repo upstream `android16-j2pro`.
