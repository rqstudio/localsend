#!/usr/bin/env python3
"""Find LocalSend devices on your local network.

Added by rqstudio. Scans your local /24 network for devices answering
on the LocalSend port (53317) so you can check both devices can see
each other before sending a file. Read-only: it only opens a TCP
connection and closes it. No data is sent.

Usage: python3 find_localsend_devices.py
"""
import socket
from concurrent.futures import ThreadPoolExecutor

PORT = 53317

def local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    finally:
        s.close()

def probe(ip):
    try:
        with socket.create_connection((ip, PORT), timeout=0.4):
            return ip
    except OSError:
        return None

def main():
    ip = local_ip()
    base = ".".join(ip.split(".")[:3])
    print(f"Your IP: {ip}")
    print(f"Scanning {base}.1-254 on port {PORT} ...")
    hosts = [f"{base}.{i}" for i in range(1, 255)]
    with ThreadPoolExecutor(max_workers=64) as pool:
        found = [r for r in pool.map(probe, hosts) if r]
    if found:
        print("LocalSend devices found:")
        for host in found:
            print(f"  - {host}")
    else:
        print("No LocalSend device answered. Check both devices are on")
        print("the same Wi-Fi and the LocalSend app is open.")

if __name__ == "__main__":
    main()
