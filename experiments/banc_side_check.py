"""Left/right check of gustatory sensory neurons on a second connectome (BANC v888).

Step 1: list the files of the BANC Harvard Dataverse deposit (doi:10.7910/DVN/7WTH1N,
Bates et al. 2026 Nature) so we can pick annotation and connectivity tables.
Runs in GitHub Actions (authorised by the project owner): this container cannot reach
dataverse.harvard.edu.
"""
from __future__ import annotations

import json
import urllib.request

DOI = "doi:10.7910/DVN/7WTH1N"
API = "https://dataverse.harvard.edu/api"


def list_files():
    req = urllib.request.Request(f"{API}/datasets/:persistentId/?persistentId={DOI}",
                                 headers={"User-Agent": "Mozilla/5.0 (compatible; flystate-research)", "Accept": "application/json"})
    with urllib.request.urlopen(req) as r:
        d = json.load(r)
    files = d["data"]["latestVersion"]["files"]
    for f in files:
        df = f["dataFile"]
        print(df["id"], df.get("filesize"), f.get("directoryLabel", ""), df["filename"], "|",
              (f.get("description") or "")[:150].replace("\n", " "))
    return files


if __name__ == "__main__":
    list_files()
