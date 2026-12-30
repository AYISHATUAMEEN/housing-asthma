"""Shared configuration: paths, harmonized definitions, and the registration guard."""
import os, json, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
PROC = os.path.join(ROOT, "data", "processed")
OUT = os.path.join(ROOT, "output")
AHCP = os.environ.get("AHCP_DIR", os.path.join(os.path.dirname(ROOT), "ahcp", "data", "processed"))
REGISTRATION = os.path.join(ROOT, "docs", "REGISTRATION.json")

# Fay BRR / successive-difference constant for AHS replicate weights (HUD/Census: var = 4/160 * sum (theta_r - theta_0)^2)
REP_K = 4.0 / 160.0
N_REP = 160

# Harmonized assistance groups (both years from the HUD administrative-record match)
#   2011 HUDADMIN: 1 public housing, 2 voucher, 3 privately owned subsidized (project-based), 4 none
#   2015 HUDSUB:   1 public housing or privately owned project-based, 2 Housing Choice Voucher, 3 all other renters
GROUPS = {"project": "HUD project-based (public housing or privately owned)", "voucher": "Housing Choice Voucher", "unassisted": "Not HUD-assisted"}

# Five core triggers, past 12 months, asked of all occupied units in both years (primary family, Holm-adjusted)
CORE_TRIGGERS = ["roach", "rodent", "mold", "leak_out", "leak_in"]
# Secondary triggers (Healthy Homes items; 2015 split sample 2 only, all units in 2011)
SECONDARY_TRIGGERS = ["musty", "smoke_inside", "smoke_incursion"]
LABELS = {"roach": "Cockroaches", "rodent": "Mice or rats", "mold": "Mold (>= letter-size area)",
          "leak_out": "Water leak from outside", "leak_in": "Water leak from inside",
          "musty": "Musty smell (at least monthly)", "smoke_inside": "Tobacco smoked inside home",
          "smoke_incursion": "Smoke entering from elsewhere in building"}

POVERTY_BANDS = [(-1, 50, "<50%"), (50, 100, "50-99%"), (100, 200, "100-199%"), (200, 400, "200-399%"), (400, 10 ** 9, "400%+")]


def registered():
    return os.path.exists(REGISTRATION)


def guard(dry_run):
    """Confirmatory outcome analyses run only after the pre-analysis plan is registered."""
    if dry_run:
        return "dryrun"
    if not registered():
        sys.exit("Refusing to run confirmatory analyses: docs/REGISTRATION.json not found. "
                 "Register the pre-analysis plan on OSF first, or use --dry-run (simulated outcomes).")
    reg = json.load(open(REGISTRATION))
    print(f"Registered plan: {reg.get('osf_url')} ({reg.get('registered_on')})")
    return "confirmatory"
