"""
CyberShield UZ — Telegram WebApp serveri.
Hisobotlarni grafik ko'rinishda ko'rsatadi. HTTPS kerak (Telegram talabi).
Ishga tushirish: WEBAPP_DATA_DIR=/path/to/data python webapp_server.py
"""
import os
from pathlib import Path

from flask import Flask, jsonify, render_template_string, request

from services.report_store import get_report, init_reports_db, list_reports

DATA_DIR = Path(os.getenv("WEBAPP_DATA_DIR", os.getenv("DATA_DIR", "./data")))
app = Flask(__name__)

init_reports_db(DATA_DIR)

# Ro'yxat sahifasi: filtr (Hammasi / APK / URL / Tuzoq) va jadval
WEBAPP_LIST_HTML = """
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <script src="https://telegram.org/js/telegram-web-app.js"></script>
  <title>CyberShield UZ — Hisobotlar</title>
  <style>
    body { font-family: -apple-system, sans-serif; padding: 12px; max-width: 640px; margin: 0 auto; }
    h1 { font-size: 1.2rem; margin-bottom: 12px; }
    .filters { margin-bottom: 12px; }
    .filters button { margin-right: 8px; margin-bottom: 6px; padding: 6px 12px; border-radius: 6px; border: 1px solid #ccc; background: #fff; cursor: pointer; }
    .filters button.active { background: #e0e0e0; font-weight: bold; }
    table { width: 100%; border-collapse: collapse; font-size: 0.9rem; }
    th, td { padding: 8px; text-align: left; border-bottom: 1px solid #eee; }
    th { background: #f5f5f5; }
    .summary { max-width: 200px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .link { color: #0066cc; text-decoration: none; }
    .link:active { opacity: 0.8; }
    #root.empty::after { content: 'Hisobotlar yo\\'q.'; display: block; padding: 16px; color: #666; }
  </style>
</head>
<body>
  <h1>Hisobotlar ro'yxati</h1>
  <div class="filters">
    <button type="button" data-type="" class="active">Hammasi</button>
    <button type="button" data-type="apk">APK</button>
    <button type="button" data-type="url">URL</button>
    <button type="button" data-type="trap">Tuzoq</button>
  </div>
  <div id="root">Yuklanmoqda…</div>
  <script>
    const baseUrl = window.location.pathname || '/webapp';
    function loadList(type) {
      const params = new URLSearchParams();
      params.set('limit', '50');
      if (type) params.set('type', type);
      fetch('/api/reports?' + params.toString()).then(r => r.json()).then(items => {
        const root = document.getElementById('root');
        if (!items || items.length === 0) {
          root.innerHTML = '';
          root.classList.add('empty');
          return;
        }
        root.classList.remove('empty');
        let html = '<table><thead><tr><th>Sana</th><th>Tip</th><th>Qisqacha</th><th></th></tr></thead><tbody>';
        const typeLabel = { apk: 'APK', url: 'URL', trap: 'Tuzoq' };
        items.forEach(row => {
          const d = (row.created_at || '').replace('T', ' ').substring(0, 19);
          const summary = (row.summary || '—').replace(/</g, '&lt;').replace(/"/g, '&quot;');
          const typeName = typeLabel[row.type] || row.type;
          const reportUrl = baseUrl + (baseUrl.indexOf('?') >= 0 ? '&' : '?') + 'report=' + row.id;
          html += '<tr><td>' + d + '</td><td>' + typeName + '</td><td class="summary" title="' + summary + '">' + summary + '</td><td><a class="link" href="' + reportUrl + '">Ko\\'rish</a></td></tr>';
        });
        html += '</tbody></table>';
        root.innerHTML = html;
      }).catch(e => { document.getElementById('root').innerHTML = '<p>Xato: ' + e.message + '</p>'; });
    }
    document.querySelectorAll('.filters button').forEach(btn => {
      btn.addEventListener('click', function() {
        document.querySelectorAll('.filters button').forEach(b => b.classList.remove('active'));
        this.classList.add('active');
        loadList(this.getAttribute('data-type') || '');
      });
    });
    loadList('');
    if (window.Telegram && window.Telegram.WebApp) window.Telegram.WebApp.ready();
  </script>
</body>
</html>
"""

# Bitta hisobot sahifasi: type ga qarab apk / url / trap render
WEBAPP_SINGLE_HTML = """
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <script src="https://telegram.org/js/telegram-web-app.js"></script>
  <title>CyberShield UZ — Hisobot</title>
  <style>
    body { font-family: -apple-system, sans-serif; padding: 12px; max-width: 600px; margin: 0 auto; }
    .card { background: #f5f5f5; border-radius: 8px; padding: 12px; margin: 8px 0; }
    .danger { color: #c00; }
    .section { margin: 12px 0; }
    code { background: #eee; padding: 2px 6px; border-radius: 4px; word-break: break-all; }
    ul { margin: 4px 0; padding-left: 20px; }
    .back { margin-bottom: 12px; }
    .back a { color: #0066cc; text-decoration: none; }
  </style>
</head>
<body>
  <div class="back"><a href="#" id="backLink">← Ro'yxatga</a></div>
  <div id="root">Yuklanmoqda…</div>
  <script>
    const reportId = new URLSearchParams(window.location.search).get('report');
    const listUrl = window.location.pathname + (window.location.pathname.indexOf('?') ? '' : '');
    document.getElementById('backLink').href = listUrl || '/webapp';
    if (!reportId) {
      document.getElementById('root').innerHTML = '<p>Hisobot ID topilmadi.</p>';
    } else {
      fetch('/api/report/' + reportId).then(r => r.json()).then(data => {
        if (data.error) {
          document.getElementById('root').innerHTML = '<p>' + data.error + '</p>';
          return;
        }
        const type = (data.type || '').toLowerCase();
        const d = data.data || {};
        function esc(s) { return (s ?? '').toString().replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
        let html = '';
        if (type === 'apk') {
          html += '<div class="card"><strong>Paket:</strong> <code>' + esc(d.package) + '</code></div>';
          if (d.dangerous_permissions && d.dangerous_permissions.length) {
            html += '<div class="card section"><span class="danger">Xavfli ruxsatnomalar</span><ul>';
            d.dangerous_permissions.forEach(p => { html += '<li>' + esc(p.split('.').pop()) + '</li>'; });
            html += '</ul></div>';
          }
          if (d.bot_tokens && d.bot_tokens.length)
            html += '<div class="card section"><strong>Bot token (masked):</strong> ' + d.bot_tokens.slice(0, 2).map(esc).join(', ') + '</div>';
          if (d.chat_ids && d.chat_ids.length)
            html += '<div class="card section"><strong>Chat ID lar:</strong> ' + d.chat_ids.slice(0, 5).map(esc).join(', ') + '</div>';
          if (d.urls && d.urls.length) {
            html += '<div class="card section"><strong>URL lar</strong><ul>';
            d.urls.slice(0, 10).forEach(u => { html += '<li><code>' + esc(u.substring(0, 80)) + '</code></li>'; });
            html += '</ul></div>';
          }
        } else if (type === 'url') {
          html += '<div class="card"><strong>URL:</strong> <code>' + esc(d.url || d.domain) + '</code></div>';
          if (d.domain) html += '<div class="card section"><strong>Domen:</strong> ' + esc(d.domain) + '</div>';
          if (d.whois_created) html += '<div class="card section"><strong>Whois (yaratilgan):</strong> ' + esc(d.whois_created) + '</div>';
          if (d.whois_registrar) html += '<div class="card section"><strong>Registrar:</strong> ' + esc(d.whois_registrar) + '</div>';
          if (d.whois_country) html += '<div class="card section"><strong>Mamlakat:</strong> ' + esc(d.whois_country) + '</div>';
          if (d.http_status) html += '<div class="card section"><strong>HTTP status:</strong> ' + esc(d.http_status) + '</div>';
          if (d.title) html += '<div class="card section"><strong>Sarlavha:</strong> ' + esc(d.title) + '</div>';
          if (d.similarity_ai) html += '<div class="card section"><strong>AI o\\'xshashlik:</strong> ' + esc(d.similarity_ai) + '</div>';
        } else if (type === 'trap') {
          html += '<div class="card"><strong>Trap ID:</strong> <code>' + esc(d.trap_id) + '</code></div>';
          html += '<div class="card section"><strong>IP:</strong> ' + esc(d.ip) + '</div>';
          if (d.geo) html += '<div class="card section"><strong>Geo:</strong> ' + esc(d.geo) + '</div>';
          if (d.user_agent) html += '<div class="card section"><strong>User-Agent:</strong> <code style="font-size:0.85em">' + esc(d.user_agent.substring(0, 120)) + '</code></div>';
        } else {
          html = '<div class="card">Noma\'lum hisobot turi: ' + esc(type) + '</div>';
        }
        document.getElementById('root').innerHTML = html || '<p>Ma\'lumot yo\'q.</p>';
      }).catch(e => { document.getElementById('root').innerHTML = '<p>Xato: ' + e.message + '</p>'; });
    }
    if (window.Telegram && window.Telegram.WebApp) window.Telegram.WebApp.ready();
  </script>
</body>
</html>
"""


@app.route("/webapp")
def webapp():
    report_id = request.args.get("report")
    if report_id:
        return render_template_string(WEBAPP_SINGLE_HTML)
    return render_template_string(WEBAPP_LIST_HTML)


@app.route("/api/reports")
def api_reports():
    limit = request.args.get("limit", "50", type=str)
    try:
        limit = min(int(limit), 100)
    except ValueError:
        limit = 50
    report_type = request.args.get("type", "").strip() or None
    if report_type and report_type not in ("apk", "url", "trap"):
        report_type = None
    items = list_reports(DATA_DIR, limit=limit, report_type=report_type)
    return jsonify(items)


@app.route("/api/report/<report_id>")
def api_report(report_id):
    r = get_report(DATA_DIR, report_id)
    if not r:
        return jsonify({"error": "Hisobot topilmadi"}), 404
    return jsonify(r)


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
