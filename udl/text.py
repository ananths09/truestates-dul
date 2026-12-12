"""Name normalisation shared by matchers (M11, M15)."""
import re

ORD = {"first": "1", "second": "2", "third": "3", "fourth": "4", "fifth": "5", "sixth": "6", "seventh": "7", "eighth": "8",
       "ninth": "9", "tenth": "10", "1st": "1", "2nd": "2", "3rd": "3", "4th": "4", "5th": "5", "6th": "6", "i": "1", "ii": "2", "iii": "3", "iv": "4"}


def nn(s):
    """normalised words: lower, & -> and, ordinals / roman numerals -> digits, punctuation -> space"""
    s = re.sub(r"[’'`]", "", str(s or "").lower().replace("&", " and "))
    return " ".join(ORD.get(w, w) for w in re.sub(r"[^a-z0-9]+", " ", s).split())


def key(s):
    return nn(s).replace(" ", "")


def digits(s):
    """the numbers in a name ('Tower 2', 'Block-22') - two names with different numbers are different buildings"""
    return tuple(int(d) for d in re.findall(r"\d+", nn(s)))


def plausible(name):
    """display form of a registry name: ALL-CAPS -> Title Case, keep short acronyms (DAMAC, JVC, DMCC) as they are"""
    s = re.sub(r"\s+", " ", str(name or "")).strip()
    if not s or s != s.upper():
        return s
    return " ".join(w if (len(w) <= 5 and w.isalpha() and w in {"DAMAC", "JVC", "JLT", "DMCC", "DIFC", "IMPZ", "MBR", "JVT", "DSO", "DIP", "BY"} and w != "BY") else w.capitalize()
                    for w in s.split()).replace(" By ", " by ")
