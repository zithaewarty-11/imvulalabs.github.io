import httpx
from sqlalchemy.orm import Session
from app.models.threat_intel import ThreatAdvisory

CISA_KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"

FALLBACK_DATA = [
    {
        "cveID": "CVE-2024-3400",
        "vulnerabilityName": "Palo Alto Networks PAN-OS Command Injection",
        "shortDescription": "A command injection vulnerability in the GlobalProtect feature of PAN-OS allows unauthenticated remote code execution.",
        "vendorProject": "Palo Alto Networks",
        "product": "PAN-OS",
        "dateAdded": "2024-04-12",
        "dueDate": "2024-04-19",
    },
    {
        "cveID": "CVE-2023-4966",
        "vulnerabilityName": "Citrix NetScaler Buffer Overflow (CitrixBleed)",
        "shortDescription": "Sensitive information disclosure vulnerability in Citrix NetScaler ADC and Gateway.",
        "vendorProject": "Citrix",
        "product": "NetScaler ADC and Gateway",
        "dateAdded": "2023-10-18",
        "dueDate": "2023-11-08",
    },
    {
        "cveID": "CVE-2024-1709",
        "vulnerabilityName": "ConnectWise ScreenConnect Authentication Bypass",
        "shortDescription": "Authentication bypass vulnerability allows an attacker to create an admin account on ScreenConnect.",
        "vendorProject": "ConnectWise",
        "product": "ScreenConnect",
        "dateAdded": "2024-02-22",
        "dueDate": "2024-02-29",
    },
    {
        "cveID": "CVE-2024-23897",
        "vulnerabilityName": "Jenkins CLI Arbitrary File Read",
        "shortDescription": "Jenkins CLI allows attackers to read arbitrary files on the Jenkins controller file system.",
        "vendorProject": "Jenkins",
        "product": "Jenkins",
        "dateAdded": "2024-01-30",
        "dueDate": "2024-02-20",
    },
    {
        "cveID": "CVE-2024-21762",
        "vulnerabilityName": "Fortinet FortiOS Out-of-Bounds Write",
        "shortDescription": "Out-of-bounds write vulnerability in FortiOS SSL VPN allowing remote code execution.",
        "vendorProject": "Fortinet",
        "product": "FortiOS",
        "dateAdded": "2024-02-09",
        "dueDate": "2024-02-16",
    },
]


async def refresh_advisories(db: Session) -> dict:
    """Fetch CISA KEV feed. Falls back to bundled data if the network fails."""
    source = "CISA"
    raw_vulns = []

    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.get(CISA_KEV_URL)
            resp.raise_for_status()
            data = resp.json()
            raw_vulns = data.get("vulnerabilities", [])[:500]  # cap at 500 to keep it fast
    except Exception as e:
        print(f"CISA fetch failed, using fallback: {e}")
        raw_vulns = FALLBACK_DATA
        source = "CISA (Fallback)"

    inserted = 0
    updated = 0
    for v in raw_vulns:
        cve = v.get("cveID", "").strip()
        if not cve:
            continue
        existing = db.query(ThreatAdvisory).filter(ThreatAdvisory.cve_id == cve).first()
        if existing:
            existing.title = v.get("vulnerabilityName", "")[:300]
            existing.description = v.get("shortDescription", "")
            existing.vendor_project = v.get("vendorProject", "")[:200]
            existing.product = v.get("product", "")[:200]
            existing.date_added = v.get("dateAdded", "")
            existing.due_date = v.get("dueDate", "")
            existing.url = f"https://nvd.nist.gov/vuln/detail/{cve}"
            updated += 1
        else:
            db.add(ThreatAdvisory(
                cve_id=cve,
                title=v.get("vulnerabilityName", "")[:300],
                description=v.get("shortDescription", ""),
                severity="high",
                source=source,
                vendor_project=v.get("vendorProject", "")[:200],
                product=v.get("product", "")[:200],
                date_added=v.get("dateAdded", ""),
                due_date=v.get("dueDate", ""),
                url=f"https://nvd.nist.gov/vuln/detail/{cve}",
            ))
            inserted += 1
    db.commit()
    return {"source": source, "inserted": inserted, "updated": updated, "total_in_feed": len(raw_vulns)}
