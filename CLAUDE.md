# Website - edwgeo.com

## Stack

- **Flask** app at `/root/website` on DigitalOcean droplet (entry point: `app:app`)
- **Gunicorn** — 4 workers on port 8000, managed by systemd
- **Nginx** — reverse proxy, SSL termination
- **Let's Encrypt** — SSL certs via Certbot

## Droplet Access

- IP: `143.110.236.40`
- Username: `root`
- SSH key: `~/.ssh/id_ed25519`

## Config Files (on droplet)

- `/etc/systemd/system/website.service` — systemd service
- `/etc/nginx/sites-enabled/` — Nginx site config
- `/etc/letsencrypt/live/edwgeo.com/` — SSL certs

## Deployment

Pushes to `master` auto-deploy via GitHub Actions (`.github/workflows/deploy.yml`):
1. SSHs into droplet using `appleboy/ssh-action`
2. Runs `git pull origin master`
3. Runs `systemctl restart website`

GitHub secrets required: `DROPLET_IP`, `SSH_PRIVATE_KEY`.

To deploy manually: push to `master` or SSH in and run `systemctl restart website`.
