# 3D Print Log — Deployment Guide for Forpsi Ubuntu Server

**Application:** 3D Print Log  
**Stack:** Python 3 / Flask / SQLite  
**Target:** Bare Ubuntu server (VPS or dedicated — e.g. Forpsi)

---

## Table of Contents

1. [Requirements](#1-requirements)
2. [Initial Server Setup](#2-initial-server-setup)
3. [Install the Application](#3-install-the-application)
4. [Configure a Secret Key](#4-configure-a-secret-key)
5. [Run with Gunicorn (production WSGI server)](#5-run-with-gunicorn-production-wsgi-server)
6. [Set Up Nginx as a Reverse Proxy](#6-set-up-nginx-as-a-reverse-proxy)
7. [Auto-start with systemd](#7-auto-start-with-systemd)
8. [Firewall (UFW)](#8-firewall-ufw)
9. [HTTPS with Let's Encrypt (optional but recommended)](#9-https-with-lets-encrypt-optional-but-recommended)
10. [Updating the Application](#10-updating-the-application)
11. [Moonraker Webhook Setup](#11-moonraker-webhook-setup)
12. [Troubleshooting](#12-troubleshooting)

---

## 1. Requirements

| Component | Version | Notes |
|---|---|---|
| **Ubuntu** | 20.04 LTS or newer | 22.04 LTS recommended |
| **Python** | 3.10 or newer | Usually pre-installed on Ubuntu 22.04 |
| **pip** | current | Included with Python |
| **git** | any | For cloning the repository |
| **Nginx** | any | Reverse proxy |
| **Gunicorn** | any | Production WSGI server |

A Forpsi VPS with 512 MB RAM and 1 vCPU is sufficient for a small team.  
You need **SSH access** to the server (provided by Forpsi in the welcome e-mail).

---

## 2. Initial Server Setup

### 2.1 Connect via SSH

```bash
ssh root@<your-server-ip>
```

Replace `<your-server-ip>` with the IP address shown in the Forpsi control panel.

### 2.2 Update the system

```bash
apt update && apt upgrade -y
```

### 2.3 Install required system packages

```bash
apt install -y python3 python3-pip python3-venv git nginx curl
```

Verify Python version (must be ≥ 3.10):

```bash
python3 --version
```

### 2.4 Create a dedicated system user (recommended)

Running the application as `root` is not recommended. Create a dedicated user:

```bash
adduser --system --group --no-create-home printlog
```

---

## 3. Install the Application

### 3.1 Create the application directory

```bash
mkdir -p /opt/printlog
chown printlog:printlog /opt/printlog
```

### 3.2 Clone the repository

```bash
cd /opt/printlog
git clone https://github.com/karillo81/3d-print-log.git .
```

> If the repository is private, you will be prompted for your GitHub credentials  
> or you can use a [Personal Access Token](https://github.com/settings/tokens).

### 3.3 Create a Python virtual environment

```bash
python3 -m venv venv
```

Activate it:

```bash
source venv/bin/activate
```

### 3.4 Install Python dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn
```

### 3.5 Compile translations

The application uses Flask-Babel for Czech/English UI translations. Compile the `.po` files into binary `.mo` files:

```bash
pybabel compile -d translations
```

> This step must be repeated every time you update the application (`git pull`).

### 3.6 Verify the installation

Start a quick test run (exit with Ctrl+C after checking):

```bash
python3 app.py
```

You should see output like:

```
* Running on http://127.0.0.1:5000
```

Press **Ctrl+C** to stop.

---

## 4. Configure a Secret Key

The default secret key in `app.py` (`mingda1000-secret`) is public. **You must change it** before exposing the server to the internet.

### 4.1 Generate a secure random key

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Copy the output — it will look like:
```
a3f8b2c1d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1
```

### 4.2 Create the local config file

```bash
nano /opt/printlog/config_local.py
```

Paste the following (replace the example key with your generated key):

```python
SECRET_KEY = "a3f8b2c1d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1"
DB_PATH    = "/opt/printlog/prints.db"
```

Save and exit (`Ctrl+O`, `Enter`, `Ctrl+X`).

> `config_local.py` is listed in `.gitignore` and will never be committed to GitHub.  
> `app.py` and `database.py` automatically read `SECRET_KEY` and `DB_PATH` from this file if it exists.

---

## 5. Run with Gunicorn (production WSGI server)

Gunicorn is a production-grade WSGI server — unlike Flask's built-in server it handles multiple requests concurrently and is stable for production use.

Test Gunicorn manually first:

```bash
cd /opt/printlog
source venv/bin/activate
gunicorn --workers 2 --bind 127.0.0.1:5000 app:app
```

If you see `Listening at: http://127.0.0.1:5000`, everything is working.  
Press **Ctrl+C** to stop — we will use systemd to keep it running permanently.

---

## 6. Set Up Nginx as a Reverse Proxy

Nginx listens on port 80 (and optionally 443 for HTTPS) and forwards requests to Gunicorn on port 5000.

### 6.1 Create an Nginx site configuration

```bash
nano /etc/nginx/sites-available/printlog
```

Paste the following (replace `your-domain.com` with your actual domain or the server IP):

```nginx
server {
    listen 80;
    server_name your-domain.com;   # or use the server IP, e.g. 1.2.3.4

    # Forward all requests to Gunicorn
    location / {
        proxy_pass         http://127.0.0.1:5000;
        proxy_set_header   Host              $host;
        proxy_set_header   X-Real-IP         $remote_addr;
        proxy_set_header   X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header   X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;
    }

    # Serve static files directly (faster than going through Python)
    location /static/ {
        alias /opt/printlog/static/;
        expires 7d;
    }
}
```

### 6.2 Enable the site and test the configuration

```bash
ln -s /etc/nginx/sites-available/printlog /etc/nginx/sites-enabled/
nginx -t
```

You should see `syntax is ok` and `test is successful`.

### 6.3 Reload Nginx

```bash
systemctl reload nginx
```

---

## 7. Auto-start with systemd

Create a systemd service so Gunicorn starts automatically on boot and restarts on failure.

### 7.1 Create the service file

```bash
nano /etc/systemd/system/printlog.service
```

Paste the following:

```ini
[Unit]
Description=3D Print Log (Gunicorn)
After=network.target

[Service]
User=printlog
Group=printlog
WorkingDirectory=/opt/printlog
ExecStart=/opt/printlog/venv/bin/gunicorn \
          --workers 2 \
          --bind 127.0.0.1:5000 \
          --access-logfile /var/log/printlog-access.log \
          --error-logfile  /var/log/printlog-error.log \
          app:app
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

### 7.2 Create log files and set permissions

```bash
touch /var/log/printlog-access.log /var/log/printlog-error.log
chown printlog:printlog /var/log/printlog-access.log /var/log/printlog-error.log
chown -R printlog:printlog /opt/printlog
```

### 7.3 Enable and start the service

```bash
systemctl daemon-reload
systemctl enable printlog
systemctl start printlog
```

### 7.4 Verify the service is running

```bash
systemctl status printlog
```

You should see `Active: active (running)`.

Check the logs if something went wrong:

```bash
journalctl -u printlog -n 50
```

---

## 8. Firewall (UFW)

### 8.1 Allow HTTP and HTTPS traffic

```bash
ufw allow OpenSSH
ufw allow 'Nginx Full'
ufw enable
```

> `Nginx Full` opens both port 80 (HTTP) and port 443 (HTTPS).  
> `OpenSSH` ensures you do not lock yourself out.

### 8.2 Verify rules

```bash
ufw status
```

Expected output:

```
Status: active

To                         Action      From
--                         ------      ----
OpenSSH                    ALLOW       Anywhere
Nginx Full                 ALLOW       Anywhere
```

### 8.3 Restricting Moonraker webhook access (optional)

If your 3D printer is on the same network or reachable via a fixed IP, you can restrict webhook access to that IP only:

```bash
ufw allow from <printer-ip> to any port 80
```

---

## 9. HTTPS with Let's Encrypt (optional but recommended)

If you have a domain name pointing to your server, you can get a free SSL certificate.

### 9.1 Install Certbot

```bash
apt install -y certbot python3-certbot-nginx
```

### 9.2 Obtain a certificate

```bash
certbot --nginx -d your-domain.com
```

Certbot will automatically update your Nginx configuration to use HTTPS and set up auto-renewal.

### 9.3 Verify auto-renewal

```bash
certbot renew --dry-run
```

> Without a domain name (using only an IP address), Let's Encrypt cannot issue a certificate. In that case, HTTP on port 80 is sufficient for local/private network use.

---

## 10. Updating the Application

When a new version is published on GitHub, update the server as follows:

```bash
cd /opt/printlog
git pull origin main
source venv/bin/activate
pip install -r requirements.txt
pybabel compile -d translations
sudo systemctl restart printlog
```

> **Your data is safe:** The database file `prints.db` is not tracked by Git and will never be overwritten by `git pull`.

---

## 11. Moonraker Webhook Setup

The application can receive webhook notifications from Klipper/Moonraker printers whenever a print starts.

### 11.1 Get the API key

1. Open the application in your browser.
2. Log in as an admin.
3. Go to **Admin → API Key**.
4. Copy the key shown on the page.

### 11.2 Configure Moonraker

Add the following to your Moonraker configuration (typically `moonraker.conf`):

```ini
[notifier print_log_webhook]
url: http://<server-ip>/api/webhook
events: started
body: {"file": "{filename}", "estimated_time": {estimated_time}, "filament_total": {filament_total}, "filament_type": "{filament_type}", "printer": "Your Printer Name"}
headers:
  X-Api-Key=YOUR_API_KEY_HERE
  Content-Type=application/json
```

> The section name `print_log_webhook` is arbitrary — you can use any name you like (e.g. `printlog`, `my_webhook`). What matters is that the `url`, `events`, `body`, and `headers` fields are correct.

Replace:
- `<server-ip>` — the IP address or domain of your Forpsi server
- `YOUR_API_KEY_HERE` — the key from step 11.1
- `Your Printer Name` — must exactly match the printer name in the application

### 11.3 Restart Moonraker

```bash
sudo systemctl restart moonraker
```

### 11.4 Test the webhook manually

```bash
curl -X POST http://<server-ip>/api/webhook \
  -H "Content-Type: application/json" \
  -H "X-Api-Key: YOUR_API_KEY_HERE" \
  -d '{"file": "test.gcode", "estimated_time": 3600, "filament_total": 5000, "filament_type": "PLA", "printer": "Your Printer Name"}'
```

Expected response:

```json
{"ok": true, "print_id": 1, "printer": "Your Printer Name"}
```

---

## 12. Troubleshooting

### Application fails to start

```
ModuleNotFoundError: No module named 'flask'
```

→ The virtual environment is not activated or dependencies are not installed:

```bash
cd /opt/printlog
source venv/bin/activate
pip install -r requirements.txt
```

---

```
Address already in use
```

→ Port 5000 is already occupied. Find what is using it:

```bash
ss -tlnp | grep 5000
```

Kill the conflicting process or change the port in the Gunicorn command.

---

### Nginx returns 502 Bad Gateway

→ Gunicorn is not running. Check the service status:

```bash
systemctl status printlog
journalctl -u printlog -n 50
```

---

### Webhook returns 401 Unauthorized

→ The API key is wrong. Copy it again from **Admin → API Key**.

---

### Database resets after restart

→ The application is starting from a different working directory and creating a new empty `prints.db`. Fix by setting an absolute path in `config_local.py`:

```python
DB_PATH = "/opt/printlog/prints.db"
```

Then restart:

```bash
sudo systemctl restart printlog
```

---

### Check printer status button does not work

1. Make sure the print has a printer assigned.
2. Go to **Admin → Printers → Edit** and set the **Moonraker URL** for that printer, e.g. `http://192.168.1.50:7125`.
3. Verify the URL is reachable from the server:
   ```bash
   curl http://192.168.1.50:7125/printer/info
   ```

---

### View live application logs

```bash
# systemd journal (Gunicorn stderr)
journalctl -u printlog -f

# Gunicorn access log
tail -f /var/log/printlog-access.log

# Gunicorn error log
tail -f /var/log/printlog-error.log
```

---

*Deployment guide for 3D Print Log on a bare Ubuntu server (Forpsi VPS or similar).*
