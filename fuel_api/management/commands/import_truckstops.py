 
from django.core.management.base import BaseCommand
from fuel_api.models import Truckstop
from fuel_api.services.geocoding import geocode_address
import csv
import os
import time

class Command(BaseCommand):
    help = "Import truckstops from OPIS CSV and geocode them"

    def add_arguments(self, parser):
        parser.add_argument(
            "csv_path",
            nargs="?",
            default="/mnt/data/fuel-prices-for-be-assessment.csv",
            help="Path to the CSV file",
        )
        parser.add_argument(
            "--skip-geocode",
            action="store_true",
            help="Import without geocoding (lat/lon will be null)",
        )

    def handle(self, *args, **options):
        csv_path = options["csv_path"]
        skip_geocode = options["skip_geocode"]

        if not os.path.exists(csv_path):
            self.stderr.write(self.style.ERROR(f"CSV not found: {csv_path}"))
            return

        created = 0
        updated = 0

        with open(csv_path, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                opis_id = int(row["OPIS Truckstop ID"])
                name = row["Truckstop Name"].strip()
                address = row["Address"].strip()
                city = row["City"].strip()
                state = row["State"].strip()
                rack_id = int(row["Rack ID"])
                retail_price = float(row["Retail Price"])

                obj, is_created = Truckstop.objects.update_or_create(
                    opis_truckstop_id=opis_id,
                    defaults={
                        "name": name,
                        "address": address,
                        "city": city,
                        "state": state,
                        "rack_id": rack_id,
                        "retail_price": retail_price,
                    },
                )

                if skip_geocode:
                    if is_created:
                        created += 1
                    else:
                        updated += 1
                    continue

                if obj.latitude is None or obj.longitude is None:
                    full_addr = f"{address}, {city}, {state}, USA"
                    try:
                        lat, lon = geocode_address(full_addr)
                        obj.latitude = lat
                        obj.longitude = lon
                        obj.save()
                        time.sleep(1)  # be nice to Nominatim
                    except Exception as e:
                        self.stderr.write(
                            self.style.WARNING(
                                f"Geocode failed for {full_addr}: {e}"
                            )
                        )
                else:
                    self.stdout.write(
                        f"Skipping geocode for {obj.name} ({obj.latitude}, {obj.longitude})"
                    )

                if is_created:
                    created += 1
                else:
                    updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Import done. Created: {created}, Updated: {updated}"
            )
        )
