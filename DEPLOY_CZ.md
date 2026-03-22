# Provozní kniha 3D tisku — Průvodce nasazením

**Aplikace:** 3D Print Log
**Technologie:** Python 3 / Flask / SQLite

---

## Obsah

1. [Požadavky](#1-požadavky)
2. [Přenesení aplikace na nový počítač/server](#2-přenesení-aplikace-na-nový-počítačserver)
3. [Instalace na Windows](#3-instalace-na-windows)
4. [Instalace na Linux (Raspberry Pi / Ubuntu / Debian)](#4-instalace-na-linux-raspberry-pi--ubuntu--debian)
5. [Konfigurace produkčního prostředí](#5-konfigurace-produkčního-prostředí)
6. [Automatické spuštění při startu systému](#6-automatické-spuštění-při-startu-systému)
7. [Přístup přes síť — firewall a adresování](#7-přístup-přes-síť--firewall-a-adresování)
8. [Nastavení Moonrakeru — odesílání webhook oznámení](#8-nastavení-moonrakeru--odesílání-webhook-oznámení)
9. [Ověření funkčnosti](#9-ověření-funkčnosti)
10. [Řešení problémů](#10-řešení-problémů)
11. [Správa kódu přes GitHub](#11-správa-kódu-přes-github)

---

## 1. Požadavky

### Software

| Komponenta | Verze | Poznámka |
|---|---|---|
| **Python** | 3.10 nebo novější | [python.org](https://www.python.org/downloads/) |
| **pip** | aktuální | součást Pythonu |
| Flask | ≥ 3.0.0 | nainstaluje se automaticky |
| Flask-Login | ≥ 0.6.3 | nainstaluje se automaticky |
| Flask-Babel | ≥ 3.0.0 | nainstaluje se automaticky |
| requests | ≥ 2.31.0 | nainstaluje se automaticky |

### Síť

- Server a tiskárny (Klipper/Moonraker) musí být ve **stejné lokální síti**, nebo musí být server dostupný z internetu přes přesměrování portů.
- Doporučená **pevná IP adresa** serveru (statická IP nebo DHCP rezervace na routeru).

---

## 2. Přenesení aplikace na nový počítač/server

### Možnost A — zkopírování složky

Zkopírujte celou složku aplikace na nový počítač. Musí obsahovat:

```
3d-provozni-kniha/
├── app.py
├── database.py
├── requirements.txt
├── babel.cfg
├── static/
│   └── style.css
├── templates/
│   └── *.html
└── translations/
    └── cs/LC_MESSAGES/messages.mo
```

> **Databáze:** Soubor `prints.db` obsahuje vaše data. Pokud přenášíte existující data, zkopírujte ho také. Pokud chcete začít s prázdnou databází, soubor nekopírujte — vytvoří se automaticky při prvním spuštění.

### Možnost B — přes USB disk nebo síťový disk

1. Zabalte složku do `.zip` archivu.
2. Přesuňte na cílový počítač a rozbalte do pracovní složky, např. `C:\Apps\provozni-kniha` nebo `/opt/provozni-kniha`.

### Možnost C — přes GitHub (doporučeno pro správu verzí)

Podrobný postup pro práci s GitHubem je popsán v sekci [11. Správa kódu přes GitHub](#11-správa-kódu-přes-github).

Stručně — na cílovém serveru stačí:

```bash
git clone https://github.com/vase-jmeno/vase-repo.git /opt/provozni-kniha
```

---

## 3. Instalace na Windows

### 3.1 Instalace Pythonu

1. Stáhněte Python 3.11 nebo novější z [python.org](https://www.python.org/downloads/).
2. Spusťte instalátor.
3. **Důležité:** Zaškrtněte možnost **„Add Python to PATH"** před kliknutím na Install.
4. Po instalaci ověřte v příkazovém řádku:
   ```cmd
   python --version
   ```
   Mělo by se zobrazit např. `Python 3.11.9`.

### 3.2 Vytvoření virtuálního prostředí

Otevřete **Příkazový řádek** (cmd) a přejděte do složky aplikace:

```cmd
cd C:\Apps\provozni-kniha
python -m venv venv
```

Aktivujte virtuální prostředí:

```cmd
venv\Scripts\activate
```

Po aktivaci se na začátku řádku zobrazí `(venv)`.

### 3.3 Instalace závislostí

```cmd
pip install -r requirements.txt
pybabel compile -d translations
```

Dojde ke stažení a instalaci Flask, Flask-Login, Flask-Babel a requests. Příkaz `pybabel compile` vytvoří zkompilované překlady potřebné pro češtinu.

### 3.4 Nastavení tajného klíče (doporučeno)

> Výchozí tajný klíč v kódu (`mingda1000-secret`) je znám každému, kdo má přístup ke zdrojovému kódu. Před nasazením ho změňte.

Otevřete `app.py` a na řádku 14 změňte:

```python
app.secret_key = "mingda1000-secret"
```

na náhodný dlouhý řetězec, např.:

```python
app.secret_key = "muj-super-tajny-klic-2026-xK9qR2mP"
```

Nebo použijte Python pro vygenerování náhodného klíče:

```cmd
python -c "import secrets; print(secrets.token_hex(32))"
```

Vygenerovaný řetězec vložte jako hodnotu `secret_key`.

### 3.5 Spuštění aplikace (vývojový server)

```cmd
python app.py
```

Aplikace se spustí na adrese `http://localhost:5000`. Vývojový server je vhodný pro **domácí / lokální použití** — není vhodný pro produkční nasazení přístupné z internetu.

### 3.6 Produkční server na Windows — Waitress

Pro stabilnější provoz nainstalujte **Waitress** (produkční WSGI server pro Windows):

```cmd
pip install waitress
```

Spuštění:

```cmd
waitress-serve --host=0.0.0.0 --port=5000 app:app
```

Přepínač `--host=0.0.0.0` zpřístupní server ze sítě (dostupný z jiných zařízení ve stejné síti).

---

## 4. Instalace na Linux (Raspberry Pi / Ubuntu / Debian)

Tento postup je doporučen pro trvalé nasazení na dedikovaný server nebo Raspberry Pi.

### 4.1 Aktualizace systému a instalace Pythonu

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3 python3-pip python3-venv
```

Ověřte verzi:

```bash
python3 --version
```

### 4.2 Vytvoření složky aplikace

```bash
sudo mkdir -p /opt/provozni-kniha
sudo chown $USER:$USER /opt/provozni-kniha
```

Zkopírujte soubory aplikace do `/opt/provozni-kniha/` (pomocí `scp`, USB nebo `git clone`).

### 4.3 Vytvoření virtuálního prostředí

```bash
cd /opt/provozni-kniha
python3 -m venv venv
source venv/bin/activate
```

### 4.4 Instalace závislostí

```bash
pip install -r requirements.txt
pybabel compile -d translations
```

### 4.5 Nastavení tajného klíče

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Zkopírujte vygenerovaný řetězec a upravte `app.py`:

```bash
nano app.py
```

Najděte řádek:
```python
app.secret_key = "mingda1000-secret"
```
Změňte na svůj vygenerovaný klíč, uložte (`Ctrl+O`, `Enter`, `Ctrl+X`).

### 4.6 Testovací spuštění

```bash
python3 app.py
```

Odezva:
```
 * Running on http://127.0.0.1:5000
```

Ukončete pomocí `Ctrl+C`.

### 4.7 Produkční server — Gunicorn

```bash
pip install gunicorn
```

Spuštění pro přístup ze sítě:

```bash
gunicorn --bind 0.0.0.0:5000 --workers 2 app:app
```

---

## 5. Konfigurace produkčního prostředí

### 5.1 Změna portu

Výchozí port je **5000**. Chcete-li změnit port:

- **Gunicorn:** `--bind 0.0.0.0:8080`
- **Waitress:** `--port=8080`
- **Flask dev:** upravte `app.run(port=8080)` v `app.py`

### 5.2 Vypnutí debug módu

V `app.py` na posledním řádku změňte:

```python
app.run(debug=True, port=5000)
```

na:

```python
app.run(debug=False, host="0.0.0.0", port=5000)
```

> **Pozor:** Debug mód nikdy nespouštějte na serveru přístupném z internetu — odhaluje citlivé informace.

### 5.3 Umístění databáze

Databáze `prints.db` se vytváří ve složce, ze které je aplikace spuštěna. Chcete-li pevně nastavit umístění, upravte v `database.py` řádek:

```python
DB_PATH = "prints.db"
```

na absolutní cestu, např.:

```python
DB_PATH = "/opt/provozni-kniha/prints.db"
```

### 5.4 Záloha dat

Databáze je jeden soubor `prints.db`. Pravidelnou zálohu zajistíte jednoduchým kopírováním:

**Linux (cron – každý den ve 2:00):**

```bash
crontab -e
```

Přidejte řádek:

```
0 2 * * * cp /opt/provozni-kniha/prints.db /opt/provozni-kniha/backup/prints_$(date +\%Y\%m\%d).db
```

**Windows (naplánovaná úloha nebo skript):**

```cmd
copy C:\Apps\provozni-kniha\prints.db C:\Backup\prints_%DATE:~-4,4%%DATE:~-10,2%%DATE:~-7,2%.db
```

---

## 6. Automatické spuštění při startu systému

### 6.1 Linux — systemd služba

Vytvořte soubor služby:

```bash
sudo nano /etc/systemd/system/provozni-kniha.service
```

Vložte následující obsah (upravte cesty podle vašeho prostředí):

```ini
[Unit]
Description=3D Print Log – Provozní kniha
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/opt/provozni-kniha
ExecStart=/opt/provozni-kniha/venv/bin/gunicorn --bind 0.0.0.0:5000 --workers 2 app:app
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

> Nahraďte `User=pi` vaším uživatelským jménem (zjistíte příkazem `whoami`).

Aktivace a spuštění:

```bash
sudo systemctl daemon-reload
sudo systemctl enable provozni-kniha
sudo systemctl start provozni-kniha
```

Ověření stavu:

```bash
sudo systemctl status provozni-kniha
```

Zobrazení logů:

```bash
sudo journalctl -u provozni-kniha -f
```

### 6.2 Windows — automatické spuštění při přihlášení

**Varianta A — Startup složka:**

1. Vytvořte soubor `start_app.bat` ve složce aplikace:
   ```bat
   @echo off
   cd /d C:\Apps\provozni-kniha
   call venv\Scripts\activate
   waitress-serve --host=0.0.0.0 --port=5000 app:app
   ```

2. Stiskněte `Win + R`, zadejte `shell:startup` a potvrďte.
3. Do otevřené složky vložte zástupce (nebo zkopírujte) soubor `start_app.bat`.

**Varianta B — Windows Scheduled Task:**

1. Otevřete **Plánovač úloh** (Task Scheduler).
2. Klikněte na **Vytvořit základní úlohu**.
3. Název: `Provozni kniha 3D`.
4. Spouštět: **Při spuštění počítače**.
5. Akce: **Spustit program** → vyberte `start_app.bat`.
6. Zaškrtněte „Spustit bez ohledu na přihlášení uživatele".

---

## 7. Přístup přes síť — firewall a adresování

### 7.1 Zjištění IP adresy serveru

**Linux:**
```bash
ip addr show | grep "inet " | grep -v 127.0.0.1
```

**Windows:**
```cmd
ipconfig
```

Hledejte sekci vaší síťové karty, např. `192.168.1.X`.

### 7.2 Otevření portu ve firewallu

**Linux (ufw):**
```bash
sudo ufw allow 5000/tcp
sudo ufw reload
```

**Linux (firewalld):**
```bash
sudo firewall-cmd --permanent --add-port=5000/tcp
sudo firewall-cmd --reload
```

**Windows:**

1. Otevřete **Windows Defender Firewall s pokročilým nastavením**.
2. Klikněte na **Příchozí pravidla → Nové pravidlo**.
3. Typ: **Port** → TCP → Konkrétní port: `5000`.
4. Akce: **Povolit připojení**.
5. Pojmenujte pravidlo `Provozni kniha 3D`.

### 7.3 Pevná IP adresa serveru (doporučeno)

Aby se IP adresa serveru neměnila, nastavte ji staticky nebo si v routeru rezervujte IP podle MAC adresy síťové karty.

**Linux — statická IP (netplan, Ubuntu/Debian):**

```bash
sudo nano /etc/netplan/01-netcfg.yaml
```

```yaml
network:
  version: 2
  ethernets:
    eth0:
      dhcp4: false
      addresses:
        - 192.168.1.100/24
      gateway4: 192.168.1.1
      nameservers:
        addresses: [8.8.8.8, 8.8.4.4]
```

```bash
sudo netplan apply
```

### 7.4 Přístup z prohlížeče

Po spuštění aplikace a otevření portu se do aplikace přihlásíte z libovolného zařízení ve stejné síti na adrese:

```
http://192.168.1.100:5000
```

(nahraďte IP adresou vašeho serveru a portem dle konfigurace)

---

## 8. Nastavení Moonrakeru — odesílání webhook oznámení

Tato část popisuje konfiguraci Moonrakeru (Klipper) tak, aby odesílal automatická oznámení do provozní knihy při zahájení každého tisku.

### 8.1 Předpoklady

- Server s provozní knihou je spuštěn a dostupný ze sítě tiskárny.
- Znáte IP adresu serveru (např. `192.168.1.100`) a port (výchozí `5000`).
- Máte přístup k souborům Moonrakeru (přes SSH nebo Mainsail/Fluidd file editor).

### 8.2 Získání API klíče

1. Přihlaste se do provozní knihy.
2. Klikněte na **API klíč** v navigaci.
3. Zkopírujte zobrazený klíč (tlačítko **Kopírovat**).

### 8.3 Konfigurace Moonrakeru — jednoduchá varianta

Otevřete konfigurační soubor Moonrakeru:

```bash
nano ~/printer_data/config/moonraker.conf
```

nebo

```bash
nano ~/klipper_config/moonraker.conf
```

Na konec souboru přidejte následující blok:

```ini
[notifier provozni_kniha_simple]
url: http://192.168.1.100:5000/api/webhook
events: started
body: {event_name}
headers:
  X-Api-Key=VAS_API_KLIC_ZDE
  Content-Type=application/json
```

Nahraďte:
- `192.168.1.100` — IP adresou vašeho serveru s provozní knihou
- `VAS_API_KLIC_ZDE` — API klíčem ze stránky API klíč

### 8.4 Konfigurace Moonrakeru — rozšířená varianta (doporučeno)

Rozšířená varianta odesílá navíc odhadovaný čas tisku, množství filamentu a typ materiálu:

```ini
[notifier provozni_kniha]
url: http://192.168.1.100:5000/api/webhook
events: started
body: {"file": "{filename}", "estimated_time": {estimated_time}, "filament_total": {filament_total}, "filament_type": "{filament_type}", "printer": "NazevVasiTiskarny"}
headers:
  X-Api-Key=VAS_API_KLIC_ZDE
  Content-Type=application/json
```

Nahraďte:
- `192.168.1.100` — IP adresou serveru
- `VAS_API_KLIC_ZDE` — API klíčem
- `NazevVasiTiskarny` — názvem tiskárny *přesně tak, jak ho máte uložený v provozní knize* (nebo libovolný nový název, který se automaticky vytvoří)

> **Proměnné Moonrakeru** `{filename}`, `{estimated_time}`, `{filament_total}`, `{filament_type}` jsou automaticky nahrazeny skutečnými hodnotami při zahájení tisku.

### 8.5 Více tiskáren

Pokud máte více tiskáren, přidejte zvláštní blok `[notifier]` pro každou z nich s jiným názvem a jiným parametrem `printer`:

```ini
[notifier provozni_kniha_mingda]
url: http://192.168.1.100:5000/api/webhook
events: started
body: {"file": "{filename}", "estimated_time": {estimated_time}, "filament_total": {filament_total}, "filament_type": "{filament_type}", "printer": "Mingda1000"}
headers:
  X-Api-Key=VAS_API_KLIC_ZDE
  Content-Type=application/json

[notifier provozni_kniha_prusa]
url: http://192.168.1.100:5000/api/webhook
events: started
body: {"file": "{filename}", "estimated_time": {estimated_time}, "filament_total": {filament_total}, "filament_type": "{filament_type}", "printer": "Prusa MK4"}
headers:
  X-Api-Key=VAS_API_KLIC_ZDE
  Content-Type=application/json
```

### 8.6 Restart Moonrakeru

Po úpravě konfigurace restartujte Moonraker:

```bash
sudo systemctl restart moonraker
```

nebo přes webové rozhraní Mainsail/Fluidd:
**Machine → Services → Moonraker → Restart**

### 8.7 Ověření webhook funkce — ruční test

Pomocí `curl` z libovolného zařízení v síti otestujte, zda webhook funguje:

```bash
curl -X POST http://192.168.1.100:5000/api/webhook \
  -H "Content-Type: application/json" \
  -H "X-Api-Key: VAS_API_KLIC_ZDE" \
  -d '{"file": "test_model.gcode", "estimated_time": 3600, "filament_total": 5000, "filament_type": "PLA", "printer": "TestTiskarna"}'
```

Očekávaná odpověď:
```json
{"ok": true, "print_id": 1, "printer": "TestTiskarna"}
```

Pokud se tisk `test_model.gcode` zobrazí v provozní knize jako nový tisk ve stavu „probíhá", webhook funguje správně.

### 8.8 Nastavení URL Moonrakeru v provozní knize (pro funkci Zkontrolovat)

Aby šlo ručně kontrolovat stav tisku přímo z tiskárny:

1. Přihlaste se jako správce.
2. Přejděte na **Tiskárny**.
3. Klikněte na **Upravit** u příslušné tiskárny.
4. Do pole **URL Moonrakeru** zadejte adresu API tiskárny, např.:
   ```
   http://192.168.1.50:7125
   ```
   (IP adresa tiskárny s Klipperem a port 7125 je výchozí port Moonrakeru)
5. Klikněte na **Uložit změny**.

---

## 9. Ověření funkčnosti

Po dokončení instalace a konfigurace ověřte celý tok:

**Krok 1 — Přihlášení**
- Otevřete `http://<IP-serveru>:5000` v prohlížeči.
- Přihlaste se nebo vytvořte admin účet.

**Krok 2 — Vytvoření zakázky a dílu**
- Vytvořte testovací zakázku (např. `TEST-001`).
- Přidejte díl (např. „Testovací díl").

**Krok 3 — Test webhooku**
- Spusťte tisk na tiskárně — v provozní knize by se měl automaticky objevit nový tisk ve stavu „probíhá".
- Nebo použijte `curl` příkaz z kroku 8.7.

**Krok 4 — Přiřazení tisku**
- Na stránce Tisky přiřaďte nový tisk k testovací zakázce a dílu.

**Krok 5 — Kontrola stavu**
- Klikněte na **Zkontrolovat** u probíhajícího tisku.
- Aplikace se dotáže Moonrakeru a aktualizuje stav.

**Krok 6 — E-mailové notifikace (volitelné)**
- Nastavte SMTP (**Admin → SMTP**).
- Vytvořte uživatele s rolí `audit` a nastaveným e-mailem.
- Odešlete testovací webhook — audit uživatel by měl obdržet e-mail.

---

## 10. Řešení problémů

### Aplikace se nespustí

```
ModuleNotFoundError: No module named 'flask'
```

→ Virtuální prostředí není aktivované. Aktivujte ho:
- Linux: `source venv/bin/activate`
- Windows: `venv\Scripts\activate`

---

```
Address already in use
```

→ Port 5000 je obsazen. Buď ukončete jiný proces na tomto portu, nebo změňte port v konfiguraci.

---

### Webhook nefunguje

**Chyba 401 Unauthorized:**
- API klíč je nesprávný. Zkopírujte klíč znovu z Admin → API klíč.

**Chyba „Connection refused" / Moonraker nedoručí webhook:**
- Ověřte, že server je dostupný z tiskárny: z Raspberry Pi tiskárny zadejte:
  ```bash
  curl http://192.168.1.100:5000/api/webhook
  ```
  Pokud se zobrazí „Connection refused", zkontrolujte firewall a IP adresu.
- Ověřte, že aplikace naslouchá na `0.0.0.0` (ne jen `127.0.0.1`).

**Tisk se nevytváří:**
- Zkontrolujte logy Moonrakeru:
  ```bash
  sudo journalctl -u moonraker -n 50
  ```
- Ověřte správný formát JSON v konfigurace `body`.

---

### Tisk se zobrazuje s nesprávnou tiskárnou

→ Hodnota `printer` v konfiguraci Moonrakeru se neshoduje s názvem tiskárny v provozní knize. Buď upravte konfiguraci Moonrakeru, nebo přejmenujte tiskárnu v aplikaci.

---

### Stav tisku nelze zkontrolovat (tlačítko Zkontrolovat nefunguje)

1. Ujistěte se, že tisk má přiřazenou tiskárnu.
2. Ověřte, že tiskárna má nastavenou URL Moonrakeru (`Admin → Tiskárny → Upravit`).
3. Ověřte, že URL je dostupná z serveru:
   ```bash
   curl http://192.168.1.50:7125/printer/info
   ```

---

### Databáze se po restartu resetuje

→ Pravděpodobně se aplikace spouští z jiné složky a vytvoří nový soubor `prints.db`. Nastavte absolutní cestu v `database.py`:
```python
DB_PATH = "/opt/provozni-kniha/prints.db"
```

---

## 11. Správa kódu přes GitHub

GitHub umožňuje verzovat kód aplikace, snadno přenášet aktualizace na server a sdílet projekt. Databáze ani tajné klíče se do GitHubu **neodesílají** — zůstávají pouze lokálně na serveru.

### 11.1 Předpoklady

Nainstalujte Git:

**Windows:**

Stáhněte a nainstalujte [git-scm.com](https://git-scm.com/download/win). Po instalaci ověřte:

```cmd
git --version
```

**Linux:**

```bash
sudo apt install -y git
git --version
```

Vytvořte si účet na [github.com](https://github.com), pokud ho ještě nemáte.

---

### 11.2 Vytvoření souboru `.gitignore`

Před prvním commitem vytvořte v kořenové složce aplikace soubor `.gitignore`, aby se do repozitáře nedostala databáze, virtuální prostředí ani tajné soubory.

Obsah `.gitignore`:

```
# Databáze — obsahuje vaše data, nesynchronizovat!
prints.db

# Virtuální prostředí Pythonu
venv/

# Zkompilované soubory Pythonu
__pycache__/
*.pyc
*.pyo

# Zkompilované překlady (generují se příkazem pybabel compile)
translations/*/LC_MESSAGES/*.mo

# Lokální konfigurace s tajným klíčem (viz sekce 11.4)
config_local.py

# Zálohy
backup/

# Systémové soubory
.DS_Store
Thumbs.db
```

Vytvořte soubor na Windows:

```cmd
cd C:\Apps\provozni-kniha
notepad .gitignore
```

Nebo na Linux:

```bash
nano /opt/provozni-kniha/.gitignore
```

---

### 11.3 Bezpečné uchování tajného klíče

Soubor `app.py` obsahuje řádek:

```python
app.secret_key = "mingda1000-secret"
```

Tento klíč byste **neměli odesílat na GitHub** (veřejné repozitáře jsou viditelné pro všechny). Doporučený postup:

1. Vytvořte soubor `config_local.py` ve složce aplikace:

   ```python
   SECRET_KEY = "vas-super-tajny-klic-zde-xK9qR2mP"
   ```

   Vygenerujte bezpečný klíč příkazem:

   ```cmd
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

2. Upravte `app.py` — načtěte klíč z `config_local.py`, pokud existuje:

   ```python
   import os
   try:
       import config_local
       app.secret_key = config_local.SECRET_KEY
   except ImportError:
       app.secret_key = "mingda1000-secret"  # fallback pro vývoj
   ```

3. Ujistěte se, že `config_local.py` je v `.gitignore` (viz sekce 11.2).

> **Výsledek:** Na GitHubu je pouze bezpečný fallback klíč. Na každém serveru existuje lokální `config_local.py` s vlastním silným klíčem.

---

### 11.4 Inicializace repozitáře a první push na GitHub

**Krok 1 — Vytvořte repozitář na GitHubu:**

1. Přihlaste se na [github.com](https://github.com).
2. Klikněte na **New repository**.
3. Název: např. `3d-provozni-kniha`.
4. Viditelnost: **Private** (doporučeno — aplikace může obsahovat citlivé údaje).
5. **Nevytvářejte** README ani `.gitignore` přes webové rozhraní — máte je již lokálně.
6. Klikněte **Create repository**.
7. Zkopírujte URL repozitáře, např.: `https://github.com/vase-jmeno/3d-provozni-kniha.git`

**Krok 2 — Inicializujte lokální repozitář:**

```cmd
cd C:\Apps\provozni-kniha
git init
git add .
git commit -m "První commit — provozní kniha 3D tisku"
```

**Krok 3 — Propojte s GitHubem a pushněte:**

```cmd
git remote add origin https://github.com/vase-jmeno/3d-provozni-kniha.git
git branch -M main
git push -u origin main
```

GitHub vás požádá o přihlásení. Doporučujeme použít **Personal Access Token** místo hesla:

1. Na GitHubu přejděte na **Settings → Developer settings → Personal access tokens → Tokens (classic)**.
2. Vytvořte token s oprávněním `repo`.
3. Token použijte jako heslo při `git push`.

> Po prvním push se celý kód (bez `prints.db`, `venv/` a `config_local.py`) nahraje na GitHub.

---

### 11.5 Klonování aplikace na nový server z GitHubu

Na novém počítači nebo serveru:

**Linux:**

```bash
sudo apt install -y git python3 python3-pip python3-venv
sudo mkdir -p /opt/provozni-kniha
sudo chown $USER:$USER /opt/provozni-kniha

git clone https://github.com/vase-jmeno/3d-provozni-kniha.git /opt/provozni-kniha
cd /opt/provozni-kniha

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pybabel compile -d translations
pip install gunicorn
```

**Windows:**

```cmd
git clone https://github.com/vase-jmeno/3d-provozni-kniha.git C:\Apps\provozni-kniha
cd C:\Apps\provozni-kniha

python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pybabel compile -d translations
pip install waitress
```

**Po naklonování — nastavte tajný klíč:**

Vytvořte lokální `config_local.py` s vlastním klíčem (viz sekce 11.3). Soubor **není** v repozitáři — je třeba ho vytvořit ručně na každém serveru.

Poté pokračujte nastavením automatického spuštění dle sekce 6.

---

### 11.6 Aktualizace instalace přes `git pull`

Když vydáte novou verzi aplikace a pushnesete ji na GitHub, aktualizace na serveru probíhá takto:

**Linux:**

```bash
cd /opt/provozni-kniha
git pull origin main
source venv/bin/activate
pip install -r requirements.txt
pybabel compile -d translations
sudo systemctl restart provozni-kniha
```

**Windows (v příkazovém řádku ve složce aplikace):**

```cmd
cd C:\Apps\provozni-kniha
git pull origin main
venv\Scripts\activate
pip install -r requirements.txt
pybabel compile -d translations
```

Poté restartujte aplikaci (ukončete Waitress a spusťte znovu, nebo restartujte naplánovanou úlohu).

> **Poznámka:** Databáze `prints.db` není ve správě Gitu — `git pull` ji nikdy nepřepíše ani nesmaže. Vaše data jsou v bezpečí.

---

### 11.7 Doporučený pracovní postup (shrnutí)

```
[Lokální počítač — vývoj]
  ↓  git add . && git commit -m "popis změny"
  ↓  git push origin main

[GitHub — repozitář]
  ↓  (uložen kód bez db a tajných souborů)

[Server — produkce]
  ↓  git pull origin main
  ↓  pip install -r requirements.txt
  ↓  pybabel compile -d translations
  ↓  systemctl restart provozni-kniha
```

---

*Průvodce nasazením pro aplikaci 3D Print Log – Provozní kniha 3D tisku.*
