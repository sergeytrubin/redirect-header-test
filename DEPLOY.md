# Deploy Redirect Header Test Server

## Option 1: Render.com (Recommended - Free)

### Step 1: Create GitHub Repo
```bash
cd /home/fireglass/development/test-redirect-server
git init
git add .
git commit -m "Initial commit"

# Create repo on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/redirect-header-test.git
git push -u origin main
```

### Step 2: Deploy on Render.com
1. Go to https://render.com and sign up (free)
2. Click **"New +"** → **"Web Service"**
3. Connect your GitHub repo
4. Settings:
   - **Name**: `redirect-header-test`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
5. Click **"Create Web Service"**
6. Wait ~2 minutes for deployment
7. Your URL will be: `https://redirect-header-test.onrender.com`

---

## Option 2: Railway.app (Free tier)

### Step 1: Install Railway CLI
```bash
npm install -g @railway/cli
railway login
```

### Step 2: Deploy
```bash
cd /home/fireglass/development/test-redirect-server
railway init
railway up
```

Your URL will be shown after deployment.

---

## Option 3: Heroku (Requires credit card for verification)

### Step 1: Install Heroku CLI
```bash
curl https://cli-assets.heroku.com/install.sh | sh
heroku login
```

### Step 2: Deploy
```bash
cd /home/fireglass/development/test-redirect-server
heroku create redirect-header-test
git push heroku main
```

Your URL: `https://redirect-header-test.herokuapp.com`

---

## Option 4: Fly.io (Free tier)

### Step 1: Install Fly CLI
```bash
curl -L https://fly.io/install.sh | sh
fly auth login
```

### Step 2: Create fly.toml
```bash
cat > fly.toml << 'EOF'
app = "redirect-header-test"
primary_region = "iad"

[build]
  builder = "paketobuildpacks/builder:base"

[http_service]
  internal_port = 8080
  force_https = true

[[services]]
  internal_port = 8080
  protocol = "tcp"

  [[services.ports]]
    port = 80
    handlers = ["http"]

  [[services.ports]]
    port = 443
    handlers = ["tls", "http"]
EOF
```

### Step 3: Deploy
```bash
fly launch
fly deploy
```

---

## Testing After Deployment

Once deployed, your server URL will be something like:
- Render: `https://redirect-header-test.onrender.com`
- Railway: `https://redirect-header-test.up.railway.app`
- Heroku: `https://redirect-header-test.herokuapp.com`

### Test URLs:
| URL | Purpose |
|-----|---------|
| `/` | Home page |
| `/login-popup` | **302 redirect** → `/passwordless-auth` |
| `/passwordless-auth` | Redirect target (shows received headers) |
| `/headers` | Direct request (no redirect) |
| `/logs` | JSON dump of all requests |
| `/api/last-request` | Just the last request (for scripts) |

### Configure RBI Policy

Add an isolation rule for your test server domain:
1. Go to isolation policy
2. Add rule: `redirect-header-test.onrender.com` → **Emulate**
3. Test by navigating to the `/login-popup` URL in RBI browser

### Verify Results

Compare:
1. **Request to `/login-popup`** headers
2. **Request to `/passwordless-auth`** headers (after 302 redirect)

If headers are different between these two requests, there's a fingerprint mismatch.

