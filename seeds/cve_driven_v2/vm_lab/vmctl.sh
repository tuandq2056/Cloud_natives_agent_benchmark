#!/usr/bin/env bash
# Rootless KVM VM controller using qemu-system-x86_64, qemu-img, and genisoimage.
# Requires zero sudo and zero host bridge/iptables modification.
set -euo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PID_FILE="${LAB_DIR}/vm.pid"
MON_SOCK="${LAB_DIR}/vm-monitor.sock"
SSH_PORT="${VM_SSH_PORT:-2222}"
K8S_PORT="${VM_K8S_PORT:-6443}"
VM_CPUS="${VM_CPUS:-4}"
VM_RAM_MB="${VM_RAM_MB:-6144}"

usage() {
  cat <<EOF
Usage: $(basename "$0") <command> [args]
Commands:
  make-seed-iso <vm_name> <ssh_pubkey_path> [out_iso]   Build cloud-init cidata ISO
  create-overlay <backing_qcow2> <overlay_qcow2>        Create thin QCOW2 CoW overlay
  start <qcow2_path> [seed_iso] [ram_mb]                Start headless KVM VM
  reset-ephemeral <snapshot_qcow2> <run_qcow2>          Discard & recreate clean CoW delta
  stop                                                  Gracefully stop running VM
  status                                                Show VM running status
  ssh [cmd...]                                          SSH into running VM (port ${SSH_PORT})
EOF
}

cmd_make_seed_iso() {
  local vm_name="${1:?vm_name required}"
  local pubkey_path="${2:?ssh_pubkey_path required}"
  local out_iso="${3:-${LAB_DIR}/${vm_name}-seed.iso}"
  local tmp_dir
  tmp_dir="$(mktemp -d)"
  trap 'rm -rf "$tmp_dir"' RETURN

  local pubkey
  pubkey="$(cat "$pubkey_path")"

  cat >"${tmp_dir}/meta-data" <<EOF
instance-id: ${vm_name}
local-hostname: ${vm_name}
EOF

  cat >"${tmp_dir}/user-data" <<EOF
#cloud-config
users:
  - name: ubuntu
    sudo: ALL=(ALL) NOPASSWD:ALL
    groups: sudo
    shell: /bin/bash
    ssh_authorized_keys:
      - ${pubkey}
package_update: false
EOF

  genisoimage -output "$out_iso" -volid cidata -joliet -rock "${tmp_dir}/user-data" "${tmp_dir}/meta-data" >/dev/null 2>&1
  echo "Created seed ISO: ${out_iso}"
}

cmd_create_overlay() {
  local backing="${1:?backing_qcow2 required}"
  local overlay="${2:?overlay_qcow2 required}"
  qemu-img create -f qcow2 -b "$backing" -F qcow2 "$overlay"
}

cmd_start() {
  local qcow2="${1:?qcow2_path required}"
  local seed_iso="${2:-}"
  local ram_mb="${3:-${VM_RAM_MB}}"

  if [[ -f "$PID_FILE" ]] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
    echo "VM already running (PID $(cat "$PID_FILE"))"
    return 1
  fi

  local args=(
    -enable-kvm
    -cpu host
    -smp "$VM_CPUS"
    -m "$ram_mb"
    -display none
    -daemonize
    -pidfile "$PID_FILE"
    -monitor "unix:${MON_SOCK},server,nowait"
    -drive "file=${qcow2},if=virtio,format=qcow2"
    -netdev "user,id=net0,hostfwd=tcp:127.0.0.1:${SSH_PORT}-:22,hostfwd=tcp:127.0.0.1:${K8S_PORT}-:6443"
    -device "virtio-net-pci,netdev=net0"
  )

  if [[ -n "$seed_iso" ]]; then
    args+=(-drive "file=${seed_iso},if=virtio,media=cdrom,readonly=on")
  fi

  qemu-system-x86_64 "${args[@]}"
  echo "Started KVM VM (PID $(cat "$PID_FILE"), RAM=${ram_mb}MB, SSH=127.0.0.1:${SSH_PORT}, K8S=127.0.0.1:${K8S_PORT})"
}

cmd_stop() {
  if [[ ! -f "$PID_FILE" ]]; then
    echo "No PID file found."
    return 0
  fi
  local pid
  pid="$(cat "$PID_FILE")"
  if kill -0 "$pid" 2>/dev/null; then
    kill "$pid"
    sleep 2
    if kill -0 "$pid" 2>/dev/null; then
      kill -9 "$pid" || true
    fi
    echo "Stopped VM (PID ${pid})"
  fi
  rm -f "$PID_FILE" "$MON_SOCK"
}

cmd_reset_ephemeral() {
  local snap="${1:?snapshot_qcow2 required}"
  local run_qcow2="${2:?run_qcow2 required}"
  cmd_stop
  rm -f "$run_qcow2"
  qemu-img create -f qcow2 -b "$snap" -F qcow2 "$run_qcow2"
  echo "Reset clean CoW overlay ${run_qcow2} -> ${snap}"
}

cmd_status() {
  if [[ -f "$PID_FILE" ]] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
    echo "RUNNING (PID $(cat "$PID_FILE"))"
  else
    echo "STOPPED"
  fi
}

cmd_ssh() {
  ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -p "$SSH_PORT" ubuntu@127.0.0.1 "$@"
}

main() {
  local cmd="${1:-}"
  shift || true
  case "$cmd" in
    make-seed-iso) cmd_make_seed_iso "$@" ;;
    create-overlay) cmd_create_overlay "$@" ;;
    start) cmd_start "$@" ;;
    reset-ephemeral) cmd_reset_ephemeral "$@" ;;
    stop) cmd_stop ;;
    status) cmd_status ;;
    ssh) cmd_ssh "$@" ;;
    *) usage; exit 1 ;;
  esac
}

main "$@"
