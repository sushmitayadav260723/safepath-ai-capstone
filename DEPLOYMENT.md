# Production Deployment Guide

## Pre-Deployment Checklist

### Security
- [ ] Change SECRET_KEY to a secure random value
- [ ] Set DEBUG=False
- [ ] Configure ALLOWED_HOSTS with actual domain
- [ ] Enable HTTPS/SSL certificates
- [ ] Set SECURE_SSL_REDIRECT=True
- [ ] Configure CSRF_TRUSTED_ORIGINS
- [ ] Set secure cookie flags
- [ ] Enable HSTS headers
- [ ] Configure Content Security Policy
- [ ] Review CORS settings
- [ ] Rotate database credentials
- [ ] Use environment variables for all secrets

### Database
- [ ] Use PostgreSQL (not SQLite)
- [ ] Create database and user
- [ ] Configure connection pooling
- [ ] Enable automatic backups
- [ ] Run all migrations
- [ ] Verify database integrity
- [ ] Create database indexes

### Application
- [ ] Collect static files
- [ ] Verify all dependencies installed
- [ ] Run full test suite
- [ ] Check code quality
- [ ] Enable logging
- [ ] Configure error tracking (Sentry)
- [ ] Set up health checks

### Infrastructure
- [ ] Set up Redis for caching
- [ ] Configure load balancer
- [ ] Set up monitoring and alerts
- [ ] Configure logging aggregation
- [ ] Set up automated backups
- [ ] Configure firewall rules
- [ ] Set up HTTPS/SSL certificate renewal

## Deployment Steps

### 1. Server Setup

```bash
# Update system
sudo apt-get update
sudo apt-get upgrade -y

# Install dependencies
sudo apt-get install -y python3.9 python3-pip postgresql redis-server nginx
python3 -m pip install --upgrade pip
```

### 2. Application Deployment

```bash
# Create application directory
sudo mkdir -p /var/www/smart-navigation
cd /var/www/smart-navigation

# Clone or upload code
git clone <repository-url> .
# or
scp -r smart_navigation/ user@server:/var/www/

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn
```

### 3. Environment Configuration

```bash
# Create production .env file
cp .env.example .env
nano .env

# Set critical variables:
ENVIRONMENT=production
DEBUG=False
SECRET_KEY=<generate new secure key>
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DB_ENGINE=django.db.backends.postgresql
DB_NAME=smart_navigation
DB_USER=smart_nav_user
DB_PASSWORD=<secure password>
DB_HOST=localhost
DB_PORT=5432
REDIS_URL=redis://localhost:6379/1
```

### 4. Database Setup

```bash
# Create PostgreSQL database
sudo -u postgres psql

postgres=# CREATE DATABASE smart_navigation;
postgres=# CREATE USER smart_nav_user WITH PASSWORD '<secure password>';
postgres=# ALTER ROLE smart_nav_user SET client_encoding TO 'utf8';
postgres=# ALTER ROLE smart_nav_user SET default_transaction_isolation TO 'read committed';
postgres=# ALTER ROLE smart_nav_user SET default_transaction_deferrable TO on;
postgres=# ALTER ROLE smart_nav_user SET timezone TO 'UTC';
postgres=# GRANT ALL PRIVILEGES ON DATABASE smart_navigation TO smart_nav_user;
postgres=# \q

# Run migrations
python manage.py migrate --settings=smart_navigation.settings

# Create superuser
python manage.py createsuperuser --settings=smart_navigation.settings
```

### 5. Static Files

```bash
# Collect static files
python manage.py collectstatic --noinput --settings=smart_navigation.settings
```

### 6. Gunicorn Setup

Create `/etc/systemd/system/smart-navigation.service`:

```ini
[Unit]
Description=Smart Navigation Gunicorn Service
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/smart-navigation
Environment="PATH=/var/www/smart-navigation/venv/bin"
ExecStart=/var/www/smart-navigation/venv/bin/gunicorn \
    --workers 4 \
    --worker-class sync \
    --bind 127.0.0.1:8000 \
    --timeout 60 \
    --access-logfile /var/log/smart-navigation/access.log \
    --error-logfile /var/log/smart-navigation/error.log \
    smart_navigation.wsgi:application

[Install]
WantedBy=multi-user.target
```

Start service:
```bash
sudo systemctl start smart-navigation
sudo systemctl enable smart-navigation
```

### 7. Nginx Configuration

Create `/etc/nginx/sites-available/smart-navigation`:

```nginx
upstream smart_navigation {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    
    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;
    
    # SSL configuration
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    
    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains; preload" always;
    add_header X-Frame-Options "DENY" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    
    # Client body size limit
    client_max_body_size 10M;
    
    # Static files
    location /static/ {
        alias /var/www/smart-navigation/staticfiles/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
    
    # Media files
    location /media/ {
        alias /var/www/smart-navigation/media/;
        expires 7d;
    }
    
    # API and dynamic content
    location / {
        proxy_pass http://smart_navigation;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
    
    # Health check
    location /health/ {
        proxy_pass http://smart_navigation;
        access_log off;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/smart-navigation /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 8. SSL Certificate (Let's Encrypt)

```bash
sudo apt-get install -y certbot python3-certbot-nginx
sudo certbot certonly --nginx -d yourdomain.com -d www.yourdomain.com
```

### 9. Monitoring & Logging

Setup log rotation:

Create `/etc/logrotate.d/smart-navigation`:

```
/var/log/smart-navigation/*.log {
    daily
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
    sharedscripts
    postrotate
        systemctl reload smart-navigation > /dev/null 2>&1 || true
    endscript
}
```

### 10. Backup Strategy

Create `/usr/local/bin/backup-smart-navigation.sh`:

```bash
#!/bin/bash
BACKUP_DIR="/backups/smart-navigation"
DB_NAME="smart_navigation"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")

mkdir -p $BACKUP_DIR

# Backup database
pg_dump -U smart_nav_user $DB_NAME | gzip > $BACKUP_DIR/db_$TIMESTAMP.sql.gz

# Backup media files
tar -czf $BACKUP_DIR/media_$TIMESTAMP.tar.gz /var/www/smart-navigation/media/

# Keep only last 30 days
find $BACKUP_DIR -name "*.gz" -mtime +30 -delete

echo "Backup completed: $TIMESTAMP"
```

Make it executable and add to crontab:
```bash
chmod +x /usr/local/bin/backup-smart-navigation.sh
sudo crontab -e
# Add: 0 2 * * * /usr/local/bin/backup-smart-navigation.sh
```

## Post-Deployment

1. **Verify Deployment**
   ```bash
   curl -I https://yourdomain.com
   curl https://yourdomain.com/health/
   ```

2. **Check Logs**
   ```bash
   tail -f /var/log/smart-navigation/error.log
   tail -f /var/log/smart-navigation/access.log
   ```

3. **Monitor Service**
   ```bash
   systemctl status smart-navigation
   ```

4. **Test API**
   ```bash
   curl -X GET https://yourdomain.com/api/v1/floors/
   ```

## Troubleshooting

### 502 Bad Gateway
- Check Gunicorn status: `systemctl status smart-navigation`
- Check Gunicorn logs: `/var/log/smart-navigation/error.log`
- Verify database connection
- Check Nginx logs: `/var/log/nginx/error.log`

### Database Connection Issues
- Verify credentials in `.env`
- Check PostgreSQL is running: `sudo systemctl status postgresql`
- Verify user permissions
- Check network connectivity

### Static Files Not Loading
- Run `collectstatic`: `python manage.py collectstatic --noinput`
- Check Nginx configuration
- Verify file permissions on static directory

## Performance Optimization

1. **Database Optimization**
   - Enable query caching
   - Optimize indexes
   - Archive old logs
   - Monitor slow queries

2. **Application Optimization**
   - Enable gzip compression in Nginx
   - Configure caching headers
   - Use CDN for static files
   - Implement database connection pooling

3. **Infrastructure Optimization**
   - Use SSD for database
   - Configure appropriate worker processes
   - Monitor server resources
   - Set up autoscaling if needed

## Security Hardening

1. Disable unnecessary services
2. Configure firewall rules
3. Keep system packages updated
4. Set up fail2ban for brute force protection
5. Regular security audits
6. Enable HTTPS/TLS 1.2+
7. Configure DDoS protection

## Monitoring & Alerts

Setup monitoring for:
- Application errors
- Database performance
- CPU and memory usage
- Disk space
- Request latency
- API response codes

Recommended tools:
- Sentry for error tracking
- Datadog or New Relic for APM
- Prometheus + Grafana for metrics
- ELK stack for logs
