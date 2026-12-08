"""Truco-ACK — Instalador offline do Contador de Tento de Truco para Galaxy Watch (Tizen 5.5).

Localiza exclusivamente o relogio configurado em WATCH_MAC (.env) na rede Wi-Fi,
envia truco.html para a memoria interna do Samsung Internet e abre automaticamente.
Funciona no Windows e macOS.
"""
from __future__ import annotations

import base64
import concurrent.futures
import ipaddress
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENV_FILE = HERE / ".env"
HTML_SRC = HERE / "truco.html"
FAVICON_PNG = HERE / "favicon.png"
REMOTE_PATH = "/opt/usr/home/owner/apps_rw/.shared/com.samsung.wbrowser/data/truco.html"

SDB_CANDIDATES = [
    Path(r"C:\Program Files\Galaxy Watch Studio\tizen\tools\sdb.exe"),
    Path(r"C:\tizen-studio\tools\sdb.exe"),
    Path.home() / "tizen-studio" / "tools" / "sdb",
    Path("/Applications/GalaxyWatchStudio.app/Contents/tizen/tools/sdb"),
]


def load_dotenv(path: Path = ENV_FILE) -> None:
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = val


def normalize_mac(mac: str) -> str:
    parts = re.split(r"[:\-]", mac.strip().lower())
    if len(parts) == 6 and all(re.fullmatch(r"[0-9a-f]{1,2}", p) for p in parts):
        return "".join(p.zfill(2) for p in parts)
    return re.sub(r"[^0-9a-f]", "", mac.lower())


def get_primary_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def lookup_arp_by_mac(target_mac: str) -> str | None:
    target = normalize_mac(target_mac)
    if len(target) != 12:
        return None
    try:
        res = subprocess.run(["arp", "-a"], capture_output=True, encoding="latin-1", errors="replace", timeout=4)
        for line in (res.stdout or "").splitlines():
            ip_m = re.search(r"(\d+\.\d+\.\d+\.\d+)", line)
            mac_m = re.search(r"([0-9a-fA-F]{1,2}(?:[:\-][0-9a-fA-F]{1,2}){5})", line)
            if ip_m and mac_m and normalize_mac(mac_m.group(1)) == target:
                return ip_m.group(1)
    except Exception:
        pass
    return None


def _probe_host(ip: str) -> None:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.22)
            s.connect_ex((ip, 26101))
    except OSError:
        pass


def discover_watch_ip(watch_mac: str) -> str | None:
    ip = lookup_arp_by_mac(watch_mac)
    if ip:
        return ip
    pc_ip = get_primary_ip()
    try:
        net = ipaddress.ip_network(f"{pc_ip}/24", strict=False)
    except ValueError:
        return None
    hosts = [str(h) for h in net.hosts() if str(h) != pc_ip]
    with concurrent.futures.ThreadPoolExecutor(max_workers=64) as ex:
        list(ex.map(_probe_host, hosts))
    return lookup_arp_by_mac(watch_mac)


def find_sdb() -> str:
    env_sdb = os.environ.get("SDB_PATH", "").strip()
    if env_sdb and Path(env_sdb).exists():
        return env_sdb
    on_path = shutil.which("sdb")
    if on_path:
        return on_path
    for c in SDB_CANDIDATES:
        if c.exists():
            return str(c)
    raise FileNotFoundError("sdb nao encontrado. Defina SDB_PATH no .env ou instale Galaxy Watch Studio / Tizen Studio.")


def main() -> None:
    load_dotenv()
    sdb = find_sdb()

    watch_ip = sys.argv[1].strip() if len(sys.argv) > 1 and sys.argv[1].strip() else ""
    if not watch_ip:
        watch_mac = os.environ.get("WATCH_MAC", "").strip()
        if len(normalize_mac(watch_mac)) != 12:
            print("ERRO: informe o IP do relogio como argumento ou configure WATCH_MAC no arquivo .env.")
            sys.exit(1)
        print(f"Procurando relogio com MAC {watch_mac} na rede Wi-Fi...")
        found = discover_watch_ip(watch_mac)
        if not found:
            print(f"ERRO: relogio com MAC {watch_mac} nao encontrado nesta rede Wi-Fi.")
            sys.exit(1)
        watch_ip = found
        print(f"Relogio encontrado: {watch_ip}")

    target = watch_ip if ":" in watch_ip else f"{watch_ip}:26101"
    subprocess.run([sdb, "connect", watch_ip], check=False)

    print(f"Enviando {HTML_SRC.name} para a memoria interna do relogio...")
    html_text = HTML_SRC.read_text(encoding="utf-8")
    if FAVICON_PNG.exists():
        b64 = base64.b64encode(FAVICON_PNG.read_bytes()).decode("ascii")
        data_uri = f"data:image/png;base64,{b64}"
        html_text = html_text.replace('href="favicon.png"', f'href="{data_uri}"')
        html_text = html_text.replace('href="icon-192.png"', f'href="{data_uri}"')
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tf:
        tf.write(html_text)
        tmp_html = Path(tf.name)
    try:
        subprocess.run([sdb, "-s", target, "push", str(tmp_html), REMOTE_PATH], check=True)
    finally:
        tmp_html.unlink(missing_ok=True)

    cmd = (
        f"chmod 644 {REMOTE_PATH}; "
        "input_generator_tool device_wakeup; sleep 1; "
        "launch_app com.samsung.wbrowser __APP_SVC_OP_TYPE__ "
        f"http://tizen.org/appcontrol/operation/view __APP_SVC_URI__ 'file://{REMOTE_PATH}'"
    )
    print("Abrindo Contador de Truco no relogio...")
    subprocess.run([sdb, "-s", target, "shell", cmd], check=True)
    print("\nPRONTO! Agora no relogio:")
    print("-> Toque nos '...' na borda direita do Samsung Internet -> Adicionar aos Favoritos.")
    print("-> Depois disso funciona 100% OFFLINE em qualquer lugar (sem PC e sem Wi-Fi)!")


if __name__ == "__main__":
    main()
