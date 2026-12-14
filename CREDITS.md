# Credits and license provenance

## Kernel (GPL-2.0)

The kernel binary in `boot.img` / `Image.gz` is built from a **third-party**
kernel tree that is not included in this git repository because of its size.
It is published unmodified as the `source-7.1.3` release asset:

* `linux_j2y18lte-msm89x7-7.1.3.zip`
* `sha256 b287f35cea88ae575aa097a3a39d559107435d8df4d86cca33a5fcb364c26730`

The build workflow does **not** edit any source file; it only generates a
`.config` from `arch/arm64/configs/msm8917_defconfig` plus
`config/android17.fragment`. All upstream copyright and SPDX headers are
therefore preserved exactly as the authors wrote them.

Components inside that tree:

* **Linux 7.1.3** — © Linus Torvalds and the kernel contributors, GPL-2.0
  (with the usual Linux-syscall-note), <https://kernel.org>.
* **msm8916-mainline** — mainline Linux support for Qualcomm MSM8916/MSM8917/
  MSM8937 and Samsung/Qualcomm boards (the `.ci-prepare.sh`, `.ci-build.sh`,
  `msm8916_defconfig` layout and most MSM8917 device trees come from this
  project): <https://github.com/msm8916-mainline/linux>.
* **MSM8917 Samsung J2 Pro 2018 DTS** — `arch/arm64/boot/dts/qcom/
  msm8917-samsung-j2y18lte.dts`: © 2023 Barnabas Czeman, GPL-2.0-only.
* **Samsung downstream-derived drivers** — SM5703 MFD/charger/fuelgauge/
  regulator/vibrator, ABOV A96T316AU touch key, Samsung EA8061S/AMS498QV01
  panel, Imagis IST3038H touchscreen, etc.: GPL-2.0-only, derived from
  Samsung's GPL kernel release for the SM-J250F and from the upstream
  mainline drivers they are based on.

## Boot image tooling

* `tools/mkdtbimg.py`, the GitHub Actions workflow and this documentation:
  written for this repository, GPL-2.0 (matching the kernel it packages).
* `android16_boot` Rust init, ramdisk builder and boot image packer:
  <https://github.com/lehoangpro0815-droid/android16-j2pro> (MIT/Apache-2.0
  per that project), itself derived from
  <https://github.com/OrkenSab/android16-msm8917-j2pro>.

## Not redistributed here

* Samsung/Qualcomm proprietary `vendor.img` blobs — you must build
  `vendor.img` yourself from your own handset (see README).
* The System UI / HAL side is an upstream **LineageOS 24.0 (Android 17) GSI**
  by Aizner (`eyzner/LineageOS-GSI`, tag `lineage-24.0-20261210`, EXT4
  `arm64_buN4`, sha256 `ba4dceea7c5275c2bb3769bb171f6c3a5df676f22de19a9c0a75bc14b168b02b`).
  `pack-gsi.yml` redistributes that image **unmodified** together with its
  `NOTICE.txt`/sha256 and a link to the upstream release; LineageOS itself is
  licensed under Apache-2.0 and other free licenses. Download it from upstream
  if you prefer to keep this repository kernel-only.

If you redistribute `boot.img` or the flashable zip, keep this file and
`build/SOURCE-INFO.txt` (also embedded in the zip as `GPL-SOURCE.txt`), and
make sure the corresponding source release above stays available.
