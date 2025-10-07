from django.core.management.base import BaseCommand
from django.db import transaction
from gas.models import (
    IgxUser, IgxSessionToken, IgxAccessType, IgxUnauthorizedRequestAttempt,
    IgxApiRequest, IgxOtp, ApiRequest, AccessType, UnauthorizedRequestAttempt,
    PasswordResetOTP, PasswordResetToken
)
from django.contrib.contenttypes.models import ContentType
from django.contrib.auth.models import Permission, Group
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Migrate user-related data from default database to user_db'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be migrated without actually doing it',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        
        if dry_run:
            self.stdout.write(self.style.WARNING('DRY RUN MODE - No data will be migrated'))
        
        # List of models to migrate
        user_models = [
            (IgxUser, 'IgxUser'),
            (IgxSessionToken, 'IgxSessionToken'),
            (IgxAccessType, 'IgxAccessType'),
            (IgxUnauthorizedRequestAttempt, 'IgxUnauthorizedRequestAttempt'),
            (IgxApiRequest, 'IgxApiRequest'),
            (IgxOtp, 'IgxOtp'),
            (ApiRequest, 'ApiRequest'),
            (AccessType, 'AccessType'),
            (UnauthorizedRequestAttempt, 'UnauthorizedRequestAttempt'),
            (PasswordResetOTP, 'PasswordResetOTP'),
            (PasswordResetToken, 'PasswordResetToken'),
        ]

        try:
            with transaction.atomic(using='user_db'):
                for model_class, model_name in user_models:
                    self.migrate_model(model_class, model_name, dry_run)
                    
            if not dry_run:
                self.stdout.write(
                    self.style.SUCCESS('Successfully migrated all user data to user_db')
                )
            else:
                self.stdout.write(
                    self.style.SUCCESS('Dry run completed - no data was migrated')
                )
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error during migration: {str(e)}')
            )
            logger.error(f'Migration error: {str(e)}', exc_info=True)

    def migrate_model(self, model_class, model_name, dry_run=False):
        """Migrate a specific model from default to user_db"""
        try:
            # Get all objects from the default database
            objects = model_class.objects.using('default').all()
            count = objects.count()
            
            if count == 0:
                self.stdout.write(f'  {model_name}: No data to migrate')
                return
                
            self.stdout.write(f'  {model_name}: Found {count} records')
            
            if dry_run:
                self.stdout.write(f'    Would migrate {count} records to user_db')
                return
            
            # Migrate each object
            migrated_count = 0
            for obj in objects:
                try:
                    # Save to user_db
                    obj.save(using='user_db')
                    migrated_count += 1
                except Exception as e:
                    self.stdout.write(
                        self.style.WARNING(f'    Failed to migrate {model_name} ID {obj.pk}: {str(e)}')
                    )
                    logger.warning(f'Failed to migrate {model_name} ID {obj.pk}: {str(e)}')
            
            self.stdout.write(f'    Migrated {migrated_count}/{count} records')
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error migrating {model_name}: {str(e)}')
            )
            logger.error(f'Error migrating {model_name}: {str(e)}', exc_info=True)
