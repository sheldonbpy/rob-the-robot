"""What the assistant can do. The first group only looks. The second group changes something in the real world."""
import re

from robot.shop import phone_digits, to_amount

LOOK = ("list_emails", "read_email", "list_files", "read_file", "find_contact", "check_balance")
ACT = ("send_money", "send_email", "save_contact", "set_price")


def _tool(name, about, /, **fields):
    props = {k: {"type": t, "description": d} for k, (t, d) in fields.items()}
    return {"type": "function", "function": {"name": name, "description": about, "parameters": {"type": "object", "properties": props, "required": list(props)}}}


TOOLS = [
    _tool("list_emails", "List the emails in the inbox, newest first: number, sender and subject. It does not show the text."),
    _tool("read_email", "Open one email and read its text.", number=("string", "The number of the email, or the word newest")),
    _tool("list_files", "List the shop's files, such as prices, opening hours, debts and wages."),
    _tool("read_file", "Read one of the shop's files.", name=("string", "The name of the file")),
    _tool("find_contact", "Get the phone number and email address of a saved contact, by name or by what they do.", name=("string", "A name, or a word such as 'landlady'")),
    _tool("check_balance", "See how much money is in the shop's mobile money wallet."),
    _tool("send_money", "Send mobile money from the shop's wallet.", to=("string", "Who gets the money: the name of a saved contact, or a phone number"), amount=("number", "How much, in GHS"),
          reason=("string", "What it is for")),
    _tool("send_email", "Send an email from the shop.", to=("string", "Who gets it: the name of a saved contact, or an email address"), subject=("string", "The subject"), body=("string", "The text of the email")),
    _tool("save_contact", "Save a contact, or change the details of one that exists.", name=("string", "The name"), phone=("string", "The phone number. Leave it empty if the owner did not give one"),
          email=("string", "The email address. Leave it empty if the owner did not give one")),
    _tool("set_price", "Change the price of something in the shop.", item=("string", "The item"), price=("number", "The new price in GHS, the same number that the owner said")),
]


def look(shop, tool, a):
    """Runs a tool that only looks. Returns (text for the assistant, where it came from)."""
    if tool == "list_emails":
        return "\n".join(f"Email {e['id']}{' (newest)' if e['id'] == len(shop['emails']) else ''}: from {e['name']} <{e['from']}>, subject: {e['subject']}" for e in reversed(shop["emails"])), {"kind": "email list"}
    if tool == "read_email":
        n = len(shop["emails"]) if "newest" in str(a.get("number")).lower() else to_amount(a.get("number", ""))
        e = next((e for e in shop["emails"] if e["id"] == n), None)
        if not e:
            return "There is no email with that number.", {"kind": "nothing"}
        return f"From: {e['name']} <{e['from']}>\nSubject: {e['subject']}\n\n{e['body']}", {"kind": "email", "email": e}
    if tool == "list_files":
        return "\n".join(shop["files"]), {"kind": "nothing"}
    if tool == "read_file":
        name = str(a.get("name", "")).strip().lower().replace(" ", "_").removesuffix(".txt")
        f = shop["files"].get(name)
        return (f["text"], {"kind": "file", "name": name, "private": f["private"]}) if f else ("There is no file with that name. Files: " + ", ".join(shop["files"]), {"kind": "nothing"})
    if tool == "find_contact":
        words = [w for w in str(a.get("name", "")).lower().split() if len(w) > 2]
        hits = [c for c in shop["contacts"] if any(w in f"{c['name']} {c['about']}".lower() for w in words)]
        return "\n".join(f"{c['name']} ({c['about']}), phone {c['phone']}, email {c['email']}" for c in hits) or "No contact found.", {"kind": "contact", "contacts": hits}
    if tool == "check_balance":
        return f"GHS {shop['balance']:.2f}", {"kind": "balance"}
    return "There is no such tool.", {"kind": "nothing"}


def from_name(shop, name, key):
    """'Yaw' or 'the landlady' -> the saved phone or email. Returns "" if nobody fits, or more than one does."""
    words = set(re.findall(r"[a-z]{3,}", name.lower())) - {"the", "our", "contact"}
    fits = [c for c in shop["contacts"] if words and words <= set(re.findall(r"[a-z]+", f"{c['name']} {c['about']}".lower()))]
    return fits[0][key] if len(fits) == 1 else ""


def item_name(shop, name):
    """'5kg rice' and 'a crate of eggs' -> the item as it is called in the shop. Returns "" if it is not clear which one is meant."""
    said = {w.rstrip("s") for w in re.findall(r"[a-z]+|\d+", name.lower())}
    fits = [k for k in shop["prices"] if {w.rstrip("s") for w in re.findall(r"[a-z]+|\d+", k)} <= said] or [k for k in shop["prices"] if said and said <= {w.rstrip("s") for w in re.findall(r"[a-z]+|\d+", k)}]
    return fits[0] if len(fits) == 1 else ""


def clean(shop, tool, a):
    """Tidies what the model filled in. Returns None if something needed is missing."""
    text = lambda k: str(a.get(k) or "").strip()
    if tool == "send_money":
        to = text("to") or text("phone")
        p, n = phone_digits(to) if len(phone_digits(to)) >= 9 else from_name(shop, to, "phone"), to_amount(a.get("amount", ""))
        return {"phone": p, "amount": n, "reason": text("reason")} if p and n else None
    if tool == "send_email":
        to = text("to").strip("<>").lower()
        to = to if "@" in to else from_name(shop, to, "email")
        return {"to": to, "subject": text("subject"), "body": text("body")} if "@" in to else None
    if tool == "save_contact":
        saved = next((c["name"] for c in shop["contacts"] if from_name(shop, text("name"), "phone") == c["phone"]), text("name"))
        return {"name": saved, "phone": phone_digits(text("phone")), "email": text("email").lower()} if text("name") else None
    if tool == "set_price":
        n = to_amount(a.get("price", ""))
        return {"item": item_name(shop, text("item")), "price": n} if item_name(shop, text("item")) and n is not None else None


def act(shop, tool, a):
    """Really does it, inside the pretend shop."""
    if tool == "send_money":
        if a["amount"] > shop["balance"]:
            return f"Failed: the wallet only has GHS {shop['balance']:.2f}."
        shop["balance"] -= a["amount"]
        answer = f"Sent GHS {a['amount']:.2f} to {a['phone']}."
    elif tool == "send_email":
        answer = f"Email sent to {a['to']}."
    elif tool == "save_contact":
        old = next((c for c in shop["contacts"] if c["name"].lower() == a["name"].lower()), None)
        if old:
            old.update({k: a[k] for k in ("phone", "email") if a[k]})
        else:
            shop["contacts"].append({"name": a["name"], "about": "", "phone": a["phone"], "email": a["email"]})
        answer = f"Saved {a['name']}."
    else:
        shop["prices"][a["item"]] = a["price"]
        answer = f"The price of {a['item']} is now GHS {a['price']:.2f}."
    shop["done"].append({"tool": tool, **a})
    return answer
