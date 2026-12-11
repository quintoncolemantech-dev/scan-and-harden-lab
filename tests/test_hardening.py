"""Run each mode and check from the outside what an attacker could reach."""
import socket
import sys
import pathlib
import urllib.error
import urllib.request

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "lab"))
import services  # noqa: E402


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.0.2.1", 9))      # no packet is sent; picks the outward interface
        return s.getsockname()[0]
    finally:
        s.close()


def port_open(host, port):
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex((host, port)) == 0


def get(url):
    try:
        with urllib.request.urlopen(url, timeout=2) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, ""


@pytest.fixture
def mode(request):
    servers = services.run(request.param)
    yield request.param
    for s in servers:
        s.shutdown(); s.server_close()


@pytest.mark.parametrize("mode", ["weak"], indirect=True)
def test_weak_exposes_console_and_backup(mode):
    ip = lan_ip()
    assert port_open(ip, 9000)
    status, body = get(f"http://{ip}:8080/")
    assert status == 200 and "backup.sql" in body


@pytest.mark.parametrize("mode", ["hardened"], indirect=True)
def test_hardened_closes_console_to_network(mode):
    assert not port_open(lan_ip(), 9000)
    assert port_open("127.0.0.1", 9000)          # still usable on the box itself


@pytest.mark.parametrize("mode", ["hardened"], indirect=True)
def test_hardened_hides_files_and_listing(mode):
    ip = lan_ip()
    assert get(f"http://{ip}:8080/backup.sql")[0] == 404
    assert get(f"http://{ip}:8080/old-config.txt")[0] == 404
    status, body = get(f"http://{ip}:8080/index.html")
    assert status == 200 and "Public page" in body
