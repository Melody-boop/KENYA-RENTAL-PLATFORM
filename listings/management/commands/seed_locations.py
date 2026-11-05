from django.core.management.base import BaseCommand
from listings.models import County, Town, Neighborhood

class Command(BaseCommand):
    help = 'Seeds initial Kenyan Counties, Towns, and Neighborhoods'

    def handle(self, *args, **kwargs):
        self.stdout.write("Starting location seeding...")

        # Structure: County -> Towns -> Neighborhoods
        locations_data = {
            "Nairobi": {
                "Nairobi Central": ["Kilimani", "Westlands", "Kileleshwa", "Lavington", "CBD"],
                "Eastlands": ["Buruburu", "Donholm", "Pipeline", "Utawala", "Fedha", "Emberakasi"],
                "Nairobi South": ["Lang'ata", "Karen", "South B", "South C", "Madaraka"],
                "Nairobi North": ["Kasaran", "Ruaraka", "Roysambu", "Zimmer", "Kaharawa Sukari"]
            },
            "Kiambu": {
                "Ruiru": ["Kimbo", "Kahawa Sukari", "Githurai 45", "Kiruvi", "Bypass"],
                "Juja": ["Gachororo", "High Point", "Juja South", "Mirimaini"],
                "Thika": ["Section 9", "Makongeni", "Landless", "Nkurumah"],
                "Kikuyu": ["Gitaru", "Kidfarmaco", "Regeneration"],
                "Kiambu Town": ["Indian Bazaar", "Kirigiti", "Ndumberi"]
            },
            "Mombasa": {
                "Mombasa Island": ["Ganjoni", "Tudor", "Tononoka", "Kizingo"],
                "Nyali": ["Cinemax", "Links Road", "Nyali Beach"],
                "Bamburi": ["Kiembeni", "Mtwapa Border", "Utange"],
                "Likoni": ["Shelly Beach", "Mtongwe"]
            },
            "Nakuru": {
                "Nakuru Town": ["Milimani", "Section 58", "Free Area", "Kapeimbwo"],
                "Naivasha": ["CCK", "Kabati", "Mirera", "Karagita"]
            },
            "Kisumu": {
                "Kisumu Central": ["Milimani", "Tom Mboya", "Migosi", "Polyview"],
                "Mamboleo": ["Lolwe", "Riat", "Airport Area"]
            }
        }

        county_count = 0
        town_count = 0
        neighborhood_count = 0

        for county_name, towns in locations_data.items():
            county, created = County.objects.get_or_create(name=county_name)
            if created:
                county_count += 1

            for town_name, neighborhoods in towns.items():
                town, created = Town.objects.get_or_create(county=county, name=town_name)
                if created:
                    town_count += 1

                for n_name in neighborhoods:
                    _, n_created = Neighborhood.objects.get_or_create(town=town, name=n_name)
                    if n_created:
                        neighborhood_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully seeded database! Added {county_count} counties, "
                f"{town_count} towns, and {neighborhood_count} neighborhoods."
            )
        )