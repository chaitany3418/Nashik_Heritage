"""
Seed script for Nashik Heritage Explorer.
Run: python seed.py
"""
from datetime import date, timedelta
from app import create_app, db
from app.models import (
    User,
    Destination,
    Attraction,
    Heritage,
    CulturalEvent,
    TravelGuide,
    Gallery,
    Itinerary,
    ItineraryDay,
    ItineraryStop,
    Review,
    VisitorInformation,
)


def slugify(text: str) -> str:
    return (
        text.lower()
        .replace("&", "and")
        .replace("(", "")
        .replace(")", "")
        .replace(",", "")
        .replace("'", "")
        .replace(" ", "-")
        .replace("--", "-")
    )


def seed():
    app = create_app("development")
    with app.app_context():
        db.create_all()

        # 1. Users
        admin = User.query.filter_by(email="admin@nashikheritage.in").first()
        if not admin:
            admin = User(
                full_name="Arjun Deshmukh",
                username="admin_nashik",
                email="admin@nashikheritage.in",
                phone="+91 253 231 4400",
                bio="Chief Heritage Curator & Platform Administrator for Nashik Heritage Explorer.",
                role="admin",
            )
            admin.set_password("Admin@123")
            db.session.add(admin)

        traveler = User.query.filter_by(email="traveler@nashikheritage.in").first()
        if not traveler:
            traveler = User(
                full_name="Ananya Kulkarni",
                username="ananya_travels",
                email="traveler@nashikheritage.in",
                phone="+91 98230 11223",
                bio="Cultural historian, photographer, and Sahyadri trekker.",
                role="user",
            )
            traveler.set_password("Travel@123")
            db.session.add(traveler)
        db.session.commit()

        # 2. Destinations
        destinations_data = [
            {
                "name": "Trimbakeshwar & Brahmagiri",
                "region": "Trimbak, Nashik District",
                "tagline": "Sacred Jyotirlinga nestled beneath the mist-crowned Brahmagiri hills.",
                "description": "Home to one of India's twelve revered Jyotirlingas and the source of the mighty Godavari River, Trimbakeshwar weaves ancient basalt temple architecture with lush Western Ghats trails.",
                "image_url": "/static/images/gallery/trimbakeshwar.jpg",
                "latitude": 19.9322,
                "longitude": 73.5308,
                "best_season": "July – February",
                "is_featured": True,
            },
            {
                "name": "Panchavati & Old Nashik",
                "region": "Central Nashik",
                "tagline": "The eternal riverfront of Ramkund, Kalaram Temple, and living traditions.",
                "description": "Steeped in legends of the Ramayana and host to the monumental Kumbh Mela every twelve years, Panchavati is the spiritual and cultural heartbeat of Nashik along the Godavari.",
                "image_url": "/static/images/gallery/ramkund.jpg",
                "latitude": 20.0080,
                "longitude": 73.7924,
                "best_season": "October – March",
                "is_featured": True,
            },
            {
                "name": "Pandavleni & Anjaneri Hills",
                "region": "Southwest Nashik",
                "tagline": "Two-millennia-old rock-cut caves and dramatic Sahyadri fort summits.",
                "description": "From the serene Hinayana Buddhist viharas of Trirashmi (Pandavleni) to the windswept plateau of Anjaneri—birthplace of Lord Hanuman—this corridor unites archaeology with high-altitude adventure.",
                "image_url": "/static/images/gallery/anjaneri.jpg",
                "latitude": 19.9420,
                "longitude": 73.7488,
                "best_season": "June – February",
                "is_featured": True,
            },
            {
                "name": "Gangapur & Wine Country",
                "region": "West Nashik",
                "tagline": "Rolling vineyards, tranquil backwaters, and golden sunset horizons.",
                "description": "Known as the Wine Capital of India, the fertile valley around Gangapur Dam pairs heritage hospitality with sweeping estates, lakeside promenades, and monsoon cascades.",
                "image_url": "/static/images/gallery/sula_vineyards.jpg",
                "latitude": 20.0063,
                "longitude": 73.6889,
                "best_season": "November – March",
                "is_featured": True,
            },
        ]

        dest_map = {}
        for d in destinations_data:
            existing = Destination.query.filter_by(name=d["name"]).first()
            if not existing:
                existing = Destination(slug=slugify(d["name"]), **d)
                db.session.add(existing)
                db.session.flush()
            else:
                existing.image_url = d["image_url"]
            dest_map[d["name"]] = existing
        db.session.commit()

        # 3. Attractions (12 rich Nashik sites across all categories)
        attractions_data = [
            {
                "destination": "Trimbakeshwar & Brahmagiri",
                "name": "Trimbakeshwar Temple",
                "category": "Temples",
                "short_description": "Iconic 18th-century black-basalt Jyotirlinga temple at the origin of the Godavari.",
                "description": "Constructed by Peshwa Balaji Baji Rao in the mid-18th century, Trimbakeshwar Temple is an extraordinary triumph of Hemadpanti-Maratha architecture. Its three-faced linga uniquely represents Brahma, Vishnu, and Maheshwara beneath a towering intricately sculpted shikhara.",
                "historical_info": "Rebuilt between 1755 and 1786 over an older shrine mentioned in ancient Puranas. The temple complex encompasses the sacred Kushavarta Kund, where pilgrims traditionally take a holy dip before darshan.",
                "address": "Trimbak, Nashik District, Maharashtra 422212",
                "latitude": 19.9322,
                "longitude": 73.5308,
                "opening_hours": "05:30 AM – 09:00 PM",
                "entry_fee": "Free (VIP Darshan ₹200)",
                "estimated_cost": 200,
                "recommended_duration_hrs": 2.5,
                "best_season": "October – February",
                "image_url": "/static/images/gallery/trimbakeshwar.jpg",
                "model_3d_key": "trimbakeshwar",
                "rating_avg": 4.8,
                "is_featured": True,
                "is_popular": True,
            },
            {
                "destination": "Pandavleni & Anjaneri Hills",
                "name": "Pandavleni Caves",
                "category": "Historical Monuments",
                "short_description": "Group of 24 ancient Buddhist rock-cut caves overlooking the Nashik plains.",
                "description": "Carved into the Trirashmi hill between the 1st century BCE and 3rd century CE, Pandavleni (Nashik Caves) preserves serene prayer halls (chaityas), monastic residences (viharas), monumental Brahmi inscriptions, and sculpted facades depicting Satavahana patronage.",
                "historical_info": "Inscriptions in Caves 3, 10, and 17 record donations by Satavahana rulers including Gautamiputra Satakarni and Western Kshatrapa prince Nahapana, making this one of Maharashtra's finest epigraphic archives.",
                "address": "Trirashmi Hill, Mumbai-Agra Hwy, Nashik 422010",
                "latitude": 19.9420,
                "longitude": 73.7488,
                "opening_hours": "08:00 AM – 05:30 PM",
                "entry_fee": "₹25 (Indian) / ₹300 (Foreign)",
                "estimated_cost": 50,
                "recommended_duration_hrs": 2.0,
                "best_season": "July – February",
                "image_url": "/static/images/gallery/pandavleni.jpg",
                "model_3d_key": "pandavleni",
                "rating_avg": 4.6,
                "is_featured": True,
                "is_popular": True,
            },
            {
                "destination": "Pandavleni & Anjaneri Hills",
                "name": "Anjaneri Fort",
                "category": "Forts & Palaces",
                "short_description": "Dramatic plateau fort revered as the birthplace of Lord Hanuman.",
                "description": "Rising to 4,264 feet in the Sahyadri range near Trimbakeshwar, Anjaneri Fort rewards trekkers with panoramic cloud-kissed ridges, ancient Jain rock-cut caves, a serene plateau pond, and the hilltop shrine of Goddess Anjani.",
                "historical_info": "Named after Anjani Mata, the fort served as a strategic watchpoint during medieval Maratha rule and features fortified gate remains and rock-cut water cisterns.",
                "address": "Anjaneri Village, Nashik–Trimbak Road, Maharashtra 422213",
                "latitude": 19.9195,
                "longitude": 73.5718,
                "opening_hours": "06:00 AM – 06:00 PM",
                "entry_fee": "₹30 Conservation Fee",
                "estimated_cost": 150,
                "recommended_duration_hrs": 4.0,
                "best_season": "June – February",
                "image_url": "/static/images/gallery/anjaneri.jpg",
                "model_3d_key": "anjaneri",
                "rating_avg": 4.7,
                "is_featured": True,
                "is_popular": True,
            },
            {
                "destination": "Gangapur & Wine Country",
                "name": "Sula Vineyards",
                "category": "Cultural Destinations",
                "short_description": "India's pioneering estate winery overlooking tranquil hills and lush vines.",
                "description": "Set against the scenic backdrop of Gangapur hills, Sula Vineyards blends contemporary viticulture with Mediterranean-inspired architecture, guided cellar tours, lakeside amphitheatres, and artisanal dining.",
                "historical_info": "Founded in 1999 by Rajeev Samant, Sula transformed Nashik into India's premier wine-producing region and hosts the celebrated SulaFest music and culture festival.",
                "address": "Gat 36/2, Govardhan Village, Gangapur-Savargaon Rd, Nashik 422222",
                "latitude": 20.0063,
                "longitude": 73.6889,
                "opening_hours": "11:00 AM – 10:30 PM",
                "entry_fee": "₹600–₹1,000 (Redeemable Cover)",
                "estimated_cost": 1000,
                "recommended_duration_hrs": 3.0,
                "best_season": "November – March",
                "image_url": "/static/images/gallery/sula_vineyards.jpg",
                "model_3d_key": "",
                "rating_avg": 4.5,
                "is_featured": True,
                "is_popular": False,
            },
            {
                "destination": "Trimbakeshwar & Brahmagiri",
                "name": "Dugarwadi Waterfall",
                "category": "Waterfalls",
                "short_description": "Emerald monsoon cascade hidden deep inside Trimbakeshwar's forested valleys.",
                "description": "Located about 30 km from Nashik city, Dugarwadi Waterfall plunges into a rocky gorge framed by misty Sahyadri peaks, offering an unforgettable monsoon landscape and quiet forest walks.",
                "historical_info": "Traditionally known to local tribal communities along the Sapgaon-Trimbak corridor, the waterfall surges during the southwest monsoon between July and September.",
                "address": "Sapgaon Road, Trimbakeshwar, Nashik 422212",
                "latitude": 19.9547,
                "longitude": 73.5048,
                "opening_hours": "07:00 AM – 05:00 PM",
                "entry_fee": "Free",
                "estimated_cost": 100,
                "recommended_duration_hrs": 2.5,
                "best_season": "July – October",
                "image_url": "/static/images/gallery/dugarwadi.jpg",
                "model_3d_key": "",
                "rating_avg": 4.6,
                "is_featured": True,
                "is_popular": False,
            },
            {
                "destination": "Panchavati & Old Nashik",
                "name": "Ramkund & Panchavati Ghats",
                "category": "Religious Places",
                "short_description": "Sacred bathing ghats on the Godavari steeped in millennia of devotion.",
                "description": "Ramkund is the most revered ghat on the Godavari River, surrounded by centuries-old stone steps, evening aarti lamps, historic wadas, and bustling floral markets of Old Nashik.",
                "historical_info": "The stone tank was constructed in 1696 by Chitrarao Khatarkar. It forms the ceremonial epicentre of the Nashik Simhastha Kumbh Mela.",
                "address": "Panchavati, Old Nashik, Maharashtra 422003",
                "latitude": 20.0080,
                "longitude": 73.7924,
                "opening_hours": "Open 24 Hours (Aarti at 06:30 PM)",
                "entry_fee": "Free",
                "estimated_cost": 50,
                "recommended_duration_hrs": 1.5,
                "best_season": "October – March",
                "image_url": "/static/images/gallery/ramkund.jpg",
                "model_3d_key": "",
                "rating_avg": 4.7,
                "is_featured": True,
                "is_popular": True,
            },
            {
                "destination": "Panchavati & Old Nashik",
                "name": "Kalaram Temple",
                "category": "Temples",
                "short_description": "Grand 1790 black-stone shrine celebrated for its exquisite Maratha craftsmanship.",
                "description": "Surrounded by a massive stone wall with 96 pillars and four arched gates, Kalaram Temple houses striking black-stone idols of Lord Rama, Sita, and Lakshmana, radiating timeless serenity.",
                "historical_info": "Built by Sardar Rangrao Odhekar in 1790. The temple is also historically significant as the site of the 1930 Kalaram Temple Satyagraha led by Dr. B. R. Ambedkar.",
                "address": "Kalaram Temple Road, Panchavati, Nashik 422003",
                "latitude": 20.0074,
                "longitude": 73.7946,
                "opening_hours": "05:00 AM – 10:00 PM",
                "entry_fee": "Free",
                "estimated_cost": 0,
                "recommended_duration_hrs": 1.0,
                "best_season": "October – March",
                "image_url": "/static/images/gallery/kalaram_temple.jpg",
                "model_3d_key": "",
                "rating_avg": 4.8,
                "is_featured": False,
                "is_popular": True,
            },
            {
                "destination": "Pandavleni & Anjaneri Hills",
                "name": "Coin Museum (IIRNS)",
                "category": "Museums",
                "short_description": "Asia's premier numismatic museum preserving 2,500 years of Indian coinage.",
                "description": "Founded by the Indian Institute of Research in Numismatic Studies, the museum showcases rare punch-marked coins, Satavahana currency, Mughal gold mohurs, copper plates, and minting dies.",
                "historical_info": "Established in 1980 on the scenic Anjaneri hill campus to document India's monetary and trade history through primary artefacts.",
                "address": "Anjaneri Hills, Nashik-Trimbakeshwar Rd, Nashik 422213",
                "latitude": 19.9355,
                "longitude": 73.5979,
                "opening_hours": "09:30 AM – 05:30 PM (Closed Sundays)",
                "entry_fee": "Free",
                "estimated_cost": 0,
                "recommended_duration_hrs": 1.5,
                "best_season": "Year-round",
                "image_url": "/static/images/gallery/coin_museum.jpg",
                "model_3d_key": "",
                "rating_avg": 4.4,
                "is_featured": False,
                "is_popular": False,
            },
            {
                "destination": "Gangapur & Wine Country",
                "name": "Gangapur Dam & Backwaters",
                "category": "Lakes",
                "short_description": "Sprawling earthen dam and serene lakeside vistas perfect for golden sunsets.",
                "description": "Built across the Godavari River, Gangapur Dam offers wide waterfront panoramas, birdwatching opportunities, and peaceful evening drives through Nashik's western valley.",
                "historical_info": "Completed in 1954, Gangapur Dam was one of independent India's earliest major earthen dam projects supporting agriculture and urban water supply.",
                "address": "Gangapur, Nashik, Maharashtra 422222",
                "latitude": 20.0294,
                "longitude": 73.6694,
                "opening_hours": "06:00 AM – 07:00 PM",
                "entry_fee": "Free",
                "estimated_cost": 0,
                "recommended_duration_hrs": 1.5,
                "best_season": "August – February",
                "image_url": "/static/images/gallery/gangapur_dam.jpg",
                "model_3d_key": "",
                "rating_avg": 4.5,
                "is_featured": False,
                "is_popular": False,
            },
            {
                "destination": "Trimbakeshwar & Brahmagiri",
                "name": "Harihar Fort",
                "category": "Mountains",
                "short_description": "Iconic hill fort renowned for its vertical rock-cut 80-degree staircase.",
                "description": "One of the most photographed treks in the Western Ghats, Harihar Fort stands atop a triangular basalt prism offering jaw-dropping cliffside vistas and dramatic monsoon fog.",
                "historical_info": "Originally constructed during the Seuna (Yadava) dynasty to guard the trade route through Gonda Ghat before passing to the Mughals and Marathas.",
                "address": "Nirgudpada, Trimbakeshwar, Nashik 422212",
                "latitude": 19.9039,
                "longitude": 73.4701,
                "opening_hours": "06:00 AM – 05:00 PM",
                "entry_fee": "₹30 Forest Entry",
                "estimated_cost": 150,
                "recommended_duration_hrs": 5.0,
                "best_season": "October – February",
                "image_url": "/static/images/gallery/harihar_fort.jpg",
                "model_3d_key": "",
                "rating_avg": 4.8,
                "is_featured": False,
                "is_popular": True,
            },
            {
                "destination": "Gangapur & Wine Country",
                "name": "Someshwar Waterfall & Park",
                "category": "Nature Parks",
                "short_description": "Accessible riverside cascade and shaded garden park along the Godavari.",
                "description": "Just minutes from Nashik's urban fringe, Someshwar Waterfall (Dudhsagar) tumbles over basalt ledges beside an ancient Shiva shrine and lush botanical pathways.",
                "historical_info": "A beloved local retreat for generations, featuring riverside walkways maintained for families and evening strollers.",
                "address": "Someshwar Colony, Gangapur Road, Nashik 422013",
                "latitude": 20.0252,
                "longitude": 73.7267,
                "opening_hours": "06:00 AM – 07:00 PM",
                "entry_fee": "Free",
                "estimated_cost": 0,
                "recommended_duration_hrs": 1.5,
                "best_season": "July – November",
                "image_url": "/static/images/gallery/someshwar_waterfall.jpg",
                "model_3d_key": "",
                "rating_avg": 4.3,
                "is_featured": False,
                "is_popular": False,
            },
            {
                "destination": "Panchavati & Old Nashik",
                "name": "Muktidham Temple",
                "category": "Religious Places",
                "short_description": "Dazzling Makrana white-marble complex housing replicas of twelve Jyotirlingas.",
                "description": "Built entirely from luminous Rajasthani marble, Muktidham showcases intricate carvings, full-text Gita inscriptions on its walls, and peaceful sunlit courtyards near Nashik Road.",
                "historical_info": "Established in 1971 by industrialist JayramBhai Bytco to bring India's major pilgrimage shrines together under one architectural sanctuary.",
                "address": "Muktidham Rd, Nashik Road, Nashik 422101",
                "latitude": 19.9560,
                "longitude": 73.8351,
                "opening_hours": "05:30 AM – 09:00 PM",
                "entry_fee": "Free",
                "estimated_cost": 0,
                "recommended_duration_hrs": 1.0,
                "best_season": "Year-round",
                "image_url": "/static/images/gallery/muktidham.jpg",
                "model_3d_key": "",
                "rating_avg": 4.6,
                "is_featured": False,
                "is_popular": False,
            },
            {
                "destination": "Panchavati & Old Nashik",
                "name": "Sundarnarayan Temple",
                "category": "Historical Monuments",
                "short_description": "1756 Peshwa-era riverside temple angled so dawn sunlight touches the sanctum.",
                "description": "Standing on the western bank of the Godavari near Ahilyabai Holkar Bridge, Sundarnarayan Temple is celebrated for its three arched entrances, domed mandapa, and celestial alignment during the equinox.",
                "historical_info": "Constructed in 1756 CE by Gangadhar Yashwant Chandrachud under Maratha patronage.",
                "address": "Raviwar Karanja, Panchavati, Nashik 422001",
                "latitude": 20.0052,
                "longitude": 73.7905,
                "opening_hours": "06:00 AM – 08:30 PM",
                "entry_fee": "Free",
                "estimated_cost": 0,
                "recommended_duration_hrs": 1.0,
                "best_season": "October – March",
                "image_url": "/static/images/gallery/sundarnarayan.jpg",
                "model_3d_key": "",
                "rating_avg": 4.6,
                "is_featured": False,
                "is_popular": False,
            },
            {
                "destination": "Pandavleni & Anjaneri Hills",
                "name": "Nandur Madhmeshwar Bird Sanctuary",
                "category": "Nature Parks",
                "short_description": "Ramsar wetland sanctuary often called the Bharatpur of Maharashtra.",
                "description": "Where the Godavari and Kadwa rivers meet, lush reed beds and shallow lagoons host over 250 migratory and resident bird species including flamingos, painted storks, and ospreys.",
                "historical_info": "Designated Maharashtra's first Ramsar Wetland of International Importance in 2019.",
                "address": "Niphad Taluka, Nashik District, Maharashtra 422303",
                "latitude": 20.0176,
                "longitude": 74.1045,
                "opening_hours": "06:00 AM – 06:00 PM",
                "entry_fee": "₹50 Sanctuary Entry",
                "estimated_cost": 100,
                "recommended_duration_hrs": 3.0,
                "best_season": "November – February",
                "image_url": "/static/images/gallery/nandur_madhmeshwar.jpg",
                "model_3d_key": "",
                "rating_avg": 4.7,
                "is_featured": False,
                "is_popular": False,
            },
            {
                "destination": "Trimbakeshwar & Brahmagiri",
                "name": "Saptashrungi Garh",
                "category": "Mountains",
                "short_description": "Sacred seven-peaked Sahyadri cliff shrine accessible by steps or funicular.",
                "description": "Perched at 4,659 feet in the Kalwan range, Saptashrungi is one of Maharashtra's revered Shakti Peethas, framed by sheer basalt cliffs, misty valleys, and vibrant Navratri festivities.",
                "historical_info": "Mentioned in the Markandeya Purana and patronized by Chhatrapati Shivaji Maharaj and the Peshwas.",
                "address": "Vani, Kalwan Taluka, Nashik District 422215",
                "latitude": 20.3886,
                "longitude": 73.9078,
                "opening_hours": "05:00 AM – 09:00 PM",
                "entry_fee": "Free (Funicular ₹100)",
                "estimated_cost": 150,
                "recommended_duration_hrs": 3.5,
                "best_season": "October – March",
                "image_url": "/static/images/gallery/saptashrungi.jpg",
                "model_3d_key": "",
                "rating_avg": 4.8,
                "is_featured": False,
                "is_popular": True,
            },
            {
                "destination": "Pandavleni & Anjaneri Hills",
                "name": "Gargoti Mineral Museum",
                "category": "Museums",
                "short_description": "India's largest collection of rare Deccan zeolites, crystals, and gems.",
                "description": "Located in Sinnar on the Nashik-Pune highway, Gargoti showcases dazzling amethyst, apophyllite, stilbite, and volcanic basalt specimens discovered across Maharashtra's Sahyadri hills.",
                "historical_info": "Founded by mineralogist K. C. Pandey, earning international acclaim for preserving Deccan Trap mineral heritage.",
                "address": "MIDC Sinnar, Nashik–Pune Highway, Maharashtra 422103",
                "latitude": 19.8620,
                "longitude": 73.9985,
                "opening_hours": "10:00 AM – 06:00 PM",
                "entry_fee": "₹100",
                "estimated_cost": 100,
                "recommended_duration_hrs": 1.5,
                "best_season": "Year-round",
                "image_url": "/static/images/gallery/gargoti_museum.jpg",
                "model_3d_key": "",
                "rating_avg": 4.6,
                "is_featured": False,
                "is_popular": False,
            },
        ]

        attr_map = {}
        for a in attractions_data:
            dest_name = a.pop("destination")
            existing = Attraction.query.filter_by(name=a["name"]).first()
            if not existing:
                existing = Attraction(
                    destination_id=dest_map[dest_name].id,
                    slug=slugify(a["name"]),
                    **a,
                )
                db.session.add(existing)
                db.session.flush()
            else:
                existing.image_url = a["image_url"]
            attr_map[a["name"]] = existing
        db.session.commit()

        # 4. Heritage Timeline & Cultural Content
        if Heritage.query.count() == 0:
            heritage_entries = [
                # Timeline
                ("Satavahana Dynasty & Trirashmi Caves", "timeline", "Classical Antiquity", "1st Century BCE – 3rd Century CE",
                 "Epigraphic golden age of Buddhist rock-cut architecture at Pandavleni.",
                 "Under the Satavahanas and Western Kshatrapas, Nashik flourished as a prosperous trading hub along the Dakshinapatha route. Royal inscriptions carved inside Pandavleni Caves document civic guilds, irrigation grants, and artistic mastery.",
                 "https://images.unsplash.com/photo-1590050752117-238cb0fb12b1?auto=format&fit=crop&w=900&q=80", 1),
                ("Seuna (Yadava) Hill Forts", "timeline", "Early Medieval", "11th – 13th Century CE",
                 "Construction of strategic Sahyadri forts including Harihar and Anjaneri.",
                 "The Yadava dynasty fortified key mountain passes linking the Deccan plateau to Konkan ports, creating enduring basalt stairways, water cisterns, and watchtowers across the Nashik ranges.",
                 "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=900&q=80", 2),
                ("Peshwa Architectural Renaissance", "timeline", "Maratha Era", "1755 – 1790 CE",
                 "Rebuilding of Trimbakeshwar Jyotirlinga, Kalaram Temple, and Sarkar Wada.",
                 "Nashik evolved into a centre of classical stone temples, carved timber wadas, and riverside ghats funded by Peshwa rulers and Maratha sardars, establishing the iconic skyline seen today.",
                 "https://images.unsplash.com/photo-1609766857041-ed402ea8069a?auto=format&fit=crop&w=900&q=80", 3),
                ("Kalaram Satyagraha & Modern Awakening", "timeline", "Modern History", "1930 CE",
                 "Landmark civil rights movement advocating equality and temple entry.",
                 "On 2 March 1930, Dr. B. R. Ambedkar led thousands in a peaceful satyagraha outside Kalaram Temple, marking a defining chapter in India's social justice history.",
                 "https://images.unsplash.com/photo-1548013146-72479768bada?auto=format&fit=crop&w=900&q=80", 4),
                ("India's Wine & Heritage Capital", "timeline", "Contemporary Era", "1999 – Present",
                 "Global recognition uniting ancient pilgrimage heritage with modern viticulture.",
                 "Today Nashik balances sacred Kumbh Mela traditions with sustainable heritage conservation, digital 3D preservation, and world-class vineyard tourism.",
                 "https://images.unsplash.com/photo-1510812431401-41d2bd2722f3?auto=format&fit=crop&w=900&q=80", 5),
                # Traditions & Arts
                ("Godavari Maha Aarti", "tradition", "Living Ritual", "Daily Dusk",
                 "Brass oil lamps, conch shells, and Vedic chants illuminating Ramkund at sunset.",
                 "Every evening as twilight settles over Panchavati, priests perform the synchronized Maha Aarti on the Godavari steps, casting warm golden reflections across the river.",
                 "https://images.unsplash.com/photo-1582510003544-4d00b7f74220?auto=format&fit=crop&w=900&q=80", 1),
                ("Nashik Brass & Copper Craft", "art_craft", "Traditional Craft", "Centuries Old",
                 "Hand-beaten sacred vessels, lamps, and temple bells forged in Old Nashik's lanes.",
                 "Artisans in Kasar Ali preserve generations-old metalwork, hand-hammering copper Kalash pitchers and ceremonial brass samai oil lamps sought across Maharashtra.",
                 "https://images.unsplash.com/photo-1565060169194-19fabf63012c?auto=format&fit=crop&w=900&q=80", 2),
                ("Paithani Weaving Heritage", "art_craft", "Textile Legacy", "Nearby Yeola",
                 "Handloom silk sarees woven with peacock motifs and pure zari borders.",
                 "Just east of Nashik city, Yeola's master weavers continue the royal Paithani tradition where a single intricate heirloom saree can take up to six months on the wooden loom.",
                 "https://images.unsplash.com/photo-1610030469983-98e550d6193c?auto=format&fit=crop&w=900&q=80", 3),
                ("Nashik Misal Pav & Kondaji Chivda", "food", "Culinary Heritage", "Local Classic",
                 "Fiery sprouted moth-bean curry layered with farsan, tarri, and pillowy pav.",
                 "Nashik's signature breakfast pairs bold black-masala rassa with crisp sev and lime. No journey ends without Kondaji Chivda and hand-pressed jaggery sweets from Old Nashik.",
                 "https://images.unsplash.com/photo-1565557623262-b51c2513a641?auto=format&fit=crop&w=900&q=80", 4),
                ("Dadasaheb Phalke", "personality", "Father of Indian Cinema", "1870 – 1944",
                 "Born in Trimbakeshwar, pioneer who directed India's first feature film Raja Harishchandra.",
                 "Dhundiraj Govind Phalke began his artistic journey in Trimbakeshwar before revolutionizing Indian storytelling in 1913. His legacy is honoured at Phalke Smarak near Pandavleni.",
                 "https://images.unsplash.com/photo-1485846234645-a62644f84728?auto=format&fit=crop&w=900&q=80", 5),
                ("Hemadpanti & Maratha Basalt Architecture", "architecture", "Monumental Craft", "13th – 18th Century",
                 "Mortar-free interlocking basalt masonry crowned by Nagara-style shikharas.",
                 "Trimbakeshwar and Kalaram exemplify the dramatic visual power of dark Deccan basalt carved with lotus medallions, scalloped arches, and towering finials.",
                 "https://images.unsplash.com/photo-1609766857041-ed402ea8069a?auto=format&fit=crop&w=900&q=80", 6),
                ("Legend of the Five Banyan Trees", "story", "Local Folklore", "Ramayana Era",
                 "How Panchavati earned its poetic name beside the bend of the Godavari.",
                 "Five ancient banyan (vata) trees still shade the quiet courtyard beside Sita Gufa. Local oral histories recount how the forest hermitage became a timeless symbol of hospitality and devotion.",
                 "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?auto=format&fit=crop&w=900&q=80", 7),
            ]
            for title, stype, era, ylbl, summ, cont, img, order in heritage_entries:
                db.session.add(Heritage(
                    title=title, section_type=stype, era=era, year_label=ylbl,
                    summary=summ, content=cont, image_url=img, sort_order=order,
                ))
            db.session.commit()

        # 5. Cultural Events & Festivals
        events = [
            ("Simhastha Kumbh Mela", "Every 12 Years (Next: 2027)", "Ramkund & Trimbakeshwar",
             "One of the world's largest spiritual gatherings where millions bathe in the sacred Godavari when Jupiter enters Leo.",
             "Shahi Snan processions, heritage exhibitions, classical concerts.",
             "https://images.unsplash.com/photo-1582510003544-4d00b7f74220?auto=format&fit=crop&w=900&q=80", True),
            ("Rathotsav (Ratha Yatra)", "March – April (Chaitra)", "Kalaram Temple, Panchavati",
             "Centuries-old ceremonial chariot procession winding gracefully through the heritage lanes of Old Nashik.",
             "Hand-carved wooden chariots, traditional lezim, evening lamps.",
             "https://images.unsplash.com/photo-1548013146-72479768bada?auto=format&fit=crop&w=900&q=80", True),
            ("SulaFest Vineyard Music Festival", "February", "Sula Vineyards, Gangapur",
             "Weekend celebration combining live indie and world music, artisanal cuisine, and curated vineyard tours.",
             "Amphitheatre concerts, wine tastings, craft market.",
             "https://images.unsplash.com/photo-1510812431401-41d2bd2722f3?auto=format&fit=crop&w=900&q=80", False),
            ("Maha Shivaratri", "February – March", "Trimbakeshwar Temple",
             "All-night devotional vigil accompanied by abhishek rituals, classical flute recitals, and glowing oil lamps.",
             "Sacred palkhi procession, midnight aarti, hill illuminations.",
             "https://images.unsplash.com/photo-1609766857041-ed402ea8069a?auto=format&fit=crop&w=900&q=80", True),
            ("Gudi Padwa Heritage Procession", "March – April", "Saraf Bazaar & Panchavati",
             "Maharashtrian New Year celebrated with colourful gudis, traditional dhol-tasha troupes, and silk attire.",
             "Morning shobha yatra, folk dances, festive puran poli.",
             "https://images.unsplash.com/photo-1587474260584-136574528ed5?auto=format&fit=crop&w=900&q=80", False),
        ]
        for name, ms, loc, desc, hl, img, maj in events:
            if not CulturalEvent.query.filter_by(name=name).first():
                db.session.add(CulturalEvent(
                    name=name, month_season=ms, location=loc, description=desc,
                    highlights=hl, image_url=img, is_major=maj,
                ))
        db.session.commit()

        # 6. Travel Guides
        guides = [
            ("How to Reach Nashik: Rail, Air & Road", "Transport",
             "Complete connectivity guide from Mumbai, Pune, and major Indian hubs.",
             "Nashik sits conveniently on the Mumbai–Agra National Highway (NH-3/NH-60) and the Central Railway main line. Scenic Kasara Ghat road drives from Mumbai take ~3.5 hours, while express trains reach Nashik Road Junction in 3 hours.",
             "Airport: Ozar (Nashik) Airport (20 km) with domestic links. Rail: Nashik Road (NK) station (9 km from city centre). Bus: MSRTC Shivneri & private luxury coaches from Mumbai (170 km) and Pune (210 km).",
             "₹400 – ₹1,800 one way", "Year-round", "Marathi, Hindi, English",
             "Book verified Ola/Uber or prepaid autos at Nashik Road Station.",
             "https://images.unsplash.com/photo-1501785888041-af3ef285b470?auto=format&fit=crop&w=900&q=80", True),
            ("Curated Heritage & Boutique Stays", "Stay",
             "Handpicked vineyard resorts, heritage hotels, and budget pilgrim lodges.",
             "Stay near Gangapur Road for tranquil vineyard resorts and modern boutiques, or choose Panchavati/CBS for quick morning access to temples and historic markets.",
             "Luxury: ₹6,000–₹15,000/night (vineyard resorts). Mid-range: ₹2,500–₹5,500/night (boutique city hotels). Budget: ₹900–₹1,800/night (verified lodges near Nashik Road).",
             "₹900 – ₹15,000 / night", "October – March", "English & Hindi widely spoken at hotels.",
             "Reserve early during Maha Shivaratri and long monsoon weekends.",
             "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=900&q=80", True),
            ("Flavours of Nashik: Where to Eat", "Food",
             "From iconic spicy Misal Pav to Maharashtrian thalis and vineyard bistros.",
             "Begin at Sadhana Chulivarchi Misal or Shamsundar for authentic wood-fired flavours, stroll Saraf Bazaar for jalebi and mastani, and dine overlooking the vines along Gangapur-Savargaon Road.",
             "Local eateries serve complete Maharashtrian thalis for ₹180–₹350, while vineyard bistros average ₹1,200–₹2,200 per guest.",
             "₹200 – ₹1,500 per meal", "Year-round", "Ask for 'kam teekha' if you prefer mild spice.",
             "Choose busy, freshly prepared stalls and bottled water.",
             "https://images.unsplash.com/photo-1565557623262-b51c2513a641?auto=format&fit=crop&w=900&q=80", True),
            ("Smart Budget & Daily Expense Guide", "Budget",
             "Realistic daily budgets for solo backpackers, families, and luxury travellers.",
             "Nashik offers remarkable value compared to metro destinations. Most historic temples and waterfalls are free or carry nominal ₹25–₹30 conservation fees.",
             "Auto-rickshaws and Citilinc electric buses connect major city landmarks affordably. For Trimbakeshwar, Anjaneri, and Harihar Fort, hiring a full-day cab costs ₹1,800–₹2,600.",
             "₹1,800 (Budget) / ₹4,500 (Comfort) / ₹10,000+ (Luxury)", "October – March", "UPI digital payments accepted nearly everywhere.",
             "Carry some cash for remote fort treks and village tea stalls.",
             "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?auto=format&fit=crop&w=900&q=80", False),
            ("Trekking Safety & Monsoon Etiquette", "Safety",
             "Essential guidance for Anjaneri, Harihar Fort, and Dugarwadi Waterfall.",
             "Western Ghats basalt steps become slippery during heavy monsoon rain. Start fort treks before 07:00 AM, carry 2L of water per person, wear high-grip footwear, and check forest advisories.",
             "Emergency dial: 112. Local forest checkpoints close trails during lightning or flash-flood warnings.",
             "Nominal forest fee ₹30", "Post-monsoon Oct – Feb safest", "Local guides speak Marathi & Hindi.",
             "Avoid solo climbs after dark and never enter fast-flowing waterfall pools.",
             "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=900&q=80", False),
            ("Useful Marathi Phrases for Visitors", "Language",
             "Warm everyday expressions to connect with local hosts and artisans.",
             "While Hindi and English are widely understood in Nashik's tourism hubs, greeting locals in Marathi brings an instant smile.",
             "Namaskar (Hello) · Kiti jhale? (How much?) · Dhanyavad (Thank you) · Ha rasta kuthe jato? (Where does this road go?) · Paani (Water).",
             "Free", "Year-round", "Marathi is the primary state language.",
             "Keep offline maps downloaded when heading toward Brahmagiri or Harihar.",
             "https://images.unsplash.com/photo-1587474260584-136574528ed5?auto=format&fit=crop&w=900&q=80", False),
            ("Best Seasons: Monsoon, Winter & Harvest", "Season",
             "Month-by-month weather rhythm for temples, waterfalls, and vineyards.",
             "July–September turns Brahmagiri, Anjaneri, and Dugarwadi emerald green with mist and waterfalls. October–February brings crisp 12°C–28°C days ideal for heritage walks and birdwatching. January–March is harvest season in Nashik's vineyards.",
             "Pack light cottons with a windcheater in monsoon, and a light shawl for winter dawns along the Godavari.",
             "Seasonal rates vary 15–25%", "October – February (Peak Heritage)", "Marathi, Hindi, English",
             "Check IMD rain alerts before planning Harihar or Dugarwadi treks in July.",
             "https://images.unsplash.com/photo-1432405972618-c60b0225b8f9?auto=format&fit=crop&w=900&q=80", False),
            ("Curated 48-Hour Weekend Recommendations", "Recommendations",
             "A balanced local-approved route uniting spirituality, history, and gastronomy.",
             "Pair early-morning heritage monuments with unhurried afternoon museum visits and golden-hour river or vineyard sunsets to avoid midday heat and peak crowds.",
             "Morning: Kalaram & Pandavleni. Afternoon: Coin Museum or Gargoti. Evening: Ramkund Aarti or Gangapur Backwaters.",
             "₹2,500 – ₹5,000 for 2 days", "October – March", "English & Hindi widely spoken",
             "Use our interactive Itinerary Planner to customize timings and export a PDF.",
             "https://images.unsplash.com/photo-1590050752117-238cb0fb12b1?auto=format&fit=crop&w=900&q=80", False),
        ]
        for title, cat, summ, cont, htr, bud, bt, lang, safe, img, feat in guides:
            if not TravelGuide.query.filter_by(title=title).first():
                db.session.add(TravelGuide(
                    destination_id=dest_map["Panchavati & Old Nashik"].id,
                    title=title, category=cat, summary=summ, content=cont,
                    how_to_reach=htr, estimated_budget=bud, best_time=bt,
                    language_tips=lang, safety_tips=safe, image_url=img, is_featured=feat,
                ))
        db.session.commit()

        # 7. Photo & Video Gallery (Real Nashik Photographs)
        Gallery.query.delete()
        gallery_items = [
            ("Trimbakeshwar Shiva Temple", "18th-century black-basalt Jyotirlinga complex at the origin of the Godavari.", "Temples", "image",
             "/static/images/gallery/trimbakeshwar.jpg", "", "Trimbakeshwar", "portrait"),
            ("Pandavleni Rock-Cut Caves", "Ancient Hinayana Buddhist caves carved into Trirashmi Hill.", "Monuments", "image",
             "/static/images/gallery/pandavleni.jpg", "", "Pandavleni Caves", "landscape"),
            ("Anjaneri Hill Fort", "Scenic Sahyadri plateau fort revered as the birthplace of Lord Hanuman.", "Nature", "image",
             "/static/images/gallery/anjaneri.jpg", "", "Anjaneri Fort", "tall"),
            ("Ramkund & Godavari Ghats", "Sacred bathing ghat in Panchavati illuminated by evening rituals.", "Culture", "image",
             "/static/images/gallery/ramkund.jpg", "", "Panchavati", "landscape"),
            ("Sula Vineyards Estate", "Lush grapevine rows across Nashik's rolling Gangapur valley.", "Vineyards", "image",
             "/static/images/gallery/sula_vineyards.jpg", "", "Sula Vineyards", "landscape"),
            ("Dugarwadi Waterfall", "Monsoon cascade plunging through emerald basalt valleys near Trimbak.", "Waterfalls", "image",
             "/static/images/gallery/dugarwadi.jpg", "", "Trimbakeshwar", "portrait"),
            ("Harihar Fort Steep Stairway", "Iconic 80-degree rock-cut steps ascending the Sahyadri prism.", "Adventure", "image",
             "/static/images/gallery/harihar_fort.jpg", "", "Harihar Fort", "landscape"),
            ("Gangapur Dam Backwaters", "Tranquil reservoir waters along Nashik's western valley.", "Nature", "image",
             "/static/images/gallery/gangapur_dam.jpg", "", "Gangapur Dam", "landscape"),
            ("Kalaram Temple, Panchavati", "Grand 1790 black-stone Maratha temple in the heart of Old Nashik.", "Temples", "image",
             "/static/images/gallery/kalaram_temple.jpg", "", "Panchavati", "portrait"),
            ("Someshwar Waterfall", "Dudhsagar cascade along the Godavari near Gangapur Road.", "Waterfalls", "image",
             "/static/images/gallery/someshwar_waterfall.jpg", "", "Someshwar", "landscape"),
        ]
        for title, cap, cat, mtype, murl, turl, loc, asp in gallery_items:
            db.session.add(Gallery(
                title=title, caption=cap, category=cat, media_type=mtype,
                media_url=murl, thumbnail_url=turl or murl, location=loc, aspect_hint=asp,
            ))
        db.session.commit()

        # 8. Visitor Information
        if True:
            vinfo = [
                ("Emergency", "National Emergency Helpline (All-in-One)", "Immediate dispatch for police, fire, and ambulance across Nashik District.", "112", "District Wide", "24/7", "Verified", "Dec 2026"),
                ("Help Centre", "MTDC Tourist Information Centre", "Official Maharashtra Tourism assistance desk for maps, certified guides, and accommodation referrals.", "+91 253 257 0059", "Old Agra Road, Golf Club Ground, Nashik", "10:00 AM – 06:00 PM", "Verified", "Dec 2026"),
                ("Hospital", "Nashik District Civil Hospital", "Major government multi-specialty hospital with 24-hour trauma and emergency care.", "+91 253 257 2386", "Trimbak Road, Nashik 422002", "24/7 Emergency", "Verified", "Dec 2026"),
                ("Police", "Panchavati & Ramkund Police Station", "Dedicated heritage-zone policing and tourist safety unit near the Godavari ghats.", "+91 253 251 2244", "Panchavati, Nashik 422003", "24/7", "Verified", "Dec 2026"),
                ("Transport", "Nashik Road Railway Station (NK)", "Primary rail gateway linking Mumbai, Pune, Delhi, and Hyderabad with prepaid auto stand.", "139 (Rail Enquiry)", "Nashik Road, Nashik 422101", "24/7", "Verified", "Dec 2026"),
                ("Parking", "Trimbakeshwar & Pandavleni Visitor Parking", "Designated multi-vehicle parking lots with shuttle access during peak festival days.", "On-site Attendant", "Near Temple Gate / Cave Base", "05:30 AM – 09:00 PM", "Needs Verification", "Oct 2026"),
                ("Accessibility", "Senior & Wheelchair Assistance", "Ramps available at Muktidham, Sula Vineyards, and lower courtyards of Kalaram Temple. Hill caves involve stepped climbs.", "+91 253 257 0059", "Selected Heritage Sites", "During Opening Hours", "Needs Verification", "Oct 2026"),
                ("Guidelines", "Temple Dress Code & Etiquette", "Modest attire recommended at Trimbakeshwar, Kalaram, and Ramkund. Photography inside inner sanctums is restricted.", "—", "All Religious Sites", "Always Active", "Verified", "Dec 2026"),
                ("Rules", "Eco-Heritage Conservation Rules", "Plastic-free zone around Pandavleni Caves, Anjaneri, and Dugarwadi Waterfall. Littering invites municipal fines.", "—", "All Forts & Nature Parks", "Always Active", "Verified", "Dec 2026"),
                ("Accommodation", "Approved Heritage & Vineyard Stays", "Verified boutique resorts on Gangapur Road and clean pilgrim guesthouses near Panchavati and CBS.", "+91 253 257 0059", "Gangapur Road & Panchavati", "24/7 Check-in", "Verified", "Dec 2026"),
                ("Restaurant", "Authentic Nashik Dining Hubs", "Hygienic traditional thali restaurants, wood-fired Misal pav kitchens, and vineyard bistros.", "—", "College Road, Panchavati & Gangapur Rd", "08:00 AM – 11:00 PM", "Verified", "Dec 2026"),
            ]
            for cat, title, desc, num, addr, hrs, status, lv in vinfo:
                if not VisitorInformation.query.filter_by(title=title).first():
                    db.session.add(VisitorInformation(
                        category=cat, title=title, description=desc, contact_number=num,
                        address=addr, hours=hrs, verification_status=status, last_verified=lv,
                    ))
            db.session.commit()

        # 9. Reviews
        if Review.query.count() == 0:
            sample_reviews = [
                ("Trimbakeshwar Temple", 5, "Deeply serene dawn architecture",
                 "Arriving at 5:45 AM with the mist hanging over Brahmagiri hills was unforgettable. The black basalt carvings glowed under the morning lamps."),
                ("Pandavleni Caves", 5, "A window into 2,000 years of history",
                 "The morning climb is gentle and the Brahmi inscriptions in Cave 3 are remarkably clear. Give yourself at least two unhurried hours here."),
                ("Anjaneri Fort", 5, "Breathtaking monsoon ridge views",
                 "Sweeping green plateau, calm hilltop lake, and unforgettable panoramic views. Wear proper trekking shoes during the rains."),
                ("Sula Vineyards", 4, "Relaxing sunset over the vines",
                 "Great ambience, friendly tasting tour guides, and lovely evening views towards Gangapur hills."),
            ]
            for aname, rating, title, comment in sample_reviews:
                attr = attr_map.get(aname)
                if attr:
                    db.session.add(Review(
                        user_id=traveler.id, attraction_id=attr.id,
                        rating=rating, title=title, comment=comment, is_approved=True,
                    ))
            db.session.commit()
            for attr in attr_map.values():
                attr.recalculate_rating()
            db.session.commit()

        # 10. Sample Saved Itinerary
        if Itinerary.query.count() == 0:
            start = date.today() + timedelta(days=7)
            itin = Itinerary(
                user_id=traveler.id,
                destination_id=dest_map["Panchavati & Old Nashik"].id,
                title="Classic 2-Day Nashik Heritage Trail",
                start_date=start,
                end_date=start + timedelta(days=1),
                travelers_count=2,
                notes="Relaxed pace combining temples, rock-cut caves, and evening lakeside sunset.",
                estimated_budget=1450.0,
                estimated_distance_km=68.5,
            )
            db.session.add(itin)
            db.session.flush()

            d1 = ItineraryDay(itinerary_id=itin.id, day_number=1, day_date=start, theme="Sacred Panchavati & Ancient Caves")
            d2 = ItineraryDay(itinerary_id=itin.id, day_number=2, day_date=start + timedelta(days=1), theme="Trimbakeshwar & Wine Country Sunset")
            db.session.add_all([d1, d2])
            db.session.flush()

            db.session.add_all([
                ItineraryStop(day_id=d1.id, attraction_id=attr_map["Kalaram Temple"].id, stop_order=1, start_time="08:00", duration_hrs=1.0, estimated_cost=0, distance_from_prev_km=0, notes="Morning prayers & quiet stone courtyard."),
                ItineraryStop(day_id=d1.id, attraction_id=attr_map["Pandavleni Caves"].id, stop_order=2, start_time="10:30", duration_hrs=2.0, estimated_cost=50, distance_from_prev_km=9.5, notes="Explore Caves 3, 10, and 18 inscriptions."),
                ItineraryStop(day_id=d1.id, attraction_id=attr_map["Ramkund & Panchavati Ghats"].id, stop_order=3, start_time="17:45", duration_hrs=1.5, estimated_cost=50, distance_from_prev_km=8.5, notes="Stay for the dusk Godavari Maha Aarti."),
                ItineraryStop(day_id=d2.id, attraction_id=attr_map["Trimbakeshwar Temple"].id, stop_order=1, start_time="07:00", duration_hrs=2.5, estimated_cost=200, distance_from_prev_km=28.0, notes="Visit Kushavarta Kund after darshan."),
                ItineraryStop(day_id=d2.id, attraction_id=attr_map["Sula Vineyards"].id, stop_order=2, start_time="15:30", duration_hrs=3.0, estimated_cost=1000, distance_from_prev_km=22.5, notes="Cellar tour & sunset terrace."),
            ])
            db.session.commit()

        print("✅ Nashik Heritage Explorer database seeded successfully!")
        print("   Admin login   : admin@nashikheritage.in / Admin@123")
        print("   Traveler login: traveler@nashikheritage.in / Travel@123")


if __name__ == "__main__":
    seed()
