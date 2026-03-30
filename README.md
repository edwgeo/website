# Deploying a Flask Website with Gunicorn, Nginx, and HTTPS on Ubuntu

This guide walks through the full process of deploying a Flask web application using **Gunicorn**, **Nginx**, and **Let's Encrypt** on a **DigitalOcean Ubuntu droplet**. It also covers SSH setup, HTTPS configuration, and proper production practices.

---

### 1️⃣ Prerequisites

- A Flask web app
- A domain name (e.g., `yourdomain.com`)
- A DigitalOcean droplet (Ubuntu 22.04 or similar)
- SSH key pair set up on your local machine

---

### 📖 Glossary of Terms

**Gunicorn (WSGI Server)**  
Gunicorn is like the engine that runs your Python app. It:

- Talks directly to your Flask code
- Manages multiple worker processes to handle requests concurrently
- Is not optimized for handling raw internet traffic or SSL directly

**Nginx (Reverse Proxy)**  
Nginx sits in front of Gunicorn, acting like a traffic controller and security guard. It:

- Handles incoming HTTP/HTTPS traffic from clients
- Terminates SSL (manages HTTPS certificates)
- Serves static files quickly (CSS, images, JS)
- Forwards (proxies) requests to Gunicorn on a private port (e.g., 127.0.0.1:8000)

**Together:**  
Nginx handles the public-facing side (secure connections, static assets), while Gunicorn focuses on efficiently running your Flask application code.

**systemd** manages background services (daemons) on Linux. For Gunicorn, it keeps your app running in the background, restarts it if it crashes, and starts it automatically on server boot.

**systemctl** is the command-line tool you use to control the services referred to above (start, stop, restart, check status).

---

### 1.  Set Up Your DigitalOcean Droplet

- Create a droplet on [DigitalOcean](https://digitalocean.com) using Ubuntu.
- Add your public SSH key during setup.
- After it's live, [SSH](https://www.reddit.com/r/learnprogramming/comments/1enupy/explain_ssh_keys_and_validation_like_im_five/) in (brief explanation of ssh keys):

```bash
ssh root@<droplet-ip>
```

---

### 2.  Install Required Software

```bash
sudo apt update && sudo apt install python3-pip nginx git -y
pip3 install flask gunicorn
```

---

### 3. Upload Your Flask Project

Your project structure should look like:

```
website/
├── app.py
├── static/
│   ├── styles.css
│   └── img/
├── templates/
│   └── index.html
```

Upload using `scp`:

```bash
scp -r ./website root@<droplet-ip>:/root/
```

---

### 4. Test Your Flask App with Gunicorn

SSH into your server and run:

```bash
cd /root/website
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

Visit `http://<droplet-ip>:8000` to verify it works.

Stop it with `Ctrl+C` for now.

---

### 5. Set Up Nginx as a Reverse Proxy

Create a new config:

```bash
sudo nano /etc/nginx/sites-available/yourapp
```

Paste in:

```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable it:

```bash
sudo ln -s /etc/nginx/sites-available/yourapp /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
```

---

### 6. Point Your Domain to Your Server

In your domain registrar's DNS settings, add A records:

| Type | Name | Value           |
|------|------|------------------|
| A    | @    | `<your droplet IP>` |
| A    | www  | `<your droplet IP>` |

Wait 5–30 minutes for DNS propagation.

---

### 7. Add HTTPS with Let's Encrypt 🔒

Install Certbot:

```bash
sudo apt install certbot python3-certbot-nginx -y
```

Request and install a certificate:

```bash
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

Certbot will auto-configure Nginx for HTTPS.

Test auto-renewal:

```bash
sudo certbot renew --dry-run
```

---

### 8. Run Gunicorn with systemd

Create a service file:

```bash
sudo nano /etc/systemd/system/yourapp.service
```

```ini
[Unit]
Description=Gunicorn for Flask app
After=network.target

[Service]
User=root
Group=www-data
WorkingDirectory=/root/website
ExecStart=/usr/local/bin/gunicorn -w 4 -b 127.0.0.1:8000 app:app
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl daemon-reload
sudo systemctl start yourapp
sudo systemctl enable yourapp
```

Check status:

```bash
sudo systemctl status yourapp
```

---

### 9. Initialize Git on the Droplet

Instead of using `scp` to copy files each time, set up Git so the droplet can pull directly from GitHub.

1. Initialize the repo on the droplet:

```bash
cd /root/website
git init
git remote add origin git@github.com:yourusername/yourrepo.git
```

2. Generate an SSH key on the droplet for GitHub access:

```bash
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519 -N '' -C 'droplet-deploy'
cat ~/.ssh/id_ed25519.pub
```

3. Copy the public key and add it as a **Deploy key** on your GitHub repo (Settings > Deploy keys). Write access is not needed.

4. Pull the repo:

```bash
git fetch origin
git branch -M master
git reset --hard origin/master
```

---

### 10. Auto-Deploy with GitHub Actions

Set up a GitHub Actions workflow so every push to `master` automatically deploys to the droplet.

1. Add these **secrets** to your GitHub repo (Settings > Secrets and variables > Actions):
   - `DROPLET_IP` — your droplet's IP address
   - `SSH_PRIVATE_KEY` — the full contents of your **local** `~/.ssh/id_ed25519` private key (including the `BEGIN` and `END` lines)

2. Create `.github/workflows/deploy.yml` in your repo:

```yaml
name: Deploy to Droplet

on:
  push:
    branches:
      - master

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - name: Deploy via SSH
        uses: appleboy/ssh-action@v1
        with:
          host: ${{ secrets.DROPLET_IP }}
          username: root
          key: ${{ secrets.SSH_PRIVATE_KEY }}
          script: |
            cd /root/website
            git pull origin master
            systemctl restart website
```

Now every push to `master` will SSH into the droplet, pull the latest code, and restart the app.

---

### ✅ Recap

You now have:
- A production Flask app served with Gunicorn (Python WSGI server)
- Nginx as a reverse proxy handling HTTPS and static assets
- Auto-start on reboot via systemd
- Automatic deployments via GitHub Actions on every push to `master`

You're fully deployed, encrypted, and production-grade 💪
```

