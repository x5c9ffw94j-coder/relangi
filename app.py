from __future__ import annotations

import json
import random
import sqlite3
from datetime import datetime, timedelta
from functools import wraps
from pathlib import Path

from flask import Flask, flash, g, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash


BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "instance" / "relangi_rms.db"

app = Flask(__name__)
app.config["SECRET_KEY"] = "restaurant-relangi-dev"
app.config["GITHUB_URL"] = "https://github.com/premkumar/restaurant-management-system"

ITEM_IMAGE_MAP = {
    "Relangi Special Biryani": "https://images.unsplash.com/photo-1701579231349-d7459c40919d?auto=format&fit=crop&w=1200&q=80",
    "Relangi Mutton Dum Biryani": "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?auto=format&fit=crop&w=1200&q=80",
    "Relangi Chicken 65 Platter": "https://images.unsplash.com/photo-1628294895950-9805252327bc?auto=format&fit=crop&w=1200&q=80",
    "Relangi Coastal Prawn Roast": "https://images.unsplash.com/photo-1565680018434-b513d5e5fd47?auto=format&fit=crop&w=1200&q=80",
    "Relangi Fish Fry": "https://images.unsplash.com/photo-1510130387422-82bed34b37e9?auto=format&fit=crop&w=1200&q=80",
    "Relangi Prawn Biryani": "https://images.unsplash.com/photo-1625944525533-473f1b3d54b3?auto=format&fit=crop&w=1200&q=80",
    "Relangi Crocodile Pepper Fry": "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&w=1200&q=80",
    "Relangi Tandoori Paneer Feast": "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?auto=format&fit=crop&w=1200&q=80",
    "Relangi Masala Cola": "https://images.unsplash.com/photo-1556679343-c7306c1976bc?auto=format&fit=crop&w=1200&q=80",
    "Relangi Royal Falooda": "https://images.unsplash.com/photo-1601050690597-df0568f70950?auto=format&fit=crop&w=1200&q=80",
    "Potti2 Noodles": "https://images.unsplash.com/photo-1617093727343-374698b1b08d?auto=format&fit=crop&w=1200&q=80",
    "Bird Fry": "https://images.unsplash.com/photo-1518492104633-130d0cc84637?auto=format&fit=crop&w=1200&q=80",
    "Snake Soup": "https://images.unsplash.com/photo-1547592180-85f173990554?auto=format&fit=crop&w=1200&q=80",
    "Snake Fry": "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&w=1200&q=80",
    "Snake Pepper Roast": "https://images.unsplash.com/photo-1604908176997-431af7d8f7c6?auto=format&fit=crop&w=1200&q=80",
    "Coastal Fish Fry": "https://images.unsplash.com/photo-1611599537845-1c7aca0091c0?auto=format&fit=crop&w=1200&q=80",
    "Paneer Pepper Roast": "https://images.unsplash.com/photo-1567188040759-fb8a883dc6d8?auto=format&fit=crop&w=1200&q=80",
    "Gongura Chicken Curry": "https://images.unsplash.com/photo-1604908176997-431af7d8f7c6?auto=format&fit=crop&w=1200&q=80",
    "Filter Coffee": "https://images.unsplash.com/photo-1509042239860-f550ce710b93?auto=format&fit=crop&w=1200&q=80",
    "Mutton Rogan Josh": "https://images.unsplash.com/photo-1545247181-516773cae754?auto=format&fit=crop&w=1200&q=80",
    "Mutton Keema Kulcha": "https://images.unsplash.com/photo-1565557623262-b51c2513a641?auto=format&fit=crop&w=1200&q=80",
    "Farmhouse Pizza": "https://images.unsplash.com/photo-1513104890138-7c749659a591?auto=format&fit=crop&w=1200&q=80",
    "Margherita Pizza": "https://images.unsplash.com/photo-1604382355076-af4b0eb60143?auto=format&fit=crop&w=1200&q=80",
    "Chicken Tikka Pizza": "https://images.unsplash.com/photo-1594007654729-407eedc4be65?auto=format&fit=crop&w=1200&q=80",
    "Tandoori Wings": "https://images.unsplash.com/photo-1562967914-608f82629710?auto=format&fit=crop&w=1200&q=80",
    "Butter Naan": "https://images.unsplash.com/photo-1613292443284-8d10ef9383fe?auto=format&fit=crop&w=1200&q=80",
    "Chocolate Brownie": "https://images.unsplash.com/photo-1606313564200-e75d5e30476c?auto=format&fit=crop&w=1200&q=80",
    "Mango Lassi": "https://images.unsplash.com/photo-1623065422902-30a2d299bbe4?auto=format&fit=crop&w=1200&q=80",
    "Virgin Mojito": "https://images.unsplash.com/photo-1513558161293-cdaf765ed2fd?auto=format&fit=crop&w=1200&q=80",
    "Blue Lagoon Mocktail": "https://images.unsplash.com/photo-1514362545857-3bc16c4c7d1b?auto=format&fit=crop&w=1200&q=80",
    "Watermelon Mint Cooler": "https://images.unsplash.com/photo-1497534446932-c925b458314e?auto=format&fit=crop&w=1200&q=80",
    "Pineapple Ginger Fizz": "https://images.unsplash.com/photo-1536935338788-846bb9981813?auto=format&fit=crop&w=1200&q=80",
    "Strawberry Lemon Spritzer": "https://images.unsplash.com/photo-1551024709-8f23befc6cf7?auto=format&fit=crop&w=1200&q=80",
    "Peri Peri Fries": "https://images.unsplash.com/photo-1573080496219-bb080dd4f877?auto=format&fit=crop&w=1200&q=80",
    "Hara Bhara Kebab": "https://images.unsplash.com/photo-1603360946369-dc9bb6258143?auto=format&fit=crop&w=1200&q=80",
    "Sizzling Brownie Sundae": "https://images.unsplash.com/photo-1563805042-7684c019e1cb?auto=format&fit=crop&w=1200&q=80",
}

CATEGORY_IMAGE_MAP = {
    "Signature Dishes": "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?auto=format&fit=crop&w=1200&q=80",
    "Seafood Specials": "https://images.unsplash.com/photo-1510130387422-82bed34b37e9?auto=format&fit=crop&w=1200&q=80",
    "Exotic Specials": "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&w=1200&q=80",
    "Noodles": "https://images.unsplash.com/photo-1617093727343-374698b1b08d?auto=format&fit=crop&w=1200&q=80",
    "Main Course": "https://images.unsplash.com/photo-1514933651103-005eec06c04b?auto=format&fit=crop&w=1200&q=80",
    "Starters": "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&w=1200&q=80",
    "Veg Specials": "https://images.unsplash.com/photo-1601050690597-df0568f70950?auto=format&fit=crop&w=1200&q=80",
    "Beverages": "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?auto=format&fit=crop&w=1200&q=80",
    "Mutton Specials": "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&w=1200&q=80",
    "Pizza": "https://images.unsplash.com/photo-1513104890138-7c749659a591?auto=format&fit=crop&w=1200&q=80",
    "Breads": "https://images.unsplash.com/photo-1613292443284-8d10ef9383fe?auto=format&fit=crop&w=1200&q=80",
    "Desserts": "https://images.unsplash.com/photo-1551024601-bec78aea704b?auto=format&fit=crop&w=1200&q=80",
    "Mocktails": "https://images.unsplash.com/photo-1513558161293-cdaf765ed2fd?auto=format&fit=crop&w=1200&q=80",
}

MENU_SEED_ITEMS = [
    ("Relangi Special Biryani", "Main Course", 320, "Available"),
    ("Relangi Mutton Dum Biryani", "Signature Dishes", 460, "Available"),
    ("Relangi Chicken 65 Platter", "Signature Dishes", 340, "Available"),
    ("Relangi Coastal Prawn Roast", "Signature Dishes", 390, "Available"),
    ("Relangi Fish Fry", "Seafood Specials", 360, "Available"),
    ("Relangi Prawn Biryani", "Seafood Specials", 440, "Available"),
    ("Relangi Crocodile Pepper Fry", "Exotic Specials", 520, "Available"),
    ("Potti2 Noodles", "Noodles", 230, "Available"),
    ("Bird Fry", "Exotic Specials", 380, "Available"),
    ("Snake Soup", "Exotic Specials", 260, "Available"),
    ("Snake Fry", "Exotic Specials", 410, "Available"),
    ("Snake Pepper Roast", "Exotic Specials", 450, "Available"),
    ("Relangi Tandoori Paneer Feast", "Signature Dishes", 310, "Available"),
    ("Coastal Fish Fry", "Starters", 280, "Available"),
    ("Paneer Pepper Roast", "Veg Specials", 240, "Limited"),
    ("Gongura Chicken Curry", "Main Course", 300, "Available"),
    ("Filter Coffee", "Beverages", 80, "Available"),
    ("Mutton Rogan Josh", "Mutton Specials", 420, "Available"),
    ("Mutton Keema Kulcha", "Mutton Specials", 360, "Available"),
    ("Farmhouse Pizza", "Pizza", 310, "Available"),
    ("Margherita Pizza", "Pizza", 260, "Available"),
    ("Chicken Tikka Pizza", "Pizza", 340, "Available"),
    ("Tandoori Wings", "Starters", 290, "Available"),
    ("Butter Naan", "Breads", 60, "Available"),
    ("Chocolate Brownie", "Desserts", 180, "Available"),
    ("Mango Lassi", "Beverages", 120, "Available"),
    ("Virgin Mojito", "Mocktails", 140, "Available"),
    ("Blue Lagoon Mocktail", "Mocktails", 160, "Available"),
    ("Watermelon Mint Cooler", "Mocktails", 150, "Available"),
    ("Pineapple Ginger Fizz", "Mocktails", 155, "Available"),
    ("Strawberry Lemon Spritzer", "Mocktails", 165, "Available"),
    ("Relangi Masala Cola", "Mocktails", 175, "Available"),
    ("Peri Peri Fries", "Starters", 190, "Available"),
    ("Hara Bhara Kebab", "Starters", 220, "Available"),
    ("Sizzling Brownie Sundae", "Desserts", 240, "Available"),
    ("Relangi Royal Falooda", "Desserts", 210, "Available"),
]

GALLERY_IMAGES = [
    {
        "title": "Candlelit dining hall",
        "caption": "A warm room made for family dinners and long evening conversations.",
        "url": "https://images.unsplash.com/photo-1552566626-52f8b828add9?auto=format&fit=crop&w=1400&q=80",
    },
    {
        "title": "Signature seafood plate",
        "caption": "Coastal flavors with crisp textures, bright spice, and rich finish.",
        "url": "https://images.unsplash.com/photo-1559847844-5315695dadae?auto=format&fit=crop&w=1400&q=80",
    },
    {
        "title": "Chef-plated mains",
        "caption": "Festive presentation for biryani nights, specials, and celebrations.",
        "url": "https://images.unsplash.com/photo-1546833999-b9f581a1996d?auto=format&fit=crop&w=1400&q=80",
    },
]

ITEM_DETAILS_MAP = {
    "Relangi Special Biryani": {
        "rating": 4.6,
        "reviews": 320,
        "description": "House biryani layered with fragrant rice, masala, and slow-cooked meat flavor.",
        "badge": "Bestseller",
        "food_type": "Non-Veg",
        "prep_time": "24 mins",
    },
    "Relangi Mutton Dum Biryani": {
        "rating": 4.8,
        "reviews": 410,
        "description": "Relangi signature dum biryani with tender mutton, saffron rice, and deep spice notes.",
        "badge": "Signature",
        "food_type": "Non-Veg",
        "prep_time": "30 mins",
    },
    "Relangi Chicken 65 Platter": {
        "rating": 4.5,
        "reviews": 260,
        "description": "Crisp chicken 65 served as a shareable platter with onions, lemon, and house dip.",
        "badge": "Top Rated",
        "food_type": "Non-Veg",
        "prep_time": "18 mins",
    },
    "Relangi Coastal Prawn Roast": {
        "rating": 4.7,
        "reviews": 188,
        "description": "Juicy prawns tossed in a fiery coastal masala finished with curry leaves.",
        "badge": "Chef Pick",
        "food_type": "Non-Veg",
        "prep_time": "22 mins",
        "cuisine": "Coastal Andhra",
        "offer_text": "15% OFF up to Rs. 120",
        "is_bestseller": True,
        "is_customizable": True,
        "spice_level": "Spicy",
        "serves": "Serves 2",
    },
    "Relangi Fish Fry": {
        "rating": 4.6,
        "reviews": 214,
        "description": "Crisp pan-fried fish marinated in Relangi masala with lemon and onion salad.",
        "badge": "Seafood Bestseller",
        "food_type": "Non-Veg",
        "prep_time": "21 mins",
        "cuisine": "Seafood",
        "offer_text": "10% OFF up to Rs. 90",
        "is_bestseller": True,
        "is_customizable": True,
        "spice_level": "Medium Spicy",
        "serves": "Serves 1-2",
    },
    "Relangi Prawn Biryani": {
        "rating": 4.7,
        "reviews": 246,
        "description": "Fragrant biryani layered with masala prawns, basmati rice, and coastal aromatics.",
        "badge": "Trending",
        "food_type": "Non-Veg",
        "prep_time": "28 mins",
        "cuisine": "Seafood Biryani",
        "offer_text": "20% OFF up to Rs. 125",
        "is_bestseller": True,
        "is_customizable": True,
        "spice_level": "Spicy",
        "serves": "Serves 2",
    },
    "Relangi Crocodile Pepper Fry": {
        "rating": 4.1,
        "reviews": 58,
        "description": "An exotic house special tossed in black pepper, curry leaf, and roasted spice blend.",
        "badge": "Chef Special",
        "food_type": "Non-Veg",
        "prep_time": "26 mins",
        "cuisine": "Exotic Grill",
        "offer_text": "Limited dish",
        "is_bestseller": False,
        "is_customizable": False,
        "spice_level": "Hot",
        "serves": "Serves 1",
    },
    "Potti2 Noodles": {
        "rating": 4.3,
        "reviews": 137,
        "description": "Street-style wok noodles tossed with crunchy vegetables, sauces, and a smoky finish.",
        "badge": "Quick Bite",
        "food_type": "Veg",
        "prep_time": "14 mins",
        "cuisine": "Indo-Chinese",
        "offer_text": "15% OFF up to Rs. 70",
        "is_bestseller": False,
        "is_customizable": True,
        "spice_level": "Medium",
        "serves": "Serves 1",
    },
    "Bird Fry": {
        "rating": 4.2,
        "reviews": 92,
        "description": "Spicy pan-fried bird meat tossed with onion, curry leaf, and pepper masala.",
        "badge": "Exotic Pick",
        "food_type": "Non-Veg",
        "prep_time": "19 mins",
        "cuisine": "Exotic Andhra",
        "offer_text": "10% OFF up to Rs. 80",
        "is_bestseller": False,
        "is_customizable": False,
        "spice_level": "Hot",
        "serves": "Serves 1",
    },
    "Snake Soup": {
        "rating": 4.0,
        "reviews": 44,
        "description": "A bold house soup with pepper broth, herbs, and slow-simmered exotic meat.",
        "badge": "Rare Dish",
        "food_type": "Non-Veg",
        "prep_time": "18 mins",
        "cuisine": "Exotic Broth",
        "offer_text": "Chef's recommendation",
        "is_bestseller": False,
        "is_customizable": False,
        "spice_level": "Medium",
        "serves": "Serves 1",
    },
    "Snake Fry": {
        "rating": 4.1,
        "reviews": 39,
        "description": "Exotic meat stir-fried with onion, curry leaf, and a sharp Andhra masala finish.",
        "badge": "Chef Special",
        "food_type": "Non-Veg",
        "prep_time": "21 mins",
        "cuisine": "Exotic Andhra",
        "offer_text": "Limited dish",
        "is_bestseller": False,
        "is_customizable": False,
        "spice_level": "Hot",
        "serves": "Serves 1",
    },
    "Snake Pepper Roast": {
        "rating": 4.2,
        "reviews": 36,
        "description": "Dry-roasted exotic meat tossed in black pepper, shallots, and roasted spice blend.",
        "badge": "Hot Seller",
        "food_type": "Non-Veg",
        "prep_time": "23 mins",
        "cuisine": "Exotic Roast",
        "offer_text": "10% OFF up to Rs. 90",
        "is_bestseller": False,
        "is_customizable": False,
        "spice_level": "Extra Hot",
        "serves": "Serves 1",
    },
    "Relangi Tandoori Paneer Feast": {
        "rating": 4.4,
        "reviews": 210,
        "description": "Tandoor-charred paneer cubes with peppers and a smoky house marinade.",
        "badge": "Popular",
        "food_type": "Veg",
        "prep_time": "20 mins",
    },
    "Coastal Fish Fry": {
        "rating": 4.3,
        "reviews": 174,
        "description": "Golden-fried fish fillets with a coastal spice crust and lemon on the side.",
        "badge": "Popular",
        "food_type": "Non-Veg",
        "prep_time": "19 mins",
    },
    "Paneer Pepper Roast": {
        "rating": 4.2,
        "reviews": 145,
        "description": "Pepper-forward paneer roast with caramelized onions and roasted capsicum.",
        "badge": "Veg Favourite",
        "food_type": "Veg",
        "prep_time": "17 mins",
    },
    "Gongura Chicken Curry": {
        "rating": 4.5,
        "reviews": 231,
        "description": "Tangy gongura-based chicken curry with rich Andhra-style masala depth.",
        "badge": "Spicy Hit",
        "food_type": "Non-Veg",
        "prep_time": "23 mins",
    },
    "Filter Coffee": {
        "rating": 4.4,
        "reviews": 112,
        "description": "Strong South Indian filter coffee with a smooth, aromatic finish.",
        "badge": "Classic",
        "food_type": "Beverage",
        "prep_time": "8 mins",
    },
    "Mutton Rogan Josh": {
        "rating": 4.6,
        "reviews": 203,
        "description": "Rich mutton curry with slow-cooked gravy and aromatic whole spices.",
        "badge": "Bestseller",
        "food_type": "Non-Veg",
        "prep_time": "28 mins",
    },
    "Mutton Keema Kulcha": {
        "rating": 4.5,
        "reviews": 154,
        "description": "Spiced keema served with buttery kulcha for a hearty meal combo.",
        "badge": "Hearty Combo",
        "food_type": "Non-Veg",
        "prep_time": "21 mins",
    },
    "Farmhouse Pizza": {
        "rating": 4.3,
        "reviews": 284,
        "description": "Loaded pizza with peppers, onions, mushrooms, and bubbling cheese.",
        "badge": "Crowd Favourite",
        "food_type": "Veg",
        "prep_time": "20 mins",
    },
    "Margherita Pizza": {
        "rating": 4.1,
        "reviews": 196,
        "description": "Simple cheese-forward pizza with classic tomato sauce and basil notes.",
        "badge": "Classic",
        "food_type": "Veg",
        "prep_time": "16 mins",
    },
    "Chicken Tikka Pizza": {
        "rating": 4.4,
        "reviews": 244,
        "description": "Fusion pizza topped with tikka-spiced chicken, onions, and melty cheese.",
        "badge": "Fusion Pick",
        "food_type": "Non-Veg",
        "prep_time": "21 mins",
    },
    "Tandoori Wings": {
        "rating": 4.5,
        "reviews": 170,
        "description": "Smoky wings marinated in tandoori spices and char-grilled to finish.",
        "badge": "Hot Seller",
        "food_type": "Non-Veg",
        "prep_time": "18 mins",
    },
    "Butter Naan": {
        "rating": 4.2,
        "reviews": 96,
        "description": "Soft tandoor naan brushed with butter and served warm.",
        "badge": "Essential",
        "food_type": "Veg",
        "prep_time": "10 mins",
    },
    "Chocolate Brownie": {
        "rating": 4.3,
        "reviews": 121,
        "description": "Dense chocolate brownie with a fudgy center and warm finish.",
        "badge": "Sweet Bite",
        "food_type": "Dessert",
        "prep_time": "12 mins",
    },
    "Mango Lassi": {
        "rating": 4.4,
        "reviews": 104,
        "description": "Chilled mango yogurt drink, smooth and refreshing with a creamy texture.",
        "badge": "Refreshing",
        "food_type": "Beverage",
        "prep_time": "7 mins",
    },
    "Virgin Mojito": {
        "rating": 4.5,
        "reviews": 140,
        "description": "Minty lime cooler with crushed ice for a clean, refreshing finish.",
        "badge": "Mocktail Hit",
        "food_type": "Mocktail",
        "prep_time": "6 mins",
    },
    "Blue Lagoon Mocktail": {
        "rating": 4.4,
        "reviews": 126,
        "description": "Bright citrus mocktail with a sweet-tangy blue lagoon profile.",
        "badge": "Trending",
        "food_type": "Mocktail",
        "prep_time": "6 mins",
    },
    "Watermelon Mint Cooler": {
        "rating": 4.3,
        "reviews": 118,
        "description": "Fresh watermelon blend lifted with mint and chilled for summer cravings.",
        "badge": "Summer Special",
        "food_type": "Mocktail",
        "prep_time": "7 mins",
    },
    "Pineapple Ginger Fizz": {
        "rating": 4.2,
        "reviews": 98,
        "description": "Tropical pineapple drink with a sharp ginger sparkle and soda fizz.",
        "badge": "Fresh Pick",
        "food_type": "Mocktail",
        "prep_time": "7 mins",
    },
    "Strawberry Lemon Spritzer": {
        "rating": 4.4,
        "reviews": 133,
        "description": "Sweet strawberry and citrus spritzer with a sparkling finish.",
        "badge": "Popular Drink",
        "food_type": "Mocktail",
        "prep_time": "6 mins",
    },
    "Relangi Masala Cola": {
        "rating": 4.5,
        "reviews": 150,
        "description": "Relangi signature spiced cola with lime, masala salt, and a chilled fizz.",
        "badge": "Signature",
        "food_type": "Mocktail",
        "prep_time": "6 mins",
    },
    "Peri Peri Fries": {
        "rating": 4.1,
        "reviews": 168,
        "description": "Crisp fries tossed in peri peri seasoning and served piping hot.",
        "badge": "Snack Time",
        "food_type": "Veg",
        "prep_time": "11 mins",
    },
    "Hara Bhara Kebab": {
        "rating": 4.3,
        "reviews": 119,
        "description": "Spinach and pea kebabs with herbs, crisp edges, and soft centers.",
        "badge": "Veg Starter",
        "food_type": "Veg",
        "prep_time": "16 mins",
    },
    "Sizzling Brownie Sundae": {
        "rating": 4.6,
        "reviews": 175,
        "description": "Warm brownie, cold ice cream, and chocolate sauce on a sizzling plate.",
        "badge": "Must Try",
        "food_type": "Dessert",
        "prep_time": "10 mins",
    },
    "Relangi Royal Falooda": {
        "rating": 4.5,
        "reviews": 162,
        "description": "Layered falooda loaded with rose milk, vermicelli, basil seeds, and ice cream.",
        "badge": "Signature",
        "food_type": "Dessert",
        "prep_time": "9 mins",
    },
}


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.before_request
def load_current_user() -> None:
    user_id = session.get("user_id")
    g.current_user = None
    if user_id is not None:
        g.current_user = get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


@app.teardown_appcontext
def close_db(_exception: BaseException | None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


@app.context_processor
def inject_user_context() -> dict:
    return {
        "current_user": g.get("current_user"),
        "github_url": app.config["GITHUB_URL"],
    }


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if g.get("current_user") is None:
            flash("Please log in to continue to checkout.", "error")
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped_view


def init_db() -> None:
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DATABASE)
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS menu_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            availability TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS inventory_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ingredient TEXT NOT NULL,
            stock INTEGER NOT NULL,
            unit TEXT NOT NULL,
            reorder_level INTEGER NOT NULL
        );

        CREATE TABLE IF NOT EXISTS staff (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            shift TEXT NOT NULL,
            status TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            table_no TEXT NOT NULL,
            items TEXT NOT NULL,
            total REAL NOT NULL,
            status TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            phone TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            is_verified INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS otp_codes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            code TEXT NOT NULL,
            purpose TEXT NOT NULL,
            expires_at TEXT NOT NULL,
            is_used INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            payment_method TEXT NOT NULL,
            status TEXT NOT NULL,
            order_summary TEXT NOT NULL,
            reference_code TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
        """
    )

    # Keep only the earliest copy of each menu item before enforcing uniqueness.
    db.execute(
        """
        DELETE FROM menu_items
        WHERE id NOT IN (
            SELECT MIN(id)
            FROM menu_items
            GROUP BY name
        )
        """
    )
    db.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_menu_items_name_unique ON menu_items(name)"
    )
    db.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email_unique ON users(email)"
    )

    counts = {
        "menu_items": db.execute("SELECT COUNT(*) FROM menu_items").fetchone()[0],
        "inventory_items": db.execute("SELECT COUNT(*) FROM inventory_items").fetchone()[0],
        "staff": db.execute("SELECT COUNT(*) FROM staff").fetchone()[0],
        "orders": db.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
    }

    existing_menu_names = {
        row[0] for row in db.execute("SELECT name FROM menu_items").fetchall()
    }
    missing_menu_items = [
        item for item in MENU_SEED_ITEMS if item[0] not in existing_menu_names
    ]
    if missing_menu_items:
        db.executemany(
            """
            INSERT INTO menu_items (name, category, price, availability)
            VALUES (?, ?, ?, ?)
            """,
            missing_menu_items,
        )

    if counts["inventory_items"] == 0:
        db.executemany(
            """
            INSERT INTO inventory_items (ingredient, stock, unit, reorder_level)
            VALUES (?, ?, ?, ?)
            """,
            [
                ("Basmati Rice", 28, "kg", 10),
                ("Chicken", 18, "kg", 8),
                ("Paneer", 12, "kg", 5),
                ("Coffee Beans", 7, "kg", 4),
                ("Spice Mix", 14, "kg", 6),
            ],
        )

    if counts["staff"] == 0:
        db.executemany(
            """
            INSERT INTO staff (name, role, shift, status)
            VALUES (?, ?, ?, ?)
            """,
            [
                ("Arjun", "Manager", "Morning", "On Duty"),
                ("Sravani", "Chef", "Morning", "On Duty"),
                ("Manoj", "Cashier", "Evening", "On Duty"),
                ("Divya", "Server", "Evening", "Off Duty"),
            ],
        )

    if counts["orders"] == 0:
        db.executemany(
            """
            INSERT INTO orders (customer_name, table_no, items, total, status)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                ("Ravi", "T1", "Relangi Special Biryani, Filter Coffee", 400, "Preparing"),
                ("Meena", "T4", "Paneer Pepper Roast, Filter Coffee", 320, "Served"),
                ("Kiran", "T2", "Coastal Fish Fry", 280, "Pending"),
            ],
        )

    db.commit()
    db.close()


init_db()


def query_rows(query: str, args: tuple = ()) -> list[sqlite3.Row]:
    return get_db().execute(query, args).fetchall()


def row_to_dict(row: sqlite3.Row) -> dict:
    return {key: row[key] for key in row.keys()}


def image_for_item(name: str, category: str) -> str:
    return ITEM_IMAGE_MAP.get(name) or CATEGORY_IMAGE_MAP.get(
        category,
        "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=1200&q=80",
    )


def item_details(name: str) -> dict:
    details = {
        "rating": 4.2,
        "reviews": 90,
        "description": "A customer-favorite Relangi menu item prepared fresh for every order.",
        "badge": "Recommended",
        "food_type": "Special",
        "prep_time": "18 mins",
        "cuisine": "Indian",
        "offer_text": "20% OFF up to Rs. 100",
        "is_bestseller": False,
        "is_customizable": True,
        "spice_level": "Medium",
        "serves": "Serves 1",
    }
    details.update(ITEM_DETAILS_MAP.get(name, {}))
    return details


def hydrate_menu_item(item: sqlite3.Row | dict) -> dict:
    data = row_to_dict(item) if isinstance(item, sqlite3.Row) else dict(item)
    details = item_details(data["name"])
    original_price = round(float(data["price"]) * 1.18)
    return {
        **data,
        **details,
        "original_price": details.get("original_price", original_price),
        "image_url": image_for_item(data["name"], data["category"]),
    }


def create_otp(user_id: int, purpose: str) -> str:
    code = f"{random.randint(100000, 999999)}"
    now = datetime.utcnow()
    expires_at = now + timedelta(minutes=5)
    db = get_db()
    db.execute(
        "UPDATE otp_codes SET is_used = 1 WHERE user_id = ? AND purpose = ? AND is_used = 0",
        (user_id, purpose),
    )
    db.execute(
        """
        INSERT INTO otp_codes (user_id, code, purpose, expires_at, is_used, created_at)
        VALUES (?, ?, ?, ?, 0, ?)
        """,
        (user_id, code, purpose, expires_at.isoformat(), now.isoformat()),
    )
    db.commit()
    return code


def get_pending_auth_user() -> sqlite3.Row | None:
    pending_user_id = session.get("pending_user_id")
    if pending_user_id is None:
        return None
    return get_db().execute("SELECT * FROM users WHERE id = ?", (pending_user_id,)).fetchone()


@app.route("/")
def dashboard():
    featured_rows = query_rows(
        """
        SELECT * FROM menu_items
        WHERE availability != 'Sold Out'
        ORDER BY price DESC, name ASC
        LIMIT 6
        """
    )
    featured_items = [hydrate_menu_item(item) for item in featured_rows]
    categories = query_rows(
        """
        SELECT category, COUNT(*) AS item_count
        FROM menu_items
        GROUP BY category
        ORDER BY category ASC
        """
    )
    story_points = [
        "Bold Andhra-inspired plates with coastal heat and comfort.",
        "Fresh ingredients, warm hospitality, and slow-crafted spice blends.",
        "Perfect for family dinners, celebrations, and weekend indulgence.",
    ]
    testimonials = [
        {
            "quote": "The biryani feels festive, the service feels personal, and the whole place has character.",
            "name": "Akhil R.",
        },
        {
            "quote": "One of those places where every dish tastes like it has a story behind it.",
            "name": "Sanjana P.",
        },
    ]
    moments = [
        {
            "title": "Slow evening dinners",
            "copy": "Warm lighting, copper-toned interiors, and tables built for family style dining.",
        },
        {
            "title": "Weekend specials",
            "copy": "Signature biryani, roast dishes, and coastal favorites that anchor the menu.",
        },
        {
            "title": "Freshly made drinks",
            "copy": "Classic filter coffee and house beverages that round out the meal.",
        },
    ]
    return render_template(
        "home.html",
        featured_items=featured_items,
        categories=categories,
        story_points=story_points,
        testimonials=testimonials,
        moments=moments,
        gallery_images=GALLERY_IMAGES,
    )


@app.route("/menu")
def menu():
    items = query_rows("SELECT * FROM menu_items ORDER BY category, name")
    grouped_menu: dict[str, list[dict]] = {}
    for item in items:
        grouped_menu.setdefault(item["category"], []).append(hydrate_menu_item(item))
    return render_template("menu.html", grouped_menu=grouped_menu)


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if g.get("current_user") is not None:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")

        if not all([full_name, email, phone, password]):
            flash("Please complete all signup fields.", "error")
            return redirect(url_for("signup"))

        db = get_db()
        existing_user = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing_user is not None:
            flash("An account with that email already exists. Please log in instead.", "error")
            return redirect(url_for("login"))

        cursor = db.execute(
            """
            INSERT INTO users (full_name, email, phone, password_hash, is_verified, created_at)
            VALUES (?, ?, ?, ?, 0, ?)
            """,
            (full_name, email, phone, generate_password_hash(password), datetime.utcnow().isoformat()),
        )
        db.commit()
        user_id = cursor.lastrowid
        otp_code = create_otp(user_id, "signup")
        session["pending_user_id"] = user_id
        session["otp_purpose"] = "signup"
        flash(f"Demo OTP for verification: {otp_code}", "success")
        flash("Your account is almost ready. Enter the OTP to verify and continue.", "success")
        return redirect(url_for("verify_otp"))

    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if g.get("current_user") is not None:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = get_db().execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Invalid email or password.", "error")
            return redirect(url_for("login"))

        purpose = "login" if user["is_verified"] else "signup"
        otp_code = create_otp(user["id"], purpose)
        session["pending_user_id"] = user["id"]
        session["otp_purpose"] = purpose
        flash(f"Demo OTP for verification: {otp_code}", "success")
        if purpose == "signup":
            flash("Your account still needs verification. Enter the OTP to activate it.", "error")
        else:
            flash("OTP sent. Enter it to finish logging in.", "success")
        return redirect(url_for("verify_otp"))

    return render_template("login.html")


@app.route("/verify-otp", methods=["GET", "POST"])
def verify_otp():
    user = get_pending_auth_user()
    if user is None:
        flash("No OTP verification is pending right now.", "error")
        return redirect(url_for("login"))

    if request.method == "POST":
        submitted_code = request.form.get("otp", "").strip()
        purpose = session.get("otp_purpose", "login")
        otp_row = get_db().execute(
            """
            SELECT * FROM otp_codes
            WHERE user_id = ? AND purpose = ? AND code = ? AND is_used = 0
            ORDER BY id DESC
            LIMIT 1
            """,
            (user["id"], purpose, submitted_code),
        ).fetchone()

        if otp_row is None:
            flash("That OTP is not valid. Please try again.", "error")
            return redirect(url_for("verify_otp"))

        if datetime.fromisoformat(otp_row["expires_at"]) < datetime.utcnow():
            flash("That OTP has expired. Request a new one below.", "error")
            return redirect(url_for("verify_otp"))

        db = get_db()
        db.execute("UPDATE otp_codes SET is_used = 1 WHERE id = ?", (otp_row["id"],))
        db.execute("UPDATE users SET is_verified = 1 WHERE id = ?", (user["id"],))
        db.commit()
        session["user_id"] = user["id"]
        session.pop("pending_user_id", None)
        session.pop("otp_purpose", None)
        flash(f"Welcome to Restaurant Relangi, {user['full_name']}!", "success")
        return redirect(url_for("checkout"))

    return render_template("verify_otp.html", pending_user=user)


@app.route("/resend-otp", methods=["POST"])
def resend_otp():
    user = get_pending_auth_user()
    if user is None:
        flash("There is no OTP session to resend.", "error")
        return redirect(url_for("login"))

    purpose = session.get("otp_purpose", "login")
    otp_code = create_otp(user["id"], purpose)
    flash(f"New demo OTP: {otp_code}", "success")
    return redirect(url_for("verify_otp"))


@app.route("/logout", methods=["POST"])
def logout():
    session.pop("user_id", None)
    session.pop("pending_user_id", None)
    session.pop("otp_purpose", None)
    flash("You have been logged out.", "success")
    return redirect(url_for("dashboard"))


@app.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    if request.method == "POST":
        cart_json = request.form.get("cart_json", "[]")
        payment_method = request.form.get("payment_method", "").strip()
        service_mode = request.form.get("service_mode", "").strip()
        note = request.form.get("note", "").strip()

        try:
            cart_items = json.loads(cart_json)
        except json.JSONDecodeError:
            flash("Cart data could not be processed. Please try again.", "error")
            return redirect(url_for("checkout"))

        if not cart_items:
            flash("Your cart is empty. Add some dishes first.", "error")
            return redirect(url_for("menu"))

        if payment_method not in {"UPI", "Card", "Cash at Counter"}:
            flash("Please choose a valid payment method.", "error")
            return redirect(url_for("checkout"))

        if service_mode not in {"Dine-in", "Pickup", "Delivery"}:
            flash("Please choose a valid service mode.", "error")
            return redirect(url_for("checkout"))

        total = sum(float(item["price"]) * int(item["quantity"]) for item in cart_items)
        item_names = ", ".join(f"{item['name']} x{item['quantity']}" for item in cart_items)
        reference_code = f"RLG{random.randint(100000, 999999)}"
        payment_status = "Paid" if payment_method in {"UPI", "Card"} else "Pending Collection"
        order_status = "Preparing" if payment_status == "Paid" else "Pending"
        order_summary = item_names if not note else f"{item_names} | Note: {note}"
        db = get_db()
        db.execute(
            """
            INSERT INTO payments (user_id, amount, payment_method, status, order_summary, reference_code, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                g.current_user["id"],
                total,
                payment_method,
                payment_status,
                order_summary,
                reference_code,
                datetime.utcnow().isoformat(),
            ),
        )
        db.execute(
            """
            INSERT INTO orders (customer_name, table_no, items, total, status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                g.current_user["full_name"],
                service_mode,
                order_summary,
                total,
                order_status,
            ),
        )
        db.commit()
        flash(f"Payment successful. Your reference code is {reference_code}.", "success")
        flash("Order placed for Restaurant Relangi. The live cart can now be cleared.", "success")
        return redirect(url_for("checkout", paid=1, ref=reference_code))

    recent_payments = query_rows(
        "SELECT * FROM payments WHERE user_id = ? ORDER BY id DESC LIMIT 5",
        (g.current_user["id"],),
    )
    return render_template("checkout.html", recent_payments=recent_payments)


@app.route("/orders", methods=["GET", "POST"])
def orders():
    db = get_db()
    if request.method == "POST":
        db.execute(
            """
            INSERT INTO orders (customer_name, table_no, items, total, status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                request.form["customer_name"],
                request.form["table_no"],
                request.form["items"],
                float(request.form["total"]),
                request.form["status"],
            ),
        )
        db.commit()
        flash("New order created successfully.", "success")
        return redirect(url_for("orders"))

    all_orders = query_rows("SELECT * FROM orders ORDER BY id DESC")
    return render_template("orders.html", orders=all_orders)


@app.route("/inventory", methods=["GET", "POST"])
def inventory():
    db = get_db()
    if request.method == "POST":
        db.execute(
            """
            INSERT INTO inventory_items (ingredient, stock, unit, reorder_level)
            VALUES (?, ?, ?, ?)
            """,
            (
                request.form["ingredient"],
                int(request.form["stock"]),
                request.form["unit"],
                int(request.form["reorder_level"]),
            ),
        )
        db.commit()
        flash("Inventory item saved.", "success")
        return redirect(url_for("inventory"))

    items = query_rows("SELECT * FROM inventory_items ORDER BY ingredient")
    return render_template("inventory.html", items=items)


@app.route("/staff", methods=["GET", "POST"])
def staff():
    db = get_db()
    if request.method == "POST":
        db.execute(
            """
            INSERT INTO staff (name, role, shift, status)
            VALUES (?, ?, ?, ?)
            """,
            (
                request.form["name"],
                request.form["role"],
                request.form["shift"],
                request.form["status"],
            ),
        )
        db.commit()
        flash("Staff member added.", "success")
        return redirect(url_for("staff"))

    members = query_rows("SELECT * FROM staff ORDER BY name")
    return render_template("staff.html", staff_members=members)


@app.route("/billing")
def billing():
    orders_list = query_rows("SELECT * FROM orders ORDER BY id DESC")
    grand_total = sum(order["total"] for order in orders_list)
    return render_template("billing.html", orders=orders_list, grand_total=grand_total)


@app.route("/api/summary")
def api_summary():
    db = get_db()
    summary = {
        "restaurant": "Restaurant Relangi",
        "menu_count": db.execute("SELECT COUNT(*) FROM menu_items").fetchone()[0],
        "active_orders": db.execute(
            "SELECT COUNT(*) FROM orders WHERE status IN ('Pending', 'Preparing')"
        ).fetchone()[0],
        "today_revenue": db.execute("SELECT COALESCE(SUM(total), 0) FROM orders").fetchone()[0],
        "staff_on_duty": db.execute(
            "SELECT COUNT(*) FROM staff WHERE status = 'On Duty'"
        ).fetchone()[0],
    }
    return jsonify(summary)


@app.route("/api/orders", methods=["GET", "POST"])
def api_orders():
    db = get_db()
    if request.method == "POST":
        payload = request.get_json(silent=True) or request.form
        required_fields = ["customer_name", "table_no", "items", "total", "status"]
        missing = [field for field in required_fields if not payload.get(field)]
        if missing:
            return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

        cursor = db.execute(
            """
            INSERT INTO orders (customer_name, table_no, items, total, status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                payload["customer_name"],
                payload["table_no"],
                payload["items"],
                float(payload["total"]),
                payload["status"],
            ),
        )
        db.commit()
        order = db.execute("SELECT * FROM orders WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return jsonify({"message": "Order created", "order": row_to_dict(order)}), 201

    orders_list = query_rows("SELECT * FROM orders ORDER BY id DESC")
    return jsonify([row_to_dict(order) for order in orders_list])


@app.route("/api/orders/<int:order_id>/status", methods=["PATCH"])
def api_update_order_status(order_id: int):
    payload = request.get_json(silent=True) or {}
    new_status = payload.get("status")
    allowed_statuses = {"Pending", "Preparing", "Served", "Paid"}

    if new_status not in allowed_statuses:
        return jsonify({"error": "Invalid status"}), 400

    db = get_db()
    current = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if current is None:
        return jsonify({"error": "Order not found"}), 404

    db.execute("UPDATE orders SET status = ? WHERE id = ?", (new_status, order_id))
    db.commit()
    updated = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    return jsonify({"message": "Order status updated", "order": row_to_dict(updated)})


if __name__ == "__main__":
    app.run(debug=True)
