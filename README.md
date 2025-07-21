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

### 9. Deploy Updates

To deploy code changes:

```bash
scp -r ./website root@<droplet-ip>:/root/
sudo systemctl restart yourapp
```

To confirm:
```bash
sudo systemctl status yourapp
```

---

### ✅ Recap

You now have:
- A production Flask app served with Gunicorn (Python WSGI server)
- Nginx as a reverse proxy handling HTTPS and static assets
- Auto-start on reboot via systemd
- A clean deployment flow via `scp`

You're fully deployed, encrypted, and production-grade 💪
```

