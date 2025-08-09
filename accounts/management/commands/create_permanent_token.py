from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import AccessToken
import datetime

class Command(BaseCommand):
    help = 'Generate a long-lived token for a superuser'

    def add_arguments(self, parser):
        parser.add_argument('email', type=str)

    def handle(self, *args, **kwargs):
        email = kwargs['email']
        User = get_user_model()

        try:
            user = User.objects.get(email=email)
            if not user.is_superuser:
                self.stdout.write(self.style.ERROR('User is not a superuser'))
                return

            token = AccessToken.for_user(user)
            token.set_exp(lifetime=datetime.timedelta(days=9999))  # practically forever

            self.stdout.write(self.style.SUCCESS(f'Permanent token for {email}:'))
            self.stdout.write(str(token))

        except User.DoesNotExist:
            self.stdout.write(self.style.ERROR('User does not exist'))
