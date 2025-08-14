# Admin User & Access Control Portal

A comprehensive Django-based admin portal for user management, access control, and system administration.

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- MySQL 8.0 or higher
- Redis (for email queue)

### Installation Steps

1. **Clone or download the project**
   ```bash
   # If using git
   git clone <repository-url>
   cd CORPORATE
   
   # Or simply extract the downloaded files
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up MySQL database**
   ```bash
   # Create a new MySQL database
   mysql -u root -p
   CREATE DATABASE admin_portal CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   CREATE USER 'admin_portal_user'@'localhost' IDENTIFIED BY 'your_password';
   GRANT ALL PRIVILEGES ON admin_portal.* TO 'admin_portal_user'@'localhost';
   FLUSH PRIVILEGES;
   EXIT;
   ```

5. **Configure environment variables**
   ```bash
   # Create a .env file in the project root
   cp .env.example .env
   
   # Edit .env file with your database credentials
   DATABASE_URL=mysql://admin_portal_user:your_password@localhost:3306/admin_portal
   SECRET_KEY=your-secret-key-here
   DEBUG=True
   ```

6. **Run database migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

7. **Create a superuser**
   ```bash
   python manage.py createsuperuser
   ```

8. **Collect static files**
   ```bash
   python manage.py collectstatic
   ```

9. **Start the development server**
   ```bash
   python manage.py runserver
   ```

10. **Access the application**
    - Main site: http://127.0.0.1:8000/
    - Admin panel: http://127.0.0.1:8000/admin/
    - User dashboard: http://127.0.0.1:8000/dashboard/

## 📁 Project Structure

```
CORPORATE/
├── admin_portal/          # Main Django project
├── accounts/              # User authentication & profiles
├── avatars/               # Avatar management
├── banned_ips/            # IP banning system
├── mass_email/            # Email messaging system
├── static/                # CSS, JS, images
├── templates/             # HTML templates
├── media/                 # User uploads
├── requirements.txt       # Python dependencies
├── manage.py             # Django management script
└── README.md             # This file
```

## 🔧 Features

### Public Authentication
- User registration with email verification
- Login with remember me functionality
- Password reset capabilities

### User Dashboard
- Profile management
- Avatar upload and selection
- Message center
- Password change

### Admin Dashboard
- User management (approve/reject, edit, delete)
- Avatar management (CRUD, defaults)
- IP banning system with wildcards
- Mass email system with file attachments

### Security Features
- Role-based access control
- IP banning with scope and action controls
- User impersonation for troubleshooting
- Secure file upload handling

## 🛠️ Configuration

### Database Settings
The application uses MySQL by default. Update `admin_portal/settings.py` if you need to use a different database.

### Email Configuration
Configure your email settings in `admin_portal/settings.py`:
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'your-smtp-server.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@domain.com'
EMAIL_HOST_PASSWORD = 'your-password'
```

### File Upload Settings
- Maximum file size: 5MB for avatars, 10MB for email attachments
- Supported formats: JPG, PNG, GIF for avatars; PDF, JPG, PNG for attachments

## 🚀 Production Deployment

1. **Set DEBUG=False in settings**
2. **Configure a production database**
3. **Set up a proper web server (nginx + gunicorn)**
4. **Configure static file serving**
5. **Set up SSL certificates**
6. **Configure Redis for email queue**

## 📞 Support

For issues or questions:
1. Check the Django documentation
2. Review the code comments
3. Check the admin panel for configuration options

## 🔒 Security Notes

- Change the default SECRET_KEY
- Use strong passwords for database and admin accounts
- Regularly update dependencies
- Monitor banned IP logs
- Backup database regularly 