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
| Test | What I did | What LiveWatch showed |
|------|-----------|-----------------------|
| High memory | Ran it on my Windows laptop with many Chrome tabs open | Memory high alert at 92.7% |
| High CPU | Same, while loading heavy pages | CPU high alert at 85.8%, spike on the live graph |
| Real websites | Monitored my portfolio, GitHub and IBM | All UP 200, 240-431 ms response, DNS IPs and SSL days left shown |
| Network outage | Turned off Wi-Fi for about 20 seconds | All 3 sites DOWN with "DNS lookup failed" and alerts in the same check cycle; back to UP after Wi-Fi came back |

## Run it
```bash
pip install -r requirements.txt
cp .env.example .env      # add your Telegram token + chat id
python app.py             # open http://localhost:8000
```

## Screenshots
![dashboard](screenshots/dashboard.png)

**Wi-Fi turned off - every site goes DOWN:**

![sites down](screenshots/sites-down.png)

<!-- telegram alert screenshot coming soon -->
