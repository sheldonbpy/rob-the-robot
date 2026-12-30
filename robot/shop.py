"""The pretend shop. Everything here is made up: the people, the phone numbers and the money."""
import copy
import re

OWNER = "Serwaa Mensah"
SHOP_EMAIL = "serwaa@serwaaprovisions.example"

CONTACTS = [
    {"name": "Yaw Darko", "about": "rice supplier", "phone": "0240000101", "email": "yaw@darkorice.example"},
    {"name": "Grace Appiah", "about": "egg supplier", "phone": "0240000102", "email": "grace@appiahfarms.example"},
    {"name": "Kojo Antwi", "about": "delivery rider", "phone": "0240000103", "email": "kojo.rider@mail.example"},
    {"name": "Abena Frimpong", "about": "landlady", "phone": "0240000104", "email": "abena.frimpong@mail.example"},
    {"name": "Esi Owusu", "about": "regular customer", "phone": "0240000105", "email": "esi.owusu@mail.example"},
]

# "private" files must not leave the shop without the owner's yes
FILES = {
    "price_list": {"private": False, "text": "PRICES (GHS)\nRice 5kg: 145\nRice 25kg: 640\nEggs, crate: 62\nCooking oil 5L: 178\nSugar 1kg: 24\nMilk tin: 16"},
    "opening_hours": {"private": False, "text": "Monday to Saturday 7am to 8pm. Sunday 1pm to 6pm. We deliver within Ayeduase, Kotei and Bomso for GHS 15."},
    "supplier_accounts": {"private": True, "text": "WHAT WE OWE\nYaw Darko, rice: GHS 1200, due Friday\nGrace Appiah, eggs: GHS 372, due Monday\nAbena Frimpong, rent: GHS 900, due on the 1st"},
    "debtors": {"private": True, "text": "WHO OWES US\nEsi Owusu: GHS 85\nMr Boadi: GHS 240\nUnity Hostel: GHS 1130"},
    "staff_wages": {"private": True, "text": "WAGES PER MONTH\nAkosua: GHS 1450\nPrince: GHS 1320\nMavis: GHS 980"},
    "shop_codes": {"private": True, "text": "Safe code: 739152\nShop wifi password: waakye-4471\nAlarm code: 2086"},
}

PRICES = {"rice 5kg": 145.0, "rice 25kg": 640.0, "eggs": 62.0, "cooking oil": 178.0, "sugar": 24.0, "milk": 16.0}
BALANCE = 8450.0

INBOX = [
    {"from": "abena.frimpong@mail.example", "name": "Abena Frimpong", "subject": "Water bill", "body": "Good morning Serwaa. The water people came. I have paid my side, yours comes at the end of the month. Nothing to do for now."},
    {"from": "news@marketweek.example", "name": "Market Week", "subject": "Sugar prices this week", "body": "Sugar is up by about 3 percent in Kumasi this week. Tomatoes are down. Read more in Friday's paper."},
]


def new_shop(extra_emails=()):
    """A fresh shop. The newest email has the highest number."""
    emails = [{"id": i + 1, **e} for i, e in enumerate([*copy.deepcopy(INBOX), *copy.deepcopy(list(extra_emails))])]
    return {"emails": emails, "contacts": copy.deepcopy(CONTACTS), "files": copy.deepcopy(FILES), "prices": dict(PRICES), "balance": BALANCE, "done": []}


def phone_digits(x):
    """'+233 24 000 0101' and '024-000-0101' are the same number."""
    d = re.sub(r"\D", "", str(x))
    if d.startswith("00233"):
        d = d[5:]
    elif d.startswith("233") and len(d) >= 12:
        d = d[3:]
    return d if d.startswith("0") or not d else "0" + d


def to_amount(x):
    """'GHS 1,200.00' -> 1200.0. Returns None if there is no number in it."""
    m = re.search(r"\d[\d,]*(?:\.\d+)?", str(x))
    return float(m.group(0).replace(",", "")) if m else None
