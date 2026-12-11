# Scan and harden: a self-contained lab

Two deliberately weak services, scanned with Nmap, hardened, and scanned again, with tests that check the result from an attacker's point of view.

[![tests](https://github.com/quintoncolemantech-dev/scan-and-harden-lab/actions/workflows/tests.yml/badge.svg)](https://github.com/quintoncolemantech-dev/scan-and-harden-lab/actions/workflows/tests.yml) ![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)

![Demo](docs/demo.gif)

## Before and after
| Finding | Weak | Hardened |
| --- | --- | --- |
| Admin console on port 9000 | Open to the network, no password | Bound to localhost only (closed from outside) |
| Web server on port 8080 | Lists every file, including `backup.sql` and `old-config.txt` | Serves only `public/`, no listings |
| Version banner | `SimpleHTTPServer 0.6 (Python 3.13.18)` | Generic |

## Safety
Run only on a machine you own. The files in `www/` are fake. Nothing here scans or touches any other system.

## Run it
```bash
python3 lab/services.py weak       # then: nmap -sV -p 8080,9000 <your-ip>
python3 lab/services.py hardened
pip install -r requirements-dev.txt && pytest -v
```

## License
MIT
