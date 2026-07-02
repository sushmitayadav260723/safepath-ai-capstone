# Smart Navigation - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Install Dependencies (1 min)

```bash
pip install -r requirements.txt
```

### Step 2: Configure Environment (1 min)

```bash
cp .env.example .env
# The .env file is already configured for development
# No changes needed for local development
```

### Step 3: Setup Database (2 min)

```bash
python manage.py migrate
python manage.py createsuperuser
```

### Step 4: Run Server (1 min)

```bash
python manage.py runserver
```

**Done!** 🎉 Your app is now running at `http://localhost:8000`

---

## 📍 What's Available

### Admin Panel
- **URL:** `http://localhost:8000/admin/`
- **Login:** Use your superuser credentials

### API Endpoints
- **Base URL:** `http://localhost:8000/api/v1/`
- **Documentation:** See `API_DOCUMENTATION.md`

### Common Tasks

```bash
# Run tests
pytest

# Format code
black navigator/

# Check code quality
flake8 navigator/

# Run all checks
make quality
```

---

## 🐳 Or Use Docker (Even Faster)

```bash
# Start everything
docker-compose up -d

# Run migrations
docker-compose exec web python manage.py migrate

# Create admin user
docker-compose exec web python manage.py createsuperuser

# View logs
docker-compose logs -f web
```

Done! Access at `http://localhost`

---

## 📚 Next: Read the Full Documentation

1. **README.md** - Full project guide
2. **API_DOCUMENTATION.md** - API reference
3. **DEPLOYMENT.md** - Production setup
4. **CONTRIBUTING.md** - How to contribute

---

## 🆘 Troubleshooting

### Port Already in Use

```bash
python manage.py runserver 8001
```

### Database Error

```bash
# Delete and recreate database
rm db.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

### Permission Issues

```bash
# On Linux/Mac
chmod +x manage.py
```

---

## ✨ Key Features Ready to Use

- ✅ Django Admin Interface
- ✅ REST API with JWT auth
- ✅ Database with fixtures
- ✅ Comprehensive testing
- ✅ Logging system
- ✅ Docker setup
- ✅ API documentation

---

## 📞 Need Help?

- Check **README.md** for detailed setup
- See **DEPLOYMENT.md** for production questions
- Read **API_DOCUMENTATION.md** for API usage
- View **CONTRIBUTING.md** for development

---

**Start developing now! 🚀**
