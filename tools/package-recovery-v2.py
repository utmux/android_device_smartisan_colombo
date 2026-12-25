from pathlib import Path
import hashlib, json, zipfile
home=Path.home(); log=home/'m1l-build-logs'; out=home/'m1l-out-lineage17.1'; img=log/'recovery-lineage17.1-colombo-v2.img'
sha='603505d787d170309c868237f52acac52d86853f635a93eca6d99575116bd23c'; old='16e699009f7af1b21dfe7951d572f78792d451c9c1f9514c90b444f1c443efea'; size=29566252
assert img.stat().st_size==size and hashlib.sha256(img.read_bytes()).hexdigest()==sha
part='/dev/block/platform/soc/624000.ufshc/by-name/recovery'; updater=out/'target/product/colombo/system/bin/updater'
assert updater.read_bytes()[:4]==b'\x7fELF'
# Fail closed if device, partition label, exact partition capacity, or supplied base image is wrong.
pre=f'p={part}; test -b "$p" || exit 1; n=$(/system/bin/basename "$(/system/bin/readlink -f "$p")") || exit 1; /system/bin/grep -qx PARTNAME=recovery "/sys/class/block/$n/uevent" || exit 1; test "$(/system/bin/blockdev --getsize64 "$p")" = 67108864 || exit 1; set -- $(/system/bin/head -c {size} "$p" | /system/bin/sha256sum); test "$1" = {old} || test "$1" = {sha}'
post=f'set -- $(/system/bin/head -c {size} {part} | /system/bin/sha256sum); test "$1" = {sha}'
q=json.dumps
script='\n'.join(['ui_print("Colombo Recovery v2 - recovery partition only");','assert(getprop("ro.product.device") == "colombo" || getprop("ro.build.product") == "colombo" || abort("Wrong device: expected colombo"));',f'assert(run_program("/system/bin/sh", "-c", {q(pre)}) == "0" || abort("Recovery partition or installed v1 identity unexpected; no changes made"));','ui_print("Verified target and current recovery");','show_progress(0.8, 5);',f'assert(package_extract_file("recovery.img", {q(part)}) || abort("Recovery write failed"));',f'assert(run_program("/system/bin/sh", "-c", {q(post)}) == "0" || abort("Recovery read-back SHA256 mismatch"));','set_progress(1.0);','ui_print("Recovery v2 installed and SHA256 verified. Reboot recovery.");',''])
unsigned=log/'recovery-lineage17.1-colombo-v2-unsigned.zip'
with zipfile.ZipFile(unsigned,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 z.write(img,'recovery.img')
 z.write(updater,'META-INF/com/google/android/update-binary')
 z.writestr('META-INF/com/google/android/updater-script',script)
 z.writestr('META-INF/com/android/metadata','ota-type=BLOCK\npre-device=colombo\n')
with zipfile.ZipFile(unsigned) as z:
 assert z.testzip() is None
 assert hashlib.sha256(z.read('recovery.img')).hexdigest()==sha
 print(z.read('META-INF/com/google/android/updater-script').decode())
print(unsigned)
