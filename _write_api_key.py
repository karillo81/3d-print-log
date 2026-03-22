import os
b = r"c:\Users\Admin\Documents\3d-provozni-kniha\templates"

# api_key.html — split around the {% raw %}...{% endraw %} blocks
# to avoid Python string issues, we build it in parts

part1 = """{% extends "base.html" %}
{% block title %}{{ _('API Key') }} \u2014 3D Print Log{% endblock %}

{% block content %}
    <div class="form-card" style="max-width: 660px;">
      <h2>{{ _('Webhook API Key') }}</h2>
      <p style="color: #6b7280; font-size: 13px; margin-bottom: 16px;">
        {{ _('Use this key to authenticate Moonraker webhook requests. Pass it as X-Api-Key header or ?apikey= query parameter.') }}
      </p>

      <div class="api-key-box">
        <code id="api-key">{{ api_key }}</code>
        <button class="btn btn-sm btn-secondary" onclick="navigator.clipboard.writeText(document.getElementById('api-key').textContent)">{{ _('Copy') }}</button>
      </div>

      <p style="color: #6b7280; font-size: 13px; margin: 18px 0 6px;">
        <strong>{{ _('Moonraker config \u2014 simple (filename only):') }}</strong>
      </p>
      <pre class="code-block">[notifier print_log]
url: json://YOUR_IP:5000/api/webhook?apikey={{ api_key }}
events: started
body: """

raw1 = "{% raw %}{{file_name}}{% endraw %}"

part2 = """
title: Mingda1000</pre>

      <p style="color: #6b7280; font-size: 13px; margin: 14px 0 6px;">
        <strong>{{ _('Moonraker config \u2014 rich (filename + estimated time, filament, material):') }}</strong>
      </p>
      <pre class="code-block">[notifier print_log_rich]
url: json://YOUR_IP:5000/api/webhook?apikey={{ api_key }}
events: started
"""

raw2 = '{% raw %}body: {"file": "{{file_name}}", "estimated_time": {{estimated_time|int}}, "filament_total": {{filament_total|round(2)}}, "filament_type": "{{filament_type}}"}{% endraw %}'

part3 = """
title: Mingda1000</pre>

      <p style="color: #6b7280; font-size: 12px; margin-top: 8px;">
        The <code>title</code> value is used as the printer name for auto-registration.
        Each printer should have a unique title. The rich body sends a JSON string in the
        <code>message</code> field, which the webhook parses automatically.
      </p>

      <p style="color: #6b7280; font-size: 13px; margin: 18px 0 6px;">
        <strong>{{ _('Postman test \u2014 POST with all fields:') }}</strong>
      </p>
      <pre class="code-block">POST  http://YOUR_IP:5000/api/webhook?apikey={{ api_key }}
Content-Type: application/json

{
  "title": "Mingda1000",
  "message": "bracket_v3.gcode",
  "estimated_time": 5400,
  "filament_total": 28000,
  "filament_type": "PLA"
}</pre>
      <p style="color: #6b7280; font-size: 12px; margin-top: 8px;">
        <code>estimated_time</code> \u2014 seconds &nbsp;|&nbsp;
        <code>filament_total</code> \u2014 millimetres of filament (auto-converted to grams)
      </p>

      <form method="post" action="{{ url_for('admin_regenerate_key') }}"
            onsubmit="return confirm('{{ _('Regenerate API key? The old key will stop working immediately.') }}')"
            style="margin-top: 18px;">
        <button class="btn btn-danger" type="submit">{{ _('Regenerate key') }}</button>
      </form>
    </div>
{% endblock %}
"""

content = part1 + raw1 + part2 + raw2 + part3

with open(os.path.join(b, "api_key.html"), "w", encoding="utf-8") as f:
    f.write(content)

print("api_key.html written successfully.")
