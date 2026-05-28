from django.core.management.base import BaseCommand
from deteccao.services.fvl_service import FVLService


class Command(BaseCommand):
    help = 'Train the FVL classification model from database images'

    def handle(self, *args, **kwargs):
        self.stdout.write('Starting FVL model training...')
        
        fvl_service = FVLService()
        count = fvl_service.train_from_database()
        
        self.stdout.write(self.style.SUCCESS(f'Successfully trained model with {count} FVL types'))
