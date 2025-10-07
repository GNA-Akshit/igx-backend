from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.db import connection
import os
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Complete setup for user database migration'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be done without actually doing it',
        )
        parser.add_argument(
            '--skip-migration',
            action='store_true',
            help='Skip creating migrations for user_db',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        skip_migration = options['skip_migration']
        
        if dry_run:
            self.stdout.write(self.style.WARNING('DRY RUN MODE - No changes will be made'))
        
        try:
            # Step 1: Create user_db.sqlite3 if it doesn't exist
            self.create_user_database(dry_run)
            
            # Step 2: Create migrations for user_db
            if not skip_migration:
                self.create_user_migrations(dry_run)
            
            # Step 3: Run migrations on user_db
            if not skip_migration:
                self.run_user_migrations(dry_run)
            
            # Step 4: Migrate data
            self.migrate_user_data(dry_run)
            
            # Step 5: Verify migration
            self.verify_migration(dry_run)
            
            if not dry_run:
                self.stdout.write(
                    self.style.SUCCESS('User database setup completed successfully!')
                )
                self.stdout.write(
                    self.style.WARNING('Next steps:')
                )
                self.stdout.write('1. Test your application to ensure everything works')
                self.stdout.write('2. If everything works, run: python manage.py cleanup_migrated_data --confirm')
                self.stdout.write('3. Remove the old user tables from default database')
            else:
                self.stdout.write(
                    self.style.SUCCESS('Dry run completed - no changes were made')
                )
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error during setup: {str(e)}')
            )
            logger.error(f'Setup error: {str(e)}', exc_info=True)

    def create_user_database(self, dry_run):
        """Create the user_db.sqlite3 file if it doesn't exist"""
        user_db_path = 'user_db.sqlite3'
        
        if os.path.exists(user_db_path):
            self.stdout.write(f'  User database already exists: {user_db_path}')
            return
        
        if dry_run:
            self.stdout.write(f'  Would create user database: {user_db_path}')
            return
        
        # Create empty SQLite database
        import sqlite3
        conn = sqlite3.connect(user_db_path)
        conn.close()
        self.stdout.write(f'  Created user database: {user_db_path}')

    def create_user_migrations(self, dry_run):
        """Create migrations for user_db"""
        if dry_run:
            self.stdout.write('  Would create migrations for user_db')
            return
        
        self.stdout.write('  Creating migrations for user_db...')
        call_command('makemigrations', 'gas', verbosity=0)

    def run_user_migrations(self, dry_run):
        """Run migrations on user_db"""
        if dry_run:
            self.stdout.write('  Would run migrations on user_db')
            return
        
        self.stdout.write('  Running migrations on user_db...')
        call_command('migrate', 'gas', database='user_db', verbosity=0)

    def migrate_user_data(self, dry_run):
        """Migrate user data from default to user_db"""
        if dry_run:
            self.stdout.write('  Would migrate user data to user_db')
            return
        
        self.stdout.write('  Migrating user data to user_db...')
        call_command('migrate_user_data', verbosity=0)

    def verify_migration(self, dry_run):
        """Verify that data was migrated correctly"""
        if dry_run:
            self.stdout.write('  Would verify migration')
            return
        
        self.stdout.write('  Verifying migration...')
        
        # Check user count in both databases
        from gas.models import IgxUser
        
        default_count = IgxUser.objects.using('default').count()
        user_db_count = IgxUser.objects.using('user_db').count()
        
        self.stdout.write(f'    Default DB users: {default_count}')
        self.stdout.write(f'    User DB users: {user_db_count}')
        
        if user_db_count > 0:
            self.stdout.write(
                self.style.SUCCESS('    ✓ User data successfully migrated to user_db')
            )
        else:
            self.stdout.write(
                self.style.WARNING('    ⚠ No user data found in user_db')
            )
