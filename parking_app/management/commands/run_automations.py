from django.core.management.base import BaseCommand
from parking_app.automations import run_system_automations


class Command(BaseCommand):
    help = 'Executes ParkEase Smart Operational Automations (No-Show releases, overstay monitoring, slot self-healing)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--grace',
            type=int,
            default=20,
            help='Grace period minutes before cancelling no-show bookings (default: 20)',
        )

    def handle(self, *args, **options):
        grace = options['grace']
        self.stdout.write(self.style.NOTICE(f"Initiating ParkEase Smart Automations (grace: {grace} mins)..."))
        result = run_system_automations(no_show_grace_minutes=grace)
        
        summary = result['summary']
        self.stdout.write(self.style.SUCCESS(
            f"Automations Completed: {summary['no_shows_released']} no-shows released, "
            f"{summary['overstays_flagged']} overstays flagged, "
            f"{summary['slots_recovered']} slots self-healed."
        ))
        for log in result['audit_logs']:
            self.stdout.write(f" - [{log['timestamp']}] {log['message']}")
