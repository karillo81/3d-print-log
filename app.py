import base64
import binascii
import json
import os
import re
import smtplib
import ssl
import uuid
from email.mime.text import MIMEText
from flask import (Flask, render_template, request, redirect, url_for, flash, jsonify, session,
                   abort, send_from_directory)
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_babel import Babel, _, lazy_gettext as _l
from datetime import datetime, timedelta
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
    db.advance_schedule()  # scheduled prints whose time has come are now in progress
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
    return render_template("prints.html", unassigned=unassigned, assigned=assigned,
                           run_counts=db.get_run_counts(), snapshot_counts=db.get_snapshot_counts())


# ── Print CRUD ────────────────────────────────────────────────────────────

def _form_estimated_duration(default=None):
    """Estimated print time in seconds from the form (filled from G-code in the browser).

    Missing field -> keep `default`; empty field -> cleared (None).
    """
    if "estimated_duration" not in request.form:
        return default
    raw = request.form.get("estimated_duration", "").strip()
    try:
        value = int(float(raw)) if raw else None
    except ValueError:
        return default
    return value if value and value > 0 else None


def _now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def _form_planned_start(default=None):
    """'2026-12-15T09:00' from <input type=datetime-local> -> '2026-12-15 09:00'."""
    if "planned_start" not in request.form:
        return default
    raw = request.form.get("planned_start", "").strip().replace("T", " ")[:16]
    if not raw:
        return None
    try:
        return datetime.strptime(raw, "%Y-%m-%d %H:%M").strftime("%Y-%m-%d %H:%M")
    except ValueError:
        raise ValueError(_("Planned start is not a valid date and time."))


def _parse_print_form(record=None):
    """Read the create/edit form. Returns a dict of values; raises ValueError with a message.

    Status rules (same for create and edit):
      planned / scheduled -> 'scheduled' when a printer and a planned start are set, else 'planned'
      done / failed / cancelled -> finished now unless a finish time is given
    """
    f = request.form
    v = {
        "model_name": f.get("model_name", "").strip(),
        "material":   f.get("material", "").strip(),
        "notes":      f.get("notes", "").strip(),
        "printer_id": int(f["printer_id"]) if f.get("printer_id") else None,
        "order_id":   int(f["order_pk"]) if f.get("order_pk") else None,
        "spool_id":   int(f["spool_id"]) if f.get("spool_id") else None,
        "part_ids":   [int(x) for x in f.getlist("part_id") if x],
        "finished_at": f.get("finished_at") or None,
        "estimated_duration": _form_estimated_duration(record["estimated_duration"] if record else None),
    }
    if not v["model_name"]:
        raise ValueError(_("Model name is required."))
    try:
        v["grams"] = float(f["grams"]) if f.get("grams") else None
    except ValueError:
        raise ValueError(_("Grams must be a number."))

    status = f.get("status") or (record["status"] if record else "planned")
    if status not in db.PRINT_STATUSES:
        status = record["status"] if record else "planned"
    v["planned_start"] = _form_planned_start(record["planned_start"] if record else None)

    if status in db.WAITING_STATUSES:
        on_calendar = bool(v["planned_start"] and v["printer_id"])
        if status == "scheduled" and not on_calendar:
            raise ValueError(_("To schedule a print, choose a printer and a planned start."))
        status = "scheduled" if on_calendar else "planned"
    v["status"] = status

    if status in ("done", "failed", "cancelled") and not v["finished_at"]:
        v["finished_at"] = _now_str()
    # Waiting prints have not started: the start is set when they really start.
    v["started_at"] = (f.get("started_at") or _now_str()) if status not in db.WAITING_STATUSES else _now_str()

    # One printer, one print at a time.
    if v["planned_start"] and v["printer_id"]:
        changed = (record is None or v["planned_start"] != record["planned_start"]
                   or v["printer_id"] != record["printer_id"]
                   or v["estimated_duration"] != record["estimated_duration"])
        item = {"planned_start": v["planned_start"], "printer_id": v["printer_id"],
                "planned_duration": record["planned_duration"] if record else None,
                "status": status, "print_duration": record["print_duration"] if record else None,
                "estimated_duration": v["estimated_duration"]}
        clash = _schedule_conflict(record["id"] if record else None, item) if changed else None
        if clash:
            raise ValueError(_("Overlaps another print on this printer") +
                             f": #{clash['id']} {clash['model_name']}")
    return v


def _render_print_form(action, data, print_id=None, current_part_ids=()):
    parts_json = json.dumps([{"part_id": p["part_id"], "part_name": p["part_name"],
                              "order_pk": p["order_pk"]} for p in db.get_all_parts_grouped()])
    return render_template("form.html", action=action, data=data, print_id=print_id,
                           printers=db.get_all_printers(), orders=db.get_all_orders(),
                           parts_json=parts_json, spools=db.get_all_spools(),
                           current_part_ids=list(current_part_ids),
                           statuses=db.PRINT_STATUSES,
                           runs=db.get_runs_for_print(print_id) if print_id else [],
                           snapshots=db.get_snapshots_for_print(print_id) if print_id else [])


@app.route("/print/new", methods=["GET", "POST"])
@login_required
def new_print():
    if request.method == "POST":
        try:
            v = _parse_print_form()
        except ValueError as exc:
            flash(str(exc), "error")
            return _render_print_form("new", request.form,
                                      current_part_ids=[int(x) for x in request.form.getlist("part_id") if x])

        db.add_print(v["model_name"], v["material"], v["grams"], v["notes"], v["started_at"],
                     printer_id=v["printer_id"], part_ids=v["part_ids"], order_id=v["order_id"],
                     estimated_duration=v["estimated_duration"], spool_id=v["spool_id"],
                     status=v["status"], planned_start=v["planned_start"],
                     finished_at=v["finished_at"])
        flash(_("Print '%(model_name)s' recorded.", model_name=v["model_name"]), "success")
        return redirect(url_for("prints_list"))

    return _render_print_form("new", {"started_at": _now_str(), "status": "planned"})


@app.route("/print/<int:print_id>/edit", methods=["GET", "POST"])
@login_required
def edit_print(print_id):
    record = db.get_print(print_id)
    if not record:
        flash(_("Print not found."), "error")
        return redirect(url_for("prints_list"))

    if request.method == "POST":
        try:
            v = _parse_print_form(record)
        except ValueError as exc:
            flash(str(exc), "error")
            return _render_print_form("edit", request.form, print_id,
                                      [int(x) for x in request.form.getlist("part_id") if x])

        db.update_print(print_id, v["model_name"], v["material"], v["grams"], v["notes"],
                        v["status"], v["finished_at"],
                        print_duration=record["print_duration"],
                        total_duration=record["total_duration"],
                        printer_id=v["printer_id"], part_ids=v["part_ids"], order_id=v["order_id"],
                        estimated_duration=v["estimated_duration"], spool_id=v["spool_id"])
        db.update_print_schedule(print_id, planned_start=v["planned_start"])
        db.advance_schedule()
        flash(_("Print '%(model_name)s' updated.", model_name=v["model_name"]), "success")
        return redirect(url_for("prints_list"))

    return _render_print_form("edit", dict(record), print_id, db.get_part_ids_for_print(print_id))


@app.route("/print/<int:print_id>/repeat", methods=["POST"])
@login_required
def repeat_print(print_id):
    record = db.get_print(print_id)
    if not record:
        flash(_("Print not found."), "error")
    elif record["status"] not in ("done", "failed", "cancelled"):
        flash(_("Only a finished print can be repeated."), "error")
    else:
        db.repeat_print(print_id)
        flash(_("Print '%(model_name)s' is planned again. Earlier runs are kept in its history.",
                model_name=record["model_name"]), "success")
    return redirect(request.referrer or url_for("prints_list"))


@app.route("/print/<int:print_id>/delete", methods=["POST"])
@login_required
def delete_print(print_id):
    record = db.get_print(print_id)
    if record:
        snapshots = db.get_snapshots_for_print(print_id)
        db.delete_print(print_id)
        for snap in snapshots:
            _remove_snapshot_file(snap)
        flash(_("Print '%(model_name)s' deleted.", model_name=record["model_name"]), "success")
    return redirect(url_for("prints_list"))


# ── Schedule calendar ─────────────────────────────────────────────────────

SCHEDULE_FIELDS = ("id", "model_name", "material", "status", "printer_id", "printer_name",
                   "order_id", "part_names", "started_at", "estimated_duration",
                   "print_duration", "planned_start", "planned_duration", "color",
                   "order_pk", "order_name")
COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def _schedule_item(row, part_ids=None):
    item = {k: row[k] for k in SCHEDULE_FIELDS}
    item["part_ids"] = part_ids if part_ids is not None else db.get_part_ids_for_print(row["id"])
    return item


def _schedule_length(p):
    """Length of a block in the calendar, in seconds (same rule as durInfo() in schedule.html)."""
    if p.get("planned_duration"):
        return p["planned_duration"]
    if p.get("status") == "done" and p.get("print_duration"):
        return p["print_duration"]
    return p.get("estimated_duration") or 3600


def _schedule_conflict(print_id, item):
    """The first print on the same printer whose time crosses `item`, or None."""
    if not item.get("planned_start") or not item.get("printer_id"):
        return None
    def parse(s):
        return datetime.strptime(s[:16].replace("T", " "), "%Y-%m-%d %H:%M")

    start = parse(item["planned_start"])
    end = start + timedelta(seconds=_schedule_length(item))
    for row in db.get_all_prints():
        other = {k: row[k] for k in SCHEDULE_FIELDS}
        if (other["id"] == print_id or other["printer_id"] != item["printer_id"]
                or not other["planned_start"]):
            continue
        o_start = parse(other["planned_start"])
        o_end = o_start + timedelta(seconds=_schedule_length(other))
        if start < o_end and o_start < end:
            return other
    return None


@app.route("/schedule")
@login_required
def schedule():
    part_map = db.get_print_part_map()
    prints = [_schedule_item(p, part_map.get(p["id"], [])) for p in db.get_all_prints()]
    used_printer_ids = {p["printer_id"] for p in prints if p["planned_start"]}
    printers = [{"id": pr["id"], "name": pr["name"]} for pr in db.get_all_printers()
                if pr["is_active"] or pr["id"] in used_printer_ids]
    # Sidebar tree: order -> part -> prints
    orders = [{"id": o["id"], "order_id": o["order_id"], "order_name": o["order_name"],
               "status": o["status"]} for o in db.get_all_orders()]
    parts = [{"id": pt["part_id"], "order_pk": pt["order_pk"], "part_name": pt["part_name"],
              "quantity_needed": pt["quantity_needed"]} for pt in db.get_all_parts_grouped()]
    return render_template("schedule.html", prints=prints, printers=printers,
                           orders=orders, parts=parts)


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

    # One printer prints one thing at a time: refuse a slot that crosses another print.
    item = dict(_schedule_item(db.get_print(print_id)), **fields)
    moved = any(k in fields for k in ("planned_start", "printer_id", "planned_duration"))
    clash = _schedule_conflict(print_id, item) if moved else None
    if clash:
        return jsonify({"ok": False, "error": _(
            "Overlaps another print on this printer") + f": #{clash['id']} {clash['model_name']}"}), 409

    db.update_print_schedule(print_id, **fields)
    db.sync_waiting_status(print_id)   # on the calendar = scheduled, taken off = planned
    db.advance_schedule()              # placed in the past = already in progress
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

    # A print planned in the app for this file starts now: promote it instead of
    # creating a second, unassigned record.
    planned = db.find_planned_for_file(file_name, printer_id, now)
    if planned:
        db.start_planned_print(planned["id"], now, printer_id, material=filament_type,
                               grams=grams, estimated_duration=estimated_duration)
        if db.get_part_ids_for_print(planned["id"]):
            return jsonify({"ok": True, "file": file_name, "printer": printer_name,
                            "printer_registered": was_new, "print_id": planned["id"],
                            "matched_planned": True})
    else:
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


# ── Home Assistant: "print finished" webhook + snapshots ─────────────────
#
# Home Assistant calls POST /api/ha/print-finished when a print ends. The app finds the
# print it belongs to, closes it (a run goes to its history) and stores a camera snapshot
# with that run. Every call is kept in webhook_events; calls that match no print wait
# on the Webhooks page to be linked by hand.

SNAPSHOT_DIR = os.path.join(os.path.dirname(os.path.abspath(db.DB_PATH)), "snapshots")
SNAPSHOT_MAX_BYTES = 15 * 1024 * 1024
DUPLICATE_WINDOW = timedelta(minutes=30)
TERMINAL = ("done", "failed", "cancelled")

# Moonraker / Home Assistant print states -> print status. Other states are ignored,
# so an automation that fires on every state change cannot close a running print.
FINISH_STATUS_MAP = {
    "complete": "done", "completed": "done", "done": "done", "finished": "done",
    "success": "done", "ok": "done",
    "error": "failed", "failed": "failed", "failure": "failed",
    "klippy_shutdown": "failed", "klippy_disconnect": "failed",
    "cancelled": "cancelled", "canceled": "cancelled", "cancel": "cancelled", "stopped": "cancelled",
}


def _api_key_ok():
    key = request.headers.get("X-Api-Key") or request.args.get("apikey")
    return bool(key) and key == db.get_api_key()


def _image_type(data):
    if data[:3] == b"\xff\xd8\xff":
        return "image/jpeg", "jpg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png", "png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp", "webp"
    if data[:4] == b"GIF8":
        return "image/gif", "gif"
    return None, None


def _store_snapshot(data, source, print_id=None, run_id=None, event_id=None):
    """Save image bytes to SNAPSHOT_DIR and record them. Raises ValueError if not an image."""
    if not data:
        raise ValueError("the image is empty")
    if len(data) > SNAPSHOT_MAX_BYTES:
        raise ValueError("the image is larger than 15 MB")
    content_type, ext = _image_type(data)
    if not content_type:
        raise ValueError("not a JPEG, PNG, WebP or GIF image")
    os.makedirs(SNAPSHOT_DIR, exist_ok=True)
    name = f"{datetime.now():%Y%m%d-%H%M%S}-{uuid.uuid4().hex[:8]}.{ext}"
    with open(os.path.join(SNAPSHOT_DIR, name), "wb") as fh:
        fh.write(data)
    return db.add_snapshot(name, content_type, source[:300], _now_str(), print_id, run_id, event_id)


def _remove_snapshot_file(row):
    try:
        os.remove(os.path.join(SNAPSHOT_DIR, row["file_name"]))
    except OSError:
        pass


def _ha_fetch(target):
    """Image bytes from a camera entity (camera.xyz, through Home Assistant) or an http(s) URL."""
    ha_url = (db.get_setting("ha_url") or "").strip().rstrip("/")
    token = db.get_setting("ha_token") or ""
    if target.startswith("camera."):
        if not ha_url:
            raise ValueError("Home Assistant URL is not set (Admin > Home Assistant)")
        url = f"{ha_url}/api/camera_proxy/{target}"
    elif target.startswith(("http://", "https://")):
        url = target
    else:
        raise ValueError(f"unknown camera '{target}': use camera.xyz or an http(s) URL")
    headers = {}
    if token and ha_url and url.startswith(ha_url):
        headers["Authorization"] = f"Bearer {token}"   # the token never goes to other hosts
    resp = http_client.get(url, headers=headers, timeout=10)
    resp.raise_for_status()
    return resp.content


def _snapshot_from_request(data, printer):
    """(image bytes, source) from the request, or (None, None) when none was offered.

    Tried in order: uploaded file 'snapshot', 'snapshot_base64', 'snapshot_url',
    'camera', then the printer's Home Assistant camera.
    """
    upload = request.files.get("snapshot")
    if upload and upload.filename:
        return upload.read(SNAPSHOT_MAX_BYTES + 1), "upload"
    b64 = data.get("snapshot_base64")
    if b64:
        b64 = str(b64)
        if b64.startswith("data:"):
            b64 = b64.split(",", 1)[-1]
        return base64.b64decode(b64), "base64"
    target = str(data.get("snapshot_url") or data.get("camera")
                 or (printer["ha_camera"] if printer else "") or "").strip()
    if target:
        return _ha_fetch(target), target
    return None, None


def _num(value):
    try:
        n = float(value)
    except (TypeError, ValueError):
        return None
    return n if n > 0 else None


def _parse_when(value):
    """'YYYY-MM-DD HH:MM[:SS]', ISO 8601 (as HA's now() gives) or a unix timestamp."""
    if value in (None, ""):
        return None
    n = _num(value)
    if n and n > 10**9:
        return datetime.fromtimestamp(n).strftime("%Y-%m-%d %H:%M")
    text = str(value).strip().replace("T", " ")[:16]
    try:
        return datetime.strptime(text, "%Y-%m-%d %H:%M").strftime("%Y-%m-%d %H:%M")
    except ValueError:
        return None


@app.route("/api/ha/print-finished", methods=["POST"])
def ha_print_finished():
    if not _api_key_ok():
        return jsonify({"ok": False, "error": "invalid or missing API key"}), 401

    data = request.get_json(silent=True)
    if not isinstance(data, dict):           # multipart / form post
        data = request.form.to_dict()
        if data.get("payload"):
            try:
                data.update(json.loads(data.pop("payload")))
            except ValueError:
                pass

    now = _now_str()
    printer_ref = str(data.get("printer") or data.get("printer_name") or data.get("title") or "").strip()
    file_name = str(data.get("file") or data.get("file_name") or data.get("filename") or "").strip()
    raw_status = str(data.get("status") or data.get("state") or "complete").strip().lower()
    status = FINISH_STATUS_MAP.get(raw_status)

    printer = db.find_printer(printer_ref)
    printer_id = printer["id"] if printer else None
    if printer:
        db.touch_printer(printer_id, now)

    mm = _num(data.get("filament_used"))
    parsed = {
        "status": status,
        "finished_at": _parse_when(data.get("finished_at")) or now,
        "print_duration": int(_num(data.get("print_duration")) or 0) or None,
        "total_duration": int(_num(data.get("total_duration")) or 0) or None,
        "grams": _num(data.get("grams")) or (round(mm * GRAMS_PER_MM, 1) if mm else None),
    }
    logged = {k: v for k, v in data.items() if k != "snapshot_base64"}
    logged["_parsed"] = parsed

    def record(result, message, print_id=None, run_id=None):
        return db.add_webhook_event(now, "home_assistant", printer_ref, printer_id, file_name,
                                    raw_status, json.dumps(logged, ensure_ascii=False), result,
                                    print_id, run_id, message)

    if status is None:
        event_id = record("ignored", f"state '{raw_status}' is not a finish")
        return jsonify({"ok": True, "result": "ignored", "event_id": event_id,
                        "message": f"state '{raw_status}' is not a finish, nothing changed"})

    # Which print is it?
    target, how = None, ""
    if str(data.get("print_id") or "").strip().isdigit():
        target = db.get_print(int(data["print_id"]))
        how = "print_id"
    if not target:
        target, how = db.find_print_to_close(printer_id, file_name, now)

    run_id = None
    if target:
        run_id = db.finish_print(target["id"], status, parsed["finished_at"], parsed["grams"],
                                 parsed["print_duration"], parsed["total_duration"])
        result = "closed" if run_id else "duplicate"
        if not run_id:
            how = "print was already finished"
            run_id = db.get_latest_run_id(target["id"])
    else:
        since = (datetime.now() - DUPLICATE_WINDOW).strftime("%Y-%m-%d %H:%M")
        target = db.find_recently_finished(printer_id, file_name, since)
        if target:
            result, how = "duplicate", "print was already finished"
            run_id = db.get_latest_run_id(target["id"])
        else:
            result = "unmatched"
    if not printer and printer_ref:
        how += f"; printer '{printer_ref}' is not in the app"

    print_id = target["id"] if target else None
    event_id = record(result, how, print_id, run_id)

    # Snapshot: kept with the run, or with the event until it is linked. A repeated
    # report does not add a second picture to a run that has one.
    snapshot_id = None
    if not (result == "duplicate" and run_id and db.run_has_snapshot(run_id)):
        try:
            image, source = _snapshot_from_request(data, printer)
            if image is not None:
                snapshot_id = _store_snapshot(image, source, print_id, run_id, event_id)
        except (ValueError, binascii.Error, http_client.RequestException) as exc:
            how += f"; snapshot failed: {exc}"
            db.update_webhook_event(event_id, message=how)

    if result == "unmatched":
        send_notification(
            f"[Print Log] Finished print not matched: {file_name or '?'} on {printer_ref or '?'}",
            f"Home Assistant reported a finished print the app could not match ({how}).\n\n"
            f"File:    {file_name or '-'}\nPrinter: {printer_ref or '-'}\nState:   {raw_status}\n"
            f"Time:    {now}\n\nLink it to a print at: /webhooks",
        )

    return jsonify({"ok": True, "result": result, "event_id": event_id, "print_id": print_id,
                    "run_id": run_id, "snapshot_id": snapshot_id, "message": how})


@app.context_processor
def inject_unmatched_events():
    if current_user.is_authenticated:
        return {"unmatched_events": db.count_unmatched_events()}
    return {}


@app.route("/webhooks")
@login_required
def webhook_events():
    prints = db.get_all_prints()
    open_prints = [p for p in prints if p["status"] not in TERMINAL]
    finished = sorted((p for p in prints if p["status"] in TERMINAL),
                      key=lambda p: p["finished_at"] or "", reverse=True)[:30]
    return render_template("webhooks.html", events=db.get_webhook_events(),
                           open_prints=open_prints, finished_prints=finished)


@app.route("/webhooks/<int:event_id>/link", methods=["POST"])
@login_required
def link_webhook_event(event_id):
    event = db.get_webhook_event(event_id)
    print_id = request.form.get("print_id", type=int)
    record = db.get_print(print_id) if print_id else None
    if not event or not record:
        flash(_("Choose a print to link."), "error")
        return redirect(url_for("webhook_events"))
    try:
        parsed = json.loads(event["payload"] or "{}").get("_parsed") or {}
    except ValueError:
        parsed = {}
    run_id = db.finish_print(print_id, parsed.get("status") or "done",
                             parsed.get("finished_at") or event["received_at"],
                             parsed.get("grams"), parsed.get("print_duration"),
                             parsed.get("total_duration"))
    if not run_id:
        run_id = db.get_latest_run_id(print_id)   # already finished: only attach the snapshot
    db.attach_event_snapshots(event_id, print_id, run_id)
    db.update_webhook_event(event_id, result="linked", print_id=print_id, run_id=run_id,
                            message=f"linked by {current_user.username}")
    flash(_("Webhook linked to print '%(model_name)s'.", model_name=record["model_name"]), "success")
    return redirect(url_for("webhook_events"))


@app.route("/webhooks/<int:event_id>/dismiss", methods=["POST"])
@login_required
def dismiss_webhook_event(event_id):
    if db.get_webhook_event(event_id):
        db.update_webhook_event(event_id, result="dismissed",
                                message=f"dismissed by {current_user.username}")
    return redirect(url_for("webhook_events"))


@app.route("/snapshot/<int:snapshot_id>")
@login_required
def snapshot_image(snapshot_id):
    row = db.get_snapshot(snapshot_id)
    if not row:
        abort(404)
    resp = send_from_directory(SNAPSHOT_DIR, row["file_name"], mimetype=row["content_type"],
                               max_age=86400)
    resp.headers["X-Content-Type-Options"] = "nosniff"
    return resp


@app.route("/print/<int:print_id>/snapshot", methods=["POST"])
@login_required
def upload_snapshot(print_id):
    record = db.get_print(print_id)
    upload = request.files.get("snapshot")
    if not record or not upload or not upload.filename:
        flash(_("Choose an image to upload."), "error")
        return redirect(url_for("edit_print", print_id=print_id))
    run_id = db.get_latest_run_id(print_id) if record["status"] in TERMINAL else None
    try:
        _store_snapshot(upload.read(SNAPSHOT_MAX_BYTES + 1), "manual", print_id, run_id)
        flash(_("Snapshot saved."), "success")
    except ValueError as exc:
        flash(_("Snapshot not saved: %(exc)s", exc=exc), "error")
    return redirect(url_for("edit_print", print_id=print_id) + "#snapshots")


@app.route("/snapshot/<int:snapshot_id>/delete", methods=["POST"])
@login_required
def delete_snapshot(snapshot_id):
    row = db.get_snapshot(snapshot_id)
    if row:
        db.delete_snapshot(snapshot_id)
        _remove_snapshot_file(row)
        flash(_("Snapshot deleted."), "success")
    return redirect((request.referrer or url_for("prints_list")).split("#")[0] + "#snapshots")


# ── Admin: Home Assistant connection ─────────────────────────────────────

@app.route("/admin/home-assistant")
@admin_required
def admin_home_assistant():
    return render_template("home_assistant.html",
                           ha_url=db.get_setting("ha_url") or "",
                           has_token=bool(db.get_setting("ha_token")),
                           api_key=db.get_api_key(), printers=db.get_all_printers(),
                           app_url=request.host_url.rstrip("/"))


@app.route("/admin/home-assistant/save", methods=["POST"])
@admin_required
def admin_home_assistant_save():
    db.set_setting("ha_url", request.form.get("ha_url", "").strip().rstrip("/"))
    token = request.form.get("ha_token", "").strip()
    if token:
        db.set_setting("ha_token", token)
    elif "clear_token" in request.form:
        db.set_setting("ha_token", "")
    flash(_("Home Assistant settings saved."), "success")
    return redirect(url_for("admin_home_assistant"))


@app.route("/admin/home-assistant/test", methods=["POST"])
@admin_required
def admin_home_assistant_test():
    camera = request.form.get("camera", "").strip()
    try:
        if camera:
            image = _ha_fetch(camera)
            if not _image_type(image)[0]:
                raise ValueError("the answer is not an image")
            flash(_("Snapshot OK: got a %(kb)s kB image from %(camera)s.",
                    kb=len(image) // 1024, camera=camera), "success")
        else:
            ha_url = (db.get_setting("ha_url") or "").rstrip("/")
            if not ha_url:
                raise ValueError("Home Assistant URL is not set")
            resp = http_client.get(f"{ha_url}/api/", timeout=10, headers={
                "Authorization": f"Bearer {db.get_setting('ha_token') or ''}"})
            resp.raise_for_status()
            flash(_("Connected to Home Assistant."), "success")
    except (ValueError, http_client.RequestException) as exc:
        flash(_("Home Assistant test failed: %(exc)s", exc=exc), "error")
    return redirect(url_for("admin_home_assistant"))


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
        ha_camera     = request.form.get("ha_camera", "").strip()

        if not name:
            flash(_("Printer name is required."), "error")
            return render_template("printer_edit.html", printer=printer)

        try:
            db.update_printer(printer_id, name, moonraker_url, is_active, ha_camera=ha_camera)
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
