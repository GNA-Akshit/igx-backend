from django.core.management.base import BaseCommand
from django.db import transaction
from gas.models import (
    IgxUser, IgxSessionToken, IgxAccessType, IgxUnauthorizedRequestAttempt,
    IgxApiRequest, IgxOtp, ApiRequest, AccessType, UnauthorizedRequestAttempt,
    PasswordResetOTP, PasswordResetToken
)
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Clean up user-related data from default database after migration'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be deleted without actually doing it',
        )
        parser.add_argument(
            '--confirm',
            action='store_true',
            help='Confirm deletion of data from default database',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        confirm = options['confirm']
        
        if dry_run:
            self.stdout.write(self.style.WARNING('DRY RUN MODE - No data will be deleted'))
        elif not confirm:
            self.stdout.write(
                self.style.ERROR('This will permanently delete user data from the default database!')
            )
            self.stdout.write('Use --confirm flag to proceed with deletion')
            return
        
        # List of models to clean up (in reverse dependency order)
        user_models = [
            (PasswordResetToken, 'PasswordResetToken'),
            (PasswordResetOTP, 'PasswordResetOTP'),
            (UnauthorizedRequestAttempt, 'UnauthorizedRequestAttempt'),
            (ApiRequest, 'ApiRequest'),
            (IgxUnauthorizedRequestAttempt, 'IgxUnauthorizedRequestAttempt'),
            (IgxApiRequest, 'IgxApiRequest'),
            (IgxOtp, 'IgxOtp'),
            (IgxSessionToken, 'IgxSessionToken'),
            (AccessType, 'AccessType'),
            (IgxAccessType, 'IgxAccessType'),
            (IgxUser, 'IgxUser'),
        ]

        try:
            with transaction.atomic(using='default'):
                for model_class, model_name in user_models:
                    self.cleanup_model(model_class, model_name, dry_run)
                    
            if not dry_run:
                self.stdout.write(
                    self.style.SUCCESS('Successfully cleaned up user data from default database')
                )
            else:
                self.stdout.write(
                    self.style.SUCCESS('Dry run completed - no data was deleted')
                )
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error during cleanup: {str(e)}')
            )
            logger.error(f'Cleanup error: {str(e)}', exc_info=True)

    def cleanup_model(self, model_class, model_name, dry_run=False):
        """Clean up a specific model from the default database"""
        try:
            # Get all objects from the default database
            objects = model_class.objects.using('default').all()
            count = objects.count()
            
            if count == 0:
                self.stdout.write(f'  {model_name}: No data to clean up')
                return
                
            self.stdout.write(f'  {model_name}: Found {count} records to delete')
            
            if dry_run:
                self.stdout.write(f'    Would delete {count} records from default database')
                return
            
            # Delete all objects
            deleted_count, _ = objects.delete()
            self.stdout.write(f'    Deleted {deleted_count} records')
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error cleaning up {model_name}: {str(e)}')
            )
            logger.error(f'Error cleaning up {model_name}: {str(e)}', exc_info=True)
