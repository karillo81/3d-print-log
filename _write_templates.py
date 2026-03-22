import os
b = r"c:\Users\Admin\Documents\3d-provozni-kniha\templates"

def w(name, txt):
    with open(os.path.join(b, name), "w", encoding="utf-8") as f:
        f.write(txt)

w("login.html", """<!doctype html>
<html lang="{{ session.get('lang', 'cs') }}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{{ _('Print Log') }} \u2014 Mingda 1000</title>
  <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body class="auth-page">
  <div class="auth-card">
    <h1>Mingda 1000</h1>
    <p class="auth-subtitle">{{ _('Print Log') }}</p>

    {% with messages = get_flashed_messages(with_categories=true) %}
      {% for category, message in messages %}
        <div class="alert alert-{{ category }}">{{ message }}</div>
      {% endfor %}
    {% endwith %}

    <form method="post">
      <div class="form-group">
        <label for="username">{{ _('Username') }}</label>
        <input id="username" name="username" type="text" required autofocus>
      </div>
      <div class="form-group">
        <label for="password">{{ _('Password') }}</label>
        <input id="password" name="password" type="password" required>
      </div>
      <button class="btn btn-primary btn-block" type="submit">{{ _('Log in') }}</button>
    </form>
  </div>
</body>
</html>
""")

w("setup.html", """<!doctype html>
<html lang="{{ session.get('lang', 'cs') }}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{{ _('Print Log') }} \u2014 Mingda 1000</title>
  <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body class="auth-page">
  <div class="auth-card">
    <h1>Mingda 1000</h1>
    <p class="auth-subtitle">{{ _('First-time setup \u2014 create admin account') }}</p>

    {% with messages = get_flashed_messages(with_categories=true) %}
      {% for category, message in messages %}
        <div class="alert alert-{{ category }}">{{ message }}</div>
      {% endfor %}
    {% endwith %}

    <form method="post">
      <div class="form-group">
        <label for="username">{{ _('Admin username') }}</label>
        <input id="username" name="username" type="text" required autofocus>
      </div>
      <div class="form-group">
        <label for="email">{{ _('Email') }}</label>
        <input id="email" name="email" type="email" placeholder="admin@example.com">
      </div>
      <div class="form-group">
        <label for="password">{{ _('Password') }}</label>
        <input id="password" name="password" type="password" required minlength="4">
      </div>
      <div class="form-group">
        <label for="confirm">{{ _('Confirm password') }}</label>
        <input id="confirm" name="confirm" type="password" required minlength="4">
      </div>
      <button class="btn btn-primary btn-block" type="submit">{{ _('Create admin account') }}</button>
    </form>
  </div>
</body>
</html>
""")

w("index.html", """{% extends "base.html" %}
{% block title %}{{ _('Orders') }} \u2014 3D Print Log{% endblock %}

{% block content %}
    <section class="stats">
      <div class="stat-card">
        <span class="stat-value">{{ stats.orders }}</span>
        <span class="stat-label">{{ _('Total orders') }}</span>
      </div>
      <div class="stat-card status-done">
        <span class="stat-value">{{ stats.done }}</span>
        <span class="stat-label">{{ _('Prints done') }}</span>
      </div>
      <div class="stat-card status-running">
        <span class="stat-value">{{ stats.running }}</span>
        <span class="stat-label">{{ _('In progress') }}</span>
      </div>
      <div class="stat-card status-failed">
        <span class="stat-value">{{ stats.failed }}</span>
        <span class="stat-label">{{ _('Failed') }}</span>
      </div>
      <div class="stat-card">
        <span class="stat-value">{{ stats.total_grams }} g</span>
        <span class="stat-label">{{ _('Material used') }}</span>
      </div>
      {% if stats.unassigned > 0 %}
      <div class="stat-card status-unassigned">
        <span class="stat-value">{{ stats.unassigned }}</span>
        <span class="stat-label">{{ _('Unassigned prints') }}</span>
      </div>
      {% endif %}
    </section>

    <div style="display: flex; gap: 12px; margin-bottom: 20px;">
      <a class="btn btn-primary btn-sm" href="{{ url_for('new_order') }}">{{ _('+ New Order') }}</a>
      {% if stats.unassigned > 0 %}
      <a class="btn btn-check btn-sm" href="{{ url_for('unassigned_prints') }}">{{ _('Assign %(n)s print', n=stats.unassigned) }}{{ 's' if stats.unassigned != 1 }}</a>
      {% endif %}
    </div>

    {% if orders %}
    <table class="prints-table">
      <thead>
        <tr>
          <th>{{ _('Order ID') }}</th>
          <th>{{ _('Order Name') }}</th>
          <th>{{ _('Status') }}</th>
          <th>{{ _('Parts') }}</th>
          <th>{{ _('Prints done') }}</th>
          <th>{{ _('Created') }}</th>
          <th>{{ _('Actions') }}</th>
        </tr>
      </thead>
      <tbody>
        {% for o in orders %}
        <tr>
          <td class="model-name">{{ o.order_id }}</td>
          <td>{{ o.order_name or '\u2014' }}</td>
          <td><span class="badge badge-{{ o.status }}">{{ o.status | replace('_', ' ') }}</span></td>
          <td>{{ o.part_count }}</td>
          <td>{{ o.done_count }}/{{ o.print_count }}</td>
          <td class="timestamp">{{ o.created_at }}</td>
          <td class="actions">
            <a class="btn btn-sm btn-primary" href="{{ url_for('order_detail', order_pk=o.id) }}">{{ _('View') }}</a>
            <a class="btn btn-sm btn-secondary" href="{{ url_for('edit_order', order_pk=o.id) }}">{{ _('Edit') }}</a>
            <form method="post" action="{{ url_for('delete_order', order_pk=o.id) }}"
                  onsubmit="return confirm('{{ _('Delete order %(id)s? Parts will be deleted, prints will become unassigned.', id=o.order_id) }}')">
              <button class="btn btn-sm btn-danger" type="submit">{{ _('Delete') }}</button>
            </form>
          </td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
    {% else %}
    <p class="empty">{{ _('No orders yet. Hit + New Order to create one.') }}</p>
    {% endif %}
{% endblock %}
""")

w("order_form.html", """{% extends "base.html" %}
{% block title %}{% if action == 'edit' %}{{ _('Edit Order') }}{% else %}{{ _('New Order') }}{% endif %} \u2014 3D Print Log{% endblock %}

{% block content %}
    <div class="form-card" style="max-width: 560px;">
      <h2>{% if action == 'edit' %}{{ _('Edit Order') }} \u2014 {{ data.order_id }}{% else %}{{ _('New Order') }}{% endif %}</h2>

      <form method="post"
            action="{{ url_for('edit_order', order_pk=order_pk) if action == 'edit' else url_for('new_order') }}">
        <div class="form-row">
          <div class="form-group">
            <label for="order_id">{{ _('Order ID') }} <span class="required">*</span></label>
            <input id="order_id" name="order_id" type="text" required
                   value="{{ data.order_id or '' }}" placeholder="{{ _('e.g. ZAK-2026-042') }}">
          </div>
          <div class="form-group">
            <label for="order_name">{{ _('Order Name') }}</label>
            <input id="order_name" name="order_name" type="text"
                   value="{{ data.order_name or '' }}" placeholder="{{ _('e.g. Brackets for customer X') }}">
          </div>
        </div>

        {% if action == 'edit' %}
        <div class="form-group">
          <label for="status">{{ _('Status') }}</label>
          <select id="status" name="status">
            {% for s in ['open', 'in_progress', 'completed', 'cancelled'] %}
            <option value="{{ s }}" {% if data.status == s %}selected{% endif %}>
              {{ s | replace('_', ' ') | title }}
            </option>
            {% endfor %}
          </select>
        </div>
        {% endif %}

        <div class="form-group">
          <label for="notes">{{ _('Notes') }}</label>
          <textarea id="notes" name="notes" rows="3"
                    placeholder="{{ _('Customer details, deadline, etc.') }}">{{ data.notes or '' }}</textarea>
        </div>

        <div class="form-actions">
          <button class="btn btn-primary" type="submit">
            {% if action == 'edit' %}{{ _('Save changes') }}{% else %}{{ _('Create order') }}{% endif %}
          </button>
          <a class="btn btn-secondary" href="{{ url_for('index') }}">{{ _('Cancel') }}</a>
        </div>
      </form>
    </div>
{% endblock %}
""")

w("order_detail.html", """{% extends "base.html" %}
{% block title %}{{ _('Order') }} {{ order.order_id }} \u2014 3D Print Log{% endblock %}

{% block content %}
    <div class="order-header">
      <div>
        <h2>{{ order.order_id }} \u2014 {{ order.order_name or 'Untitled' }}</h2>
        <span class="badge badge-{{ order.status }}">{{ order.status | replace('_', ' ') }}</span>
        {% if order.notes %}
        <p class="order-notes">{{ order.notes }}</p>
        {% endif %}
      </div>
      <div class="order-header-actions">
        <a class="btn btn-primary btn-sm" href="{{ url_for('new_part', order_pk=order.id) }}">{{ _('+ Add Part') }}</a>
        <a class="btn btn-secondary btn-sm" href="{{ url_for('edit_order', order_pk=order.id) }}">{{ _('Edit Order') }}</a>
      </div>
    </div>

    {% if parts %}
    {% for part in parts %}
    <div class="part-card">
      <div class="part-header">
        <div>
          <strong>{{ part.part_name }}</strong>
          <span class="part-progress">{{ part.done_count }}/{{ part.quantity_needed }} {{ _('Prints done') }}
            {% if part.print_count > part.done_count %}
            ({{ part.print_count - part.done_count }} {{ _('in progress') }})
            {% endif %}
          </span>
        </div>
        <div class="actions">
          <a class="btn btn-sm btn-secondary" href="{{ url_for('edit_part', order_pk=order.id, part_id=part.id) }}">{{ _('Edit') }}</a>
          <form method="post" action="{{ url_for('delete_part', order_pk=order.id, part_id=part.id) }}"
                onsubmit="return confirm('{{ _('Delete') }} {{ part.part_name }}?')">
            <button class="btn btn-sm btn-danger" type="submit">{{ _('Delete') }}</button>
          </form>
        </div>
      </div>
      {% if part.notes %}
      <p class="part-notes">{{ part.notes }}</p>
      {% endif %}

      <div class="progress-bar-container">
        {% set pct = (part.done_count / part.quantity_needed * 100) if part.quantity_needed > 0 else 0 %}
        <div class="progress-bar" style="width: {{ [pct, 100] | min }}%"></div>
      </div>

      {% set prints = part_prints.get(part.id, []) %}
      {% if prints %}
      <table class="nested-table">
        <thead>
          <tr>
            <th>{{ _('File') }}</th>
            <th>{{ _('Status') }}</th>
            <th>{{ _('Printer') }}</th>
            <th>{{ _('Started') }}</th>
            <th>{{ _('Duration') }}</th>
            <th>{{ _('Grams') }}</th>
            <th>{{ _('Actions') }}</th>
          </tr>
        </thead>
        <tbody>
          {% for p in prints %}
          <tr>
            <td class="model-name">{{ p.model_name }}</td>
            <td><span class="badge badge-{{ p.status }}">{{ p.status | replace('_', ' ') }}</span></td>
            <td>{{ p.printer_name or '\u2014' }}</td>
            <td class="timestamp">{{ p.started_at }}</td>
            <td class="timestamp">{{ p.print_duration | duration }}</td>
            <td>{{ p.grams ~ ' g' if p.grams else '\u2014' }}</td>
            <td class="actions">
              {% if p.status == 'in_progress' %}
              <form method="post" action="{{ url_for('check_status', print_id=p.id) }}">
                <button class="btn btn-sm btn-check" type="submit">{{ _('Check') }}</button>
              </form>
              {% endif %}
              <a class="btn btn-sm btn-secondary" href="{{ url_for('edit_print', print_id=p.id) }}">{{ _('Edit') }}</a>
            </td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
      {% else %}
      <p class="empty-part">{{ _('No prints linked to this part yet.') }}</p>
      {% endif %}
    </div>
    {% endfor %}
    {% else %}
    <p class="empty">{{ _('No parts in this order yet. Hit + Add Part to add one.') }}</p>
    {% endif %}
{% endblock %}
""")

w("part_form.html", """{% extends "base.html" %}
{% block title %}{% if action == 'edit' %}{{ _('Edit Part') }}{% else %}{{ _('New Part') }}{% endif %} \u2014 3D Print Log{% endblock %}

{% block content %}
    <div class="form-card" style="max-width: 560px;">
      <h2>{% if action == 'edit' %}{{ _('Edit Part') }}{% else %}{{ _('Add Part to %(order)s', order=order.order_id) }}{% endif %}</h2>

      <form method="post"
            action="{{ url_for('edit_part', order_pk=order.id, part_id=part.id) if action == 'edit' else url_for('new_part', order_pk=order.id) }}">
        <div class="form-row">
          <div class="form-group">
            <label for="part_name">{{ _('Part name') }} <span class="required">*</span></label>
            <input id="part_name" name="part_name" type="text" required
                   value="{{ data.part_name or '' }}" placeholder="{{ _('e.g. Left bracket') }}">
          </div>
          <div class="form-group">
            <label for="quantity_needed">{{ _('Quantity needed') }}</label>
            <input id="quantity_needed" name="quantity_needed" type="number" min="1"
                   value="{{ data.quantity_needed or 1 }}" placeholder="1">
          </div>
        </div>

        <div class="form-group">
          <label for="notes">{{ _('Notes') }}</label>
          <textarea id="notes" name="notes" rows="3"
                    placeholder="{{ _('Material requirements, orientation, etc.') }}">{{ data.notes or '' }}</textarea>
        </div>

        <div class="form-actions">
          <button class="btn btn-primary" type="submit">
            {% if action == 'edit' %}{{ _('Save changes') }}{% else %}{{ _('Add part') }}{% endif %}
          </button>
          <a class="btn btn-secondary" href="{{ url_for('order_detail', order_pk=order.id) }}">{{ _('Cancel') }}</a>
        </div>
      </form>
    </div>
{% endblock %}
""")

w("prints.html", """{% extends "base.html" %}
{% block title %}{{ _('All Prints') }} \u2014 3D Print Log{% endblock %}

{% block content %}
    <div style="display: flex; gap: 12px; margin-bottom: 20px;">
      <a class="btn btn-primary btn-sm" href="{{ url_for('new_print') }}">{{ _('+ New Print') }}</a>
    </div>

    {% if prints %}
    <table class="prints-table">
      <thead>
        <tr>
          <th>#</th>
          <th>{{ _('Model') }}</th>
          <th>{{ _('Order') }}</th>
          <th>{{ _('Part') }}</th>
          <th>{{ _('Printer') }}</th>
          <th>{{ _('Material') }}</th>
          <th>{{ _('Grams') }}</th>
          <th>{{ _('Status') }}</th>
          <th>{{ _('Started') }}</th>
          <th>{{ _('Duration') }}</th>
          <th>{{ _('Est. Time') }}</th>
          <th>{{ _('Notes') }}</th>
          <th>{{ _('Actions') }}</th>
        </tr>
      </thead>
      <tbody>
        {% for p in prints %}
        <tr>
          <td>{{ p.id }}</td>
          <td class="model-name">{{ p.model_name }}</td>
          <td>{{ p.order_id or '\u2014' }}</td>
          <td>{{ p.part_name or '\u2014' }}</td>
          <td>{{ p.printer_name or '\u2014' }}</td>
          <td>{{ p.material or '\u2014' }}</td>
          <td>{{ p.grams ~ ' g' if p.grams else '\u2014' }}</td>
          <td><span class="badge badge-{{ p.status }}">{{ p.status | replace('_', ' ') }}</span></td>
          <td class="timestamp">{{ p.started_at }}</td>
          <td class="timestamp">{{ p.print_duration | duration }}</td>
          <td class="timestamp">{{ p.estimated_duration | duration }}</td>
          <td class="notes">{{ p.notes or '' }}</td>
          <td class="actions">
            {% if p.status == 'in_progress' %}
            <form method="post" action="{{ url_for('check_status', print_id=p.id) }}">
              <button class="btn btn-sm btn-check" type="submit">{{ _('Check') }}</button>
            </form>
            {% endif %}
            {% if not p.part_id %}
            <a class="btn btn-sm btn-check" href="{{ url_for('assign_print_view', print_id=p.id) }}">{{ _('Assign') }}</a>
            {% endif %}
            <a class="btn btn-sm btn-secondary" href="{{ url_for('edit_print', print_id=p.id) }}">{{ _('Edit') }}</a>
            <form method="post" action="{{ url_for('delete_print', print_id=p.id) }}"
                  onsubmit="return confirm('{{ _('Delete this record?') }}')">
              <button class="btn btn-sm btn-danger" type="submit">{{ _('Delete') }}</button>
            </form>
          </td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
    {% else %}
    <p class="empty">{{ _('No prints recorded yet.') }}</p>
    {% endif %}
{% endblock %}
""")

w("unassigned_prints.html", """{% extends "base.html" %}
{% block title %}{{ _('Unassigned Prints') }} \u2014 3D Print Log{% endblock %}

{% block content %}
    <h2 style="margin-bottom: 16px;">{{ _('Unassigned Prints') }}</h2>
    <p style="color: #6b7280; font-size: 13px; margin-bottom: 20px;">
      {{ _('These prints are not linked to any order/part. Assign them to track progress.') }}
    </p>

    {% if prints %}
    <table class="prints-table">
      <thead>
        <tr>
          <th>#</th>
          <th>{{ _('Model') }}</th>
          <th>{{ _('Printer') }}</th>
          <th>{{ _('Status') }}</th>
          <th>{{ _('Started') }}</th>
          <th>{{ _('Grams') }}</th>
          <th>{{ _('Actions') }}</th>
        </tr>
      </thead>
      <tbody>
        {% for p in prints %}
        <tr>
          <td>{{ p.id }}</td>
          <td class="model-name">{{ p.model_name }}</td>
          <td>{{ p.printer_name or '\u2014' }}</td>
          <td><span class="badge badge-{{ p.status }}">{{ p.status | replace('_', ' ') }}</span></td>
          <td class="timestamp">{{ p.started_at }}</td>
          <td>{{ p.grams ~ ' g' if p.grams else '\u2014' }}</td>
          <td class="actions">
            <a class="btn btn-sm btn-primary" href="{{ url_for('assign_print_view', print_id=p.id) }}">{{ _('Assign') }}</a>
            {% if p.status == 'in_progress' %}
            <form method="post" action="{{ url_for('check_status', print_id=p.id) }}">
              <button class="btn btn-sm btn-check" type="submit">{{ _('Check') }}</button>
            </form>
            {% endif %}
            <a class="btn btn-sm btn-secondary" href="{{ url_for('edit_print', print_id=p.id) }}">{{ _('Edit') }}</a>
          </td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
    {% else %}
    <p class="empty">{{ _('All prints are assigned. Nothing to do here.') }}</p>
    {% endif %}
{% endblock %}
""")

w("assign_print.html", """{% extends "base.html" %}
{% block title %}{{ _('Assign Print') }} \u2014 3D Print Log{% endblock %}

{% block content %}
    <div class="form-card" style="max-width: 560px;">
      <h2>{{ _('Assign Print #%(id)s', id=print.id) }}</h2>
      <p style="color: #6b7280; font-size: 13px; margin-bottom: 16px;">
        <strong>{{ print.model_name }}</strong>
        {% if print.printer_name %} on {{ print.printer_name }}{% endif %}
        \u2014 {{ _('Started') | lower }} {{ print.started_at }}
      </p>

      <form method="post" action="{{ url_for('assign_print_view', print_id=print.id) }}">
        <div class="form-group">
          <label for="order_pk">{{ _('Order') }}</label>
          <select id="order_pk" name="order_pk" onchange="filterParts()">
            <option value="">{{ _('\u2014 select order \u2014') }}</option>
            {% for o in orders %}
            <option value="{{ o.id }}">{{ o.order_id }} \u2014 {{ o.order_name or 'Untitled' }}</option>
            {% endfor %}
          </select>
        </div>

        <div class="form-group">
          <label for="part_id">{{ _('Part') }}</label>
          <select id="part_id" name="part_id" required>
            <option value="">{{ _('\u2014 select part \u2014') }}</option>
          </select>
        </div>

        <div class="form-actions">
          <button class="btn btn-primary" type="submit">{{ _('Assign') }}</button>
          <a class="btn btn-secondary" href="{{ url_for('unassigned_prints') }}">{{ _('Cancel') }}</a>
        </div>
      </form>
    </div>

    <script>
      var partsData = {{ parts_json | safe }};
      function filterParts() {
        var orderPk = document.getElementById('order_pk').value;
        var partSelect = document.getElementById('part_id');
        partSelect.innerHTML = '<option value="">\u2014 select part \u2014</option>';
        if (!orderPk) return;
        partsData.forEach(function(p) {
          if (String(p.order_pk) === orderPk) {
            var opt = document.createElement('option');
            opt.value = p.part_id;
            opt.textContent = p.part_name;
            partSelect.appendChild(opt);
          }
        });
      }
    </script>
{% endblock %}
""")

w("form.html", """{% extends "base.html" %}
{% block title %}{% if action == 'edit' %}{{ _('Edit Print') }}{% else %}{{ _('Record New Print') }}{% endif %} \u2014 3D Print Log{% endblock %}

{% block content %}
    <div class="form-card">
      <h2>{% if action == 'edit' %}{{ _('Edit Print #%(id)s', id=print_id) }}{% else %}{{ _('Record New Print') }}{% endif %}</h2>

      <form method="post"
            action="{{ url_for('edit_print', print_id=print_id) if action == 'edit' else url_for('new_print') }}">

        <div class="form-group">
          <label for="model_name">{{ _('Model / File name') }} <span class="required">*</span></label>
          <input id="model_name" name="model_name" type="text" required
                 value="{{ data.model_name or '' }}" placeholder="{{ _('e.g. bracket_v3.gcode') }}">
        </div>

        <div class="form-row">
          <div class="form-group">
            <label for="material">{{ _('Material') }}</label>
            <input id="material" name="material" type="text"
                   value="{{ data.material or '' }}" list="material-list" placeholder="{{ _('e.g. PLA, PETG, ABS') }}">
            <datalist id="material-list">
              <option value="PLA">
              <option value="PETG">
              <option value="ABS">
              <option value="TPU">
              <option value="ASA">
              <option value="Nylon">
              <option value="Carbon-PETG">
            </datalist>
          </div>
          <div class="form-group">
            <label for="grams">{{ _('Estimated grams') }}</label>
            <input id="grams" name="grams" type="number" min="0" step="0.1"
                   value="{{ data.grams or '' }}" placeholder="{{ _('e.g. 85.5') }}">
          </div>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label for="printer_id">{{ _('Printer') }}</label>
            <select id="printer_id" name="printer_id">
              <option value="">{{ _('\u2014 none \u2014') }}</option>
              {% for pr in printers %}
              <option value="{{ pr.id }}" {% if (data.printer_id or '')|string == pr.id|string %}selected{% endif %}>
                {{ pr.name }}
              </option>
              {% endfor %}
            </select>
          </div>
          <div class="form-group">
            <label for="part_id">{{ _('Assign to part') }}</label>
            <select id="part_id" name="part_id">
              <option value="">{{ _('\u2014 unassigned \u2014') }}</option>
              {% for pg in parts_grouped %}
              <option value="{{ pg.part_id }}" {% if (data.part_id or '')|string == pg.part_id|string %}selected{% endif %}>
                [{{ pg.order_id }}] {{ pg.part_name }}
              </option>
              {% endfor %}
            </select>
          </div>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label for="started_at">{{ _('Started at') }}</label>
            <input id="started_at" name="started_at" type="datetime-local"
                   value="{{ data.started_at or '' }}">
          </div>
          {% if action == 'edit' %}
          <div class="form-group">
            <label for="finished_at">{{ _('Finished at') }}</label>
            <input id="finished_at" name="finished_at" type="datetime-local"
                   value="{{ data.finished_at or '' }}">
          </div>
          {% endif %}
        </div>

        {% if action == 'edit' %}
        <div class="form-group">
          <label for="status">{{ _('Status') }}</label>
          <select id="status" name="status">
            {% for s in ['in_progress', 'done', 'failed', 'cancelled'] %}
            <option value="{{ s }}" {% if data.status == s %}selected{% endif %}>
              {{ s | replace('_', ' ') | title }}
            </option>
            {% endfor %}
          </select>
        </div>

        {% if data.print_duration is not none or data.total_duration is not none or data.estimated_duration is not none %}
        <div class="form-row">
          <div class="form-group">
            <label>{{ _('Est. duration') }}</label>
            <span class="duration">{{ data.estimated_duration | duration }}</span>
          </div>
          <div class="form-group">
            <label>{{ _('Print duration') }}</label>
            <span class="duration">{{ data.print_duration | duration }}</span>
          </div>
          <div class="form-group">
            <label>{{ _('Total duration') }}</label>
            <span class="duration">{{ data.total_duration | duration }}</span>
          </div>
        </div>
        {% endif %}
        {% endif %}

        <div class="form-group">
          <label for="notes">{{ _('Notes') }}</label>
          <textarea id="notes" name="notes" rows="3"
                    placeholder="{{ _('Layer adhesion issues, supports used, etc.') }}">{{ data.notes or '' }}</textarea>
        </div>

        <div class="form-actions">
          <button class="btn btn-primary" type="submit">
            {% if action == 'edit' %}{{ _('Save changes') }}{% else %}{{ _('Start / Record print') }}{% endif %}
          </button>
          <a class="btn btn-secondary" href="{{ url_for('prints_list') }}">{{ _('Cancel') }}</a>
        </div>
      </form>
    </div>
{% endblock %}
""")

w("printers.html", """{% extends "base.html" %}
{% block title %}{{ _('Printers') }} \u2014 3D Print Log{% endblock %}

{% block content %}
    <div class="form-card" style="max-width: 700px; margin-bottom: 28px;">
      <h2>{{ _('Add printer') }}</h2>
      <form method="post" action="{{ url_for('admin_add_printer') }}">
        <div class="form-row">
          <div class="form-group">
            <label for="name">{{ _('Printer name') }} <span class="required">*</span></label>
            <input id="name" name="name" type="text" required placeholder="{{ _('e.g. Mingda1000') }}">
          </div>
          <div class="form-group">
            <label for="moonraker_url">{{ _('Moonraker URL') }}</label>
            <input id="moonraker_url" name="moonraker_url" type="text" placeholder="{{ _('e.g. http://192.168.1.50:7125') }}">
          </div>
        </div>
        <button class="btn btn-primary" type="submit">{{ _('Add printer') }}</button>
      </form>
    </div>

    <table class="prints-table" style="max-width: 700px;">
      <thead>
        <tr>
          <th>#</th>
          <th>{{ _('Printer name') }}</th>
          <th>{{ _('Moonraker URL') }}</th>
          <th>{{ _('Active') }}</th>
          <th>{{ _('Last seen') }}</th>
          <th>{{ _('Actions') }}</th>
        </tr>
      </thead>
      <tbody>
        {% for p in printers %}
        <tr>
          <td>{{ p.id }}</td>
          <td class="model-name">{{ p.name }}</td>
          <td class="timestamp">{{ p.moonraker_url or _('\u2014 not configured \u2014') }}</td>
          <td><span class="badge {{ 'badge-done' if p.is_active else 'badge-cancelled' }}">{{ _('yes') if p.is_active else _('no') }}</span></td>
          <td class="timestamp">{{ p.last_seen_at or '\u2014' }}</td>
          <td class="actions">
            <a class="btn btn-sm btn-secondary" href="{{ url_for('admin_edit_printer', printer_id=p.id) }}">{{ _('Edit') }}</a>
            <form method="post" action="{{ url_for('admin_delete_printer', printer_id=p.id) }}"
                  onsubmit="return confirm('{{ _('Delete printer %(name)s?', name=p.name) }}')">
              <button class="btn btn-sm btn-danger" type="submit">{{ _('Delete') }}</button>
            </form>
          </td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
{% endblock %}
""")

w("printer_edit.html", """{% extends "base.html" %}
{% block title %}{{ _('Edit Printer') }} \u2014 3D Print Log{% endblock %}

{% block content %}
    <div class="form-card" style="max-width: 560px;">
      <h2>{{ _('Edit Printer') }} \u2014 {{ printer.name }}</h2>

      <form method="post" action="{{ url_for('admin_edit_printer', printer_id=printer.id) }}">
        <div class="form-group">
          <label for="name">{{ _('Printer name') }} <span class="required">*</span></label>
          <input id="name" name="name" type="text" required value="{{ printer.name }}">
        </div>
        <div class="form-group">
          <label for="moonraker_url">{{ _('Moonraker URL') }}</label>
          <input id="moonraker_url" name="moonraker_url" type="text"
                 value="{{ printer.moonraker_url or '' }}" placeholder="{{ _('e.g. http://192.168.1.50:7125') }}">
        </div>
        <div class="form-group">
          <label class="checkbox-label">
            <input type="checkbox" name="is_active" {{ 'checked' if printer.is_active else '' }}> {{ _('Active') }}
          </label>
        </div>

        <div class="form-actions">
          <button class="btn btn-primary" type="submit">{{ _('Save changes') }}</button>
          <a class="btn btn-secondary" href="{{ url_for('admin_printers') }}">{{ _('Cancel') }}</a>
        </div>
      </form>
    </div>
{% endblock %}
""")

w("users.html", """{% extends "base.html" %}
{% block title %}{{ _('Users') }} \u2014 3D Print Log{% endblock %}

{% block content %}
    <div class="form-card" style="max-width: 700px; margin-bottom: 28px;">
      <h2>{{ _('Add user') }}</h2>
      <form method="post" action="{{ url_for('admin_add_user') }}">
        <div class="form-row">
          <div class="form-group">
            <label for="username">{{ _('Username') }}</label>
            <input id="username" name="username" type="text" required>
          </div>
          <div class="form-group">
            <label for="email">{{ _('Email') }}</label>
            <input id="email" name="email" type="email" placeholder="user@example.com">
          </div>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label for="role">{{ _('Role') }}</label>
            <input id="role" name="role" type="text" list="role-list" placeholder="{{ _('e.g. operator, manager') }}">
            <datalist id="role-list">
              <option value="operator">
              <option value="manager">
              <option value="technician">
              <option value="admin">
            </datalist>
          </div>
          <div class="form-group">
            <label for="password">{{ _('Password') }}</label>
            <input id="password" name="password" type="password" required minlength="4">
          </div>
        </div>
        <div class="form-group">
          <label class="checkbox-label">
            <input type="checkbox" name="is_admin"> {{ _('Admin privileges') }}
          </label>
        </div>
        <button class="btn btn-primary" type="submit">{{ _('Create user') }}</button>
      </form>
    </div>

    <table class="prints-table" style="max-width: 700px;">
      <thead>
        <tr>
          <th>#</th>
          <th>{{ _('Username') }}</th>
          <th>{{ _('Email') }}</th>
          <th>{{ _('Role') }}</th>
          <th>{{ _('Admin') }}</th>
          <th>{{ _('Created') }}</th>
          <th>{{ _('Actions') }}</th>
        </tr>
      </thead>
      <tbody>
        {% for u in users %}
        <tr>
          <td>{{ u.id }}</td>
          <td>{{ u.username }}</td>
          <td class="timestamp">{{ u.email or '\u2014' }}</td>
          <td>{{ u.role or '\u2014' }}</td>
          <td><span class="badge {{ 'badge-done' if u.is_admin else 'badge-cancelled' }}">{{ _('yes') if u.is_admin else _('no') }}</span></td>
          <td class="timestamp">{{ u.created_at }}</td>
          <td class="actions">
            <a class="btn btn-sm btn-secondary" href="{{ url_for('admin_edit_user', user_id=u.id) }}">{{ _('Edit') }}</a>
            {% if u.id != current_user.id %}
            <form method="post" action="{{ url_for('admin_delete_user', user_id=u.id) }}"
                  onsubmit="return confirm('{{ _('Delete user %(name)s?', name=u.username) }}')">
              <button class="btn btn-sm btn-danger" type="submit">{{ _('Delete') }}</button>
            </form>
            {% else %}
            <span class="badge badge-in_progress">{{ _('you') }}</span>
            {% endif %}
          </td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
{% endblock %}
""")

w("edit_user.html", """{% extends "base.html" %}
{% block title %}{{ _('Edit User') }} \u2014 3D Print Log{% endblock %}

{% block content %}
    <div class="form-card" style="max-width: 560px;">
      <h2>{{ _('Edit User') }} \u2014 {{ user.username }}</h2>

      <form method="post" action="{{ url_for('admin_edit_user', user_id=user.id) }}">
        <div class="form-row">
          <div class="form-group">
            <label for="username">{{ _('Username') }} <span class="required">*</span></label>
            <input id="username" name="username" type="text" required value="{{ user.username }}">
          </div>
          <div class="form-group">
            <label for="email">{{ _('Email') }}</label>
            <input id="email" name="email" type="email" value="{{ user.email or '' }}" placeholder="user@example.com">
          </div>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label for="role">{{ _('Role') }}</label>
            <input id="role" name="role" type="text" value="{{ user.role or '' }}" list="role-list" placeholder="{{ _('e.g. operator, manager') }}">
            <datalist id="role-list">
              <option value="operator">
              <option value="manager">
              <option value="technician">
              <option value="admin">
            </datalist>
          </div>
          <div class="form-group">
            <label for="password">{{ _('New password') }}</label>
            <input id="password" name="password" type="password" minlength="4" placeholder="{{ _('Leave blank to keep current') }}">
          </div>
        </div>

        <div class="form-group">
          <label class="checkbox-label">
            <input type="checkbox" name="is_admin" {{ 'checked' if user.is_admin else '' }}> {{ _('Admin privileges') }}
          </label>
        </div>

        <div class="form-actions">
          <button class="btn btn-primary" type="submit">{{ _('Save changes') }}</button>
          <a class="btn btn-secondary" href="{{ url_for('admin_users') }}">{{ _('Cancel') }}</a>
        </div>
      </form>
    </div>
{% endblock %}
""")

w("smtp.html", """{% extends "base.html" %}
{% block title %}{{ _('SMTP / Email Settings') }} \u2014 3D Print Log{% endblock %}

{% block content %}
    <div class="form-card" style="max-width: 560px;">
      <h2>{{ _('SMTP / Email Settings') }}</h2>
      <p style="color: #6b7280; font-size: 13px; margin-bottom: 20px;">
        {{ _('Emails are sent to every user whose role is audit and who has an email address set. Notifications are triggered automatically when a new print arrives via the webhook.') }}
      </p>

      <form method="post" action="{{ url_for('admin_smtp_save') }}">
        <div class="form-row">
          <div class="form-group">
            <label for="smtp_host">{{ _('SMTP host') }}</label>
            <input id="smtp_host" name="smtp_host" type="text"
                   value="{{ config.smtp_host }}" placeholder="smtp.gmail.com">
          </div>
          <div class="form-group" style="max-width: 120px;">
            <label for="smtp_port">{{ _('Port') }}</label>
            <input id="smtp_port" name="smtp_port" type="number" min="1" max="65535"
                   value="{{ config.smtp_port or 587 }}" placeholder="587">
          </div>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label for="smtp_user">{{ _('Username / address') }}</label>
            <input id="smtp_user" name="smtp_user" type="email"
                   value="{{ config.smtp_user }}" placeholder="you@example.com">
          </div>
          <div class="form-group">
            <label for="smtp_pass">{{ _('Password') }} <span style="font-weight:400;color:#9ca3af;">({{ _('leave blank to keep current') }})</span></label>
            <input id="smtp_pass" name="smtp_pass" type="password"
                   value="" autocomplete="new-password" placeholder="\u2022\u2022\u2022\u2022\u2022\u2022\u2022\u2022">
          </div>
        </div>

        <div class="form-group">
          <label for="smtp_from">{{ _('From address') }} <span style="font-weight:400;color:#9ca3af;">({{ _('optional, defaults to username') }})</span></label>
          <input id="smtp_from" name="smtp_from" type="email"
                 value="{{ config.smtp_from }}" placeholder="3D Print Log <you@example.com>">
        </div>

        <div class="form-group" style="display:flex; align-items:center; gap:10px;">
          <input id="smtp_tls" name="smtp_tls" type="checkbox"
                 {% if config.smtp_tls != '0' %}checked{% endif %}
                 style="width:auto; margin:0;">
          <label for="smtp_tls" style="margin:0;">{{ _('Use STARTTLS (recommended for port 587)') }}</label>
        </div>

        <div class="form-actions">
          <button class="btn btn-primary" type="submit">{{ _('Save settings') }}</button>
        </div>
      </form>
    </div>

    <div class="form-card" style="max-width: 560px; margin-top: 24px;">
      <h3 style="margin-bottom: 8px;">{{ _('Send test email') }}</h3>
      <p style="color: #6b7280; font-size: 13px; margin-bottom: 16px;">
        {{ _('Sends a test message to your own account email') }}
        ({{ current_user.email or ('<em>' + _('no email set on your account') + '</em>') | safe }}).
        {{ _('Save settings above before testing.') }}
      </p>
      <form method="post" action="{{ url_for('admin_smtp_test') }}">
        <button class="btn btn-secondary" type="submit">{{ _('Send test email') }}</button>
      </form>
    </div>
{% endblock %}
""")

# api_key.html is written separately
print("All 15 templates written successfully.")
