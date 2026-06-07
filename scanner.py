#!/usr/bin/env python3
"""
DockerScan - A simple port scanner built for learning Docker + cybersecurity.
Author: Built with Python + Docker
Usage: docker run --rm -e TARGET=192.168.1.1 dockerscan
"""

import socket
import os
import sys
import time
import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

# ── ANSI Colors ────────────────────────────────────────────────────────────────
GREEN   = "\033[92m"
RED     = "\033[91m"
YELLOW  = "\033[93m"
CYAN    = "\033[96m"
BOLD    = "\033[1m"
DIM     = "\033[2m"
RESET   = "\033[0m"

# ── Well-known port names ──────────────────────────────────────────────────────
PORT_NAMES = {
    21:   "FTP",
    22:   "SSH",
    23:   "Telnet",
    25:   "SMTP",
    53:   "DNS",
    80:   "HTTP",
    110:  "POP3",
    135:  "RPC",
    139:  "NetBIOS",
    143:  "IMAP",
    443:  "HTTPS",
    445:  "SMB",
    3306: "MySQL",
    3389: "RDP",
    5432: "PostgreSQL",
    5900: "VNC",
    6379: "Redis",
    8080: "HTTP-Alt",
    8443: "HTTPS-Alt",
    9200: "Elasticsearch",
    27017:"MongoDB",
}

# ── Risk levels ────────────────────────────────────────────────────────────────
HIGH_RISK = {23, 135, 139, 445, 3389, 5900}   # Telnet, RPC, NetBIOS, SMB, RDP, VNC
MED_RISK  = {21, 25, 110, 143, 6379, 27017}    # FTP, SMTP, POP3, IMAP, Redis, Mongo


def banner():
    print(f"""
{CYAN}{BOLD}
  ██████╗  ██████╗  ██████╗██╗  ██╗███████╗██████╗
  ██╔══██╗██╔═══██╗██╔════╝██║ ██╔╝██╔════╝██╔══██╗
  ██║  ██║██║   ██║██║     █████╔╝ █████╗  ██████╔╝
  ██║  ██║██║   ██║██║     ██╔═██╗ ██╔══╝  ██╔══██╗
  ██████╔╝╚██████╔╝╚██████╗██║  ██╗███████╗██║  ██║
  ╚═════╝  ╚═════╝  ╚═════╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝
  {RESET}{DIM}  Dockerized Port Scanner | Educational Use Only{RESET}
""")


def resolve_host(target):
    """Resolve hostname to IP."""
    try:
        ip = socket.gethostbyname(target)
        return ip
    except socket.gaierror:
        print(f"{RED}[ERROR] Cannot resolve host: {target}{RESET}")
        sys.exit(1)


def grab_banner(ip, port, timeout=1.5):
    """Try to grab service banner from open port."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            s.connect((ip, port))
            s.send(b"HEAD / HTTP/1.0\r\n\r\n")
            banner = s.recv(1024).decode(errors="ignore").strip()
            first_line = banner.split("\n")[0][:60]
            return first_line if first_line else None
    except:
        return None


def scan_port(ip, port, timeout=1.0):
    """Scan a single port. Returns (port, is_open)."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            result = s.connect_ex((ip, port))
            return (port, result == 0)
    except:
        return (port, False)


def risk_label(port):
    if port in HIGH_RISK:
        return f"{RED}[HIGH RISK]{RESET}"
    elif port in MED_RISK:
        return f"{YELLOW}[MEDIUM]{RESET}"
    else:
        return f"{GREEN}[LOW]{RESET}"


def print_result(port, service, banner_txt):
    risk = risk_label(port)
    svc  = f"{CYAN}{service:<15}{RESET}"
    port_str = f"{BOLD}{port:<6}{RESET}"
    banner_part = f"  {DIM}→ {banner_txt[:55]}{RESET}" if banner_txt else ""
    print(f"  {GREEN}[OPEN]{RESET}  Port {port_str}  {svc}  {risk}{banner_part}")


def scan(target, start_port, end_port, threads, grab_banners, timeout):
    ip = resolve_host(target)
    total_ports = end_port - start_port + 1

    print(f"  {DIM}Target    :{RESET} {BOLD}{target}{RESET}  ({ip})")
    print(f"  {DIM}Port range:{RESET} {start_port} – {end_port}  ({total_ports} ports)")
    print(f"  {DIM}Threads   :{RESET} {threads}")
    print(f"  {DIM}Started   :{RESET} {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"\n  {'─'*60}")
    print(f"  {'PORT':<8}{'SERVICE':<16}{'RISK':<16}BANNER")
    print(f"  {'─'*60}\n")

    open_ports   = []
    scanned      = 0
    start_time   = time.time()

    ports = list(range(start_port, end_port + 1))

    with ThreadPoolExecutor(max_workers=threads) as executor:
        futures = {executor.submit(scan_port, ip, p, timeout): p for p in ports}
        for future in as_completed(futures):
            port, is_open = future.result()
            scanned += 1

            # Progress bar every 100 ports
            if scanned % 100 == 0 or scanned == total_ports:
                pct = int((scanned / total_ports) * 30)
                bar = f"[{'█' * pct}{'░' * (30 - pct)}]"
                print(f"\r  {DIM}Scanning {bar} {scanned}/{total_ports}{RESET}", end="", flush=True)

            if is_open:
                open_ports.append(port)

    print(f"\r{' ' * 60}\r", end="")  # Clear progress line

    if not open_ports:
        print(f"  {YELLOW}No open ports found in range {start_port}–{end_port}{RESET}\n")
    else:
        open_ports.sort()
        for port in open_ports:
            service    = PORT_NAMES.get(port, "Unknown")
            banner_txt = grab_banner(ip, port) if grab_banners else None
            print_result(port, service, banner_txt)

    elapsed = round(time.time() - start_time, 2)
    print(f"\n  {'─'*60}")
    print(f"  {BOLD}Scan complete{RESET} — {len(open_ports)} open port(s) found in {elapsed}s")
    print(f"  {DIM}Scanned {scanned} ports on {target} ({ip}){RESET}\n")

    return open_ports


def main():
    # ── Read config from environment variables (Docker-friendly) ──────────────
    target      = os.getenv("TARGET", "").strip()
    start_port  = int(os.getenv("START_PORT", "1"))
    end_port    = int(os.getenv("END_PORT", "1024"))
    threads     = int(os.getenv("THREADS", "100"))
    grab_banners= os.getenv("GRAB_BANNERS", "true").lower() == "true"
    timeout     = float(os.getenv("TIMEOUT", "1.0"))

    banner()

    # Allow CLI override: python scanner.py <target>
    if len(sys.argv) > 1:
        target = sys.argv[1]
    if len(sys.argv) > 2:
        start_port = int(sys.argv[2])
    if len(sys.argv) > 3:
        end_port = int(sys.argv[3])

    if not target:
        print(f"{RED}[ERROR] No target specified!{RESET}")
        print(f"{YELLOW}Usage:{RESET}")
        print(f"  Docker : docker run --rm -e TARGET=scanme.nmap.org dockerscan")
        print(f"  Local  : python scanner.py scanme.nmap.org 1 1024\n")
        sys.exit(1)

    scan(target, start_port, end_port, threads, grab_banners, timeout)


if __name__ == "__main__":
    main()
