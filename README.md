# j2pro-mainline-android17

Mainline **Linux 7.1.3** kernel build for the **Samsung Galaxy J2 Pro 2018**
(`SM-J250F/G`, `j2y18lte`, Qualcomm MSM8917 / Snapdragon 425) with the kernel
options a modern **Android 17 / LineageOS 24** arm64 userspace expects.

The kernel is a **third-party GPL-2.0 tree** and is cloned unmodified from its
own repository at one pinned commit:

* <https://github.com/youheng7185/linux_j2y18lte>
* branch `msm89x7/7.1.3`, commit
  `8bb699b74290241cd47617184f13006bc215e1a4`
* (fork of <https://github.com/msm89x7-mainline/linux>; contains the
  `msm8917-samsung-j2y18lte` DTS, SM5703 PMIC/charger/fuelgauge/vibrator,
  A96T316AU touchkey, EA8061S/AMS498QV01 panel and the msm8917 defconfig)

The archive of exactly that commit is
`https://github.com/youheng7185/linux_j2y18lte/archive/8bb699b74290241cd47617184f13006bc215e1a4.tar.gz`.
The workflow never edits a source file — it only generates `.config`.
No kernel source is hosted in this repository; the upstream repo above is the
corresponding source.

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

The ready-made combination is the **LineageOS 24.0 GSI + mainline boot** zip
produced by `.github/workflows/pack-gsi.yml` (see next section). Manual order:

1. `Wipe → Format Data` if you are switching from another ROM.
2. Install `lineage-24.0-j2y18lte-gsi-boot.zip` (GSI system + `boot.img`), or
   install `boot-mainline-j2y18lte.zip` and the system image separately.
3. Vendor: the vendor blobs are **built on your own machine from your own
   device** (`vendor.img`, proprietary Samsung/Qualcomm blobs — not part of
   this repo), e.g.

   ```sh
   mke2fs -t ext4 -b 4096 -L vendor -O ^has_journal -d vendor_root vendor.img 512M
   ```

### This handset has no vendor partition

SM-J250F/G is a **non-Treble** device: the stock GPT has no `vendor` partition,
so `/vendor` has to be synthesised at boot. The Rust init therefore tries, in
order:

1. **the free tail of the system partition** — the GSI only occupies
   3,122,057,216 of the 3,514,826,752 bytes of p45, so `update-binary` writes a
   352 MiB `vendor.img` at the first MiB boundary after the system filesystem.
   The GSI stays byte-identical, nothing is stored in `/data`, and it survives
   `Format Data`. At boot the init reads the ext4 superblock of p45, derives the
   same offset and loop-mounts the slice as `/vendor`.
2. a real `p49` partition (only present if you repartitioned with
   `make_vendor_partition.sh`),
3. `/data/vendor.img` — an ext4 image loop-mounted as `/vendor` (used when the
   image does not fit the tail),
4. `/data/vendor/` — a plain directory with `etc/`, `lib/`, `bin/`, ... that is
   bind-mounted read-only as `/vendor`; update the blobs with `adb push`
   instead of re-imaging the image.

A `Format Data` deletes the `/data` variants, so re-flash the zip (or push the
blobs again) afterwards. Repartitioning is optional, and is the only way to get
a "real" vendor partition.

## LineageOS 24.0 (Android 17) GSI flash set

`pack-gsi.yml` (Actions → *Pack LineageOS 24.0 (Android 17) GSI + mainline boot*)
downloads an upstream LineageOS 24 arm64 GSI, verifies its `sha256`, checks that
the raw ext4 image fits the 3,514,826,752-byte system partition, and wraps it
with the `boot.img` from the `boot-7.1.3-r3` release (Rust init that mounts the
system APEX packages and publishes the `by-name` aliases `fs_mgr` expects) into
`lineage-24.0-j2y18lte-gsi-boot.zip`:

| Entry | Contents |
|---|---|
| `system.img.xz` | LineageOS 24.0 (Android 17) GSI, stored unmodified (xz) |
| `boot.img` | mainline Linux 7.1.3 kernel + QCDT dtb + Rust init |
| `update-binary` | streams `unxz → dd` into the system partition, writes boot, flashes `vendor.img` if present |
| `GPL-SOURCE.txt`, `NOTICE.txt` | kernel corresponding-source pointer and GSI attribution |

`update-binary` defaults: system `/dev/block/bootdevice/by-name/system` (p45),
boot `/dev/block/bootdevice/by-name/boot`. If the zip contains `vendor.img` it
is streamed into `by-name/vendor` (p49) when that partition exists, otherwise
it is written to `/data/vendor.img`, which init loop-mounts as `/vendor`.
Nothing is unpacked into the ramdisk tmpfs, so a 1.5 GiB handset does not run
out of RAM mid-flash.

The public zip deliberately **does not contain `vendor.img`** (proprietary
blobs). Add your own vendor image to a local copy if you want a single zip:

```sh
zip -0 lineage-24.0-j2y18lte-gsi-boot-full.zip vendor.img
```

or flash `vendor.img` to the vendor partition yourself before/after the zip.


## Reality check for LineageOS 24 (Android 17)

* This repository builds the **kernel + boot image** and packages an upstream
  **LineageOS 24 GSI** into a flashable zip. A full LineageOS 24 tree is not part
  of it (a full `repo sync` needs ~250 GB and the device has no LineageOS device
  tree for MSM8917/mainline yet).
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
  khác**, không phải viết trong repo này. Nguồn chính thức (nguyên vẹn, không
  sửa một file nào):

  <https://github.com/youheng7185/linux_j2y18lte>
  branch `msm89x7/7.1.3`, commit
  `8bb699b74290241cd47617184f13006bc215e1a4`

  (fork của <https://github.com/msm89x7-mainline/linux>). File nguồn của đúng
  commit đó:

  `https://github.com/youheng7185/linux_j2y18lte/archive/8bb699b74290241cd47617184f13006bc215e1a4.tar.gz`

  Repo này **không** lưu/host source kernel — nguồn tương ứng là repo upstream
  ở trên (GPL chỉ cần nguồn công khai, đúng commit; không cần bản mirror).

  Workflow chỉ sinh `.config` từ `arch/arm64/configs/msm8917_defconfig` +
  `config/android17.fragment`, nên toàn bộ header bản quyền/SPDX của tác giả gốc
  còn nguyên.
* Khi chia sẻ `boot.img`/zip flash, **phải kèm nguồn tương ứng**: giữ file
  `GPL-SOURCE.txt` (workflow nhúng sẵn trong zip) trỏ về repo + commit trên.
* **Tên dev & nguồn của dev đó** (đầy đủ ở [`CREDITS.md`](CREDITS.md)):
  * **youheng7185** (`lapchong`) — maintainer của
    `github.com/youheng7185/linux_j2y18lte`, viết phần lớn port j2y18lte
    (modem/BAM-DMUX/Venus/WCNSS, touchkey A96T316AU, proximity STK3013,
    accel K2HH, camera sau HI-846, audio ADSP). Nguồn của dev này:
    fork từ **msm89x7-mainline/linux**.
  * **msm89x7-mainline** — nền tảng mainline cho MSM8917/37/40, SDM429/439,
    QM215, `msm8917_defconfig`, CI, hầu hết DTS MSM8917. Nguồn của dev này:
    `codeberg.org/msm89x7-mainline/linux` (mirror GitHub), fork từ
    **msm8916-mainline/linux**.
  * **msm8916-mainline** — bring-up mainline MSM8916/8917/8937 ban đầu. Nguồn:
    `github.com/msm8916-mainline/linux`, dựa trên **Linux 7.1.3** (kernel.org).
  * **Barnabas Czeman** — DTS `msm8917-samsung-j2y18lte` © 2023 (từ
    msm8916-mainline).
  * **kaito** — driver SM5703 MFD/charger/fuelgauge/regulator, node sound/QCOM
    DSP (đóng góp cho linux_j2y18lte).
  * **dkwifwdic** (Artem Kravchenko) — panel EA8061S/AMS498QV01, enable
    display+GPU, devfreq GPU MSM8917 (đóng góp cho linux_j2y18lte).
  * **Udara Vimarsha** (`udaravima`) — toạ độ touch IST3038H, fix EA8061S
    wake/green tint, vibrator, flash trước, ma trận accel, camera trước
    S5K5E3YX (đóng góp cho linux_j2y18lte).
  * Init Rust + boot packer: `lehoangpro0815-droid/android16-j2pro`.
* **Không** phát hành `vendor.img` (blob độc quyền Samsung/Qualcomm). GSI
  LineageOS 24 trong zip flash là bản **nguyên gốc** của upstream
  (`eyzner/LineageOS-GSI`, tag `lineage-24.0-20261210`, có ghi sha256 + link
  nguồn trong `NOTICE.txt`), không chỉnh sửa.

## License

* Kernel và các file phái sinh từ kernel: **GPL-2.0** (xem [`LICENSE`](LICENSE)).
* `tools/mkdtbimg.py`, workflow, tài liệu: GPL-2.0.
* Rust init / boot packer: MIT/Apache-2.0 theo repo upstream `android16-j2pro`.
