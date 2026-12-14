# Credits and license provenance

## Kernel (GPL-2.0)

The kernel binary in `boot.img` / `Image.gz` is built from a **third-party**
kernel tree that is not included in this git repository. The canonical source
is the author's own public repository:

* <https://github.com/youheng7185/linux_j2y18lte>
* branch `msm89x7/7.1.3`, commit
  `8bb699b74290241cd47617184f13006bc215e1a4`
* fork of <https://github.com/msm89x7-mainline/linux>

The archive of exactly that commit is
<https://github.com/youheng7185/linux_j2y18lte/archive/8bb699b74290241cd47617184f13006bc215e1a4.tar.gz>.
No kernel source is hosted in this repository: GPL-2.0 only requires the source
to be publicly available, and the upstream repository above is it.

The build workflow (`build.yml`, step *Fetch kernel source*) shallow-clones the
repository, checks out the pinned commit and verifies `git rev-parse HEAD`, then
does **not** edit any source file; it only generates a `.config` from
`arch/arm64/configs/msm8917_defconfig` plus `config/android17.fragment`. All
upstream copyright and SPDX headers are therefore preserved exactly as the
authors wrote them.

### Who wrote what (developers and *their* sources)

The tree we pin is maintained by **youheng7185**, who took it from
**msm89x7-mainline**, which in turn forked **msm8916-mainline**, which is
mainline Linux from **kernel.org**. Every contributor below is credited with
the upstream project their work came from.

| Developer | Work in this kernel | Their source |
|---|---|---|
| **youheng7185** (`lapchong`, youheng7185@gmail.com) | maintains <https://github.com/youheng7185/linux_j2y18lte>; the j2y18lte port itself: modem / BAM-DMUX / Venus / WCNSS bring-up, ABOV A96T316AU touch key, STK3013 proximity, K2HH accelerometer, HI-846 rear camera, audio ADSP + sound nodes, defconfig work | forked from **msm89x7-mainline/linux** |
| **msm89x7-mainline** project | MSM8917 / MSM8937 / MSM8940 / SDM429 / SDM439 / QM215 mainline support, `msm8917_defconfig` and `.ci-prepare.sh` layout, most MSM8917 device trees, j2y18lte base port | <https://codeberg.org/msm89x7-mainline/linux> (GitHub mirror <https://github.com/msm89x7-mainline/linux>), forked from **msm8916-mainline/linux** |
| **msm8916-mainline** project | original MSM8916/8917/8937 mainline bring-up, board DT scaffolding, Samsung MSM8916 devices | <https://github.com/msm8916-mainline/linux>, on top of **Linux 7.1.3** from <https://kernel.org> |
| **Barnabas Czeman** | `arch/arm64/boot/dts/qcom/msm8917-samsung-j2y18lte.dts` © 2023, GPL-2.0-only | msm8916-mainline tree |
| **kaito** (user@email.com) | SM5703 MFD / charger / fuelgauge / regulator drivers, SM5703+Bluetooth DT wiring, sound / QCOM DSP nodes | contributed to **youheng7185/linux_j2y18lte** |
| **dkwifwdic** (Artem Kravchenko, kravcenkoartem2013@gmail.com) | Samsung EA8061S / AMS498QV01 panel initialisation, J2 Pro display + GPU enablement, MSM8917 GPU devfreq/clocks | contributed to **youheng7185/linux_j2y18lte** |
| **Udara Vimarsha** (`udaravima`, udaravima@gmail.com) | IST3038H (Imagis) burst-read touch coordinates + clientdata fix, EA8061S cold-init/green-tint and screen-unblank fix, vibrator, front flash, accelerometer matrix, S5K5E3YX front camera | contributed to **youheng7185/linux_j2y18lte** |

The drivers above are GPL-2.0-only and are derived partly from Samsung's GPL
kernel release for the SM-J250F and partly from the upstream mainline drivers
they are based on; the in-file copyright/SPDX headers are kept untouched.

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
