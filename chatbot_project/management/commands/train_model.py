from django.core.management.base import BaseCommand
from chatbot_project.ml.trainer import train


class Command(BaseCommand):
    help = 'Train the chatbot intent classifier from jsonfile.json'

    def handle(self, *args, **options):
        self.stdout.write('Training chatbot model...')
        try:
            result = train()
            self.stdout.write(self.style.SUCCESS(
                f"\nModel trained successfully!"
                f"\n  Intents   : {result['num_intents']}"
                f"\n  Patterns  : {result['num_patterns']}"
                f"\n  CV Accuracy: {result['cv_accuracy']:.1%} ± {result['cv_std']:.1%}"
                f"\n  Saved to  : {result['model_path']}"
            ))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Training failed: {e}"))
            raise
