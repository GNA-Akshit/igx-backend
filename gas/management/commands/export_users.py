from django.core.management.base import BaseCommand
import csv
import json
from datetime import datetime
from gas.models import IgxUser
import pandas as pd


class Command(BaseCommand):
    help = 'Export IgxUser data with email, full_name, company, designation, and phone to CSV and JSON files'

    def add_arguments(self, parser):
        parser.add_argument(
            '--format',
            type=str,
            choices=['csv', 'json', 'xlsx', 'all'],
            default='all',
            help='Export format: csv, json, xlsx, or all (default: all)'
        )
        parser.add_argument(
            '--output',
            type=str,
            help='Output filename (without extension). Default: igx_users_export_YYYYMMDD_HHMMSS'
        )
        parser.add_argument(
            '--active-only',
            action='store_true',
            help='Export only active users (not banned)'
        )

    def handle(self, *args, **options):
        # Generate output filename if not provided
        if not options['output']:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            base_filename = f'igx_users_export_{timestamp}'
        else:
            base_filename = options['output']

        # Get users based on filter
        if options['active_only']:
            users = IgxUser.objects.filter(isBanned=False)
            self.stdout.write(f'Exporting {users.count()} active users...')
        else:
            users = IgxUser.objects.all()
            self.stdout.write(f'Exporting {users.count()} users...')

        # Prepare data
        user_data = []
        for user in users:
            user_data.append({
                'email': user.email,
                'full_name': user.full_name or '',
                'company': user.company or '',
                'designation': user.designation or '',
                'phone': user.phone or '',
                'username': user.username or '',
                'date_joined': user.date_joined.isoformat() if user.date_joined else ''
            })

        # Export to CSV
        if options['format'] in ['csv', 'all']:
            csv_filename = f'{base_filename}.csv'
            self.export_to_csv(user_data, csv_filename)
            self.stdout.write(
                self.style.SUCCESS(f'Successfully exported user data to {csv_filename}')
            )

        # Export to JSON
        if options['format'] in ['json', 'all']:
            json_filename = f'{base_filename}.json'
            self.export_to_json(user_data, json_filename)
            self.stdout.write(
                self.style.SUCCESS(f'Successfully exported user data to {json_filename}')
            )

        # Export to XLSX
        if options['format'] in ['xlsx', 'all']:
            xlsx_filename = f'{base_filename}.xlsx'
            self.export_to_xlsx(user_data, xlsx_filename)
            self.stdout.write(
                self.style.SUCCESS(f'Successfully exported user data to {xlsx_filename}')
            )

        # Print summary
        self.stdout.write(
            self.style.SUCCESS(
                f'Export completed! Total users exported: {len(user_data)}'
            )
        )

    def export_to_csv(self, user_data, filename):
        """Export user data to CSV format"""
        if not user_data:
            return

        fieldnames = user_data[0].keys()
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(user_data)

    def export_to_json(self, user_data, filename):
        """Export user data to JSON format"""
        export_data = {
            'export_info': {
                'export_date': datetime.now().isoformat(),
                'total_users': len(user_data),
                'fields_exported': ['email', 'full_name', 'company', 'designation', 'phone']
            },
            'users': user_data
        }
        
        with open(filename, 'w', encoding='utf-8') as jsonfile:
            json.dump(export_data, jsonfile, indent=2, ensure_ascii=False)

    def export_to_xlsx(self, user_data, filename):
        """Export user data to XLSX format"""
        if not user_data:
            return

        # Create DataFrame from user data
        df = pd.DataFrame(user_data)
        
        # Create Excel writer with formatting options
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Write the main data
            df.to_excel(writer, sheet_name='Users', index=False)
            
            # Get the workbook and worksheet
            workbook = writer.book
            worksheet = writer.sheets['Users']
            
            # Auto-adjust column widths
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                
                adjusted_width = min(max_length + 2, 50)  # Cap at 50 characters
                worksheet.column_dimensions[column_letter].width = adjusted_width
            
            # Add a summary sheet
            summary_data = {
                'Export Information': [
                    'Export Date',
                    'Total Users Exported',
                                    'Fields Exported',
                'Format'
            ],
            'Value': [
                datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                len(user_data),
                'email, full_name, company, designation, phone, username, date_joined',
                'XLSX'
                ]
            }
            
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Export Summary', index=False)
            
            # Auto-adjust summary sheet column widths
            summary_worksheet = writer.sheets['Export Summary']
            for column in summary_worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                
                adjusted_width = min(max_length + 2, 50)
                summary_worksheet.column_dimensions[column_letter].width = adjusted_width 