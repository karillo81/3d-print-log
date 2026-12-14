import json
import re
import smtplib
import ssl
from email.mime.text import MIMEText
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_babel import Babel, _, lazy_gettext as _l
from datetime import datetime
from functools import wraps
import requests as http_client
import database as db

app = Flask(__name__)
app.secret_key = "mingda1000-secret"

# 1.75 mm PLA filament: ~0.003 g per mm
GRAMS_PER_MM = 0.003


# ── Internationalisation ─────────────────────────────────────────────────

def get_locale():
    return session.get("lang", "cs")

babel = Babel(app, locale_selector=get_locale)


# ── Jinja2 filters ─────────────────────────────────────────────────────

@app.template_filter("duration")
def duration_filter(seconds):
    """Format seconds as a human-readable duration string."""
    if seconds is None:
        return "—"
    seconds = int(seconds)
    if seconds < 60:
        return f"{seconds}s"
    minutes = seconds // 60
    secs = seconds % 60
    if minutes < 60:
        return f"{minutes}m {secs}s" if secs else f"{minutes}m"
    hours = minutes // 60
    mins = minutes % 60
    if mins:
        return f"{hours}h {mins}m"
    return f"{hours}h"


# ── Flask-Login setup ────────────────────────────────────────────────────

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
login_manager.login_message = _l("Please log in to access this page.")
login_manager.login_message_category = "error"


class User(UserMixin):
    def __init__(self, row):
        self.id = row["id"]
        self.username = row["username"]
        self.email = row["email"]
        self.role = row["role"]
        self.is_admin = bool(row["is_admin"])


@login_manager.user_loader
def load_user(user_id):
    row = db.get_user_by_id(int(user_id))
    return User(row) if row else None


def admin_required(f):
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if not current_user.is_admin:
            flash(_("Admin access required."), "error")
            return redirect(url_for("index"))
        return f(*args, **kwargs)
    return decorated


# ── Email notification ───────────────────────────────────────────────────

def send_notification(subject, body):
    """Send email to all audit users. Returns a list of errors (empty = all OK)."""
    host   = db.get_setting("smtp_host") or ""
    port   = int(db.get_setting("smtp_port") or 587)
    user   = db.get_setting("smtp_user") or ""
    passwd = db.get_setting("smtp_pass") or ""
    sender = db.get_setting("smtp_from") or user
    tls    = db.get_setting("smtp_tls") != "0"

    if not host or not user:
        return ["SMTP not configured"]

    recipients = db.get_audit_users()
    errors = []
    for rec in recipients:
        try:
            msg = MIMEText(body)
            msg["Subject"] = subject
            msg["From"]    = sender
            msg["To"]      = rec["email"]
            ctx = ssl.create_default_context()
            with smtplib.SMTP(host, port) as s:
                if tls:
                    s.starttls(context=ctx)
                s.login(user, passwd)
                s.sendmail(sender, rec["email"], msg.as_string())
        except Exception as e:
            errors.append(f"{rec['email']}: {e}")
    return errors


# ── Init DB on every request ─────────────────────────────────────────────

@app.before_request
def before():
    db.init_db()
    if not request.path.startswith("/static") and request.endpoint not in ("setup", None):
        if not db.has_users():
            return redirect(url_for("setup"))


# ── Language switcher ────────────────────────────────────────────────────

@app.route("/set-lang/<lang>")
def set_lang(lang):
    if lang in ("en", "cs"):
        session["lang"] = lang
    return redirect(request.referrer or url_for("index"))


# ── Setup (first run) ───────────────────────────────────────────────────

@app.route("/setup", methods=["GET", "POST"])
def setup():
    if db.has_users():
        return redirect(url_for("login"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email    = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()
        confirm  = request.form.get("confirm", "").strip()

        if not username or not password:
            flash(_("Username and password are required."), "error")
            return render_template("setup.html")
        if password != confirm:
            flash(_("Passwords do not match."), "error")
            return render_template("setup.html")
        if len(password) < 4:
            flash(_("Password must be at least 4 characters."), "error")
            return render_template("setup.html")

        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        db.create_user(username, email, "admin", password, is_admin=True, created_at=now)
        db.get_api_key()
        flash(_("Admin account created. Please log in."), "success")
        return redirect(url_for("login"))

    return render_template("setup.html")


# ── Login / Logout ───────────────────────────────────────────────────────

@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        row = db.verify_user(username, password)
        if row:
            login_user(User(row))
            return redirect(request.args.get("next") or url_for("index"))
        flash(_("Invalid username or password."), "error")

    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash(_("Logged out."), "success")
    return redirect(url_for("login"))


# ── Orders dashboard (main page) ─────────────────────────────────────────

@app.route("/")
@login_required
def index():
    orders = db.get_all_orders()
    stats = db.get_stats()
    return render_template("index.html", orders=orders, stats=stats)


# ── Order CRUD ────────────────────────────────────────────────────────────

@app.route("/order/new", methods=["GET", "POST"])
@login_required
def new_order():
    if request.method == "POST":
        order_id   = request.form.get("order_id", "").strip()
        order_name = request.form.get("order_name", "").strip()
        notes      = request.form.get("notes", "").strip()

        if not order_id:
            flash(_("Order ID is required."), "error")
            return render_template("order_form.html", action="new", data=request.form)

        try:
            now = datetime.now().strftime("%Y-%m-%d %H:%M")
            order_pk = db.add_order(order_id, order_name, notes, now)
            flash(_("Order '%(order_id)s' created.", order_id=order_id), "success")
        except Exception:
            flash(_("Order ID '%(order_id)s' already exists.", order_id=order_id), "error")
            return render_template("order_form.html", action="new", data=request.form)

        return redirect(url_for("new_part", order_pk=order_pk))

    return render_template("order_form.html", action="new", data={})


@app.route("/order/<int:order_pk>")
@login_required
def order_detail(order_pk):
    order = db.get_order(order_pk)
    if not order:
        flash(_("Order not found."), "error")
        return redirect(url_for("index"))

    parts = db.get_parts_for_order(order_pk)
    part_prints = {}
    for part in parts:
        part_prints[part["id"]] = db.get_prints_for_part(part["id"])

    return render_template("order_detail.html", order=order, parts=parts, part_prints=part_prints)


@app.route("/order/<int:order_pk>/edit", methods=["GET", "POST"])
@login_required
def edit_order(order_pk):
    order = db.get_order(order_pk)
    if not order:
        flash(_("Order not found."), "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        order_id   = request.form.get("order_id", "").strip()
        order_name = request.form.get("order_name", "").strip()
        status     = request.form.get("status", "open")
        notes      = request.form.get("notes", "").strip()

        if not order_id:
            flash(_("Order ID is required."), "error")
            return render_template("order_form.html", action="edit", data=request.form, order_pk=order_pk)

        try:
            now = datetime.now().strftime("%Y-%m-%d %H:%M")
            db.update_order(order_pk, order_id, order_name, status, notes, now)
            flash(_("Order '%(order_id)s' updated.", order_id=order_id), "success")
        except Exception:
            flash(_("Order ID '%(order_id)s' already exists.", order_id=order_id), "error")
            return render_template("order_form.html", action="edit", data=request.form, order_pk=order_pk)

        return redirect(url_for("index"))

    return render_template("order_form.html", action="edit", data=dict(order), order_pk=order_pk)


@app.route("/order/<int:order_pk>/delete", methods=["POST"])
@login_required
def delete_order(order_pk):
    order = db.get_order(order_pk)
    if order:
        db.delete_order(order_pk)
        flash(_("Order '%(order_id)s' deleted.", order_id=order["order_id"]), "success")
    return redirect(url_for("index"))


# ── Part CRUD ─────────────────────────────────────────────────────────────

@app.route("/order/<int:order_pk>/part/new", methods=["GET", "POST"])
@login_required
def new_part(order_pk):
    order = db.get_order(order_pk)
    if not order:
        flash(_("Order not found."), "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        part_name       = request.form.get("part_name", "").strip()
        quantity_needed = request.form.get("quantity_needed", "1")
        notes           = request.form.get("notes", "").strip()

        if not part_name:
            flash(_("Part name is required."), "error")
            return render_template("part_form.html", action="new", order=order, data=request.form)

        try:
            quantity_needed = max(1, int(quantity_needed))
        except ValueError:
            quantity_needed = 1

        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        db.add_part(order_pk, part_name, quantity_needed, notes, now)
        flash(_("Part '%(part_name)s' added.", part_name=part_name), "success")
        return redirect(url_for("order_detail", order_pk=order_pk))

    return render_template("part_form.html", action="new", order=order, data={})


@app.route("/order/<int:order_pk>/part/<int:part_id>/edit", methods=["GET", "POST"])
@login_required
def edit_part(order_pk, part_id):
    order = db.get_order(order_pk)
    part = db.get_part(part_id)
    if not order or not part:
        flash(_("Order or part not found."), "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        part_name       = request.form.get("part_name", "").strip()
        quantity_needed = request.form.get("quantity_needed", "1")
        notes           = request.form.get("notes", "").strip()

        if not part_name:
            flash(_("Part name is required."), "error")
            return render_template("part_form.html", action="edit", order=order, part=part, data=request.form)

        try:
            quantity_needed = max(1, int(quantity_needed))
        except ValueError:
            quantity_needed = 1

        db.update_part(part_id, part_name, quantity_needed, notes)
        flash(_("Part '%(part_name)s' updated.", part_name=part_name), "success")
        return redirect(url_for("order_detail", order_pk=order_pk))

    return render_template("part_form.html", action="edit", order=order, part=part, data=dict(part))


@app.route("/order/<int:order_pk>/part/<int:part_id>/delete", methods=["POST"])
@login_required
def delete_part(order_pk, part_id):
    part = db.get_part(part_id)
    if part:
        db.delete_part(part_id)
        flash(_("Part '%(part_name)s' deleted.", part_name=part["part_name"]), "success")
    return redirect(url_for("order_detail", order_pk=order_pk))


# ── Print list (flat view) ───────────────────────────────────────────────

@app.route("/prints")
@login_required
def prints_list():
    all_prints = db.get_all_prints()
    unassigned = [p for p in all_prints if not p["part_names"]]
    assigned   = [p for p in all_prints if p["part_names"]]
    return render_template("prints.html", unassigned=unassigned, assigned=assigned)


# ── Print CRUD ────────────────────────────────────────────────────────────

@app.route("/print/new", methods=["GET", "POST"])
@login_required
def new_print():
    printers = db.get_all_printers()
    orders = db.get_all_orders()
    parts_grouped = db.get_all_parts_grouped()
    spools = db.get_all_spools()
    parts_json = json.dumps([{"part_id": p["part_id"], "part_name": p["part_name"],
                              "order_pk": p["order_pk"]} for p in parts_grouped])

    if request.method == "POST":
        model_name = request.form["model_name"].strip()
        material   = request.form.get("material", "").strip()
        grams      = request.form.get("grams") or None
        notes      = request.form.get("notes", "").strip()
        started_at = request.form.get("started_at") or datetime.now().strftime("%Y-%m-%d %H:%M")
        printer_id = request.form.get("printer_id") or None
        order_id   = request.form.get("order_pk") or None
        spool_id   = request.form.get("spool_id") or None
        part_ids   = [int(x) for x in request.form.getlist("part_id") if x]

        if not model_name:
            flash(_("Model name is required."), "error")
            return render_template("form.html", action="new", data=request.form,
                                   printers=printers, orders=orders, parts_json=parts_json,
                                   spools=spools, current_part_ids=[])

        try:
            grams = float(grams) if grams else None
        except ValueError:
            flash(_("Grams must be a number."), "error")
            return render_template("form.html", action="new", data=request.form,
                                   printers=printers, orders=orders, parts_json=parts_json,
                                   spools=spools, current_part_ids=[])

        printer_id = int(printer_id) if printer_id else None
        order_id = int(order_id) if order_id else None
        spool_id = int(spool_id) if spool_id else None

        db.add_print(model_name, material, grams, notes, started_at,
                     printer_id=printer_id, part_ids=part_ids, order_id=order_id,
                     spool_id=spool_id)
        flash(_("Print '%(model_name)s' recorded.", model_name=model_name), "success")
        return redirect(url_for("prints_list"))

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    return render_template("form.html", action="new", data={"started_at": now},
                           printers=printers, orders=orders, parts_json=parts_json,
                           spools=spools, current_part_ids=[])


@app.route("/print/<int:print_id>/edit", methods=["GET", "POST"])
@login_required
def edit_print(print_id):
    record = db.get_print(print_id)
    if not record:
        flash(_("Print not found."), "error")
        return redirect(url_for("prints_list"))

    printers = db.get_all_printers()
    orders = db.get_all_orders()
    parts_grouped = db.get_all_parts_grouped()
    spools = db.get_all_spools()
    parts_json = json.dumps([{"part_id": p["part_id"], "part_name": p["part_name"],
                              "order_pk": p["order_pk"]} for p in parts_grouped])

    if request.method == "POST":
        model_name  = request.form["model_name"].strip()
        material    = request.form.get("material", "").strip()
        grams       = request.form.get("grams") or None
        notes       = request.form.get("notes", "").strip()
        status      = request.form["status"]
        finished_at = request.form.get("finished_at") or None
        printer_id  = request.form.get("printer_id") or None
        order_id    = request.form.get("order_pk") or None
        spool_id    = request.form.get("spool_id") or None
        part_ids    = [int(x) for x in request.form.getlist("part_id") if x]

        if not model_name:
            flash(_("Model name is required."), "error")
            return render_template("form.html", action="edit", data=request.form,
                                   print_id=print_id, printers=printers, orders=orders,
                                   parts_json=parts_json, spools=spools,
                                   current_part_ids=db.get_part_ids_for_print(print_id))

        try:
            grams = float(grams) if grams else None
        except ValueError:
            flash(_("Grams must be a number."), "error")
            return render_template("form.html", action="edit", data=request.form,
                                   print_id=print_id, printers=printers, orders=orders,
                                   parts_json=parts_json, spools=spools,
                                   current_part_ids=db.get_part_ids_for_print(print_id))

        if status in ("done", "failed", "cancelled") and not finished_at:
            finished_at = datetime.now().strftime("%Y-%m-%d %H:%M")

        printer_id = int(printer_id) if printer_id else None
        order_id = int(order_id) if order_id else None
        spool_id = int(spool_id) if spool_id else None

        db.update_print(print_id, model_name, material, grams, notes, status, finished_at,
                        print_duration=record["print_duration"],
                        total_duration=record["total_duration"],
                        printer_id=printer_id, part_ids=part_ids, order_id=order_id,
                        estimated_duration=record["estimated_duration"],
                        spool_id=spool_id)
        flash(_("Print '%(model_name)s' updated.", model_name=model_name), "success")
        return redirect(url_for("prints_list"))

    current_part_ids = db.get_part_ids_for_print(print_id)
    return render_template("form.html", action="edit", data=dict(record),
                           print_id=print_id, printers=printers, orders=orders,
                           parts_json=parts_json, spools=spools,
                           current_part_ids=current_part_ids)


@app.route("/print/<int:print_id>/delete", methods=["POST"])
@login_required
def delete_print(print_id):
    record = db.get_print(print_id)
    if record:
        db.delete_print(print_id)
        flash(_("Print '%(model_name)s' deleted.", model_name=record["model_name"]), "success")
    return redirect(url_for("prints_list"))


# ── Schedule calendar ─────────────────────────────────────────────────────

SCHEDULE_FIELDS = ("id", "model_name", "material", "status", "printer_id", "printer_name",
                   "order_id", "part_names", "started_at", "estimated_duration",
                   "print_duration", "planned_start", "planned_duration", "color")
COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def _schedule_item(row):
    return {k: row[k] for k in SCHEDULE_FIELDS}


@app.route("/schedule")
@login_required
def schedule():
    prints = [_schedule_item(p) for p in db.get_all_prints()]
    used_printer_ids = {p["printer_id"] for p in prints if p["planned_start"]}
    printers = [{"id": pr["id"], "name": pr["name"]} for pr in db.get_all_printers()
                if pr["is_active"] or pr["id"] in used_printer_ids]
    return render_template("schedule.html", prints=prints, printers=printers)


@app.route("/api/schedule/<int:print_id>", methods=["POST"])
@login_required
def api_schedule(print_id):
    if not db.get_print(print_id):
        return jsonify({"ok": False, "error": _("Print not found.")}), 404

    data = request.get_json(silent=True) or {}
    fields = {}
    try:
        if "planned_start" in data:
            start = data["planned_start"]
            if start:
                start = datetime.strptime(start, "%Y-%m-%d %H:%M").strftime("%Y-%m-%d %H:%M")
            fields["planned_start"] = start or None
        if "printer_id" in data:
            printer_id = int(data["printer_id"]) if data["printer_id"] else None
            if printer_id and not db.get_printer(printer_id):
                raise ValueError("unknown printer")
            fields["printer_id"] = printer_id
        if "planned_duration" in data:
            dur = int(data["planned_duration"]) if data["planned_duration"] else None
            if dur is not None and not (60 <= dur <= 30 * 86400):
                raise ValueError("duration out of range")
            fields["planned_duration"] = dur
        if "color" in data:
            color = data["color"] or None
            if color and not COLOR_RE.match(color):
                raise ValueError("invalid color")
            fields["color"] = color
    except (TypeError, ValueError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400

    db.update_print_schedule(print_id, **fields)
    return jsonify({"ok": True, "print": _schedule_item(db.get_print(print_id))})


# ── Unassigned prints + assignment ────────────────────────────────────────

@app.route("/prints/unassigned")
@login_required
def unassigned_prints():
    prints = db.get_unassigned_prints()
    return render_template("unassigned_prints.html", prints=prints)


@app.route("/print/<int:print_id>/assign", methods=["GET", "POST"])
@login_required
def assign_print_view(print_id):
    record = db.get_print(print_id)
    if not record:
        flash(_("Print not found."), "error")
        return redirect(url_for("unassigned_prints"))

    if request.method == "POST":
        order_pk = request.form.get("order_pk") or None
        part_ids = [int(x) for x in request.form.getlist("part_id") if x]
        if not part_ids or not order_pk:
            flash(_("Please select a part."), "error")
        else:
            db.assign_print(print_id, part_ids, int(order_pk))
            flash(_("Print '%(model_name)s' assigned.", model_name=record["model_name"]), "success")
            return redirect(url_for("unassigned_prints"))

    orders = db.get_all_orders()
    parts_data = db.get_all_parts_grouped()
    parts_json = json.dumps([{"part_id": p["part_id"], "part_name": p["part_name"],
                              "order_pk": p["order_pk"]} for p in parts_data])

    return render_template("assign_print.html", print=record, orders=orders, parts_json=parts_json)


# ── Moonraker webhook (API key auth) ────────────────────────────────────

@app.route("/api/webhook", methods=["POST"])
def moonraker_webhook():
    api_key = request.headers.get("X-Api-Key") or request.args.get("apikey")
    expected = db.get_api_key()
    if api_key != expected:
        return jsonify({"ok": False, "error": "invalid or missing API key"}), 401

    data = request.get_json(silent=True) or {}
    raw_message = data.get("message", "").strip() or "unknown"
    printer_name = data.get("title", "").strip()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    # Support rich JSON body embedded in the message field.
    # Moonraker config example (rich):
    #   body: {{"file": "{file_name}", "estimated_time": {estimated_time|int},
    #           "filament_total": {filament_total|round(2)}, "filament_type": "{filament_type}"}}
    meta = {}
    if raw_message.startswith("{"):
        try:
            meta = json.loads(raw_message)
        except ValueError:
            pass

    file_name          = (meta.get("file") or raw_message).strip() or "unknown"
    estimated_time     = meta.get("estimated_time")  or data.get("estimated_time")
    filament_total     = meta.get("filament_total")  or data.get("filament_total")
    filament_type      = (meta.get("filament_type")  or data.get("filament_type")
                          or data.get("material") or "")

    estimated_duration = int(estimated_time) if estimated_time else None
    grams              = round(float(filament_total) * GRAMS_PER_MM, 1) if filament_total else None

    # Resolve printer
    printer_id = None
    was_new = False
    if not printer_name:
        printer_name = f"printer-{request.remote_addr}"

    printer = db.get_printer_by_name(printer_name)
    if printer:
        printer_id = printer["id"]
        db.touch_printer(printer_id, now)
    else:
        printer_id = db.add_printer(printer_name, "", now)
        was_new = True

    db.add_print(file_name, filament_type, grams, "via Moonraker", now,
                 printer_id=printer_id, estimated_duration=estimated_duration)

    subject = f"[Print Log] New print: {file_name} on {printer_name}"
    body = (
        f"A new print was started and needs an order/part assignment.\n\n"
        f"File:    {file_name}\n"
        f"Printer: {printer_name}\n"
        f"Time:    {now}\n\n"
        f"Assign it at: /prints/unassigned"
    )
    send_notification(subject, body)  # errors silently swallowed

    return jsonify({"ok": True, "file": file_name, "printer": printer_name, "printer_registered": was_new})


# ── Check status against Moonraker ──────────────────────────────────────

MOONRAKER_STATUS_MAP = {
    "completed":         "done",
    "cancelled":         "cancelled",
    "error":             "failed",
    "klippy_shutdown":   "failed",
    "klippy_disconnect": "failed",
}


@app.route("/print/<int:print_id>/check-status", methods=["POST"])
@login_required
def check_status(print_id):
    record = db.get_print(print_id)
    if not record:
        flash(_("Print not found."), "error")
        return redirect(url_for("prints_list"))

    if not record["printer_id"]:
        flash(_("No printer associated with this print. Edit the print to assign a printer."), "error")
        return redirect(url_for("prints_list"))

    printer = db.get_printer(record["printer_id"])
    if not printer or not printer["moonraker_url"]:
        flash(_("Printer has no Moonraker URL configured. Edit the printer in admin settings."), "error")
        return redirect(url_for("prints_list"))

    moonraker_url = printer["moonraker_url"].rstrip("/")
    filename = record["model_name"]

    try:
        resp = http_client.get(
            f"{moonraker_url}/server/history/list",
            params={"limit": 50, "order": "desc"},
            timeout=5,
        )
        resp.raise_for_status()
        jobs = resp.json().get("result", {}).get("jobs", [])

        for job in jobs:
            if job.get("filename") == filename:
                new_status = MOONRAKER_STATUS_MAP.get(job["status"], job["status"])
                finished = None
                if job.get("end_time") and job["end_time"] > 0:
                    finished = datetime.fromtimestamp(job["end_time"]).strftime("%Y-%m-%d %H:%M")

                filament_mm = job.get("filament_used", 0)
                grams = round(filament_mm * GRAMS_PER_MM, 1) if filament_mm > 0 else record["grams"]
                print_duration = int(job.get("print_duration", 0)) or None
                total_duration = int(job.get("total_duration", 0)) or None

                db.update_print_from_moonraker(
                    print_id, new_status, finished, grams, print_duration, total_duration
                )
                flash(_("Status updated to '%(status)s'.", status=new_status), "success")
                return redirect(url_for("prints_list"))

        resp2 = http_client.get(
            f"{moonraker_url}/printer/objects/query",
            params={"print_stats": ""},
            timeout=5,
        )
        resp2.raise_for_status()
        stats = resp2.json().get("result", {}).get("status", {}).get("print_stats", {})
        if stats.get("filename") == filename and stats.get("state") == "printing":
            flash(_("Print is still running."), "success")
            return redirect(url_for("prints_list"))

        flash(_("No matching job found in Moonraker for '%(filename)s'.", filename=filename), "error")

    except http_client.RequestException as exc:
        flash(_("Could not reach Moonraker: %(exc)s", exc=exc), "error")

    return redirect(url_for("prints_list"))


# ── Admin: printer management ─────────────────────────────────────────────

@app.route("/admin/printers")
@admin_required
def admin_printers():
    printers = db.get_all_printers()
    return render_template("printers.html", printers=printers)


@app.route("/admin/printers/add", methods=["POST"])
@admin_required
def admin_add_printer():
    name          = request.form.get("name", "").strip()
    moonraker_url = request.form.get("moonraker_url", "").strip()

    if not name:
        flash(_("Printer name is required."), "error")
        return redirect(url_for("admin_printers"))

    try:
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        db.add_printer(name, moonraker_url, now)
        flash(_("Printer '%(name)s' added.", name=name), "success")
    except Exception:
        flash(_("Printer '%(name)s' already exists.", name=name), "error")

    return redirect(url_for("admin_printers"))


@app.route("/admin/printers/<int:printer_id>/edit", methods=["GET", "POST"])
@admin_required
def admin_edit_printer(printer_id):
    printer = db.get_printer(printer_id)
    if not printer:
        flash(_("Printer not found."), "error")
        return redirect(url_for("admin_printers"))

    if request.method == "POST":
        name          = request.form.get("name", "").strip()
        moonraker_url = request.form.get("moonraker_url", "").strip()
        is_active     = "is_active" in request.form

        if not name:
            flash(_("Printer name is required."), "error")
            return render_template("printer_edit.html", printer=printer)

        try:
            db.update_printer(printer_id, name, moonraker_url, is_active)
            flash(_("Printer '%(name)s' updated.", name=name), "success")
        except Exception:
            flash(_("Printer name '%(name)s' already exists.", name=name), "error")
            return render_template("printer_edit.html", printer=printer)

        return redirect(url_for("admin_printers"))

    return render_template("printer_edit.html", printer=printer)


@app.route("/admin/printers/<int:printer_id>/delete", methods=["POST"])
@admin_required
def admin_delete_printer(printer_id):
    printer = db.get_printer(printer_id)
    if printer:
        db.delete_printer(printer_id)
        flash(_("Printer '%(name)s' deleted.", name=printer["name"]), "success")
    return redirect(url_for("admin_printers"))


# ── Admin: user management ───────────────────────────────────────────────

@app.route("/admin/users")
@admin_required
def admin_users():
    users = db.get_all_users()
    return render_template("users.html", users=users)


@app.route("/admin/users/add", methods=["POST"])
@admin_required
def admin_add_user():
    username = request.form.get("username", "").strip()
    email    = request.form.get("email", "").strip()
    role     = request.form.get("role", "").strip()
    password = request.form.get("password", "").strip()
    is_admin = "is_admin" in request.form

    if not username or not password:
        flash(_("Username and password are required."), "error")
        return redirect(url_for("admin_users"))
    if len(password) < 4:
        flash(_("Password must be at least 4 characters."), "error")
        return redirect(url_for("admin_users"))

    try:
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        db.create_user(username, email, role, password, is_admin=is_admin, created_at=now)
        flash(_("User '%(username)s' created.", username=username), "success")
    except Exception:
        flash(_("Username '%(username)s' already exists.", username=username), "error")

    return redirect(url_for("admin_users"))


@app.route("/admin/users/<int:user_id>/edit", methods=["GET", "POST"])
@admin_required
def admin_edit_user(user_id):
    user = db.get_user_by_id(user_id)
    if not user:
        flash(_("User not found."), "error")
        return redirect(url_for("admin_users"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email    = request.form.get("email", "").strip()
        role     = request.form.get("role", "").strip()
        password = request.form.get("password", "").strip() or None
        is_admin = "is_admin" in request.form

        if not username:
            flash(_("Username is required."), "error")
            return render_template("edit_user.html", user=user)
        if password and len(password) < 4:
            flash(_("Password must be at least 4 characters."), "error")
            return render_template("edit_user.html", user=user)

        try:
            db.update_user(user_id, username, email, role, is_admin, password)
            flash(_("User '%(username)s' updated.", username=username), "success")
        except Exception:
            flash(_("Username '%(username)s' already exists.", username=username), "error")
            return render_template("edit_user.html", user=user)

        return redirect(url_for("admin_users"))

    return render_template("edit_user.html", user=user)


@app.route("/admin/users/<int:user_id>/delete", methods=["POST"])
@admin_required
def admin_delete_user(user_id):
    if user_id == current_user.id:
        flash(_("Cannot delete your own account."), "error")
        return redirect(url_for("admin_users"))
    user = db.get_user_by_id(user_id)
    if user:
        db.delete_user(user_id)
        flash(_("User '%(username)s' deleted.", username=user["username"]), "success")
    return redirect(url_for("admin_users"))


# ── Admin: API key ───────────────────────────────────────────────────────

@app.route("/admin/api-key")
@admin_required
def admin_api_key():
    key = db.get_api_key()
    return render_template("api_key.html", api_key=key)


@app.route("/admin/api-key/regenerate", methods=["POST"])
@admin_required
def admin_regenerate_key():
    db.regenerate_api_key()
    flash(_("API key regenerated."), "success")
    return redirect(url_for("admin_api_key"))


# ── Admin: SMTP / email settings ─────────────────────────────────────────

SMTP_KEYS = ("smtp_host", "smtp_port", "smtp_user", "smtp_pass", "smtp_from", "smtp_tls")


@app.route("/admin/smtp")
@admin_required
def admin_smtp():
    config = {k: (db.get_setting(k) or "") for k in SMTP_KEYS}
    return render_template("smtp.html", config=config)


@app.route("/admin/smtp/save", methods=["POST"])
@admin_required
def admin_smtp_save():
    for key in SMTP_KEYS:
        if key == "smtp_pass" and not request.form.get(key):
            continue  # blank password field → keep existing value
        if key == "smtp_tls":
            db.set_setting(key, "1" if key in request.form else "0")
        else:
            db.set_setting(key, request.form.get(key, "").strip())
    flash(_("SMTP settings saved."), "success")
    return redirect(url_for("admin_smtp"))


@app.route("/admin/smtp/test", methods=["POST"])
@admin_required
def admin_smtp_test():
    recipient = current_user.email
    if not recipient:
        flash(_("Your account has no email address set."), "error")
        return redirect(url_for("admin_smtp"))
    host   = db.get_setting("smtp_host") or ""
    port   = int(db.get_setting("smtp_port") or 587)
    user   = db.get_setting("smtp_user") or ""
    passwd = db.get_setting("smtp_pass") or ""
    sender = db.get_setting("smtp_from") or user
    tls    = db.get_setting("smtp_tls") != "0"
    if not host or not user:
        flash(_("SMTP not configured — fill in host and username first."), "error")
        return redirect(url_for("admin_smtp"))
    try:
        msg = MIMEText("This is a test email from your 3D Print Log app.")
        msg["Subject"] = "[Print Log] SMTP test"
        msg["From"]    = sender
        msg["To"]      = recipient
        ctx = ssl.create_default_context()
        with smtplib.SMTP(host, port) as s:
            if tls:
                s.starttls(context=ctx)
            s.login(user, passwd)
            s.sendmail(sender, recipient, msg.as_string())
        flash(_("Test email sent to %(email)s.", email=recipient), "success")
    except Exception as e:
        flash(_("Failed to send test email: %(exc)s", exc=e), "error")
    return redirect(url_for("admin_smtp"))


# ── Material / spool management ──────────────────────────────────────────

MATERIAL_DEFAULTS = {
    "PLA":    1.24,
    "PETG":   1.27,
    "ABS":    1.04,
    "ASA":    1.07,
    "TPU":    1.21,
    "Nylon":  1.10,
    "PC":     1.20,
    "PVA":    1.23,
    "HIPS":   1.03,
}


@app.route("/materials")
@login_required
def materials_list():
    spools = db.get_all_spools()
    return render_template("materials.html", spools=spools)


@app.route("/material/new", methods=["GET", "POST"])
@login_required
def new_spool():
    if request.method == "POST":
        name              = request.form.get("name", "").strip()
        brand             = request.form.get("brand", "").strip()
        material          = request.form.get("material", "").strip()
        color             = request.form.get("color", "").strip()
        diameter_mm       = request.form.get("diameter_mm", "1.75")
        density           = request.form.get("density_g_per_cm3", "1.24")
        initial_weight_g  = request.form.get("initial_weight_g", "")
        spool_weight_g    = request.form.get("spool_weight_g", "0")
        notes             = request.form.get("notes", "").strip()

        errors = []
        if not name:
            errors.append(_("Spool name is required."))
        if not material:
            errors.append(_("Material is required."))
        try:
            initial_weight_g = float(initial_weight_g)
            if initial_weight_g <= 0 or initial_weight_g > 20000:
                errors.append(_("Initial weight must be between 1 and 20000 g."))
        except ValueError:
            errors.append(_("Initial weight must be a number."))
        try:
            diameter_mm = float(diameter_mm)
        except ValueError:
            errors.append(_("Diameter must be a number."))
        try:
            density = float(density)
        except ValueError:
            errors.append(_("Density must be a number."))
        try:
            spool_weight_g = float(spool_weight_g) if spool_weight_g else 0.0
        except ValueError:
            spool_weight_g = 0.0

        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("material_form.html", action="new", data=request.form,
                                   material_defaults=MATERIAL_DEFAULTS)

        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        db.add_spool(name, brand, material, color, diameter_mm, density,
                     initial_weight_g, spool_weight_g, notes, now)
        flash(_("Spool '%(name)s' added.", name=name), "success")
        return redirect(url_for("materials_list"))

    return render_template("material_form.html", action="new", data={},
                           material_defaults=MATERIAL_DEFAULTS)


@app.route("/material/<int:spool_id>")
@login_required
def spool_detail(spool_id):
    spool = db.get_spool(spool_id)
    if not spool:
        flash(_("Spool not found."), "error")
        return redirect(url_for("materials_list"))
    prints = db.get_prints_for_spool(spool_id)
    return render_template("material_detail.html", spool=spool, prints=prints)


@app.route("/material/<int:spool_id>/edit", methods=["GET", "POST"])
@login_required
def edit_spool(spool_id):
    spool = db.get_spool(spool_id)
    if not spool:
        flash(_("Spool not found."), "error")
        return redirect(url_for("materials_list"))

    if request.method == "POST":
        name              = request.form.get("name", "").strip()
        brand             = request.form.get("brand", "").strip()
        material          = request.form.get("material", "").strip()
        color             = request.form.get("color", "").strip()
        diameter_mm       = request.form.get("diameter_mm", "1.75")
        density           = request.form.get("density_g_per_cm3", "1.24")
        initial_weight_g  = request.form.get("initial_weight_g", "")
        spool_weight_g    = request.form.get("spool_weight_g", "0")
        remaining_weight_g = request.form.get("remaining_weight_g", "")
        is_active         = "is_active" in request.form
        notes             = request.form.get("notes", "").strip()

        errors = []
        if not name:
            errors.append(_("Spool name is required."))
        if not material:
            errors.append(_("Material is required."))
        try:
            initial_weight_g = float(initial_weight_g)
        except ValueError:
            errors.append(_("Initial weight must be a number."))
            initial_weight_g = spool["initial_weight_g"]
        try:
            remaining_weight_g = float(remaining_weight_g)
            if remaining_weight_g < 0:
                remaining_weight_g = 0.0
        except ValueError:
            errors.append(_("Remaining weight must be a number."))
            remaining_weight_g = spool["remaining_weight_g"]
        try:
            diameter_mm = float(diameter_mm)
        except ValueError:
            errors.append(_("Diameter must be a number."))
        try:
            density = float(density)
        except ValueError:
            errors.append(_("Density must be a number."))
        try:
            spool_weight_g = float(spool_weight_g) if spool_weight_g else 0.0
        except ValueError:
            spool_weight_g = 0.0

        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("material_form.html", action="edit", data=request.form,
                                   spool=spool, material_defaults=MATERIAL_DEFAULTS)

        db.update_spool(spool_id, name, brand, material, color, diameter_mm, density,
                        initial_weight_g, spool_weight_g, remaining_weight_g, is_active, notes)
        flash(_("Spool '%(name)s' updated.", name=name), "success")
        return redirect(url_for("materials_list"))

    return render_template("material_form.html", action="edit", data=spool,
                           spool=spool, material_defaults=MATERIAL_DEFAULTS)


@app.route("/material/<int:spool_id>/delete", methods=["POST"])
@login_required
def delete_spool(spool_id):
    spool = db.get_spool(spool_id)
    if spool:
        try:
            db.delete_spool(spool_id)
            flash(_("Spool '%(name)s' deleted.", name=spool["name"]), "success")
        except ValueError as e:
            flash(str(e), "error")
    return redirect(url_for("materials_list"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
