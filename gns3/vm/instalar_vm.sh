#!/bin/bash
# Deja una GNS3 VM recién importada lista para `build_project.py crear`. Idempotente.
#
#   desde la PC, en la raíz del repo:
#     tar czf - gns3 nms/experimentos tools | ssh gns3-capstone 'mkdir -p ~/capstone && tar xzf - -C ~/capstone'
#     ssh gns3-capstone 'LLAVE_PC="ssh-ed25519 AAAA..." bash ~/capstone/gns3/vm/instalar_vm.sh'
#
# Antes hay que copiar las dos imágenes Cisco (no se distribuyen) a /opt/gns3/images/{IOS,QEMU}.
# Si el servidor GNS3 pide usuario y contraseña: exportar GNS3_USER y GNS3_PASS.
set -euo pipefail
SRC=$(cd "$(dirname "$0")/../.." && pwd)
IMG=/opt/gns3/images
NMS_IMG=$IMG/QEMU/ubuntu-22.04-server-cloudimg-amd64.img
paso() { echo; echo "== $*"; }

paso "imágenes Cisco"
mkdir -p $IMG/IOS $IMG/QEMU
( cd $IMG && sha256sum -c - ) <<'S'
ceeb28632ff27e32b35cd7fd26ed8f7cafdf43a48479626f176222ca690a5efe  IOS/c7200-adventerprisek9-mz.124-24.T5.image
6f98da74fefa2a5232802fae72907ede62833c0b7bec491b6e0594cf4fb84389  QEMU/vios_l2-adventerprisek9-m.03.2017.qcow2
S

paso "red de gestión br-mgmt + NAT"
sudo install -m 600 "$SRC/gns3/vm/95_capstone_br_mgmt.yaml" /etc/netplan/
sudo install -m 755 "$SRC/gns3/vm/capstone-nat.sh" /usr/local/sbin/
sudo install -m 644 "$SRC/gns3/vm/capstone-nat.service" /etc/systemd/system/
ip -br a show br-mgmt 2>/dev/null | grep -q 132.1.2.254 || { sudo netplan apply; sleep 3; }
sudo systemctl daemon-reload
sudo systemctl enable --now capstone-nat.service

paso "atajos consola, en, nms, correr.sh, te.sh, s1.sh"
mkdir -p /opt/gns3/tools
cp "$SRC"/tools/{consola.py,en,nms} "$SRC"/nms/experimentos/{correr.sh,te.sh,s1.sh} /opt/gns3/tools/
chmod +x /opt/gns3/tools/*
sudo ln -sf /opt/gns3/tools/consola.py /usr/local/bin/consola
for f in en nms correr.sh te.sh s1.sh; do sudo ln -sf /opt/gns3/tools/$f /usr/local/bin/$f; done

paso "imágenes Docker (digests con los que se midió)"
bajar() { docker image inspect "$1" >/dev/null 2>&1 || { docker pull -q "${1%:*}@$2"; docker tag "${1%:*}@$2" "$1"; }; }
bajar gns3/openvswitch:latest sha256:e06fc817d0030753014aee0399ca229adfa56bbe477cc4081a5f42cbb003112d
bajar onosproject/onos:2.7.0  sha256:bc844aaafd64e6b3834c7043bad83fa1eecc6afb6984e9b4887c12e1a307a7c2
bajar ubuntu:20.04            sha256:8feb4d8ca5354def3d8fce243717141ce31e2c428701f6682bd2fafe15388214
bajar alpine:latest           sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf
docker image inspect capstone-host:1.1 >/dev/null 2>&1 || docker build -t capstone-host:1.1 "$SRC/gns3/capstone-host"

paso "NMS: imagen cloud de 12 GiB y seed con la llave de ESTA VM"
[ -f ~/.ssh/id_ed25519 ] || ssh-keygen -q -t ed25519 -N '' -f ~/.ssh/id_ed25519
if [ ! -f "$NMS_IMG" ]; then
  wget -q https://cloud-images.ubuntu.com/jammy/current/jammy-server-cloudimg-amd64.img -O "$NMS_IMG.tmp"
  qemu-img resize "$NMS_IMG.tmp" 12G && mv "$NMS_IMG.tmp" "$NMS_IMG"
fi
SEED=/opt/gns3/nms-seed; mkdir -p $SEED
cp "$SRC"/gns3/nms-seed/{meta-data,network-config} $SEED/
{ grep -v '^ *- ssh-' "$SRC/gns3/nms-seed/user-data" | sed '/^ssh_authorized_keys:/,$d'
  echo "ssh_authorized_keys:"
  echo "  - $(cat ~/.ssh/id_ed25519.pub)"
  [ -z "${LLAVE_PC:-}" ] || echo "  - $LLAVE_PC"
  sed '1,/^ssh_authorized_keys:/d' "$SRC/gns3/nms-seed/user-data" | grep -v '^ *- ssh-'
} > $SEED/user-data
docker run --rm -v $SEED:/s -v $IMG/QEMU:/o -w /s alpine sh -c \
  "apk add -q xorriso && xorriso -as mkisofs -quiet -volid cidata -joliet -rock -o /o/seed-nms.iso user-data meta-data network-config && chown $(id -u):$(id -g) /o/seed-nms.iso"
rm -f $IMG/QEMU/seed-nms.iso.md5sum        # GNS3 lo recalcula; el viejo ya no coincide

paso "plantillas GNS3"
python3 "$SRC/gns3/crear_plantillas.py"
echo; echo "Listo. Sigue en la PC: python gns3/build_project.py crear"
