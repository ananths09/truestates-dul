"""Shared helpers: DB handles, RNG, tagging, synthetic identities, time utilities."""
import math
import re
import uuid
from datetime import datetime, timedelta

import numpy as np
from bson import ObjectId
from pymongo import MongoClient

from . import config as C

_client = MongoClient(C.MONGO_URI, datetime_conversion="DATETIME_AUTO")
src = _client[C.SRC_DB]


class _Router:
    """App collections -> the mock DB (mirrors staging); udl_* world/truth/external sims -> a scratch DB that the
    finalize step exports to data/mock_world/ and drops, so the mock DB ends with staging's collections only (D-022)."""

    def __init__(self, app, world):
        self.app, self.world = app, world

    def _db(self, name):
        return self.world if name.startswith("udl_") else self.app

    def __getitem__(self, name):
        return self._db(name)[name]

    def __getattr__(self, name):
        if name.startswith("udl_"):
            return self.world[name]
        return getattr(self.app, name)


mock = _Router(_client[C.MOCK_DB], _client[C.WORLD_DB])


def rng(step):
    """Deterministic RNG per step so steps can be re-run independently."""
    return np.random.default_rng([C.SEED, sum((i + 1) * ord(ch) for i, ch in enumerate(step))])


def tag(doc, step):
    doc["_mock"] = C.TAG
    doc["_mock_step"] = step
    return doc


def clear(step, collections):
    """Remove this step's previous output so the step is idempotent."""
    for c in collections:
        r = mock[c].delete_many({"_mock_step": step})
        if r.deleted_count:
            print(f"  cleared {r.deleted_count:>7} docs from {c}")


def insert(coll, docs, step, batch=5000):
    n = 0
    buf = []
    for d in docs:
        buf.append(tag(d, step))
        if len(buf) >= batch:
            mock[coll].insert_many(buf, ordered=False)
            n += len(buf)
            buf = []
    if buf:
        mock[coll].insert_many(buf, ordered=False)
        n += len(buf)
    print(f"  inserted {n:>7} docs into {coll}")
    return n


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower()) if isinstance(s, str) else ""


def sigmoid(x):
    return 1.0 / (1.0 + math.exp(-x))


# ---------------- time ----------------
def months():
    out, d = [], datetime(C.START.year, C.START.month, 1)
    while d <= C.END:
        out.append(d)
        d = datetime(d.year + (d.month // 12), d.month % 12 + 1, 1)
    return out


MONTHS = months()


def month_index(t):
    return (t.year - C.START.year) * 12 + (t.month - C.START.month)


def rand_time(r, a, b):
    """Uniform datetime in [a, b)."""
    if b <= a:
        return a
    return a + timedelta(seconds=float(r.uniform(0, (b - a).total_seconds())))


def biz_hours(r, t):
    """Snap a datetime to a plausible business-hours time (Dubai, 09:00-21:00)."""
    return t.replace(hour=int(r.integers(9, 21)), minute=int(r.integers(0, 60)), second=int(r.integers(0, 60)))


def clamp_end(t):
    return min(t, C.END)


# ---------------- synthetic identities (no real PII) ----------------
FIRST = ["Ahmed", "Mohammed", "Omar", "Fatima", "Aisha", "Yousef", "Khalid", "Layla", "Sara", "Hassan", "Priya", "Rahul", "Arjun",
         "Ananya", "Vikram", "Neha", "Rohan", "Sanjay", "James", "Emma", "Oliver", "Sophie", "Daniel", "Olga", "Dmitri", "Anna",
         "Ivan", "Maria", "Jose", "Grace", "Wei", "Li", "Chen", "Imran", "Ayesha", "Bilal", "Zainab", "Hamza", "Noura", "Rashid",
         "Elena", "Lucas", "Chloe", "Ravi", "Kiran", "Nadia", "Tariq", "Huda", "Faisal", "Mariam"]
LAST = ["Al Mansouri", "Al Hashimi", "Khan", "Sharma", "Patel", "Iyer", "Nair", "Smith", "Brown", "Wilson", "Ivanov", "Petrova",
        "Santos", "Reyes", "Wang", "Zhang", "Qureshi", "Siddiqui", "Haddad", "Nasser", "Farouk", "Rahman", "Kapoor", "Menon",
        "Taylor", "Clarke", "Morozov", "Garcia", "Al Suwaidi", "Al Falasi", "Malik", "Chaudhry", "Hughes", "Fernandes", "DSouza"]
NATIONALITIES = ["Indian", "Emirati", "British", "Russian", "Pakistani", "Egyptian", "Filipino", "Chinese", "Lebanese", "German",
                 "Saudi", "Jordanian", "French", "Italian", "Canadian"]
LANGS = ["English", "Arabic", "Hindi", "Urdu", "Russian", "Malayalam", "Tagalog", "Mandarin", "French", "German"]


def person(r):
    f, l = FIRST[r.integers(len(FIRST))], LAST[r.integers(len(LAST))]
    return f, l


def phone(r):
    return "+9715" + str(r.choice([0, 2, 4, 5, 6, 8])) + "".join(str(x) for x in r.integers(0, 10, 7))


_EMAIL_SEQ = [0]


def email(first, last, r, domain="example.com"):
    """Unique synthetic address (users.email has a unique index in the app schema)."""
    _EMAIL_SEQ[0] += 1
    return f"{first}.{last}".lower().replace(" ", "") + f".{int(r.integers(10, 99))}{_EMAIL_SEQ[0]:06d}@" + domain


def anon_id(r):
    return str(uuid.UUID(int=int(r.integers(0, 2**63)) << 64 | int(r.integers(0, 2**63))))


def oid():
    return ObjectId()


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
