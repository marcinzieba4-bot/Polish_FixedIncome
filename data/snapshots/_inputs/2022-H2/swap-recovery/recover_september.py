"""Reconstruct three September 2022 prior-session closes, with explicit rounding bounds.

The estimated PLN swap/FRA values are the baseline implied by the next Polish
session's Santander market table. The original C-dated rates were market
observations, but the subtraction is only a reconstruction. Official C-dated
WIBOR rates are read directly from GPW Benchmark annual PDF, page 5.
"""
from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
source = json.loads((ROOT / "09" / "santander.json").read_text())
sessions = sorted(json.loads(f.read_text())["date"] for f in (ROOT / "09" / "raw").glob("bondspot_*.json"))
wibor_url = "https://gpwbenchmark.pl/pub/BENCHMARK/files/WIBID_WIBOR/roczne/WIBID_WIBOR_stawki_referencyjne_2022.pdf"
tenors = ("on", "tn", "sw", "2w", "1m", "3m", "6m", "1y")
official = {
    # GPWB page 5 columns alternate WIBID, WIBOR, starting with Overnight.
    "2022-09-02": (6.76, 6.79, 6.89, 6.95, 6.96, 7.15, 7.35, 7.51),
    "2022-09-16": (6.73, 6.71, 6.87, 6.91, 7.00, 7.15, 7.32, 7.46),
    "2022-09-22": (6.64, 6.68, 6.95, 7.00, 7.04, 7.14, 7.32, 7.46),
}


def bps(quote):
    return round(quote * 100)


def recover(level, change):
    if len(level) != len(change) or level.keys() != change.keys():
        raise ValueError("The quote and change columns disagree on tenors.")
    return {tenor: (bps(quote) - int(change[tenor])) / 100 for tenor, quote in level.items()}


def contracts(row):
    return (
        (row["irs"]["PLN"], row["irs_change_bp"]["PLN"]),
        (row["fra"], row["fra_change_bp"]),
    )


control = {"PLN IRS": Counter(), "PLN FRA": Counter(), "WIBOR": Counter()}
pairs = 0
for before, after in zip(sessions, sessions[1:]):
    row0 = next((r for r in source.values() if r["market_cutoff"] == before and not r.get("identical_to_issue")), None)
    row1 = next((r for r in source.values() if r["market_cutoff"] == after and not r.get("identical_to_issue")), None)
    if row0 is None or row1 is None:
        continue
    for name, quotes, levels in zip(
        control, (*contracts(row0), (row0["wibor"], row0["wibor_change_bp"])),
        (*contracts(row1), (row1["wibor"], row1["wibor_change_bp"])),
    ):
        for tenor in levels[0].keys() & quotes[0].keys():
            residual = bps(levels[0][tenor]) - bps(quotes[0][tenor]) - int(levels[1][tenor])
            control[name][residual] += 1
    pairs += 1

assert pairs == 15, pairs
assert all(abs(bp) <= 1 for name in ("PLN IRS", "PLN FRA") for bp in control[name]), control
assert control["WIBOR"].keys() == {0}, control
output = {}
for cutoff, fixings in official.items():
    i = sessions.index(cutoff)
    report, next_issue = sessions[i + 1:i + 3]
    stale, following = source[report], source[next_issue]
    stale_origin = source[stale["identical_to_issue"]]
    assert stale["irs"]["PLN"] == stale_origin["irs"]["PLN"] and stale["fra"] == stale_origin["fra"]
    assert following["market_cutoff"] == report and following["publication_date"] == next_issue
    assert not following.get("identical_to_issue")
    wibor = dict(zip(tenors, fixings))
    wibor_from_change = recover(following["wibor"], following["wibor_change_bp"])
    assert wibor_from_change == wibor, (cutoff, wibor_from_change, wibor)
    irs, fra = (recover(*quotes) for quotes in contracts(following))
    stale_curve_difference = {
        tenor: bps(quote) - bps(stale["irs"]["PLN"][tenor]) for tenor, quote in irs.items()
    }
    assert sum(abs(delta) > 1 for delta in stale_curve_difference.values()) >= 2
    note = (
        f"PLN IRS and FRA are estimates for the {cutoff} close, reconstructed by subtracting "
        f"the prior-session changes from the following table dated {report}. The {report} issue "
        "duplicates earlier IRS/FRA values and was discarded. On independent adjacent printed "
        "September observations, the subtraction differed by up to 1 bp. The exact C-dated WIBOR "
        "fixings are from GPW Benchmark page 5 and match the inferred change baseline on all eight tenors. "
        "No market level or commentary after the market cutoff is shown as a report input."
    )
    output[report] = {
        "report_date": report,
        "market_cutoff": cutoff,
        "publication_date": following["publication_date"],
        "archive_stamp": following["archive_stamp"],
        "source": following["source"],
        "source_market_cutoff": following["market_cutoff"],
        "source_table_heading": following["table_heading"],
        "irs": {"PLN": irs},
        "wibor": wibor,
        "fra": fra,
        "reconstructed": True,
        "precision_bp": 1,
        "audit_note": note,
        "wibor_source": wibor_url,
        "wibor_source_page": 5,
        "reconstruction": {
            "status": "estimated_prior_session",
            "source_market_cutoff": report,
            "stale_issue": stale["source"],
            "stale_source_issue": stale["identical_to_issue"],
            "stale_table_label": stale["table_heading"],
            "calibration_pair_count": pairs,
            "control_residuals_bp": control,
            "estimate_minus_stale_irs_bp": stale_curve_difference,
            "wibor_source": wibor_url,
            "wibor_source_page": 5,
            "audit_note": note,
        },
    }

(ROOT / "recovery" / "09.json").write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n")
print(pairs, control)
for report, row in output.items():
    print(report, row["market_cutoff"], row["reconstruction"]["estimate_minus_stale_irs_bp"])
