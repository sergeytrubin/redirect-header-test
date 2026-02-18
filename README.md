# Redirect Header Test Server

This server helps verify what HTTP headers actually arrive at the server after CEF's header manipulation.

## Quick Start

### Step 1: Deploy the Server

**Option A: Run on your test tenant (recommended)**

```bash
# SSH to your test tenant
ssh fireglass@internal-sergeytr-udemy2-1-me-west1

# Create directory and copy the script
mkdir -p /tmp/header-test
cd /tmp/header-test

# Create the server script (copy server.py content)
cat > server.py << 'EOF'
# Paste the entire server.py content here
EOF

# Run the server
python3 server.py 8888
```

**Option B: Run in Docker**

```bash
# On the test tenant
docker run -it --rm -p 8888:8888 -v $(pwd):/app python:3.9-slim python3 /app/server.py
```

### Step 2: Configure Isolation Policy

Add a rule to isolate traffic to your test server:

1. Go to the isolation policy configuration
2. Add a rule for `internal-sergeytr-udemy2-1-me-west1:8888` → **Emulate**
3. Or use the server's IP address

### Step 3: Test the Redirect Flow

1. Open the RBI browser
2. Navigate to: `http://<server-ip>:8888/login-popup`
3. Watch the server console output

The server will log:
- **Request 1**: `/login-popup` - Headers before redirect
- **Request 2**: `/passwordless-auth` - Headers after redirect (the critical one!)

### Step 4: Analyze Results

Compare the headers in:
- **Request 1** vs **Request 2** - Are they consistent?
- **Server logs** vs **HAR capture** - Do they match?

If HAR shows different headers than what the server receives, then HAR captures headers **before** manipulation.

## Expected Results

### If fix is working correctly:

```
/login-popup:
  User-Agent: Mozilla/5.0 (X11; Linux x86_64) ... Chrome/124.0.0.0
  sec-ch-ua: "Chromium";v="124" (or not sent)
  sec-ch-ua-platform: [NOT SENT] (removed by fix)

/passwordless-auth (redirect target):
  User-Agent: Mozilla/5.0 (X11; Linux x86_64) ... Chrome/124.0.0.0
  sec-ch-ua: "Chromium";v="124"
  sec-ch-ua-platform: "Linux" (or not sent)
```

### If there's still a problem:

```
/login-popup:
  User-Agent: Mozilla/5.0 (X11; Linux x86_64) ... Chrome/124.0.0.0
  sec-ch-ua: "Chromium";v="143" ← WRONG!
  
/passwordless-auth:
  User-Agent: Mozilla/5.0 (X11; Linux x86_64) ... Chrome/124.0.0.0  
  sec-ch-ua: "Chromium";v="124" ← Different from above = MISMATCH!
```

## Test URLs

| URL | Purpose |
|-----|---------|
| `/` | Home page with links |
| `/login-popup` | Returns 302 redirect (simulates Udemy) |
| `/passwordless-auth` | Redirect target, shows all headers |
| `/headers` | Direct request, no redirect |
| `/logs` | JSON dump of all captured requests |
| `/clear-logs` | Reset captured logs |

## Troubleshooting

### Server not accessible from RBI?

1. Check firewall: `sudo ufw allow 8888`
2. Check if server is listening: `netstat -tlnp | grep 8888`
3. Try accessing from the tenant itself: `curl http://localhost:8888/`

### Need to test with HTTPS?

For HTTPS testing, you'll need certificates. Quick self-signed cert:

```bash
openssl req -x509 -newkey rsa:4096 -keyout key.pem -out cert.pem -days 365 -nodes
```

Then modify server.py to use ssl.wrap_socket().

