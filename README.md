# Realtime Chat

Django Channels va WebSocket asosidagi real vaqt rejimida ishlaydigan chat ilovasi. Telegram Web uslubidagi qorong'i interfeys.

## Imkoniyatlar

- Umumiy chat, guruhlar va shaxsiy (direct) suhbatlar
- Real vaqtda xabar almashish (WebSocket)
- Rasm va video yuborish
- Foydalanuvchilarning online/offline holati
- Ro'yxatdan o'tish va tizimga kirish
- Zamonaviy dizayndagi admin panel

## Skrinshotlar

### Kirish sahifasi
![Kirish sahifasi](docs/screenshots/login.png)

### Asosiy sahifa
![Asosiy sahifa](docs/screenshots/home.png)

## Texnologiyalar

- Python 3.12, Django 6.1
- Django Channels 4 + Daphne (ASGI)
- Redis (channel layer)
- SQLite

## O'rnatish

```bash
git clone https://github.com/umurzakovjavokhir/realtime_chat.git
cd realtime_chat

python -m venv .venv
.venv\Scripts\activate        # Linux/macOS: source .venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
```

Redis `127.0.0.1:6379` manzilida ishlab turishi kerak (masalan, Docker orqali):

```bash
docker run -d -p 6379:6379 redis
```

## Ishga tushirish

```bash
python manage.py runserver
```

- Ilova: http://127.0.0.1:8000/
- Kirish: http://127.0.0.1:8000/users/login/
- Admin panel: http://127.0.0.1:8000/admin/
