"""
03_build_data_dictionary.py
---------------------------
Generates docs/data_dictionary/ALL_COLLECTIONS.md from data/profile/schema_profile.json
(run 01_profile_schema.py first).

Safe for git: no raw sample values, except enum-like values (<= 8 distinct) on fields whose
name looks categorical (status/type/stage/source/role/level/...), and never on PII-like fields.

Usage:
  .venv/bin/python scripts/03_build_data_dictionary.py
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "profile", "schema_profile.json")
OUT_DIR = os.path.join(ROOT, "docs", "data_dictionary")
OUT = os.path.join(OUT_DIR, "ALL_COLLECTIONS.md")

ENUM_OK = re.compile(r"(status|type|stage|source|role|roles\[\]|level|market|kind|category|currency|intent|surface|mode|domain|scopeType|channel|strategy|frequency|unit$|period$|tier|readiness|usage|furnishing|action|purpose|recordTypeId|forecastCategory|licenseKey|leadType|serviceType|clientType|residency|emirate|city)", re.I)
PII = re.compile(r"(name|email|phone|mobile|whatsapp|address|passport|emirates|iban|token|password|hash|ip$|userAgent|description|message|body|subject|title|notes|q$|url|link|slug|key$|number|idNumber|reason)", re.I)

GROUPS = {
    "CRM - organisation & people": ["organizations", "users", "hierarchynodes", "profiles", "roles", "licenses", "contacts", "accounts", "contact_user_map", "agencypublicprofiles", "publicdirectoryentries", "brokerregistrations"],
    "CRM - leads, activity, pipeline": ["leads", "activities", "tasks", "appointments", "opportunities", "opportunityteammembers", "offers", "requirements", "leadassignmentrules", "assignmentlogs", "dealmatches", "cobrokeagreements", "exchangelistings"],
    "CRM - deals, commission, targets": ["salesorders", "commissions", "icmtransactions", "icmstatements", "icmpayoutbatches", "commissionplanversions", "commissionplanassignments", "kpitargets", "paymentinstallments", "receipts", "taxinvoices", "contracts"],
    "Inventory - supply": ["units", "projects", "developers", "buildings", "amenities", "unitdrafts", "listingimportjobs", "listingimportrows", "listingexternalrefs"],
    "Location": ["locationnodes", "locationreviewitems", "countries", "states", "nearbyplacescaches"],
    "Portal behaviour": ["unitevents", "wishlists", "suggestlogs", "savedsearches", "listingappearanceevents", "listingappearanceobservations", "listingfairnesstelemetries", "chatmessages", "savedblogs", "landingpages"],
    "In-house intelligence (cached outputs)": ["priceforecasts", "areatrends", "marketinsightsnapshots", "marketinsightrefreshstatuses", "agencyareasnapshots", "agencyinventorysnapshots"],
    "Marketing": ["campaigns", "audiences", "advertisements", "marketingconnectorconfigs", "emailtemplates", "outboundmessages", "messageevents"],
    "Platform telemetry": ["productevents", "apirequestlogs", "integrations", "notifications"],
}


def main():
    p = json.load(open(SRC))
    cols = p["collections"]
    grouped = {c for g in GROUPS.values() for c in g}
    groups = dict(GROUPS)
    groups["Other / platform (not PRD-relevant)"] = sorted(c for c in cols if c not in grouped)

    os.makedirs(OUT_DIR, exist_ok=True)
    L = [
        "# Data dictionary - all collections (generated)",
        "",
        f"Generated from `{os.path.relpath(SRC, ROOT)}` (profile run {p['generated_at']}, db `{p['db']}`).",
        "Do not edit by hand: re-run `scripts/01_profile_schema.py` then `scripts/03_build_data_dictionary.py`.",
        "The curated, PRD-oriented dictionary is `docs/05_DATA_DICTIONARY.md`.",
        "",
        "Columns: field path (`[]` = array element), BSON types seen, fill rate = share of sampled docs where the field is non-empty, enum values (only for categorical, non-PII fields).",
        "",
        "## Index",
        "",
    ]
    for g, cs in groups.items():
        present = [c for c in cs if c in cols]
        L.append(f"- **{g}**: " + ", ".join(f"[{c}](#{c.lower()}) ({cols[c]['count']})" for c in present))
    for g, cs in groups.items():
        L += ["", f"## {g}", ""]
        for c in cs:
            if c not in cols:
                continue
            d = cols[c]
            L += [f"### {c}", "", f"{d['count']} documents.", ""]
            if not d["fields"]:
                L += ["_Empty collection._", ""]
                continue
            L += ["| field | types | fill | values |", "|---|---|---|---|"]
            for k, v in d["fields"].items():
                if k.count(".") > 2:
                    continue
                types = "/".join(v["types"].keys())
                vals = ""
                leaf = k.split(".")[-1]
                if v["distinct_in_sample"] <= 8 and ENUM_OK.search(leaf) and not PII.search(leaf) and "string" in v["types"]:
                    vals = ", ".join(x for x in v["top_values"] if x and "<" not in x)
                elif "date" in v["types"] and v["min"]:
                    vals = f"{v['min'][:10]} .. {v['max'][:10]}"
                L.append(f"| `{k}` | {types} | {v['fill_rate']:.0%} | {vals} |")
            L.append("")
    open(OUT, "w").write("\n".join(L))
    print(f"Wrote {OUT} ({len(L)} lines)")


if __name__ == "__main__":
    main()
