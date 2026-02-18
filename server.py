#!/usr/bin/env python3
"""
Test server to verify HTTP headers on redirect scenarios.
Simulates Udemy's redirect flow: /login-popup -> 302 -> /passwordless-auth

Usage:
    python3 server.py [port]
    
Default port: 8888

Test URLs:
    http://<server>:8888/                    - Home page with test links
    http://<server>:8888/login-popup         - Returns 302 redirect to /passwordless-auth
    http://<server>:8888/passwordless-auth   - Final page, logs all headers
    http://<server>:8888/headers             - Just logs headers (no redirect)
    http://<server>:8888/logs                - View captured request logs
"""

import http.server
import json
import sys
from datetime import datetime
from urllib.parse import urlparse, parse_qs

# Store all request logs
request_logs = []

class RedirectTestHandler(http.server.BaseHTTPRequestHandler):
    
    def log_request_headers(self, path):
        """Log all request headers with timestamp"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'path': path,
            'method': self.command,
            'client_address': self.client_address[0],
            'headers': {}
        }
        
        # Capture all headers
        for header, value in self.headers.items():
            log_entry['headers'][header] = value
        
        request_logs.append(log_entry)
        
        # Print to console with highlighting
        print("\n" + "="*80)
        print(f"[{log_entry['timestamp']}] {self.command} {path}")
        print(f"Client: {self.client_address[0]}")
        print("-"*80)
        
        # Highlight important headers
        important_headers = [
            'User-Agent', 
            'sec-ch-ua', 
            'sec-ch-ua-mobile', 
            'sec-ch-ua-platform',
            'sec-ch-ua-arch',
            'sec-ch-ua-bitness',
            'sec-ch-ua-full-version',
            'sec-ch-ua-full-version-list',
            'sec-ch-ua-model',
            'sec-ch-ua-platform-version'
        ]
        
        print(">>> IMPORTANT HEADERS <<<")
        for h in important_headers:
            value = self.headers.get(h, '[NOT SENT]')
            status = "✓" if value != '[NOT SENT]' else "✗"
            print(f"  {status} {h}: {value}")
        
        print("\n>>> ALL HEADERS <<<")
        for header, value in sorted(self.headers.items()):
            print(f"  {header}: {value}")
        print("="*80 + "\n")
        
        return log_entry
    
    def do_GET(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path == '/':
            self.serve_home_page()
        elif path == '/login-popup':
            self.serve_redirect()
        elif path == '/passwordless-auth':
            self.serve_final_page()
        elif path == '/headers':
            self.serve_headers_only()
        elif path == '/logs':
            self.serve_logs()
        elif path == '/clear-logs':
            self.clear_logs()
        else:
            self.send_error(404, "Not Found")
    
    def serve_home_page(self):
        """Home page with test links"""
        self.log_request_headers('/')
        
        html = """<!DOCTYPE html>
<html>
<head>
    <title>Redirect Test Server</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
        .container { max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        h1 { color: #333; }
        .test-link { display: block; padding: 15px; margin: 10px 0; background: #007bff; color: white; text-decoration: none; border-radius: 4px; }
        .test-link:hover { background: #0056b3; }
        .description { color: #666; font-size: 14px; margin-top: 5px; }
        code { background: #e9ecef; padding: 2px 6px; border-radius: 3px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔍 Redirect Header Test Server</h1>
        <p>This server logs all incoming HTTP headers to verify what actually arrives after header manipulation.</p>
        
        <h2>Test Scenarios:</h2>
        
        <a href="/login-popup" class="test-link">
            1. Test Redirect Flow: /login-popup → 302 → /passwordless-auth
        </a>
        <p class="description">Simulates Udemy's login redirect. Check server console for headers on both requests.</p>
        
        <a href="/headers" class="test-link">
            2. Direct Request: /headers (no redirect)
        </a>
        <p class="description">Simple request to see headers without any redirect involved.</p>
        
        <a href="/logs" class="test-link">
            3. View All Captured Logs (JSON)
        </a>
        <p class="description">See all request logs in JSON format.</p>
        
        <a href="/clear-logs" class="test-link" style="background: #dc3545;">
            4. Clear All Logs
        </a>
        <p class="description">Reset the log storage.</p>
        
        <h2>Important Headers to Watch:</h2>
        <ul>
            <li><code>User-Agent</code> - Should match impersonation config</li>
            <li><code>sec-ch-ua</code> - Should be removed or match Chrome version</li>
            <li><code>sec-ch-ua-platform</code> - Should be removed (per your fix)</li>
            <li><code>sec-ch-ua-mobile</code> - Should be present</li>
        </ul>
    </div>
</body>
</html>"""
        
        self.send_response(200)
        self.send_header('Content-Type', 'text/html')
        self.send_header('Content-Length', len(html))
        self.end_headers()
        self.wfile.write(html.encode())
    
    def serve_redirect(self):
        """Simulate /login-popup returning 302 redirect"""
        log_entry = self.log_request_headers('/login-popup')
        
        print(">>> SENDING 302 REDIRECT to /passwordless-auth <<<")
        
        self.send_response(302)
        self.send_header('Location', '/passwordless-auth?redirected=true')
        self.send_header('Content-Length', 0)
        self.end_headers()
    
    def serve_final_page(self):
        """Simulate /passwordless-auth - the redirect target"""
        log_entry = self.log_request_headers('/passwordless-auth')
        
        # Check for inconsistencies
        ua = self.headers.get('User-Agent', '')
        sec_ch_ua = self.headers.get('sec-ch-ua', '')
        sec_ch_ua_platform = self.headers.get('sec-ch-ua-platform', '[NOT SENT]')
        
        warnings = []
        
        # Check User-Agent vs sec-ch-ua consistency
        if 'Chrome/124' in ua and '124' not in sec_ch_ua and sec_ch_ua:
            warnings.append(f"❌ MISMATCH: User-Agent has Chrome/124 but sec-ch-ua shows: {sec_ch_ua}")
        if 'Linux' in ua and sec_ch_ua_platform and 'Linux' not in sec_ch_ua_platform and sec_ch_ua_platform != '[NOT SENT]':
            warnings.append(f"❌ MISMATCH: User-Agent has Linux but sec-ch-ua-platform is: {sec_ch_ua_platform}")
        
        if not warnings:
            warnings.append("✅ Headers appear consistent!")
        
        html = f"""<!DOCTYPE html>
<html>
<head>
    <title>Passwordless Auth - Headers Received</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }}
        .container {{ max-width: 900px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; }}
        h1 {{ color: #28a745; }}
        .warning {{ background: #fff3cd; padding: 15px; border-radius: 4px; margin: 10px 0; }}
        .success {{ background: #d4edda; padding: 15px; border-radius: 4px; margin: 10px 0; }}
        .header-table {{ width: 100%; border-collapse: collapse; }}
        .header-table th, .header-table td {{ padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }}
        .header-table th {{ background: #f8f9fa; }}
        .important {{ background: #fff3cd; }}
        code {{ background: #e9ecef; padding: 2px 6px; border-radius: 3px; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📥 Headers Received at /passwordless-auth</h1>
        <p>This is the redirect target page. Below are the actual headers that arrived:</p>
        
        <h2>Analysis:</h2>
        {"".join(f'<div class="warning">{w}</div>' if '❌' in w else f'<div class="success">{w}</div>' for w in warnings)}
        
        <h2>Key Headers:</h2>
        <table class="header-table">
            <tr class="important"><th>User-Agent</th><td><code>{ua}</code></td></tr>
            <tr class="important"><th>sec-ch-ua</th><td><code>{sec_ch_ua or '[NOT SENT]'}</code></td></tr>
            <tr class="important"><th>sec-ch-ua-platform</th><td><code>{sec_ch_ua_platform}</code></td></tr>
            <tr class="important"><th>sec-ch-ua-mobile</th><td><code>{self.headers.get('sec-ch-ua-mobile', '[NOT SENT]')}</code></td></tr>
        </table>
        
        <h2>All Headers:</h2>
        <table class="header-table">
            <tr><th>Header</th><th>Value</th></tr>
            {"".join(f'<tr><td>{h}</td><td><code>{v}</code></td></tr>' for h, v in sorted(self.headers.items()))}
        </table>
        
        <p><a href="/">← Back to Home</a> | <a href="/logs">View All Logs</a></p>
    </div>
</body>
</html>"""
        
        self.send_response(200)
        self.send_header('Content-Type', 'text/html')
        self.send_header('Content-Length', len(html.encode()))
        self.end_headers()
        self.wfile.write(html.encode())
    
    def serve_headers_only(self):
        """Just log headers without redirect"""
        log_entry = self.log_request_headers('/headers')
        
        html = f"""<!DOCTYPE html>
<html>
<head><title>Headers Only</title></head>
<body>
    <h1>Headers Received (No Redirect)</h1>
    <pre>{json.dumps(log_entry, indent=2)}</pre>
    <p><a href="/">← Back</a></p>
</body>
</html>"""
        
        self.send_response(200)
        self.send_header('Content-Type', 'text/html')
        self.end_headers()
        self.wfile.write(html.encode())
    
    def serve_logs(self):
        """Return all captured logs as JSON"""
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(request_logs, indent=2).encode())
    
    def clear_logs(self):
        """Clear all logs"""
        global request_logs
        request_logs = []
        self.send_response(302)
        self.send_header('Location', '/')
        self.end_headers()

def run_server(port=8888):
    server_address = ('0.0.0.0', port)
    httpd = http.server.HTTPServer(server_address, RedirectTestHandler)
    print(f"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    🔍 REDIRECT HEADER TEST SERVER                            ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  Server running on port {port}                                                 ║
║                                                                              ║
║  Test URLs:                                                                  ║
║    http://<server>:{port}/              - Home page                            ║
║    http://<server>:{port}/login-popup   - 302 redirect (like Udemy)            ║
║    http://<server>:{port}/passwordless-auth - Redirect target                  ║
║    http://<server>:{port}/headers       - Direct request (no redirect)         ║
║    http://<server>:{port}/logs          - View all captured logs               ║
║                                                                              ║
║  Watch this console for incoming headers!                                    ║
╚══════════════════════════════════════════════════════════════════════════════╝
""")
    httpd.serve_forever()

if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8888
    run_server(port)

