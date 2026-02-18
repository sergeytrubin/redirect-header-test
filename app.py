"""
Redirect Header Test Server for Cloud Deployment
Deploy to: Render.com, Railway.app, or Heroku

Tests HTTP headers on redirect scenarios to verify what actually arrives at the server.
"""

from flask import Flask, request, jsonify, redirect, render_template_string
from datetime import datetime
import os

app = Flask(__name__)

# Store request logs in memory
request_logs = []
MAX_LOGS = 100

def log_request(path):
    """Log all request headers"""
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'path': path,
        'method': request.method,
        'client_ip': request.remote_addr,
        'headers': dict(request.headers)
    }
    
    request_logs.append(log_entry)
    if len(request_logs) > MAX_LOGS:
        request_logs.pop(0)
    
    # Print to console for server logs
    print("\n" + "="*80)
    print(f"[{log_entry['timestamp']}] {request.method} {path}")
    print(f"Client: {request.remote_addr}")
    print("-"*40)
    
    important = ['User-Agent', 'Sec-Ch-Ua', 'Sec-Ch-Ua-Mobile', 'Sec-Ch-Ua-Platform',
                 'Sec-Ch-Ua-Arch', 'Sec-Ch-Ua-Bitness', 'Sec-Ch-Ua-Full-Version',
                 'Sec-Ch-Ua-Full-Version-List', 'Sec-Ch-Ua-Model', 'Sec-Ch-Ua-Platform-Version']
    
    for h in important:
        val = request.headers.get(h, '[NOT SENT]')
        print(f"  {'✓' if val != '[NOT SENT]' else '✗'} {h}: {val}")
    print("="*80)
    
    return log_entry

HOME_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>🔍 Redirect Header Test Server</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; 
               margin: 0; padding: 20px; background: #f0f2f5; }
        .container { max-width: 800px; margin: 0 auto; }
        .card { background: white; border-radius: 12px; padding: 24px; margin-bottom: 16px; 
                box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
        h1 { margin-top: 0; color: #1a1a1a; }
        .btn { display: block; padding: 16px 24px; margin: 8px 0; background: #0066ff; 
               color: white; text-decoration: none; border-radius: 8px; font-weight: 500;
               transition: background 0.2s; }
        .btn:hover { background: #0052cc; }
        .btn.red { background: #dc3545; }
        .btn.red:hover { background: #c82333; }
        .btn.green { background: #28a745; }
        code { background: #f1f3f4; padding: 2px 8px; border-radius: 4px; font-size: 14px; }
        .info { background: #e7f3ff; padding: 16px; border-radius: 8px; margin: 16px 0; }
        ul { padding-left: 20px; }
        li { margin: 8px 0; }
    </style>
</head>
<body>
    <div class="container">
        <div class="card">
            <h1>🔍 Redirect Header Test Server</h1>
            <p>This server logs HTTP headers to verify what actually arrives after browser/proxy header manipulation.</p>
            
            <div class="info">
                <strong>How to test:</strong>
                <ol>
                    <li>Click "Test Redirect Flow" below</li>
                    <li>Server will redirect you: <code>/login-popup</code> → 302 → <code>/passwordless-auth</code></li>
                    <li>Check the results page for actual received headers</li>
                    <li>View <a href="/logs">/logs</a> for JSON data</li>
                </ol>
            </div>
        </div>
        
        <div class="card">
            <h2>Test Scenarios</h2>
            <a href="/login-popup" class="btn">1. 🔄 Test Redirect Flow (like Udemy)</a>
            <a href="/headers" class="btn green">2. 📋 Direct Request (no redirect)</a>
            <a href="/logs" class="btn" style="background:#6c757d">3. 📊 View All Logs (JSON)</a>
            <a href="/clear" class="btn red">4. 🗑️ Clear Logs</a>
        </div>
        
        <div class="card">
            <h2>Headers to Watch</h2>
            <ul>
                <li><code>User-Agent</code> - Browser/version identification</li>
                <li><code>Sec-Ch-Ua</code> - Client Hints brand/version</li>
                <li><code>Sec-Ch-Ua-Platform</code> - OS platform (Linux/macOS/Windows)</li>
                <li><code>Sec-Ch-Ua-Mobile</code> - Mobile device flag</li>
            </ul>
            <p><strong>Goal:</strong> Headers should be consistent between original request and redirect-follow request.</p>
        </div>
    </div>
</body>
</html>
"""

RESULT_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>📥 Headers Received - {{ path }}</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; 
               margin: 0; padding: 20px; background: #f0f2f5; }
        .container { max-width: 900px; margin: 0 auto; }
        .card { background: white; border-radius: 12px; padding: 24px; margin-bottom: 16px; 
                box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
        h1 { margin-top: 0; }
        .success { background: #d4edda; color: #155724; padding: 12px 16px; border-radius: 8px; margin: 8px 0; }
        .warning { background: #fff3cd; color: #856404; padding: 12px 16px; border-radius: 8px; margin: 8px 0; }
        .error { background: #f8d7da; color: #721c24; padding: 12px 16px; border-radius: 8px; margin: 8px 0; }
        table { width: 100%; border-collapse: collapse; margin: 16px 0; }
        th, td { padding: 12px; text-align: left; border-bottom: 1px solid #e9ecef; }
        th { background: #f8f9fa; font-weight: 600; }
        .important { background: #fff9e6; }
        code { background: #f1f3f4; padding: 2px 8px; border-radius: 4px; font-size: 13px; 
               word-break: break-all; }
        .back-link { display: inline-block; margin-top: 16px; color: #0066ff; text-decoration: none; }
        .timestamp { color: #6c757d; font-size: 14px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="card">
            <h1>📥 Headers Received at <code>{{ path }}</code></h1>
            <p class="timestamp">Timestamp: {{ timestamp }}</p>
            {% if redirected %}
            <div class="warning">⚠️ This page was reached via 302 redirect from <code>/login-popup</code></div>
            {% endif %}
        </div>
        
        <div class="card">
            <h2>Analysis</h2>
            {% for msg in analysis %}
                {% if '✅' in msg %}
                <div class="success">{{ msg }}</div>
                {% elif '❌' in msg %}
                <div class="error">{{ msg }}</div>
                {% else %}
                <div class="warning">{{ msg }}</div>
                {% endif %}
            {% endfor %}
        </div>
        
        <div class="card">
            <h2>Key Headers</h2>
            <table>
                <tr class="important"><th>User-Agent</th><td><code>{{ headers.get('User-Agent', '[NOT SENT]') }}</code></td></tr>
                <tr class="important"><th>Sec-Ch-Ua</th><td><code>{{ headers.get('Sec-Ch-Ua', '[NOT SENT]') }}</code></td></tr>
                <tr class="important"><th>Sec-Ch-Ua-Platform</th><td><code>{{ headers.get('Sec-Ch-Ua-Platform', '[NOT SENT]') }}</code></td></tr>
                <tr class="important"><th>Sec-Ch-Ua-Mobile</th><td><code>{{ headers.get('Sec-Ch-Ua-Mobile', '[NOT SENT]') }}</code></td></tr>
                <tr><th>Sec-Ch-Ua-Arch</th><td><code>{{ headers.get('Sec-Ch-Ua-Arch', '[NOT SENT]') }}</code></td></tr>
                <tr><th>Sec-Ch-Ua-Bitness</th><td><code>{{ headers.get('Sec-Ch-Ua-Bitness', '[NOT SENT]') }}</code></td></tr>
                <tr><th>Sec-Ch-Ua-Full-Version</th><td><code>{{ headers.get('Sec-Ch-Ua-Full-Version', '[NOT SENT]') }}</code></td></tr>
                <tr><th>Sec-Ch-Ua-Model</th><td><code>{{ headers.get('Sec-Ch-Ua-Model', '[NOT SENT]') }}</code></td></tr>
            </table>
        </div>
        
        <div class="card">
            <h2>All Headers</h2>
            <table>
                <tr><th>Header</th><th>Value</th></tr>
                {% for key, value in headers.items() | sort %}
                <tr><td>{{ key }}</td><td><code>{{ value }}</code></td></tr>
                {% endfor %}
            </table>
        </div>
        
        <a href="/" class="back-link">← Back to Home</a>
        <a href="/logs" class="back-link" style="margin-left: 16px;">View All Logs →</a>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    log_request('/')
    return render_template_string(HOME_HTML)

@app.route('/login-popup')
def login_popup():
    """Simulate Udemy's /login-popup - returns 302 redirect"""
    log_request('/login-popup')
    return redirect('/passwordless-auth?redirected=true', code=302)

@app.route('/passwordless-auth')
def passwordless_auth():
    """Simulate Udemy's /passwordless-auth - the redirect target"""
    log_entry = log_request('/passwordless-auth')
    headers = dict(request.headers)
    
    # Analyze headers for issues
    analysis = []
    ua = headers.get('User-Agent', '')
    sec_ch_ua = headers.get('Sec-Ch-Ua', '')
    sec_ch_ua_platform = headers.get('Sec-Ch-Ua-Platform', '')
    
    # Check for Chrome version mismatch
    if 'Chrome/124' in ua:
        if sec_ch_ua and '124' not in sec_ch_ua:
            analysis.append(f"❌ MISMATCH: User-Agent has Chrome/124 but Sec-Ch-Ua shows different version")
        else:
            analysis.append("✅ Chrome version consistent in User-Agent and Sec-Ch-Ua")
    elif 'Chrome/143' in ua:
        if sec_ch_ua and '143' not in sec_ch_ua:
            analysis.append(f"❌ MISMATCH: User-Agent has Chrome/143 but Sec-Ch-Ua shows different version")
    
    # Check for platform mismatch
    if 'Linux' in ua:
        if sec_ch_ua_platform and 'Linux' not in sec_ch_ua_platform:
            analysis.append(f"❌ MISMATCH: User-Agent says Linux but Sec-Ch-Ua-Platform is: {sec_ch_ua_platform}")
        elif not sec_ch_ua_platform:
            analysis.append("✅ Sec-Ch-Ua-Platform not sent (expected if removed by proxy)")
        else:
            analysis.append("✅ Platform consistent (Linux)")
    elif 'Macintosh' in ua or 'Mac OS' in ua:
        if sec_ch_ua_platform and 'macOS' not in sec_ch_ua_platform:
            analysis.append(f"❌ MISMATCH: User-Agent says Mac but Sec-Ch-Ua-Platform is: {sec_ch_ua_platform}")
    
    if not analysis:
        analysis.append("ℹ️ Unable to determine consistency - check headers manually")
    
    redirected = request.args.get('redirected') == 'true'
    
    return render_template_string(RESULT_HTML, 
                                  path='/passwordless-auth',
                                  timestamp=log_entry['timestamp'],
                                  headers=headers,
                                  analysis=analysis,
                                  redirected=redirected)

@app.route('/headers')
def headers_only():
    """Direct request - no redirect"""
    log_entry = log_request('/headers')
    headers = dict(request.headers)
    
    analysis = ["ℹ️ This was a direct request (no redirect)"]
    
    return render_template_string(RESULT_HTML,
                                  path='/headers',
                                  timestamp=log_entry['timestamp'],
                                  headers=headers,
                                  analysis=analysis,
                                  redirected=False)

@app.route('/logs')
def get_logs():
    """Return all logs as JSON"""
    return jsonify(request_logs)

@app.route('/clear')
def clear_logs():
    """Clear all logs"""
    global request_logs
    request_logs = []
    return redirect('/')

@app.route('/api/last-request')
def last_request():
    """Get just the last request - useful for automated testing"""
    if request_logs:
        return jsonify(request_logs[-1])
    return jsonify({'error': 'No requests logged yet'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8888))
    app.run(host='0.0.0.0', port=port, debug=True)

