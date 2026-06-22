"""
SmartReco AI — Data Generation
Generates realistic e-commerce datasets for ML training
"""
import json
import random
import numpy as np
from datetime import datetime, timedelta

random.seed(42)
np.random.seed(42)

# ── Product Catalog ──────────────────────────────────────────────────────────

CATEGORIES = {
    "Electronics": {
        "icon": "💻",
        "products": [
            {"name": "ProBook Ultra 15 Laptop", "brand": "TechCore", "price": 1299.99, "img": "laptop"},
            {"name": "Wireless Noise-Cancel Headphones", "brand": "SoundWave", "price": 349.99, "img": "headphones"},
            {"name": "4K OLED Smart TV 55\"", "brand": "VisionX", "price": 899.99, "img": "tv"},
            {"name": "Mechanical Gaming Keyboard", "brand": "KeyForge", "price": 129.99, "img": "keyboard"},
            {"name": "USB-C Hub 10-in-1", "brand": "ConnectPro", "price": 59.99, "img": "hub"},
            {"name": "Wireless Charging Pad", "brand": "PowerDock", "price": 39.99, "img": "charger"},
            {"name": "Portable SSD 2TB", "brand": "SpeedStore", "price": 159.99, "img": "ssd"},
            {"name": "Webcam 4K Pro", "brand": "ClearView", "price": 199.99, "img": "webcam"},
            {"name": "Ergonomic Mouse", "brand": "ComfortClick", "price": 79.99, "img": "mouse"},
            {"name": "Smart Speaker Mini", "brand": "EchoNest", "price": 49.99, "img": "speaker"},
        ]
    },
    "Books": {
        "icon": "📚",
        "products": [
            {"name": "Clean Code: A Handbook", "brand": "TechPress", "price": 34.99, "img": "book"},
            {"name": "The Pragmatic Programmer", "brand": "DevBooks", "price": 39.99, "img": "book"},
            {"name": "Designing Data-Intensive Apps", "brand": "O'Reilly", "price": 49.99, "img": "book"},
            {"name": "Deep Learning with Python", "brand": "Manning", "price": 44.99, "img": "book"},
            {"name": "System Design Interview", "brand": "BytePress", "price": 32.99, "img": "book"},
            {"name": "The Art of Problem Solving", "brand": "AoPS", "price": 29.99, "img": "book"},
            {"name": "Atomic Habits", "brand": "Penguin", "price": 17.99, "img": "book"},
            {"name": "Zero to One: Startup Notes", "brand": "Crown", "price": 19.99, "img": "book"},
        ]
    },
    "Home & Kitchen": {
        "icon": "🏠",
        "products": [
            {"name": "Smart Coffee Maker Pro", "brand": "BrewMaster", "price": 129.99, "img": "coffee"},
            {"name": "Air Purifier HEPA 360", "brand": "PureAir", "price": 199.99, "img": "purifier"},
            {"name": "Instant Pot 7-in-1 Cooker", "brand": "InstaCook", "price": 89.99, "img": "instapot"},
            {"name": "Robot Vacuum & Mop", "brand": "CleanBot", "price": 299.99, "img": "vacuum"},
            {"name": "Standing Desk Converter", "brand": "ErgoWork", "price": 249.99, "img": "desk"},
            {"name": "Smart LED Strip Lights", "brand": "GlowHome", "price": 29.99, "img": "lights"},
            {"name": "Blender High-Performance", "brand": "VitaMix", "price": 179.99, "img": "blender"},
            {"name": "Cast Iron Cookware Set", "brand": "IronChef", "price": 89.99, "img": "cookware"},
        ]
    },
    "Sports & Fitness": {
        "icon": "🏋️",
        "products": [
            {"name": "Adjustable Dumbbell Set", "brand": "IronFlex", "price": 249.99, "img": "dumbbell"},
            {"name": "Yoga Mat Premium 6mm", "brand": "ZenFlow", "price": 49.99, "img": "yoga"},
            {"name": "Smart Fitness Tracker", "brand": "FitPulse", "price": 129.99, "img": "tracker"},
            {"name": "Resistance Band Set (5 levels)", "brand": "BandPro", "price": 34.99, "img": "bands"},
            {"name": "Foam Roller Deep Tissue", "brand": "RecoveryPro", "price": 29.99, "img": "foam"},
            {"name": "Treadmill Foldable Smart", "brand": "RunTech", "price": 599.99, "img": "treadmill"},
            {"name": "Pull-Up Bar Doorframe", "brand": "StrengthBar", "price": 39.99, "img": "pullup"},
        ]
    },
    "Beauty & Health": {
        "icon": "✨",
        "products": [
            {"name": "Vitamin C Serum 20%", "brand": "GlowLab", "price": 29.99, "img": "serum"},
            {"name": "Electric Toothbrush Pro", "brand": "SmileCare", "price": 79.99, "img": "toothbrush"},
            {"name": "Sunscreen SPF 50+ Daily", "brand": "SunShield", "price": 19.99, "img": "sunscreen"},
            {"name": "Hair Dryer Ionic 2200W", "brand": "SilkDry", "price": 89.99, "img": "hairdryer"},
            {"name": "Multivitamin Daily Pack", "brand": "NutriCore", "price": 24.99, "img": "vitamins"},
            {"name": "Face Moisturizer SPF 30", "brand": "DermaClear", "price": 34.99, "img": "moisturizer"},
        ]
    },
    "Gaming": {
        "icon": "🎮",
        "products": [
            {"name": "Gaming Controller Pro Wireless", "brand": "PlayEdge", "price": 69.99, "img": "controller"},
            {"name": "Gaming Chair Ergonomic", "brand": "ComfortGames", "price": 299.99, "img": "gchair"},
            {"name": "Monitor 27\" 165Hz Gaming", "brand": "FPSView", "price": 349.99, "img": "monitor"},
            {"name": "Gaming Headset 7.1 Surround", "brand": "HearAll", "price": 99.99, "img": "gheadset"},
            {"name": "RGB Gaming Mouse Pad XL", "brand": "LitSurface", "price": 39.99, "img": "mousepad"},
            {"name": "Capture Card 4K HDMI", "brand": "StreamPro", "price": 149.99, "img": "capture"},
        ]
    }
}

def build_product_catalog():
    products = []
    pid = 1
    for cat, data in CATEGORIES.items():
        for p in data["products"]:
            rating_base = round(random.uniform(3.8, 4.9), 1)
            reviews = random.randint(45, 8500)
            discount = random.choice([0, 0, 0, 5, 10, 15, 20, 25])
            products.append({
                "id": pid,
                "name": p["name"],
                "brand": p["brand"],
                "category": cat,
                "category_icon": data["icon"],
                "price": p["price"],
                "original_price": round(p["price"] / (1 - discount/100), 2) if discount else p["price"],
                "discount": discount,
                "rating": rating_base,
                "review_count": reviews,
                "img_type": p["img"],
                "in_stock": random.random() > 0.08,
                "prime": random.random() > 0.3,
                "tags": random.sample(["bestseller", "new", "trending", "deal", "award"], k=random.randint(0, 2))
            })
            pid += 1
    return products

def build_users(n=120):
    first = ["Alice", "Bob", "Carol", "David", "Emma", "Frank", "Grace", "Henry", "Iris", "Jack",
             "Karen", "Leo", "Mia", "Noah", "Olivia", "Paul", "Quinn", "Rachel", "Sam", "Tara",
             "Uma", "Victor", "Wendy", "Xander", "Yara", "Zoe", "Aryan", "Bella", "Carlos", "Diana",
             "Ethan", "Fiona", "George", "Hannah", "Ivan", "Julia", "Kevin", "Laura", "Mike", "Nina"]
    last = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Wilson",
            "Moore", "Taylor", "Anderson", "Thomas", "Jackson", "White", "Harris", "Martin", "Thompson",
            "Martinez", "Robinson", "Clark", "Rodriguez", "Lewis", "Lee", "Walker", "Hall", "Allen", "Young"]

    personas = [
        {"type": "tech_enthusiast", "pref_cats": ["Electronics", "Gaming"], "weight": 0.3},
        {"type": "bookworm", "pref_cats": ["Books", "Electronics"], "weight": 0.2},
        {"type": "fitness_buff", "pref_cats": ["Sports & Fitness", "Beauty & Health"], "weight": 0.2},
        {"type": "home_maker", "pref_cats": ["Home & Kitchen", "Beauty & Health"], "weight": 0.15},
        {"type": "casual_gamer", "pref_cats": ["Gaming", "Electronics"], "weight": 0.15},
    ]

    users = []
    for i in range(1, n + 1):
        persona = random.choices(personas, weights=[p["weight"] for p in personas])[0]
        users.append({
            "id": i,
            "name": f"{random.choice(first)} {random.choice(last)}",
            "email": f"user{i}@example.com",
            "persona": persona["type"],
            "preferred_categories": persona["pref_cats"],
            "joined": (datetime.now() - timedelta(days=random.randint(30, 1000))).strftime("%Y-%m-%d"),
            "orders": random.randint(1, 45)
        })
    return users

def build_interactions(users, products):
    interactions = []
    iid = 1
    for user in users:
        pref_cats = user["preferred_categories"]
        n_interact = random.randint(8, 35)

        for _ in range(n_interact):
            # Bias toward preferred categories
            if random.random() < 0.72:
                cat_products = [p for p in products if p["category"] in pref_cats]
            else:
                cat_products = products

            if not cat_products:
                continue
            product = random.choice(cat_products)

            # Rating influenced by product quality + noise
            base = product["rating"]
            rating = round(min(5.0, max(1.0, random.gauss(base - 0.3, 0.7))), 1)
            rating = round(rating * 2) / 2  # round to 0.5 steps

            interaction_type = random.choices(
                ["view", "view", "view", "cart", "purchase"],
                weights=[30, 20, 10, 20, 20]
            )[0]

            interactions.append({
                "id": iid,
                "user_id": user["id"],
                "product_id": product["id"],
                "rating": rating,
                "interaction_type": interaction_type,
                "timestamp": (datetime.now() - timedelta(
                    days=random.randint(0, 365),
                    hours=random.randint(0, 23)
                )).strftime("%Y-%m-%d %H:%M:%S")
            })
            iid += 1

    return interactions

if __name__ == "__main__":
    products = build_product_catalog()
    users = build_users(120)
    interactions = build_interactions(users, products)

    with open("data/products.json", "w") as f:
        json.dump(products, f, indent=2)
    with open("data/users.json", "w") as f:
        json.dump(users, f, indent=2)
    with open("data/interactions.json", "w") as f:
        json.dump(interactions, f, indent=2)

    print(f"✅ Generated {len(products)} products, {len(users)} users, {len(interactions)} interactions")
