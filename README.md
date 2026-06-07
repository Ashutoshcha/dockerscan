## DockerScan — Dockerized Port Scanner

# Author
# Ashutosh Chauhan
DockerScan is a lightweight, containerized port scanner built with Python and Docker by Ashutosh Chauhan. It scans any target IP or domain for open ports, identifies running services (SSH, HTTP, FTP, MySQL, RDP, and more), assigns risk levels (High / Medium / Low), and optionally grabs service banners for deeper reconnaissance. The scanner supports multithreaded scanning for speed, fully configurable port ranges, and is entirely controlled via environment variables — making it simple to run anywhere Docker is installed without any local Python setup. Built as a hands-on cybersecurity learning project, it demonstrates core concepts of network reconnaissance, socket programming, containerization, and Docker Compose multi-service orchestration.
# DockerScan — Dockerized Port Scanner

A beginner-friendly port scanner built with Python, packaged in Docker.
**For educational and ethical use only. Only scan targets you own or have permission to scan.**

---

## Project Structure

```
portscanner/
├── scanner.py          # Main Python scanner
├── Dockerfile          # Docker image definition
├── docker-compose.yml  # Easy multi-config runner
└── README.md           # This file
```

---

## Quick Start

### Step 1 — Build the Docker image
```bash
docker build -t dockerscan .
```

### Step 2 — Run a scan
```bash
# Scan a target (ports 1–1024)
docker run --rm -e TARGET=scanme.nmap.org dockerscan

# Custom port range
docker run --rm -e TARGET=scanme.nmap.org -e START_PORT=1 -e END_PORT=500 dockerscan

# Full scan (all 65535 ports) — faster threads, no banners
docker run --rm \
  -e TARGET=scanme.nmap.org \
  -e START_PORT=1 \
  -e END_PORT=65535 \
  -e THREADS=300 \
  -e GRAB_BANNERS=false \
  dockerscan
```

---

## Environment Variables

| Variable       | Default        | Description                         |
|----------------|----------------|-------------------------------------|
| `TARGET`       | *(required)*   | IP address or hostname to scan      |
| `START_PORT`   | `1`            | First port in range                 |
| `END_PORT`     | `1024`         | Last port in range                  |
| `THREADS`      | `100`          | Concurrent threads (higher = faster)|
| `GRAB_BANNERS` | `true`         | Try to grab service banners         |
| `TIMEOUT`      | `1.0`          | Socket timeout in seconds           |

---

## Using docker-compose

```bash
# Quick scan (ports 1-1024)
docker-compose run portscan

# Full scan (all ports)
docker-compose run fullscan

# Web ports only (80-8443)
docker-compose run webscan
```

To change target, edit `docker-compose.yml` and update the `TARGET` value.

---

## Run Without Docker (Local Python)

```bash
python scanner.py scanme.nmap.org
python scanner.py scanme.nmap.org 1 500
```

---

## Sample Output

```
  [OPEN]  Port 22     SSH             [LOW]
  [OPEN]  Port 80     HTTP            [LOW]      → HTTP/1.1 200 OK
  [OPEN]  Port 445    SMB             [HIGH RISK]
  [OPEN]  Port 3389   RDP             [HIGH RISK]

  ────────────────────────────────────────────────
  Scan complete — 4 open port(s) found in 6.32s
```

---

## Legal Notice

Only scan systems you own or have explicit written permission to test.
Unauthorized port scanning may be illegal under IT Act 2000 (India) and similar laws.
`scanme.nmap.org` is a legal practice target provided by the Nmap project.

---

## Skills Demonstrated

- Python socket programming
- Multithreading with `ThreadPoolExecutor`
- Docker image creation and containerization
- Environment variable configuration
- Docker Compose multi-service setup
- Network reconnaissance concepts

##### Basic Command


# Default scan (ports 1-1024)
docker run --rm -e TARGET=scanme.nmap.org dockerscan

# Custom port range
docker run --rm -e TARGET=scanme.nmap.org -e START_PORT=1 -e END_PORT=500 dockerscan

# Full scan (all 65535 ports)
docker run --rm -e TARGET=scanme.nmap.org -e END_PORT=65535 -e THREADS=300 -e GRAB_BANNERS=false dockerscan

# Web ports only
docker run --rm -e TARGET=scanme.nmap.org -e START_PORT=80 -e END_PORT=8443 dockerscan

# Single port check
docker run --rm -e TARGET=scanme.nmap.org -e START_PORT=22 -e END_PORT=22 dockerscan


##### For Scan Your Own Network
# own router
docker run --rm -e TARGET=192.168.1.1 dockerscan

# own PC
docker run --rm -e TARGET=127.0.0.1 dockerscan

###### Speed control:
# Fast scan 
docker run --rm -e TARGET=scanme.nmap.org -e THREADS=300 -e TIMEOUT=0.5 dockerscan

# Slow but accurate
docker run --rm -e TARGET=scanme.nmap.org -e THREADS=50 -e TIMEOUT=2.0 dockerscan

##### docker-compose se:

cmddocker-compose run portscan    # ports 1-1024
docker-compose run fullscan    # all 65535 ports
docker-compose run webscan     # web ports 80-8443

##### Save Scan result in file 
cmddocker run --rm -e TARGET=scanme.nmap.org dockerscan > result.txt