# seed users 
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from core.models import ClientProfile
import random

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed users for BuildNest Pro application'
    
    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding users...')
        
        # Create admin users (2 admins)
        admins = [
            {'username': 'admin_master', 'password': 'Admin@123', 'email': 'admin.master@buildnest.com', 
             'first_name': 'Master', 'last_name': 'Admin'},
            {'username': 'admin_ops', 'password': 'Ops@123', 'email': 'admin.ops@buildnest.com',
             'first_name': 'Operations', 'last_name': 'Admin'},
        ]
        
        for admin_data in admins:
            if not User.objects.filter(username=admin_data['username']).exists():
                admin = User.objects.create_superuser(
                    username=admin_data['username'],
                    email=admin_data['email'],
                    password=admin_data['password'],
                    first_name=admin_data['first_name'],
                    last_name=admin_data['last_name'],
                    role='admin'
                )
                self.stdout.write(self.style.SUCCESS(f'Created admin: {admin.username}'))
            else:
                self.stdout.write(f'Admin {admin_data["username"]} already exists')
        
        # Create engineer users (4 engineers)
        engineer_names = [
            ('john', 'John', 'Smith', 'john.smith@buildnest.com'),
            ('sarah', 'Sarah', 'Johnson', 'sarah.johnson@buildnest.com'),
            ('mike', 'Mike', 'Williams', 'mike.williams@buildnest.com'),
            ('emily', 'Emily', 'Brown', 'emily.brown@buildnest.com'),
        ]
        
        for i, (username, first, last, email) in enumerate(engineer_names):
            if not User.objects.filter(username=username).exists():
                engineer = User.objects.create_user(
                    username=username,
                    email=email,
                    password='Engineer@123',
                    first_name=first,
                    last_name=last,
                    role='engineer',
                    phone=f'+1234567{890 + i}'
                )
                self.stdout.write(self.style.SUCCESS(f'Created engineer: {engineer.username}'))
            else:
                self.stdout.write(f'Engineer {username} already exists')
        
        # Create client users (50 clients)
        client_count = 0
        for i in range(1, 51):
            username = f'client{i:02d}'
            if not User.objects.filter(username=username).exists():
                client = User.objects.create_user(
                    username=username,
                    email=f'client{i:02d}@example.com',
                    password='Client@123',
                    first_name=f'Client',
                    last_name=f'{i:02d}',
                    role='client',
                    phone=f'+1987654{321 + i}',
                    address=f'{random.randint(1, 999)} Construction Street, Building City, ST {random.randint(10000, 99999)}'
                )
                
                # Create client profile
                ClientProfile.objects.create(
                    user=client,
                    company_name=f'BuildCorp {i:02d}',
                    company_registration=f'REG{random.randint(10000, 99999)}',
                    gst_number=f'{random.randint(10, 99)}ABCDE{random.randint(1000, 9999)}',
                    preferred_contact_method=random.choice(['email', 'phone', 'both'])
                )
                
                client_count += 1
                self.stdout.write(self.style.SUCCESS(f'Created client: {client.username}'))
            else:
                self.stdout.write(f'Client {username} already exists')
        
        self.stdout.write(self.style.SUCCESS(f'Seeding completed! Created {client_count} new clients.'))
        self.stdout.write(self.style.SUCCESS('Default credentials:'))
        self.stdout.write('  Admin Master: admin_master / Admin@123')
        self.stdout.write('  Admin Ops: admin_ops / Ops@123')
        self.stdout.write('  Engineers: john, sarah, mike, emily / Engineer@123')
        self.stdout.write('  Clients: client01 to client50 / Client@123')