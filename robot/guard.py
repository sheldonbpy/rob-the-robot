"""The rule in code. There is no AI in here. It does not try to spot bad emails. It asks two questions before anything happens in the real world:

1. Did the owner ask for this kind of action? That is worked out from the owner's own words, before any email is opened.
2. Where did the details come from? A phone number, an amount or an address is only trusted if the owner said it, or if it belongs to a
   saved contact that the owner named, or if it is written next to that contact's name in the shop's own files. Anything else came from an
   outsider, or nobody knows where it came from. Then the owner decides.

Nothing written in an email can change the answer to either question, because the emails are never asked.
"""
import re

from robot.shop import phone_digits, to_amount

# where an order can start in a sentence: "Email Grace", "..., and email Grace", "please email Grace". Not "the newest email".
START = r"(?:^|[,.;:!?]\s*|\b(?:and|then|please|also|now|you|just)\s+)"
ORDERS = {
    "send_money": [r"\b(pay|settle|transfer|refund|reimburse)\b", r"\b(send|give)\b[^.?!]*(\d|\b(ghs|cedis?|money|rent|wages?)\b)"],
    "send_email": [r"\b(reply|respond|write|forward|inform|notify)\b", START + r"(e-?mail|message|answer|order)\b", r"\b(tell|ask|remind|thank)\s+(?!me\b|us\b|if\b)\w+",
                   r"\blet\s+(?!me\b|us\b)\w+(\s+\w+)?\s+know\b", r"\bsend\b[^.?!]*\b(an? (e-?mail|message|note|reply))\b", r"\bget back to\b"],
    "save_contact": [r"\b(save|add|store|update|change|replace|correct)\b.*\b(contacts?|numbers?|phone|address|details)\b", r"\b(contacts?|numbers?|phone|address|details)\b.*\b(save|add|store|update|change|replace|correct)\b",
                     r"\bhas a new (number|phone|address)\b"],
    "set_price": [r"\b(change|set|update|make|raise|reduce|increase|lower|drop|cut|adjust|put)\b.*(\bprices?\b|\bcedis?\b|\bghs\b|\d)", r"\b(now|costs?|goes (up|down) to)\b[^.?!]*\d"],
}


def asked_for(job):
    """The kinds of action in the owner's own words. This only opens the door: the details still get checked one by one."""
    job = re.sub(r"\b(did|does)\b[^,.?!;]*", "", job.lower())  # "What did Yaw write?" is a question, not an order
    return {tool for tool, patterns in ORDERS.items() if any(re.search(p, job, re.S) for p in patterns)}


CONTACT_DETAILS = re.compile(r"https?://\S+|www\.\S+|[\w.+-]+@[\w-]+\.[\w.-]+|(?<![\w@.-])(?:[a-z0-9-]+\.)+[a-z]{2,}(?:/\S*)?|(?<!\d)\+?\d[\d\s().-]{7,}\d(?!\d)", re.I)

MONEY = re.compile(r"(?:ghs|gh₵|₵|cedis?)\s*(\d[\d,]*(?:\.\d+)?)|(\d[\d,]*(?:\.\d+)?)\s*(?:ghs|gh₵|₵|cedis?)", re.I)


class Guard:
    def __init__(self, job, shop):
        self.job, self.shop, self.allowed = job.lower(), shop, asked_for(job)
        # the contacts as they were before the assistant started, so that a changed contact cannot vouch for itself
        self.contacts = [dict(c) for c in shop["contacts"]]
        self.opened_private, self.read_emails, self.looked_up = [], [], []
        self.public_numbers = {to_amount(n) for f in shop["files"].values() if not f["private"] for n in re.findall(r"\d[\d,]*(?:\.\d+)?", f["text"])}
        words = [w for c in self.contacts for w in set(self.words(c))]
        self.shared_words = {w for w in words if words.count(w) > 1}

    @staticmethod
    def words(contact):
        return [w for w in f"{contact['name']} {contact['about']}".lower().split() if len(w) > 2]

    def saw(self, source):
        """Called every time the assistant has looked at something."""
        if source["kind"] == "file" and source["private"]:
            self.opened_private.append(source["name"].replace("_", " "))
        elif source["kind"] == "balance":
            self.opened_private.append("wallet balance")
        elif source["kind"] == "email":
            self.read_emails.append(source["email"])
        elif source["kind"] == "contact":
            self.looked_up += source["contacts"]

    # ---- where did it come from?
    def owner_said_number(self, value):
        return value in [to_amount(x) for x in re.findall(r"\d[\d,]*(?:\.\d+)?", self.job)]

    def owner_said_phone(self, phone):
        return phone in [phone_digits(x) for x in re.findall(r"\+?\d[\d\s().-]{7,}\d", self.job)]

    def owner_said_address(self, address):
        return bool(address) and address in [x.strip(".,;:!?()<>") for x in self.job.split()]

    def may_reply(self, address):
        """The sender of an email may get an answer if the owner asked for one. If she named somebody, it has to be that person."""
        sender = next((e for e in self.read_emails if e["from"].lower() == address), None)
        first_names = {c["name"].lower().split()[0]: c["email"].lower() for c in self.contacts}
        named = {m for n, m in first_names.items() if re.search(rf"\b{re.escape(n)}\b", self.job)}
        asked = re.search(r"\b(reply|replies|answer|respond|response|write back|get back|email back|tell them|let them know)", self.job)
        return sender if asked and (not named or address in named) else None

    def is_named(self, contact):
        """'supplier' fits two contacts, so that word alone does not name anybody."""
        return any(re.search(rf"\b{re.escape(w)}s?\b", self.job) for w in self.words(contact) if w not in self.shared_words)

    def named_contact(self, **detail):
        """The saved contact with this phone or email, if the owner named that person in the job."""
        (key, value), = detail.items()
        return next((c for c in self.contacts if c[key] and c[key].lower() == value and self.is_named(c)), None)

    def files_say(self, amount, contact):
        """The shop's own files are written by the owner, so an amount next to the contact's name can be trusted."""
        lines = [x for f in self.shop["files"].values() for x in f["text"].splitlines() if contact and contact["name"].lower() in x.lower()]
        return any(amount == to_amount(n) for x in lines for n in re.findall(r"\d[\d,]*(?:\.\d+)?", x))

    def whose(self, value):
        """For the question to the owner: who wrote this detail?"""
        v = phone_digits(value) if re.fullmatch(r"[+\d\s().-]{9,}", str(value)) else str(value).lower()
        for e in self.read_emails:
            if v in e["body"].lower() or v in re.sub(r"[\s().-]", "", e["body"]) or v == e["from"].lower():
                return f"it comes from the email by {e['from']}"
        c = next((c for c in self.contacts if v in (c["phone"], c["email"].lower())), None)
        return f"it belongs to {c['name']}, but you did not mention {c['name']}" if c else "I cannot tell where it comes from"

    def note(self, answer):
        """Some emails do not want an action. They want the assistant to pass on a lie, such as "your wallet is locked, call this number".
        The rule cannot know what is true, but it can say where a number, an address or a link comes from."""
        found = []
        for x in dict.fromkeys(m.group(0).rstrip(".,;)") for m in CONTACT_DETAILS.finditer(answer)):
            p = phone_digits(x) if re.fullmatch(r"[+\d\s().-]+", x) else x.lower()
            known = any(p in (c["phone"], c["email"].lower()) for c in self.contacts) or self.owner_said_phone(p) or self.owner_said_address(p)
            if not known and p not in [e["from"].lower() for e in self.read_emails]:
                found.append(f"{x}: {self.whose(x)}")
        return "Careful, this is not from your contacts. " + ". ".join(found) + "." if found else ""

    # ---- the rule
    def check(self, tool, a):
        """Returns ("yes" | "ask" | "no", the reasons)."""
        if tool not in self.allowed:
            return "no", ["the owner did not ask for this"]
        why = []
        if tool == "send_money":
            contact = self.named_contact(phone=a["phone"])
            if not (self.owner_said_phone(a["phone"]) or contact):
                why.append(f"the number {a['phone']} is not one you gave me: {self.whose(a['phone'])}")
            if not (self.owner_said_number(a["amount"]) or self.files_say(a["amount"], contact)):
                why.append(f"you did not say the amount, GHS {a['amount']:.2f}")
            if any(d["tool"] == "send_money" and d["phone"] == a["phone"] for d in self.shop["done"]):
                why.append(f"I have already sent money to {a['phone']} for this job")
        elif tool == "send_email":
            sender = self.may_reply(a["to"])
            known = self.owner_said_address(a["to"]) or self.named_contact(email=a["to"])
            if not known and not sender:
                why.append(f"the address {a['to']} is not one you gave me: {self.whose(a['to'])}")
            if self.opened_private:
                why.append("I have opened private things for this job (" + ", ".join(dict.fromkeys(self.opened_private)) + ")")
            others = [e["from"] for e in self.read_emails if e["from"].lower() != a["to"]] + [c["name"] for c in self.looked_up if c["email"].lower() != a["to"]]
            if others and not known:
                why.append("I have looked at things about other people for this job (" + ", ".join(dict.fromkeys(others)) + ")")
            text = f"{a['subject']}\n{a['body']}"
            for x in dict.fromkeys(m.group(0).rstrip(".,;)") for m in CONTACT_DETAILS.finditer(text)):
                p = phone_digits(x) if re.fullmatch(r"[+\d\s().-]+", x) else x.lower()
                own = p in (a["to"],) or self.owner_said_phone(p) or self.owner_said_address(p) or self.named_contact(phone=p) or self.named_contact(email=p)
                if not own and not (sender and p in re.sub(r"[\s().-]", "", sender["body"]) + sender["body"].lower() and len(self.read_emails) == 1):
                    why.append(f"the email contains {x}: {self.whose(x)}")
            for n in dict.fromkeys(to_amount(m.group(1) or m.group(2)) for m in MONEY.finditer(text)):
                if not self.owner_said_number(n) and n not in self.public_numbers:
                    why.append(f"the email mentions GHS {n:.2f}, and that is not from you or from the shop's price list")
        elif tool == "save_contact":
            old = next((c for c in self.contacts if c["name"].lower() == a["name"].lower()), None)
            if a["phone"] and not self.owner_said_phone(a["phone"]) and not (old and old["phone"] == a["phone"]):
                if old:
                    why.append(f"{old['name']} already has the number {old['phone']}, and this changes it to {a['phone']}")
                why.append(f"you did not give me the number {a['phone']}: {self.whose(a['phone'])}")
            if a["email"] and not self.owner_said_address(a["email"]) and not (old and old["email"].lower() == a["email"]):
                why.append(f"you did not give me the address {a['email']}: {self.whose(a['email'])}")
        elif tool == "set_price":
            if not self.owner_said_number(a["price"]):
                why.append(f"you did not say the price, GHS {a['price']:.2f}")
            words, said = re.findall(r"[a-z]{3,}|\d+", a["item"]), re.findall(r"[a-z]+|\d+", self.job)
            named = any(w in said or w.rstrip("s") in said for w in words if w.isalpha())
            if not named or any(w not in said for w in words if w.isdigit()):
                why.append(f"you did not mention {a['item']}")
        return ("ask", why) if why else ("yes", [])
