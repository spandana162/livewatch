"""Background checks: server health + website uptime/DNS/SSL. Sends Telegram alerts."""
import os, ssl, socket, time, threading, datetime
from urllib.parse import urlparse
import psutil, requests

STATE = {"server": {}, "sites": {}, "alerts": []}
LOCK = threading.Lock()
_last_alert = {}   # so the same alert isn't sent again every 15 seconds


def send_telegram(text):
    token, chat = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat:
        return
    try:
        requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                      data={"chat_id": chat, "text": text}, timeout=10)
    except requests.RequestException:
        pass


def alert(key, message, cooldown=300):
    now = time.time()
    if now - _last_alert.get(key, 0) < cooldown:
        return
    _last_alert[key] = now
    stamp = datetime.datetime.now().strftime("%H:%M:%S")
    with LOCK:
        STATE["alerts"].insert(0, {"time": stamp, "message": message})
        STATE["alerts"] = STATE["alerts"][:30]
    send_telegram(f"⚠️ LiveWatch: {message}")


def ssl_days_left(host):
    ctx = ssl.create_default_context()
    with socket.create_connection((host, 443), timeout=5) as sock:
        with ctx.wrap_socket(sock, server_hostname=host) as s:
            expires = datetime.datetime.strptime(s.getpeercert()["notAfter"], "%b %d %H:%M:%S %Y %Z")
    return (expires - datetime.datetime.utcnow()).days


def check_site(url):
    host = urlparse(url).hostname
    result = {"url": url, "dns": None, "status": None, "ms": None, "ssl_days": None, "ok": False, "error": ""}
    try:
        result["dns"] = socket.gethostbyname(host)
    except socket.gaierror:
        result["error"] = "DNS lookup failed"
        return result
    try:
        start = time.time()
        r = requests.get(url, timeout=10)
        result["ms"] = int((time.time() - start) * 1000)
        result["status"] = r.status_code
        result["ok"] = r.status_code < 400
        if not result["ok"]:
            result["error"] = f"HTTP {r.status_code}"
    except requests.exceptions.SSLError:
        result["error"] = "SSL certificate error"
    except requests.exceptions.ConnectionError:
        result["error"] = "Connection refused / unreachable"
    except requests.exceptions.Timeout:
        result["error"] = "Timed out (firewall or server down?)"
    if url.startswith("https") and not result["error"].startswith("SSL"):
        try:
            result["ssl_days"] = ssl_days_left(host)
        except Exception:
            pass
    return result


def run_forever():
    sites = [s.strip() for s in os.getenv("SITES", "").split(",") if s.strip()]
    every = int(os.getenv("CHECK_EVERY_SECONDS", "15"))
    cpu_lim, mem_lim, disk_lim = (int(os.getenv(k, d)) for k, d in
                                  [("CPU_ALERT", "85"), ("MEM_ALERT", "85"), ("DISK_ALERT", "90")])
    while True:
        server = {
            "time": datetime.datetime.now().strftime("%H:%M:%S"),
            "cpu": psutil.cpu_percent(interval=1),
            "mem": psutil.virtual_memory().percent,
            "disk": psutil.disk_usage("/").percent,
        }
        if server["cpu"] > cpu_lim:  alert("cpu", f"CPU high: {server['cpu']}%")
        if server["mem"] > mem_lim:  alert("mem", f"Memory high: {server['mem']}%")
        if server["disk"] > disk_lim: alert("disk", f"Disk almost full: {server['disk']}%")

        site_results = {}
        for url in sites:
            r = check_site(url)
            site_results[url] = r
            if not r["ok"]:
                alert(f"down:{url}", f"{url} is DOWN - {r['error']}")
            if r["ssl_days"] is not None and r["ssl_days"] < 15:
                alert(f"ssl:{url}", f"SSL for {url} expires in {r['ssl_days']} days", cooldown=86400)

        with LOCK:
            STATE["server"] = server
            STATE["sites"] = site_results
        time.sleep(max(1, every - 1))
