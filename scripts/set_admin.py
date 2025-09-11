import os
import sys
import django

def main():
	os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'appli_ads.settings')
	django.setup()
	from django.contrib.auth import get_user_model, authenticate
	User = get_user_model()
	# Accept optional args: username password
	username = sys.argv[1] if len(sys.argv) > 1 else 'admin'
	password = sys.argv[2] if len(sys.argv) > 2 else 'Admin@123'
	u, created = User.objects.get_or_create(username=username, defaults={'email': f'{username}@example.com'})
	u.set_password(password)
	u.is_staff = True
	u.is_superuser = True
	u.save()
	print('created=', created)
	print('username=', u.username)
	print('is_active=', u.is_active, 'is_staff=', u.is_staff, 'is_superuser=', u.is_superuser)
	print('auth_ok=', bool(authenticate(username=username, password=password)))

if __name__ == '__main__':
	main()
