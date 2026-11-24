from django.core.management.base import BaseCommand
from listings.models import County, Town, Neighborhood


class Command(BaseCommand):
    help = "Seeds all 47 Kenyan counties, major towns, and popular rental neighborhoods."

    def handle(self, *args, **options):
        # Complete hierarchical dataset of all 47 Kenyan Counties -> Towns -> Neighborhoods
        kenya_locations = {
            "Mombasa": {
                "Mombasa Island": ["CBD", "Tudor", "Ganjoni", "Buxton", "Kizingo", "Majengo"],
                "Nyali": ["Nyali Cinemax", "Bombolulu", "Kongowea", "Links Road", "Bamburi", "Shanzu"],
                "Likoni": ["Likoni Ferry", "Shelly Beach", "Timbwani", "Mtongwe"],
                "Changamwe": ["Changamwe", "Port Reitz", "Chaani", "Miritini"],
                "Kisauni": ["Kisauni", "Mtwapa Border", "Utange", "Mishomoroni"],
                "Jomvu": ["Mikindani", "Jomvu Kuu", "Bangladesh"],
            },
            "Kwale": {
                "Ukunda": ["Diani Beach", "Ukunda Town", "Kona Musa", "Mvindeni"],
                "Kwale Town": ["Kwale CBD", "Golini"],
                "Msambweni": ["Msambweni", "Lunga Lunga", "Shimoni"],
                "Kinango": ["Kinango Town", "Samburu"],
            },
            "Kilifi": {
                "Kilifi Town": ["Mnarani", "Kibaoni", "Kilifi CBD", "Bofa"],
                "Malindi": ["Malindi Town", "Casuarina", "Watamu", "Shella"],
                "Mtwapa": ["Mtwapa Town", "Shimo La Tewa", "Kikambala", "Kanamai"],
                "Mariakani": ["Mariakani Town", "Kaloleni"],
            },
            "Tana River": {
                "Hola": ["Hola Town", "Laza"],
                "Garsen": ["Garsen Town", "Minjila"],
                "Bura": ["Bura Irrigation Scheme", "Bura Town"],
            },
            "Lamu": {
                "Lamu Town": ["Lamu Island", "Shella", "Matondoni"],
                "Mpeketoni": ["Mpeketoni Town", "Hongwe"],
                "Hindi": ["Hindi Town", "Mokowe"],
            },
            "Taita-Taveta": {
                "Voi": ["Voi CBD", "Kaloleni", "Sikujua", "Mwakingali"],
                "Taveta": ["Taveta Town", "Chala"],
                "Wundanyi": ["Wundanyi Town", "Mwatate"],
            },
            "Garissa": {
                "Garissa Town": ["Garissa CBD", "Bulla Iftin", "Bulla Mzuri", "Galbet"],
                "Dadaab": ["Dadaab Town", "Hagadera"],
                "Masalani": ["Masalani Town"],
            },
            "Wajir": {
                "Wajir Town": ["Wajir CBD", "Jogoo", "Halane"],
                "Habaswein": ["Habaswein Town"],
                "Moyale Border / Buna": ["Buna Town", "Griftu"],
            },
            "Mandera": {
                "Mandera Town": ["Mandera CBD", "Bulla Mpya", "Bulla Jamhuria"],
                "Elwak": ["Elwak Town"],
                "Rhamu": ["Rhamu Town"],
            },
            "Marsabit": {
                "Marsabit Town": ["Marsabit CBD", "Manyatta Jillo", "Nagayo"],
                "Moyale": ["Moyale Town", "Butiye"],
                "Laisamis": ["Laisamis Town", "Loiyangalani"],
            },
            "Isiolo": {
                "Isiolo Town": ["Isiolo CBD", "Bulla Pesa", "Kambi Garba", "Wabera"],
                "Garbatulla": ["Garbatulla Town", "Kinna"],
                "Merti": ["Merti Town"],
            },
            "Meru": {
                "Meru Town": ["Meru CBD", "Makutano", "Milimani", "KEMU Area", "Gakoromone"],
                "Maua": ["Maua Town", "Kangeta"],
                "Nkubu": ["Nkubu Town", "Kanyakine"],
                "Timau": ["Timau Town", "Subuiga"],
            },
            "Tharaka-Nithi": {
                "Chuka": ["Chuka Town", "Ndagani (Chuka University)", "Kibugua"],
                "Chogoria": ["Chogoria Town", "Marima"],
                "Marimanti": ["Marimanti Town", "Kathwana"],
            },
            "Embu": {
                "Embu Town": ["Embu CBD", "Kangaru", "Blue Valley", "Dallas", "Kamiu"],
                "Runyenjes": ["Runyenjes Town", "Kanja"],
                "Siakago": ["Siakago Town", "Kiritiri"],
            },
            "Kitui": {
                "Kitui Town": ["Kitui CBD", "Kalundu", "Kwa Vonza (SEKU)", "Majengo"],
                "Mwingi": ["Mwingi Town", "Kwa Siku"],
                "Mutomo": ["Mutomo Town"],
            },
            "Machakos": {
                "Machakos Town": ["Machakos CBD", "Katoloni", "Eastleigh", "Miwani", "Mua"],
                "Athi River": ["Athi River Town", "Daystar Area", "Syokimau", "Katani", "Mlolongo"],
                "Kangundo": ["Kangundo Town", "Tala"],
                "Matuu": ["Matuu Town", "Kithimani"],
            },
            "Makueni": {
                "Wote": ["Wote Town", "Uniu", "Kwa Kathoka"],
                "Emali": ["Emali Town", "Sultan Hamud"],
                "Makindu": ["Makindu Town", "Kibwezi"],
                "Mtito Andei": ["Mtito Andei Town"],
            },
            "Nyandarua": {
                "Ol Kalou": ["Ol Kalou Town", "Rurii"],
                "Engineer": ["Engineer Town", "Njabini"],
                "Nyahururu Border / Ndaragwa": ["Ndaragwa", "Mairo Inya"],
            },
            "Nyeri": {
                "Nyeri Town": ["Nyeri CBD", "Ruring'u", "King'ong'o", "Skuta", "Kamakwa"],
                "Karatina": ["Karatina Town", "Kagochi"],
                "Othaya": ["Othaya Town"],
                "Naro Moru": ["Naro Moru Town", "Chaka", "Mweiga"],
            },
            "Kirinyaga": {
                "Kerugoya": ["Kerugoya Town", "Kutus", "Kagio"],
                "Sagana": ["Sagana Town", "Makutano"],
                "Wang'uru (Mwea)": ["Wang'uru Town", "Ngurubani"],
                "Baricho": ["Baricho Town"],
            },
            "Murang'a": {
                "Murang'a Town": ["Murang'a CBD", "Mukuyu", "Kiharu", "Mumbi"],
                "Kenol": ["Kenol Town", "Kabati", "Makuyu"],
                "Kangema": ["Kangema Town", "Kiria-ini"],
                "Kandara": ["Kandara Town", "Gaichanjiru"],
            },
            "Kiambu": {
                "Thika": ["Thika CBD", "Makongeni", "Section 9", "Landless", "Ngoingwa", "Witeithie", "Kiganjo", "Pilot"],
                "Ruiru": ["Ruiru Town", "Kahawa Sukari", "Kahawa Wendani", "Membley", "Kamakis", "Bypass", "Kimbo", "Githurai 45"],
                "Juja": ["Juja Town", "Gate A", "Gate B", "Gate C", "Highpoint", "Kalimoni", "Toll"],
                "Kiambu Town": ["Kiambu CBD", "Kirigiti", "Ndumberi", "Riabai", "Thindigua", "Ridgeways Border"],
                "Kikuyu": ["Kikuyu Town", "Kinoo", "Uthiru", "Regen", "Zambezi", "Ondiri"],
                "Ruaka": ["Ruaka Town", "Ndenderu", "Banana Hill", "Muchatha"],
                "Limuru": ["Limuru Town", "Tigoni", "Bibirioni"],
                "Githunguri": ["Githunguri Town", "Ikinu"],
                "Gatundu": ["Gatundu Town", "Kiganjo"],
            },
            "Turkana": {
                "Lodwar": ["Lodwar CBD", "Kanamkemer", "Nawoitorong"],
                "Kakuma": ["Kakuma Town", "Kalobeyei"],
                "Lokichoggio": ["Lokichoggio Town"],
            },
            "West Pokot": {
                "Kapenguria": ["Kapenguria Town", "Makutano", "Chepareria"],
                "Ortum": ["Ortum Town", "Sigor"],
            },
            "Samburu": {
                "Maralal": ["Maralal CBD", " Shabaa", "Loikas"],
                "Baragoi": ["Baragoi Town"],
                "Archers Post": ["Archers Post", "Wamba"],
            },
            "Trans Nzoia": {
                "Kitale": ["Kitale CBD", "Milimani", "Section 6", "Kipsongo", "Matisi"],
                "Kiminini": ["Kiminini Town", "Saboti"],
                "Endebess": ["Endebess Town"],
            },
            "Uasin Gishu": {
                "Eldoret": ["Eldoret CBD", "Elgon View", "Pioneer", "Langas", "Kapsoya", "Annex", "Kimumu", "Action", "Huruma"],
                "Turbo": ["Turbo Town", "Jua Kali"],
                "Burnt Forest": ["Burnt Forest Town"],
                "Moiben": ["Moiben Town", "Ziwa"],
            },
            "Elgeyo-Marakwet": {
                "Iten": ["Iten Town", "Mindililwo", "Chepkorio"],
                "Kapsowar": ["Kapsowar Town"],
            },
            "Nandi": {
                "Kapsabet": ["Kapsabet CBD", "Chebarbar", "Kamobo", "Showground"],
                "Nandi Hills": ["Nandi Hills Town"],
                "Mosoriot": ["Mosoriot Town", "Chepterit"],
            },
            "Baringo": {
                "Kabarnet": ["Kabarnet Town", "Kituro"],
                "Eldama Ravine": ["Eldama Ravine Town", "Mumberes"],
                "Marigat": ["Marigat Town", "Mogotio"],
            },
            "Laikipia": {
                "Nanyuki": ["Nanyuki CBD", "Likii", "Thingithu", "Majengo", "Nturukuma"],
                "Nyahururu": ["Nyahururu CBD", "Manguo", "Igwamiti"],
                "Rumuruti": ["Rumuruti Town"],
            },
            "Nakuru": {
                "Nakuru City": ["Nakuru CBD", "Milimani", "Section 58", "Lanet", "Pipeline", "London", "Shabab", "Free Area", "Kiamunyi"],
                "Naivasha": ["Naivasha CBD", "Kayole", "Karagita", "Kabati", "Mirera", "Kinungi"],
                "Gilgil": ["Gilgil Town", "Kikopey"],
                "Molo": ["Molo Town", "Elburgon"],
                "Njoro": ["Njoro Town", "Egerton Area"],
            },
            "Narok": {
                "Narok Town": ["Narok CBD", "Total", "Majengo", "London", "Maasai Mara Univ Area"],
                "Kilgoris": ["Kilgoris Town"],
                "Suswa": ["Suswa Town", "Ntulele"],
            },
            "Kajiado": {
                "Ongata Rongai": ["Rongai Town", "Tuskys Area", "Maasai Lodge", "Rimpa", "Nkoroi", "Kware", "Mayor Road"],
                "Kitengela": ["Kitengela Town", "Yukos", "Milimani", "Acacia", "Chuna", "New Valley", "EPZ"],
                "Ngong": ["Ngong Town", "Kiserian", "Matasia", "Bulbul", "Oloolua"],
                "Kajiado Town": ["Kajiado CBD", "Majengo"],
                "Isinya": ["Isinya Town", "Kiserian"],
                "Loitokitok": ["Loitokitok Town", "Kimana"],
            },
            "Kericho": {
                "Kericho Town": ["Kericho CBD", "Nyagacho", "Brooke", "Kapkatet", "Majengo"],
                "Litein": ["Litein Town"],
                "Londiani": ["Londiani Town", "Kipkelion"],
            },
            "Bomet": {
                "Bomet Town": ["Bomet CBD", "Silibwet", "Kyogong"],
                "Sotik": ["Sotik Town", "Chebilat"],
                "Longisa": ["Longisa Town"],
            },
            "Kakamega": {
                "Kakamega Town": ["Kakamega CBD", "Milimani", "Lurambi (MMUST)", "Sichirai", "Amalemba", "Mahiakalo"],
                "Mumias": ["Mumias Town", "Shianda"],
                "Malava": ["Malava Town", "Lugari"],
            },
            "Vihiga": {
                "Mbale": ["Mbale Town", "Chavakali"],
                "Luanda": ["Luanda Town", "Maseno Border"],
                "Majengo": ["Majengo Town", "Serem"],
            },
            "Bungoma": {
                "Bungoma Town": ["Bungoma CBD", "Kanduyi", "Musikoma", "Marell", "Khalaba"],
                "Webuye": ["Webuye Town", "Matulo"],
                "Kimilili": ["Kimilili Town", "Chwele"],
            },
            "Busia": {
                "Busia Town": ["Busia CBD", "Marachi", "Amerikwai", "Burumba"],
                "Malaba": ["Malaba Town", "Amagoro"],
                "Nambale": ["Nambale Town", "Bumala"],
            },
            "Siaya": {
                "Siaya Town": ["Siaya CBD", "Karapul", "Awelo"],
                "Bondo": ["Bondo Town", "JOOUST Area", "Usenge"],
                "Ugunja": ["Ugunja Town", "Yala"],
            },
            "Kisumu": {
                "Kisumu City": ["Kisumu CBD", "Milimani", "Mamboleo", "Kondele", "Manyatta", "Lolwe", "Nyalenda", "Migosi", "Polyview"],
                "Ahero": ["Ahero Town", "Katito"],
                "Maseno": ["Maseno Town", "Luanda Border"],
                "Muhoroni": ["Muhoroni Town", "Chemelil"],
            },
            "Homa Bay": {
                "Homa Bay Town": ["Homa Bay CBD", "Sofia", "Makongeni", "Shauri Yako"],
                "Mbita": ["Mbita Town", "Rusinga"],
                "Oyugis": ["Oyugis Town", "Kendu Bay"],
            },
            "Migori": {
                "Migori Town": ["Migori CBD", "Oruba", "Wasweta", "Arogo"],
                "Rongo": ["Rongo Town", "Kitere (Rongo Univ)"],
                "Awendo": ["Awendo Town", "Uriri"],
                "Isebania": ["Isebania Town", "Kehancha"],
            },
            "Kisii": {
                "Kisii Town": ["Kisii CBD", "Milimani", "Mwembe", "Nyanchwa", "Jogoo", "Daraja Mbili", "Kisii Univ Area"],
                "Ogembo": ["Ogembo Town", "Suneka"],
                "Keroka": ["Keroka Town"],
            },
            "Nyamira": {
                "Nyamira Town": ["Nyamira CBD", "Konate", "Bonyunyu"],
                "Keroka Border": ["Keroka Town", "Nyansiongo"],
                "Ekerenyo": ["Ekerenyo Town"],
            },
            "Nairobi": {
                "Westlands": ["Westlands CBD", "Parklands", "Highridge", "Kitisuru", "Lavington", "Kilimani", "Kileleshwa", "Muthaiga", "Kangemi", "Mountain View"],
                "Kasarani": ["Kasarani", "Roysambu", "Zimmerman", "Kahawa West", "Githurai 44", "Mwiki", "Clay City", "Seasons", "Garden Estate", "Thome"],
                "Embakasi": ["Pipeline", "Fedha", "Tassia", "Donholm", "Umoja 1", "Umoja 2", "Umoja Innercore", "Savannah", "Nyayo Estate", "Utawala", "Ruai", "Kayole", "Komarock"],
                "Lang'ata": ["Lang'ata", "South C", "South B", "Nairobi West", "Madaraka", "Karen", "Otiende", "Akila"],
                "Dagoretti": ["Kawangware", "Riruta", "Dagoretti Corner", "Satellite", "Waithaka", "Mutuini"],
                "Ruaraka": ["Baba Dogo", "Lucky Summer", "Kariobangi North", "Korogocho", "Mathare North", "Survey", "Utalii"],
                "Starehe / CBD": ["Nairobi CBD", "Ngara", "Pangani", "Ziwani", " Kariokor", "South B Border"],
                "Makadara": ["Buruburu Phase 1-5", "Hamza", "Jericho", "Maringo", "Jogoo Road", "Industrial Area"],
                "Kamukunji": ["Eastleigh", "California", "Pumwani", "Shauri Moyo"],
                "Kibra": ["Kibera", "Woodley", "Jamhuri", "Adams Arcade", "Ayany"],
            },
        }

        counties_created = 0
        towns_created = 0
        neighborhoods_created = 0

        self.stdout.write(self.style.NOTICE("Seeding Kenyan counties, towns, and neighborhoods..."))

        for county_name, towns_dict in kenya_locations.items():
            county_obj, created = County.objects.get_or_create(name=county_name)
            if created:
                counties_created += 1

            for town_name, neighborhoods_list in towns_dict.items():
                town_obj, t_created = Town.objects.get_or_create(
                    county=county_obj,
                    name=town_name
                )
                if t_created:
                    towns_created += 1

                for hood_name in neighborhoods_list:
                    _, h_created = Neighborhood.objects.get_or_create(
                        town=town_obj,
                        name=hood_name.strip()
                    )
                    if h_created:
                        neighborhoods_created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeding complete! Added {counties_created} counties, "
                f"{towns_created} towns, and {neighborhoods_created} neighborhoods.\n"
                f"Total in DB: {County.objects.count()} Counties | "
                f"{Town.objects.count()} Towns | "
                f"{Neighborhood.objects.count()} Neighborhoods."
            )
        )