# LiveWatch - Real-Time Server and Website Monitor

A small monitoring tool I built to learn how cloud support teams spot problems early.
It runs on an AWS EC2 Linux server and shows live CPU, memory and disk usage, checks my
websites every 15 seconds (HTTP status, response time, DNS and SSL certificate expiry),
and sends me a **Telegram alert** the moment something breaks.

**Tech:** Python, Flask, psutil, Chart.js, Telegram Bot API, AWS EC2 (Ubuntu), Linux

## What it checks
| Check | Alert when |
|-------|-----------|
| CPU / Memory | above 85% |
| Disk | above 90% |
| Website | DNS fails, timeout, connection refused, HTTP 4xx/5xx |
| SSL certificate | expires in less than 15 days |

## Problems I tested it with
(Fill this in with what you actually did and saw)
| Test | What I did | What LiveWatch showed |
|------|-----------|-----------------------|
| High CPU | `stress --cpu 2 --timeout 120` | |
| Disk filling up | `fallocate -l 5G big.bin` | |
| Site down | stopped a test site / wrong URL | |
| DNS failure | added a fake domain | |

## Run it
```bash
pip install -r requirements.txt
cp .env.example .env      # add your Telegram token + chat id
python app.py             # open http://localhost:8000
```

## Screenshots
![dashboard](screenshots/dashboard.png)

<!-- telegram alert screenshot coming soon -->
