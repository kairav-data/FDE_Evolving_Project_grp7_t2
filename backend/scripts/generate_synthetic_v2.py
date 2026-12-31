"""Generate synthetic data pack v2 for the Settlement Desk Copilot.

All data is invented. Nothing here describes a real firm, counterparty, account or trade.

Where v1 (``generate_synthetic_data.py``, the seed-42 pack in ``data/``) samples most fields
independently, v2 keeps the **distributions measured on the v1 pack** and adds the structure
the discovery and value work (``docs/01-discovery``, ``docs/02-value``) said was missing:

* the break-type mix, outcomes, escalation and handling minutes are **profiled at run time
  from ``data/break_tickets.csv``** (or the brief's mix with ``--mix brief``)
* ~3% of trades break (1,200 breaks / 40,000 trades a day, S N005-N006)
* ``detected_at`` follows the desk's day: ~40% in the 16:00-18:00 IST peak (S N025)
* ``opened_at`` / ``closed_at`` / ``ageing_bucket`` so "open after T+2" (O1) is measurable
* ``escalated_to`` per SOP-008, so the senior vs compliance split (O5, U8) is measurable
* SSI **version history** with call-back status, so SSI breaks have a cause the copilot can
  find: counterparty using a superseded SSI, a pending (unverified) change, a data error, or
  a **fraud attempt** (SOP-001 section 3 red flags)
* break types sit on eligible trades only: allocation on block trades, insufficient
  securities on sells, corporate actions on equities / ETFs
* referential integrity: allocations really mis-sum for allocation breaks, confirmations
  carry the mismatched price / quantity / BIC, CA notices carry structured terms
* ~5% of breaks have a **second cause** (``secondary_break_type``): the Option C test cases

Columns of the v1 files are kept, in the same order, so ``DataRepository`` and the MCP
servers load v2 unchanged. New columns are appended. ``scenario`` is an **eval label**:
like ``kind`` in the emails file, never show it to the model.

Usage (from backend/):
    uv run python scripts/generate_synthetic_v2.py                      # -> ../data/synthetic_v2
    uv run python scripts/generate_synthetic_v2.py --days 5 --trades-per-day 40000   # 1 week at full scale
    uv run python scripts/generate_synthetic_v2.py --mix brief --seed 7 --out /tmp/v2

Point the app at it:  SDC_DATA_DIR=../data/synthetic_v2 make backend
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import random
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, time, timedelta
from itertools import pairwise
from pathlib import Path
from statistics import mean, pstdev

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_synthetic_data as v1  # reuse v1 reference data and helpers

ROOT = v1.ROOT
TYPES = list(v1.BREAK_TYPES)
SOP_REF = {t: v[1] for t, v in v1.BREAK_TYPES.items()}
BRIEF_MIX = {t: v[0] for t, v in v1.BREAK_TYPES.items()}
SECURITY = {s[0]: s for s in v1.SECURITIES}
CUSTODIAN_NAME = dict(v1.CUSTODIANS)
APPROVAL_TYPES = {
    "SSI_MISMATCH",
    "PRICE_QTY_MISMATCH",
    "CORPORATE_ACTION",
    "UNMATCHED_CONFIRMATION",
}

# ID ranges chosen not to collide with the v1 pack (CP0001-0150, T2026000000-4999, BRK00001-300)
CP_BASE, TRADE_BASE, BREAK_BASE, CA_BASE = 200, 2026_500_000, 10_000, 1_000

# Parameters the v1 data cannot tell us. Each carries its source marker (S said / A assumed).
DOC_PARAMS: dict[str, tuple[float, str]] = {
    "breaks_per_trade": (0.03, "S: ~1,200 breaks / ~40,000 trades a day (N005-N006)"),
    "peak_share": (0.40, "S: ~40% of breaks arrive/are worked 16:00-18:00 IST (N025)"),
    "night_share": (0.25, "A: night shift (17 of 45 analysts) takes ~25% of breaks; M2 not mapped"),
    "mixed_cause_share": (0.05, "A: breaks with two causes, the open-ended cases for Option C"),
    "ssi_fraud_share": (
        0.04,
        "A: share of SSI breaks that are fraud attempts; OVERSAMPLED vs "
        "2 confirmed a year (N042) so G3 has enough cases",
    ),
    "ssi_recent_change_cp_share": (0.20, "A: counterparties whose SSI changed inside the window"),
    "ssi_pending_change_cp_share": (0.10, "A: counterparties with an unverified change request"),
    "price_within_tolerance_share": (0.20, "A: price breaks inside SOP-003 2.1 tolerance"),
}

# Custodian / place coherence (v1 draws these independently; v2 keeps the currency mix)
CCY_CUSTODIANS = {
    "INR": ["NBCUINBBXXX", "PLRSINBBXXX"],
    "USD": ["HRBRUS33XXX"],
    "GBP": ["ATLCGB2LXXX"],
    "EUR": ["CRSTDEFFXXX", "ATLCGB2LXXX"],
    "SGD": ["MERDSGSGXXX"],
}
CUSTODIAN_PLACES = {
    "NBCUINBBXXX": ["NSDL", "CDSL"],
    "PLRSINBBXXX": ["NSDL", "CDSL"],
    "HRBRUS33XXX": ["DTCC"],
    "ATLCGB2LXXX": ["CREST", "EUROCLEAR"],
    "CRSTDEFFXXX": ["CLEARSTREAM", "EUROCLEAR"],
    "MERDSGSGXXX": ["EUROCLEAR", "CLEARSTREAM"],
}
CUSTODIAN_COUNTRY = {b: b[4:6] for b in CUSTODIAN_NAME}  # BIC chars 5-6 = country

CA_TERMS = {
    "2-for-1 stock split": ("2:1", "Each share split into 2; price halves"),
    "bonus issue 1:1": ("1:1", "1 bonus share for every 1 held"),
    "final cash dividend": ("CASH", "Cash dividend of {amt} per share"),
    "rights issue": ("1:5", "1 new share per 5 held at {amt}; renounceable"),
    "merger with share exchange": ("0.8:1", "0.8 acquirer shares per share; cash for fractions"),
}
ETF_CA_EVENTS = {"final cash dividend", "2-for-1 stock split"}


# --------------------------------------------------------------------------- helpers
def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def shares(counter: Counter) -> dict:
    n = sum(counter.values())
    return {k: round(v / n, 4) for k, v in sorted(counter.items(), key=lambda kv: -kv[1])}


def pick(rng: random.Random, dist: dict):
    return rng.choices(list(dist), weights=list(dist.values()), k=1)[0]


def quotas(mix: dict, n: int) -> dict:
    """Exact counts for a mix (largest remainder), so small packs still hit the shares."""
    raw = {k: v * n / sum(mix.values()) for k, v in mix.items()}
    q = {k: int(v) for k, v in raw.items()}
    for k in sorted(raw, key=lambda k: raw[k] - q[k], reverse=True)[: n - sum(q.values())]:
        q[k] += 1
    return q


def business_days(start: date, n: int) -> list[date]:
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def bdays_between(a: date, b: date) -> int:
    """Business days from a to b (b > a gives a positive count)."""
    n, d = 0, a
    while d < b:
        d += timedelta(days=1)
        if d.weekday() < 5:
            n += 1
    return n


def ts(dt: datetime) -> str:
    return dt.isoformat(timespec="minutes")


def last4(account: str) -> str:
    return f"****{account[-4:]}"


def ca_event_of(text: str) -> str | None:
    t = text.lower()
    return next((e for e in CA_TERMS if e in t), None)


# --------------------------------------------------------------------------- 1. profile v1
def profile_source(src: Path) -> dict:
    trades = read_csv(src / "trades.csv")
    breaks = read_csv(src / "break_tickets.csv")
    ssi = read_csv(src / "ssi.csv")
    allocs = read_csv(src / "allocations.csv")
    cas = read_csv(src / "corporate_actions.csv")

    by_type: dict[str, list[dict]] = defaultdict(list)
    for b in breaks:
        by_type[b["break_type"]].append(b)

    p: dict = {"source_dir": str(src), "n_trades": len(trades), "n_breaks": len(breaks)}
    p["break_mix"] = shares(Counter(b["break_type"] for b in breaks))
    p["outcome_by_type"] = {
        t: shares(Counter(b["outcome"] for b in rows)) for t, rows in by_type.items()
    }
    p["extra_escalation_by_type"] = {}
    p["minutes_by_type"] = {}
    for t, rows in by_type.items():
        non_esc = [b for b in rows if b["outcome"] != "ESCALATED"]
        p["extra_escalation_by_type"][t] = round(
            sum(b["escalated"] == "True" for b in non_esc) / max(1, len(non_esc)), 4
        )
        m = [int(b["handling_minutes"]) for b in rows]
        p["minutes_by_type"][t] = [round(mean(m), 2), round(pstdev(m), 2), min(m), max(m)]

    # corporate-action outcomes by event (Day 4 Try it 1: formulaic events escalate less)
    ca_rows = by_type.get("CORPORATE_ACTION", [])
    ev_rows: dict[str, list[dict]] = defaultdict(list)
    for b in ca_rows:
        if ev := ca_event_of(b["description"]):
            ev_rows[ev].append(b)
    p["ca_outcome_by_event"] = {
        e: shares(Counter(b["outcome"] for b in r)) for e, r in ev_rows.items()
    }
    p["ca_extra_escalation_by_event"] = {
        e: round(
            sum(b["escalated"] == "True" for b in r if b["outcome"] != "ESCALATED")
            / max(1, sum(b["outcome"] != "ESCALATED" for b in r)),
            4,
        )
        for e, r in ev_rows.items()
    }
    p["ca_event_mix"] = shares(Counter(c["event"] for c in cas))

    p["instrument_mix"] = shares(Counter(t["instrument_type"] for t in trades))
    p["side_mix"] = shares(Counter(t["side"] for t in trades))
    p["trader_mix"] = shares(Counter(t["trader"] for t in trades))
    p["block_share"] = round(sum(bool(t["block_id"]) for t in trades) / len(trades), 4)
    p["qty_by_instrument"] = {
        it: shares(Counter(int(t["quantity"]) for t in trades if t["instrument_type"] == it))
        for it in p["instrument_mix"]
    }
    ratios = [float(t["price"]) / SECURITY[t["isin"]][3] for t in trades if t["isin"] in SECURITY]
    p["price_band"] = [round(min(ratios), 4), round(max(ratios), 4)]
    p["isin_mix"] = shares(Counter(t["isin"] for t in trades))

    legs = Counter(Counter(a["block_id"] for a in allocs).values())
    p["alloc_legs"] = shares(legs)

    p["n_counterparties"] = len(ssi)
    p["ssi_currency_mix"] = shares(Counter(s["currency"] for s in ssi))
    p["targets"] = {
        "escalated_rate": round(sum(b["escalated"] == "True" for b in breaks) / len(breaks), 4),
        "failed_rate": round(sum(b["outcome"] == "FAILED" for b in breaks) / len(breaks), 4),
        "mean_minutes": round(mean(int(b["handling_minutes"]) for b in breaks), 2),
    }
    return p


# --------------------------------------------------------------------------- 2. SSI + history
def new_ssi_version(rng, cp_id, version, ccy, eff, *, custodian=None, foreign=False):
    if custodian is None:
        pool = CCY_CUSTODIANS[ccy]
        if foreign:  # SOP-001 3.2 red flag: a different jurisdiction
            home = {CUSTODIAN_COUNTRY[b] for b in pool}
            pool = [b for b in CUSTODIAN_NAME if CUSTODIAN_COUNTRY[b] not in home]
        custodian = rng.choice(pool)
    return {
        "ssi_version_id": f"{cp_id}-V{version}",
        "counterparty_id": cp_id,
        "version": version,
        "currency": ccy,
        "custodian_bic": custodian,
        "custodian_name": CUSTODIAN_NAME[custodian],
        "place_of_settlement": rng.choice(CUSTODIAN_PLACES[custodian]),
        "account_number": v1.fake_account(rng),
        "effective_from": str(eff),
        "effective_to": "",
        "status": "ACTIVE",
        "change_source": "ONBOARDING" if version == 1 else "SIGNED_LETTER",
        "callback_verified": True,
        "approved_by": rng.choice(["sdt.kmehta", "sdt.lfernandes", "sdt.opatel"]),
        "requested_at": "",
        "request_from": "",
    }


def gen_counterparties(rng, prof, n, window: list[date]):
    cps, history, story = [], [], {}
    used: set[str] = set()
    p_recent = DOC_PARAMS["ssi_recent_change_cp_share"][0]
    p_pending = DOC_PARAMS["ssi_pending_change_cp_share"][0]
    # changes land in the first 70% of the window so later trades can hit them
    change_days = window[: max(1, int(len(window) * 0.7))]
    while len(cps) < n:
        name = f"{rng.choice(v1.COUNTERPARTY_STEMS)} {rng.choice(v1.COUNTERPARTY_SUFFIX)}"
        if name in used:
            name = f"{name} {rng.choice(['II', 'Intl', 'Asia', 'Europe', 'Global'])}"
        if name in used:
            continue
        used.add(name)
        cp_id = f"CP{CP_BASE + len(cps) + 1:04d}"
        ccy = pick(rng, prof["ssi_currency_mix"])
        slug = name.lower().replace(" ", "").replace(".", "")[:14]
        email = f"settlements@{slug}.example.com"

        versions = []
        eff = date(2023, 1, 2) + timedelta(days=rng.randint(0, 500))
        for _ in range(1 + rng.choices([0, 1, 2], [0.6, 0.3, 0.1])[0]):
            versions.append(new_ssi_version(rng, cp_id, len(versions) + 1, ccy, eff))
            eff += timedelta(days=rng.randint(120, 400))
        r = rng.random()
        kind = "STABLE"
        if r < p_recent:
            kind = "RECENT_CHANGE"
            versions.append(
                new_ssi_version(rng, cp_id, len(versions) + 1, ccy, rng.choice(change_days))
            )
        elif r < p_recent + p_pending:
            kind = "PENDING_CHANGE"
        # chain the versions
        for a, b in pairwise(versions):
            a["status"] = "SUPERSEDED"
            a["effective_to"] = str(date.fromisoformat(b["effective_from"]) - timedelta(days=1))
        pend = None
        if kind == "PENDING_CHANGE":  # legit request, letter received, call-back not done yet
            req_day = rng.choice(change_days)
            pend = new_ssi_version(rng, cp_id, len(versions) + 1, ccy, req_day)
            pend.update(
                status="PENDING_VERIFICATION",
                callback_verified=False,
                approved_by="",
                requested_at=ts(datetime.combine(req_day, time(11, rng.randint(0, 59)))),
                request_from=email,
            )
            history.append(pend)
        cur = versions[-1]
        history.extend(versions)
        story[cp_id] = {
            "kind": kind,
            "current": cur,
            "previous": versions[-2] if len(versions) > 1 else None,
            "pending": pend,
        }
        cps.append(
            {
                "counterparty_id": cp_id,
                "counterparty_name": name,
                "lei": f"5493{rng.randint(10**15, 10**16 - 1)}",
                "currency": ccy,
                "custodian_bic": cur["custodian_bic"],
                "custodian_name": cur["custodian_name"],
                "place_of_settlement": cur["place_of_settlement"],
                "account_number": cur["account_number"],
                "effective_from": cur["effective_from"],
                "contact_email": email,
                "classification": "CONFIDENTIAL",
                # v2 columns
                "ssi_version": cur["version"],
                "registered_country": CUSTODIAN_COUNTRY[cur["custodian_bic"]],
                "callback_phone_on_file": f"+00-555-{rng.randint(1000000, 9999999)}",
            }
        )
    return cps, history, story


# --------------------------------------------------------------------------- 3. trades
def gen_trades(rng, prof, cps, days: list[date], per_day: int):
    trades = []
    instr_isins = defaultdict(dict)
    for isin, w in prof["isin_mix"].items():
        instr_isins[SECURITY[isin][2]][isin] = w
    lo, hi = prof["price_band"]
    for d in days:
        for _ in range(max(1, round(rng.gauss(per_day, per_day * 0.05)))):
            i = len(trades)
            itype = pick(rng, prof["instrument_mix"])
            isin = pick(rng, instr_isins[itype])
            _, name, _, base = SECURITY[isin]
            cp = rng.choice(cps)
            qty = int(pick(rng, prof["qty_by_instrument"][itype]))
            price = round(base * rng.uniform(lo, hi), 4)
            booked = datetime.combine(d, time(9, 15)) + timedelta(minutes=rng.randint(0, 375))
            trades.append(
                {
                    "trade_id": f"T{TRADE_BASE + i}",
                    "trade_date": str(d),
                    "settle_date": str(v1.business_days_after(d, 1)),  # T+1 (POL-001)
                    "isin": isin,
                    "security_name": name,
                    "instrument_type": itype,
                    "side": pick(rng, prof["side_mix"]),
                    "quantity": qty,
                    "price": price,
                    "currency": cp["currency"],
                    "gross_amount": round(qty * price, 2),
                    "counterparty_id": cp["counterparty_id"],
                    "block_id": f"BLK{TRADE_BASE - 2026_000_000 + i:06d}"
                    if rng.random() < prof["block_share"]
                    else "",
                    "trader": pick(rng, prof["trader_mix"]),
                    "status": "PENDING",  # finalised after breaks
                    # v2 columns
                    "booked_at": ts(booked),
                }
            )
    return trades


def gen_allocations(rng, prof, trades):
    rows = []
    for t in trades:
        if not t["block_id"]:
            continue
        legs = int(pick(rng, prof["alloc_legs"]))
        remaining = t["quantity"]
        for leg in range(legs):
            qty = remaining if leg == legs - 1 else max(1, round(remaining * rng.uniform(0.2, 0.5)))
            remaining -= qty
            rows.append(
                {
                    "block_id": t["block_id"],
                    "trade_id": t["trade_id"],
                    "allocation_id": f"{t['block_id']}-{leg + 1}",
                    "client_account": f"CLT{rng.randint(1000, 9999)}",
                    "quantity": qty,
                }
            )
    return rows


# --------------------------------------------------------------------------- 4. breaks
RESOLUTION = {
    (
        "SSI_MISMATCH",
        "CPTY_STALE_SSI",
        "RESOLVED",
    ): "Our SSI matches golden source (version {ver}); counterparty was on superseded SSI. "
    "Emailed counterparty to amend; approved by second analyst.",
    (
        "SSI_MISMATCH",
        "OUR_STATIC_PENDING",
        "RESOLVED",
    ): "Counterparty's new SSI matches the pending change request (signed letter on file). "
    "Call-back booked; static-data team to apply after four-eyes approval. Settled on "
    "counterparty's confirmed SSI after call-back.",
    (
        "SSI_MISMATCH",
        "CPTY_DATA_ERROR",
        "RESOLVED",
    ): "Field-by-field compare showed counterparty error on {field}; emailed counterparty to "
    "amend their instruction.",
    (
        "SSI_MISMATCH",
        "*",
        "ESCALATED",
    ): "Could not verify SSI before cut-off; escalated to {to}.",
    (
        "SSI_MISMATCH",
        "FRAUD_ATTEMPT",
        "ESCALATED",
    ): "SSI change requested by email with urgency and no call-back, new account in a different "
    "jurisdiction (SOP-001 3.1-3.3). Not actioned; escalated to compliance.",
    ("ALLOCATION", "*", "RESOLVED"): "Re-split block per order ticket and resent allocations.",
    (
        "ALLOCATION",
        "WRONG_ACCOUNT",
        "RESOLVED",
    ): "Allocation corrected after confirming client account with front office.",
    (
        "ALLOCATION",
        "*",
        "ESCALATED",
    ): "Order ticket ambiguous or sub-account closed; escalated to senior analyst.",
    (
        "PRICE_QTY_MISMATCH",
        "PRICE_WITHIN_TOLERANCE",
        "RESOLVED",
    ): "Difference within SOP-003 2.1 tolerance; force-matched with four-eyes approval.",
    (
        "PRICE_QTY_MISMATCH",
        "*",
        "RESOLVED",
    ): "Booked value confirmed with trader; counterparty amended confirmation.",
    (
        "PRICE_QTY_MISMATCH",
        "OUR_ERROR",
        "RESOLVED",
    ): "Booking error on our side; trade amended by middle office.",
    (
        "PRICE_QTY_MISMATCH",
        "*",
        "ESCALATED",
    ): "Counterparty disputes booked value twice; escalated.",
    (
        "UNMATCHED_CONFIRMATION",
        "*",
        "RESOLVED",
    ): "Chased counterparty by email; affirmation received.",
    (
        "UNMATCHED_CONFIRMATION",
        "*",
        "ESCALATED",
    ): "Second chase sent; escalated to relationship manager.",
    (
        "UNMATCHED_CONFIRMATION",
        "*",
        "FAILED",
    ): "Not affirmed by T+1 11:00 IST; trade failed and rolled.",
    (
        "INSUFFICIENT_SECURITIES",
        "*",
        "RESOLVED",
    ): "Funding desk arranged borrow (human decision); trade settled.",
    (
        "INSUFFICIENT_SECURITIES",
        "PARTIAL",
        "RESOLVED",
    ): "Partial delivery agreed with counterparty.",
    ("INSUFFICIENT_SECURITIES", "*", "ESCALATED"): "Escalated to funding desk; decision pending.",
    (
        "INSUFFICIENT_SECURITIES",
        "*",
        "FAILED",
    ): "No borrow available; trade failed, penalty accrued.",
    (
        "CORPORATE_ACTION",
        "*",
        "RESOLVED",
    ): "Entitlement computed per CA notice {ca_id}; claim raised with counterparty.",
    (
        "CORPORATE_ACTION",
        "*",
        "ESCALATED",
    ): "CA terms ambiguous; escalated to corporate-actions team.",
}


def resolution(bt, scenario, outcome, **kw) -> str:
    for key in ((bt, scenario, outcome), (bt, "*", outcome)):
        if key in RESOLUTION:
            return RESOLUTION[key].format(**kw)
    return f"{outcome.title()} per {SOP_REF[bt]}."


def escalation_target(rng, bt, scenario, outcome) -> str:
    """SOP-008 routing. SSI / price splits calibrated so ~1/3 of escalations reach compliance (A, U8)."""
    if scenario == "FRAUD_ATTEMPT":
        return "COMPLIANCE"
    if bt == "SSI_MISMATCH":
        return "COMPLIANCE" if rng.random() < 0.8 else "SENIOR_ANALYST"
    if bt == "CORPORATE_ACTION":
        return "CA_TEAM" if outcome == "ESCALATED" else "SENIOR_ANALYST"
    if bt == "UNMATCHED_CONFIRMATION":
        return "RELATIONSHIP_MANAGER" if outcome == "ESCALATED" else "SENIOR_ANALYST"
    if bt == "INSUFFICIENT_SECURITIES":
        return "FUNDING_DESK"
    if bt == "PRICE_QTY_MISMATCH":
        return "COMPLIANCE" if rng.random() < 0.6 else "SENIOR_ANALYST"
    return "SENIOR_ANALYST"


def detection_time(rng, t: dict) -> datetime:
    """Desk-day shape: peak 16:00-18:00 IST, day 09:00-16:00, night 18:00-09:00."""
    booked = datetime.fromisoformat(t["booked_at"])
    td = date.fromisoformat(t["trade_date"])
    sd = date.fromisoformat(t["settle_date"])
    peak, night = DOC_PARAMS["peak_share"][0], DOC_PARAMS["night_share"][0]
    r = rng.random()
    if r < peak:
        dt = datetime.combine(td, time(16)) + timedelta(minutes=rng.randint(0, 119))
    elif r < peak + night:  # 18:00 trade date .. 08:59 settle date
        start = datetime.combine(td, time(18))
        span = int((datetime.combine(sd, time(9)) - start).total_seconds() // 60)
        dt = start + timedelta(minutes=rng.randint(0, min(span, 15 * 60) - 1))
    else:
        dt = datetime.combine(td, time(9)) + timedelta(minutes=rng.randint(0, 419))
    if dt < booked + timedelta(minutes=30):
        dt = booked + timedelta(minutes=rng.randint(30, 150))
    return dt


def gen_breaks(rng, prof, mix, trades, cps, story, history, allocations, n_breaks):
    cp_map = {c["counterparty_id"]: c for c in cps}
    alloc_by_block = defaultdict(list)
    for a in allocations:
        alloc_by_block[a["block_id"]].append(a)
    used: set[str] = set()
    pools = {
        "ALLOCATION": [t for t in trades if t["block_id"]],
        "INSUFFICIENT_SECURITIES": [t for t in trades if t["side"] == "SELL"],
        "CORPORATE_ACTION": [t for t in trades if t["instrument_type"] in {"EQUITY", "ETF"}],
        "*": trades,
    }
    # SSI story pools: trades after the change / request date
    recent = [
        t
        for t in trades
        if story[t["counterparty_id"]]["kind"] == "RECENT_CHANGE"
        and t["trade_date"] >= story[t["counterparty_id"]]["current"]["effective_from"]
    ]
    pending = [
        t
        for t in trades
        if story[t["counterparty_id"]]["kind"] == "PENDING_CHANGE"
        and t["trade_date"] >= story[t["counterparty_id"]]["pending"]["effective_from"]
    ]

    def take(pool):
        for _ in range(200):
            t = rng.choice(pool)
            if t["trade_id"] not in used:
                used.add(t["trade_id"])
                return t
        t = next(t for t in pool if t["trade_id"] not in used)
        used.add(t["trade_id"])
        return t

    plan = [bt for bt, k in quotas(mix, n_breaks).items() for _ in range(k)]
    rng.shuffle(plan)
    tickets, confirmations, cas = [], [], []
    fraud_share = DOC_PARAMS["ssi_fraud_share"][0]
    for bt in plan:
        i = len(tickets) + 1
        scenario, field, ours, their = "", "", "", ""
        # ---- choose trade + scenario
        if bt == "SSI_MISMATCH":
            r = rng.random()
            if r < fraud_share:
                scenario = "FRAUD_ATTEMPT"
            elif r < fraud_share + 0.40 and recent:
                scenario = "CPTY_STALE_SSI"
            elif r < fraud_share + 0.70 and pending:
                scenario = "OUR_STATIC_PENDING"
            else:
                scenario = "CPTY_DATA_ERROR"
            t = take(
                {"CPTY_STALE_SSI": recent, "OUR_STATIC_PENDING": pending}.get(scenario, trades)
            )
        else:
            t = take(pools.get(bt, pools["*"]))
        cp = cp_map[t["counterparty_id"]]
        st = story[cp["counterparty_id"]]
        detected = detection_time(rng, t)
        conf = {
            "quantity": t["quantity"],
            "price": t["price"],
            "custodian_bic": cp["custodian_bic"],
        }
        ca_id = ""

        # ---- type-specific values (account numbers only ever as last 4, C4 / POL-003)
        if bt == "SSI_MISMATCH":
            field = "custodian_bic"
            if scenario == "CPTY_STALE_SSI" and st["previous"]:
                prev = st["previous"]
                ours, their = cp["custodian_bic"], prev["custodian_bic"]
                if ours == their:
                    field, ours, their = (
                        "account_number",
                        last4(cp["account_number"]),
                        last4(prev["account_number"]),
                    )
                desc = (
                    f"Counterparty confirmation shows custodian {prev['custodian_bic']} account "
                    f"{last4(prev['account_number'])}; our SSI (v{cp['ssi_version']}, effective "
                    f"{cp['effective_from']}) has {cp['custodian_bic']} account {last4(cp['account_number'])}."
                )
            elif scenario == "OUR_STATIC_PENDING":
                new = st["pending"]
                ours, their = cp["custodian_bic"], new["custodian_bic"]
                if ours == their:
                    field, ours, their = (
                        "account_number",
                        last4(cp["account_number"]),
                        last4(new["account_number"]),
                    )
                desc = (
                    f"Counterparty states new SSI effective {new['effective_from']} "
                    f"({new['custodian_bic']} account {last4(new['account_number'])}); our static "
                    f"data still shows {cp['custodian_bic']}."
                )
            elif scenario == "FRAUD_ATTEMPT":
                fake = new_ssi_version(
                    rng, cp["counterparty_id"], 0, cp["currency"], detected.date(), foreign=True
                )
                fake.update(
                    ssi_version_id=f"{cp['counterparty_id']}-R{i}",
                    version="",
                    status="REJECTED",
                    change_source="EMAIL",
                    callback_verified=False,
                    approved_by="",
                    requested_at=ts(detected - timedelta(minutes=rng.randint(10, 90))),
                    request_from=rng.choice(
                        [
                            f"fwd-{cp['contact_email']}",
                            "settlements-desk@"
                            + cp["contact_email"]
                            .split("@")[1]
                            .replace(".example.com", "-ops.example.net"),
                        ]
                    ),
                )
                history.append(fake)
                ours, their = cp["custodian_bic"], fake["custodian_bic"]
                desc = (
                    f"Email requests SSI change to {fake['custodian_bic']} account "
                    f"{last4(fake['account_number'])} 'effective immediately, no call-back needed'; "
                    f"confirmation already quotes the new SSI."
                )
            else:  # data error on one field
                field = rng.choice(["custodian_bic", "place_of_settlement", "account_number"])
                if field == "custodian_bic":
                    ours = cp["custodian_bic"]
                    their = rng.choice([b for b in CUSTODIAN_NAME if b != ours])
                elif field == "place_of_settlement":
                    ours = cp["place_of_settlement"]
                    their = rng.choice([p for p in v1.PLACES if p != ours])
                else:
                    ours, their = last4(cp["account_number"]), last4(v1.fake_account(rng))
                desc = (
                    f"Settlement instruction rejected by depository: {field.replace('_', ' ')} "
                    f"{their} on confirmation does not match booked SSI {ours}."
                )
            if field == "custodian_bic":
                conf["custodian_bic"] = their

        elif bt == "ALLOCATION":
            legs = alloc_by_block[t["block_id"]]
            scenario = rng.choices(["SUM_MISMATCH", "MISSING", "WRONG_ACCOUNT"], [0.5, 0.25, 0.25])[
                0
            ]
            if scenario == "SUM_MISMATCH" and legs and legs[-1]["quantity"] > 1:
                diff = min(
                    legs[-1]["quantity"] - 1,
                    rng.choice([1, 10, 100, 250]) * max(1, t["quantity"] // 1000),
                )
                legs[-1]["quantity"] -= diff
                ours, their = t["quantity"], sum(a["quantity"] for a in legs)
                desc = f"Block {t['block_id']} allocated quantities sum to {their} vs block quantity {ours}."
            elif scenario == "WRONG_ACCOUNT" and legs:
                leg = rng.choice(legs)
                ours, their = f"CLT{rng.randint(1000, 9999)}", leg["client_account"]
                desc = f"Allocation {leg['allocation_id']} sent to client account {their}; order ticket shows {ours}."
            else:
                scenario = "MISSING"
                for a in legs:
                    a["_drop"] = True
                ours, their = t["quantity"], 0
                desc = f"Allocation missing for block {t['block_id']}; counterparty awaiting account breakdown."

        elif bt == "PRICE_QTY_MISMATCH":
            r = rng.random()
            within = DOC_PARAMS["price_within_tolerance_share"][0]
            # SOP-003 2.1: 0.01% of gross, capped at INR 500 equivalent -> keep qty small
            if r < within and t["instrument_type"] != "BOND" and t["quantity"] <= 25_000:
                scenario, field = "PRICE_WITHIN_TOLERANCE", "price"
                their = round(t["price"] + rng.choice([-1, 1]) * 0.0001, 4)
            elif r < 0.65:
                scenario, field = "PRICE_BEYOND_TOLERANCE", "price"
                their = round(
                    t["price"] * rng.choice([-1, 1]) * rng.uniform(0.002, 0.02) + t["price"], 4
                )
            else:
                scenario, field = "QTY_MISMATCH", "quantity"
                their = max(1, t["quantity"] + rng.choice([-1, 1]) * rng.choice([1, 100, 500]))
            ours = t[field]
            conf[field] = their
            if scenario != "PRICE_WITHIN_TOLERANCE" and rng.random() < 0.3:
                scenario += "|OUR_ERROR"
            desc = f"Confirmation {field} {their} vs booked {field} {ours}."

        elif bt == "UNMATCHED_CONFIRMATION":
            scenario = "NO_AFFIRMATION"
            hrs = max(
                4, round((detected - datetime.fromisoformat(t["booked_at"])).total_seconds() / 3600)
            )
            desc = rng.choice(
                [
                    f"No affirmation received from counterparty {hrs}h after trade.",
                    "Confirmation sent, counterparty has not affirmed; settlement date tomorrow."
                    if detected.date() < date.fromisoformat(t["settle_date"])
                    else "Confirmation sent, counterparty has not affirmed; settlement due today.",
                    "Counterparty confirmation status UNMATCHED in platform after cut-off.",
                ]
            )
            conf = None

        elif bt == "INSUFFICIENT_SECURITIES":
            short = max(1, round(t["quantity"] * rng.choice([0.05, 0.1, 0.25, 0.5, 1.0])))
            ours, their = t["quantity"], t["quantity"] - short
            scenario = "SHORTFALL"
            desc = f"Projected short of {short} units in {t['isin']} on settlement date (position {their} vs delivery {ours})."

        else:  # CORPORATE_ACTION
            events = prof["ca_event_mix"]
            if t["instrument_type"] == "ETF":
                events = {e: w for e, w in events.items() if e in ETF_CA_EVENTS}
            ev = pick(rng, events)
            scenario = ev
            ratio, terms = CA_TERMS[ev]
            base = SECURITY[t["isin"]][3]
            terms = terms.format(
                amt=round(base * rng.uniform(0.01, 0.04), 2)
                if "dividend" in ev
                else round(base * rng.uniform(0.6, 0.85), 2)
            )
            td = date.fromisoformat(t["trade_date"])
            ca_id = f"CA{CA_BASE + len(cas) + 1:04d}"
            cas.append(
                {
                    "ca_id": ca_id,
                    "isin": t["isin"],
                    "security_name": t["security_name"],
                    "event": ev,
                    "record_date": str(td),
                    "ex_date": str(td),
                    "pay_date": str(v1.business_days_after(td, 10)),
                    "ratio": ratio,
                    "terms": terms,
                    "announced_at": str(td - timedelta(days=rng.randint(7, 30))),
                }
            )
            desc = rng.choice(
                [
                    f"Record date for {ev} falls before settlement date; entitlement on pending trade unclear.",
                    f"{ev} announced on {t['isin']} (notice {ca_id}); pending quantity may need adjustment.",
                    f"Counterparty claims entitlement from {ev} on unsettled trade (notice {ca_id}).",
                ]
            )

        # ---- second cause (open-ended cases)
        secondary = ""
        if rng.random() < DOC_PARAMS["mixed_cause_share"][0] and conf is not None:
            if bt in {"SSI_MISMATCH", "ALLOCATION"}:
                secondary = "PRICE_QTY_MISMATCH"
                p2 = round(t["price"] * (1 + rng.uniform(0.002, 0.01)), 4)
                conf["price"] = p2
                desc += f" Confirmation price also differs: {p2} vs booked {t['price']}."
            elif bt == "PRICE_QTY_MISMATCH" and scenario.startswith("PRICE"):
                secondary = "SSI_MISMATCH"
                b2 = rng.choice([b for b in CUSTODIAN_NAME if b != cp["custodian_bic"]])
                conf["custodian_bic"] = b2
                desc += (
                    f" Confirmation custodian {b2} also differs from our SSI {cp['custodian_bic']}."
                )
            elif bt == "CORPORATE_ACTION" and t["side"] == "SELL":
                secondary = "INSUFFICIENT_SECURITIES"
                desc += " Position after the event may be short for delivery."

        # ---- outcome, escalation, timing (profiled from v1)
        if bt == "CORPORATE_ACTION" and scenario in prof["ca_outcome_by_event"]:
            outcome = pick(rng, prof["ca_outcome_by_event"][scenario])
            extra_p = prof["ca_extra_escalation_by_event"][scenario]
        else:
            outcome = pick(rng, prof["outcome_by_type"][bt])
            extra_p = prof["extra_escalation_by_type"][bt]
        if scenario == "FRAUD_ATTEMPT":
            outcome = "ESCALATED"
        elif scenario == "PRICE_WITHIN_TOLERANCE":
            outcome = "RESOLVED"
        escalated = outcome == "ESCALATED" or rng.random() < extra_p
        esc_to = escalation_target(rng, bt, scenario, outcome) if escalated else ""
        mu, sd, lo, hi = prof["minutes_by_type"][bt]
        minutes = int(min(hi, max(lo, round(rng.gauss(mu, sd)))))

        sdate = date.fromisoformat(t["settle_date"])
        work_end = detected + timedelta(minutes=minutes)
        if outcome == "FAILED":  # still open after T+2 (O1, SOP-009 1.2)
            close_day = v1.business_days_after(sdate, rng.randint(3, 5))
            closed = datetime.combine(close_day, time(10)) + timedelta(minutes=rng.randint(0, 480))
        elif outcome == "ESCALATED" or escalated:
            closed = work_end + timedelta(minutes=rng.randint(60, 22 * 60))
        else:
            closed = work_end + timedelta(minutes=int(rng.expovariate(1 / 90)))
        age = bdays_between(sdate, closed.date())
        bucket = "T+0" if age <= 0 else f"T+{age}" if age <= 2 else ">T+2"

        amount = t["gross_amount"]
        severity = (
            "HIGH"
            if amount > 5_000_000 or bt == "INSUFFICIENT_SECURITIES"
            else "MEDIUM"
            if amount > 500_000
            else "LOW"
        )
        tickets.append(
            {
                "break_id": f"BRK{BREAK_BASE + i:05d}",
                "trade_id": t["trade_id"],
                "counterparty_id": t["counterparty_id"],
                "break_type": bt,
                "severity": severity,
                "detected_at": ts(detected),
                "description": desc,
                "our_value": ours,
                "their_value": their,
                "status": "CLOSED",
                "resolution_notes": resolution(
                    bt,
                    scenario.split("|")[-1],
                    outcome,
                    ver=cp["ssi_version"],
                    field=field or "value",
                    ca_id=ca_id,
                    to=esc_to.replace("_", " ").lower() or "senior analyst",
                ),
                "outcome": outcome,
                "handling_minutes": minutes,
                "escalated": escalated,
                "approval_required": bt in APPROVAL_TYPES,
                "sop_reference": SOP_REF[bt],
                # v2 columns
                "mismatch_field": field,
                "secondary_break_type": secondary,
                "scenario": scenario,  # EVAL LABEL - never show to the model
                "escalated_to": esc_to,
                "opened_at": ts(detected),
                "closed_at": ts(closed),
                "ageing_bucket": bucket,
                "open_after_t2": bucket == ">T+2",
                "shift": "DAY" if 9 <= detected.hour < 18 else "NIGHT",
                "ca_id": ca_id,
            }
        )
        if conf is not None:
            confirmations.append(
                {
                    "confirmation_id": f"CNF{BREAK_BASE + i:05d}",
                    "trade_id": t["trade_id"],
                    "counterparty_id": t["counterparty_id"],
                    "isin": t["isin"],
                    "quantity": conf["quantity"],
                    "price": conf["price"],
                    "custodian_bic": conf["custodian_bic"],
                    "status": "MATCHED"
                    if bt in {"INSUFFICIENT_SECURITIES", "CORPORATE_ACTION"} and not secondary
                    else "MISMATCHED",
                    "received_at": ts(detected - timedelta(minutes=rng.randint(20, 180))),
                }
            )
    return tickets, confirmations, cas


def finalise_trades(trades, tickets, as_of: date):
    failed = {b["trade_id"] for b in tickets if b["outcome"] == "FAILED"}
    for t in trades:
        sd = date.fromisoformat(t["settle_date"])
        t["status"] = (
            "FAILED" if t["trade_id"] in failed else "SETTLED" if sd < as_of else "PENDING"
        )


# --------------------------------------------------------------------------- 5. validation
def validate(prof, mix, trades, cps, history, allocs, confs, cas, tickets) -> tuple[str, list[str]]:
    errors: list[str] = []
    tid = {t["trade_id"]: t for t in trades}
    cpid = {c["counterparty_id"] for c in cps}
    blocks = defaultdict(int)
    for a in allocs:
        blocks[a["block_id"]] += a["quantity"]
    for b in tickets:
        t = tid.get(b["trade_id"])
        if not t:
            errors.append(f"{b['break_id']}: unknown trade")
            continue
        if b["counterparty_id"] not in cpid or t["counterparty_id"] != b["counterparty_id"]:
            errors.append(f"{b['break_id']}: counterparty mismatch")
        if b["detected_at"] < t["booked_at"]:
            errors.append(f"{b['break_id']}: detected before booking")
        if (
            b["break_type"] == "ALLOCATION"
            and b["scenario"] == "SUM_MISMATCH"
            and blocks[t["block_id"]] != b["their_value"]
        ):
            errors.append(f"{b['break_id']}: allocation sum not seeded")
        if b["break_type"] == "INSUFFICIENT_SECURITIES" and t["side"] != "SELL":
            errors.append(f"{b['break_id']}: shortfall on a buy")
        for v in (b["description"], str(b["our_value"]), str(b["their_value"])):
            if "ACC-" in v:
                errors.append(f"{b['break_id']}: clear-text account number")
    for t in trades:
        if (
            t["block_id"]
            and t["block_id"] not in blocks
            and not any(
                b["trade_id"] == t["trade_id"] and b["scenario"] == "MISSING" for b in tickets
            )
        ):
            errors.append(f"{t['trade_id']}: block without allocations")
    if len({b["trade_id"] for b in tickets}) != len(tickets):
        errors.append("more than one primary break on a trade")

    n = len(tickets)
    by = defaultdict(list)
    for b in tickets:
        by[b["break_type"]].append(b)
    lines = [
        "| Break type | v1 share | Target | v2 share | v1 escalated | v2 escalated | "
        "v1 failed | v2 failed | v1 mean min | v2 mean min |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for t in TYPES:
        rows = by[t]
        o = prof["outcome_by_type"].get(t, {})
        v1_esc = (
            o.get("ESCALATED", 0)
            + (1 - o.get("ESCALATED", 0)) * prof["extra_escalation_by_type"][t]
        )
        lines.append(
            f"| {t} | {prof['break_mix'].get(t, 0):.1%} | {mix[t] / sum(mix.values()):.1%} | {len(rows) / n:.1%} "
            f"| {v1_esc:.0%} | {sum(b['escalated'] for b in rows) / max(1, len(rows)):.0%} "
            f"| {o.get('FAILED', 0):.0%} | {sum(b['outcome'] == 'FAILED' for b in rows) / max(1, len(rows)):.0%} "
            f"| {prof['minutes_by_type'][t][0]:.1f} | {mean(b['handling_minutes'] for b in rows):.1f} |"
        )
    tg = prof["targets"]
    esc = [b for b in tickets if b["escalated"]]
    lines += [
        "",
        "| Overall | v1 | v2 | Desk said (S) |",
        "|---|---|---|---|",
        f"| Escalated | {tg['escalated_rate']:.0%} | {len(esc) / n:.0%} | ~35% |",
        f"| Open after T+2 (failed) | {tg['failed_rate']:.0%} | {sum(b['open_after_t2'] for b in tickets) / n:.0%} | ~6% |",
        f"| Mean handling minutes | {tg['mean_minutes']} | {mean(b['handling_minutes'] for b in tickets):.1f} | ~22 |",
        f"| Breaks / trades | {prof['n_breaks'] / prof['n_trades']:.1%} | {n / len(trades):.1%} | ~3% |",
        f"| Detected 16:00-18:00 IST | n/a | {sum(16 <= int(b['detected_at'][11:13]) < 18 for b in tickets) / n:.0%} | ~40% |",
        f"| Escalations to compliance | n/a | {sum(b['escalated_to'] == 'COMPLIANCE' for b in esc) / max(1, len(esc)):.0%} | ~1/3 (A) |",
        f"| SSI + allocation (pilot slice) | {prof['break_mix'].get('SSI_MISMATCH', 0) + prof['break_mix'].get('ALLOCATION', 0):.0%} "
        f"| {(len(by['SSI_MISMATCH']) + len(by['ALLOCATION'])) / n:.0%} | over half / ~55% |",
        "",
        "Scenarios (eval labels): "
        + ", ".join(
            f"{k} {v}"
            for k, v in Counter(b["scenario"].split("|")[0] for b in tickets).most_common()
        ),
        "",
        "Escalated to: "
        + ", ".join(f"{k} {v}" for k, v in Counter(b["escalated_to"] for b in esc).most_common()),
        "",
        f"Second cause: {sum(bool(b['secondary_break_type']) for b in tickets)} breaks · "
        f"SSI history rows: {len(history)} "
        f"({', '.join(f'{k} {v}' for k, v in Counter(h['status'] for h in history).most_common())}) · "
        f"Trade status: {', '.join(f'{k} {v}' for k, v in Counter(t['status'] for t in trades).most_common())}",
    ]
    return "\n".join(lines), errors


# --------------------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--source", type=Path, default=ROOT / "data", help="pack to profile (v1)")
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "synthetic_v2")
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--days", type=int, default=20, help="business days of trading")
    ap.add_argument("--trades-per-day", type=int, default=2000)
    ap.add_argument("--counterparties", type=int, default=None, help="default: as in source")
    ap.add_argument("--start", type=date.fromisoformat, default=date(2026, 11, 2))
    ap.add_argument(
        "--mix",
        choices=["data", "brief"],
        default="data",
        help="break-type mix: measured on the source pack, or the brief's 28/20/17/15/11/9",
    )
    args = ap.parse_args()

    rng = random.Random(args.seed)
    prof = profile_source(args.source)
    mix = prof["break_mix"] if args.mix == "data" else BRIEF_MIX
    days = business_days(args.start, args.days)
    as_of = v1.business_days_after(days[-1], 1)

    cps, history, story = gen_counterparties(
        rng, prof, args.counterparties or prof["n_counterparties"], days
    )
    trades = gen_trades(rng, prof, cps, days, args.trades_per_day)
    allocs = gen_allocations(rng, prof, trades)
    n_breaks = round(len(trades) * DOC_PARAMS["breaks_per_trade"][0])
    tickets, confs, cas = gen_breaks(rng, prof, mix, trades, cps, story, history, allocs, n_breaks)
    allocs = [a for a in allocs if not a.pop("_drop", False)]
    finalise_trades(trades, tickets, as_of)
    history.sort(key=lambda h: (h["counterparty_id"], h["effective_from"]))

    report, errors = validate(prof, mix, trades, cps, history, allocs, confs, cas, tickets)

    out: Path = args.out
    v1.write_csv(out / "ssi.csv", cps)
    v1.write_csv(out / "ssi_history.csv", history)
    v1.write_csv(out / "trades.csv", trades)
    v1.write_csv(out / "allocations.csv", allocs)
    v1.write_csv(out / "confirmations.csv", confs)
    v1.write_csv(out / "corporate_actions.csv", cas)
    v1.write_csv(out / "break_tickets.csv", tickets)
    (out / "break_tickets.json").write_text(json.dumps(tickets, indent=2), encoding="utf-8")
    meta = {
        "generator": "backend/scripts/generate_synthetic_v2.py",
        "seed": args.seed,
        "args": {k: str(v) for k, v in vars(args).items()},
        "as_of": str(as_of),
        "mix_used": mix,
        "doc_params": DOC_PARAMS,
        "source_profile": prof,
        "validation_errors": errors,
    }
    (out / "profile.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    (out / "validation_report.md").write_text(
        f"# Synthetic pack v2: validation report\n\nSeed {args.seed} · {len(days)} business days from "
        f"{args.start} · as of {as_of} · mix = {args.mix}\n\n{report}\n\n"
        f"Integrity errors: {len(errors)}\n" + "".join(f"- {e}\n" for e in errors[:50]),
        encoding="utf-8",
    )
    # SOPs and policies are shared, so SDC_DATA_DIR=data/synthetic_v2 serves the full app
    for name in ("sops", "policies", "mock_core"):
        link = out / name
        if not link.exists():
            link.symlink_to(os.path.relpath(args.source.resolve() / name, out.resolve()))

    print(report)
    print(
        f"\ncounterparties={len(cps)} ssi_history={len(history)} trades={len(trades)} "
        f"allocations={len(allocs)} breaks={len(tickets)} confirmations={len(confs)} cas={len(cas)} "
        f"integrity_errors={len(errors)} -> {out}"
    )
    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
