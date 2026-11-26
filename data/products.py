PRODUCTS = [
    {
        "id": "tshirt_1",
        "category": "tshirts",
        "name": "ФУТБОЛКА 'DEAR LORD'",
        "price": 6000,
        "description": "Whenever you’re lost, it’ll find you in the darkest corners of your soul…",
        "sizes": ["S", "M", "L",],
        "photo": "images/tshirt_1.jpg",
    },
    {
        "id": "tshirt_2",
        "category": "tshirts",
        "name": "ФУТБОЛКА 'CROSS'",
        "price": 6000,
        "description": "Fortis is something that lives inside your. It helps you wake up every f*cking morning, do your duties and move forward trough the darkness. Fortis is your inner sword.",
        "sizes": ["XS", "S", "M"],
        "photo": "images/tshirt_2.jpg",
    },
    {
        "id": "tshirt_3",
        "category": "tshirts",
        "name": "ФУТБОЛКА 'EXISTENTIAL INTERSECTION №XVII'",
        "price": 6000,
        "description": "XVII smells like tobacco. They are similar to the august heat, languishing, sexually aroused sight. Smell like a ‘jazz club’, like freedom, strain. They, they are ecstasy and you are lost in this ecstasy…",
        "sizes": ["XS", "S", "M"],
        "photo": "images/tshirt_3.jpg",
    },
    {
        "id": "top_1",
        "category": "tops",
        "name": "ТОП 'PURE ANGEL'",
        "price": 5000,
        "description": "You’re blessed with strength, besides living under the certain circumstances of darkness you’re still pure. Pure angel.",
        "sizes": ["S", "M", "L"],
        "photo": "images/top_1.jpg",
    },
    {
        "id": "top_2",
        "category": "tops",
        "name": "ТОП 'SMOKING HEALS'",
        "price": 4500,
        "description": "Rituals exists not only in magic. Everyday we hold hundreds of our personal rituals. Staying in tobacco sense, breathing poisonous fumes and healing our souls.",
        "sizes": ["S", "M", "L"],
        "photo": "images/top_2.jpg",
    },
    {
        "id": "dress",
        "category": "dresses",
        "name": "ПЛАТЬЕ 'TENSION'",
        "price": 14900,
        "description": "TENSION, SEXUALITY, STRENGTH",
        "sizes": ["S", "M", "L"],
        "photo": "images/dress_1.jpg",
    },

]

def get_product(product_id: str) -> dict | None:
    return next((p for p in PRODUCTS if p["id"] == product_id), None)
