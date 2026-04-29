# ChatGBT Investing - AI Investment Education Platform

An intelligent web application that helps users learn about investing through interactive AI conversations. Built with Django and PyTorch.

## Features

- **User Authentication**: Secure registration, login, and password reset
- **AI Chatbot**: Neural network trained on investment concepts
- **User Profiles**: Manage profile information and profile pictures
- **Responsive Design**: Works on desktop and mobile devices
- **Real-time Chat**: Ask questions about investing and get instant responses

## Tech Stack

- **Backend**: Django 4.2.4
- **AI/ML**: PyTorch 2.0.0
- **Database**: SQLite (development) / PostgreSQL (production)
- **Frontend**: HTML, CSS, JavaScript
- **Image Processing**: Pillow

## Prerequisites

- Python 3.8+
- pip (Python package manager)
- Virtual environment (recommended)

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/ChatGBT_INVESTING.git
cd ChatGBT_INVESTING/ChatGBT_INVESTING
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On Mac/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Environment Setup

Create a `.env` file in the project root:


### 5. Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create Superuser (Admin)

```bash
python manage.py createsuperuser
```

### 7. Collect Static Files

```bash
python manage.py collectstatic --noinput
```

### 8. Run Development Server

```bash
python manage.py runserver
```

Visit `http://localhost:8000` in your browser.

## Usage

### User Registration

1. Go to `/join/` or click "Sign Up"
2. Enter username, email, and password
3. Password must be at least 8 characters
4. Click "Create Account"

### Login

1. Go to `/login/` or click "Login"
2. Enter username and password
3. Click "Login"

### Chat with AI

1. Go to `/chat/` after logging in
2. Type your investment question
3. Get instant AI responses

### Edit Profile

1. Go to `/dashboard/` after logging in
2. Click "Edit Profile"
3. Upload a profile picture
4. Click "Save"

## API Endpoints

### Authentication
- `GET /` - Home page
- `POST /join/` - Register new user
- `POST /login/` - Login user
- `GET /logout/` - Logout user
- `POST /reset/` - Reset password

### Dashboard
- `GET /dashboard/` - User dashboard
- `POST /edit/` - Edit profile
- `POST /delete/` - Delete account

### Chat
- `GET /chat/` - Chat page
- `POST /chat/` - Send message to bot

## Deployment

### Deploy to Heroku

```bash
# Create Procfile
echo "web: gunicorn InvestChat.wsgi" > Procfile

# Create runtime.txt
echo "python-3.9.16" > runtime.txt

# Commit and push
git add .
git commit -m "Prepare for Heroku deployment"
git push heroku main
```

### Deploy to Render

1. Push code to GitHub
2. Go to https://render.com
3. Create new Web Service
4. Connect GitHub repository
5. Set environment variables
6. Deploy

## Configuration

### Settings.py Changes for Production

```python
DEBUG = False
ALLOWED_HOSTS = ['your-domain.com']
CSRF_TRUSTED_ORIGINS = ['https://your-domain.com']
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
```

## Logging

Logs are stored in `logs/` directory. Check for debugging information and error tracking.

## Testing

```bash
python manage.py test
```

## Troubleshooting

### Issue: "No module named 'torch'"
**Solution**: `pip install torch torchvision torchaudio`

### Issue: "ModuleNotFoundError: No module named 'Invest'"
**Solution**: Make sure you're in the correct directory: `ChatGBT_INVESTING/`

### Issue: Database migrations fail
**Solution**: 
```bash
python manage.py flush  # WARNING: Deletes data
python manage.py migrate
```

### Issue: Static files not loading
**Solution**: 
```bash
python manage.py collectstatic
```

## Security Considerations

- ? Password hashing using Django's built-in system
- ? CSRF protection on all forms
- ? SQL injection protection
- ? XSS protection
- ? Secure password reset via email
- ? User authentication required for sensitive operations

## Performance Optimization

- Model loaded once using singleton pattern (not on every request)
- Efficient database queries with select_related/prefetch_related
- Static file caching
- Database indexing on frequently queried fields

## Future Improvements

- [ ] Add two-factor authentication
- [ ] Implement chat history storage
- [ ] Add more investment topics
- [ ] Create admin dashboard for analytics
- [ ] Add email notifications
- [ ] Implement API rate limiting
- [ ] Add user feedback system

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Support

For issues and questions:
- GitHub Issues: [Link to issues]
- Email: your-email@example.com

## Authors

- **Your Name** - Initial work

## Acknowledgments

- Django community
- PyTorch team
- Investment education resources
- All contributors