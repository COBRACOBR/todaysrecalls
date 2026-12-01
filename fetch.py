"""Download fresh public recall data (US government, public domain) into data/.

NHTSA: bulk flat file (all vehicle recalls since 2010), updated daily.
FDA:   openFDA food enforcement reports (last 2 years).
CPSC:  consumer product recalls (since 2022).
"""
import json, pathlib, sys, time, urllib.request, urllib.parse, datetime

ROOT = pathlib.Path(__file__).resolve().parent
if ROOT.name == "gen":
    ROOT = ROOT.parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
UA = {"User-Agent": "todaysrecalls-site-builder/1.0"}


def get(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception as e:  # network hiccup: retry with backoff
            if i == tries - 1:
                raise
            print("retry", url, e, file=sys.stderr)
            time.sleep(5 * (i + 1))


def fetch_nhtsa():
    b = get("https://static.nhtsa.gov/odi/ffdd/rcl/FLAT_RCL_POST_2010.zip")
    (DATA / "FLAT_RCL_POST_2010.zip").write_bytes(b)
    print("nhtsa bytes", len(b))


CMPL_FILES = ["COMPLAINTS_RECEIVED_2010-2014.zip", "COMPLAINTS_RECEIVED_2015-2019.zip",
              "COMPLAINTS_RECEIVED_2020-2024.zip", "COMPLAINTS_RECEIVED_2025-2026.zip"]


def fetch_cmpl():
    """NHTSA owner complaints, by year received (big files, streamed to disk)."""
    for name in CMPL_FILES:
        req = urllib.request.Request("https://static.nhtsa.gov/odi/ffdd/cmpl/" + name, headers=UA)
        with urllib.request.urlopen(req, timeout=600) as r, open(DATA / name, "wb") as f:
            while True:
                b = r.read(1 << 20)
                if not b:
                    break
                f.write(b)
        print("cmpl", name, (DATA / name).stat().st_size)


def fetch_fda():
    since = (datetime.date.today() - datetime.timedelta(days=730)).strftime("%Y%m%d")
    today = datetime.date.today().strftime("%Y%m%d")
    out, skip = [], 0
    while True:
        q = urllib.parse.urlencode({
            "search": f"report_date:[{since} TO {today}]",
            "sort": "report_date:desc", "limit": 1000, "skip": skip})
        try:
            js = json.loads(get("https://api.fda.gov/food/enforcement.json?" + q))
        except Exception as e:
            if skip and "404" in str(e):
                break
            raise
        res = js.get("results", [])
        out += res
        total = js["meta"]["results"]["total"]
        skip += len(res)
        if not res or skip >= total or skip >= 25000:
            break
        time.sleep(0.5)
    (DATA / "fda_food.json").write_text(json.dumps(out), encoding="utf-8")
    print("fda food", len(out))


def fetch_cpsc():
    b = get("https://www.saferproducts.gov/RestWebServices/Recall?format=json&RecallDateStart=2022-01-01")
    js = json.loads(b)
    (DATA / "cpsc.json").write_text(json.dumps(js), encoding="utf-8")
    print("cpsc", len(js))


if __name__ == "__main__":
    which = sys.argv[1:] or ["nhtsa", "cmpl", "fda", "cpsc"]
    for w in which:
        globals()["fetch_" + w]()
