from django.core.management.base import BaseCommand

from core.dispatch import LIBS, dispatch


class Command(BaseCommand):
    help = "Enqueue generate_report(n) on a given library."

    def add_arguments(self, parser):
        parser.add_argument("lib", choices=LIBS)
        parser.add_argument("n", type=int)

    def handle(self, *args, **options):
        lib = options["lib"]
        n = options["n"]

        result = dispatch(lib, n)

        self.stdout.write(
            self.style.SUCCESS(f"Enqueued generate_report({n}) via {lib} -> {result}")
        )
