import os
import time

import httpx

ENDPOINT = "https://cahier-de-prepa.fr/mp2i-thiers"  # If you are not in Thiers' MP2I, replace this with your own url
COOKIES = "CDP_SESSION_PERM=???; CDP_SESSION=???"  # Put your session cookies here
OUTPUT_FOLDER = "Cahier_de_Prepa_Backup"  # Replace if needed

session = httpx.Client(
    headers={
        "User-Agent": "cahier-de-prepa-downloader/1.0 (https://github.com/mp2i-thiers/cahier-de-prepa-downloader)",
    },
    cookies=dict([x.split("=") for x in COOKIES.split("; ")]),
)


def process_page(url: str, folder: str):
    time.sleep(0.3)
    print(f"Processing {url}")
    resp = session.get(url)
    if resp.status_code != 200 or '<a class="icon-connexion"' in (text := resp.text):
        raise RuntimeError("Not logged in, script cannot proceed")

    files = text.split("  </p>\n\n")[1].split('  <div id="aide-download">')[0].split("<h3>Documents récents</h3>")[0]
    docs = []
    for line in files.splitlines():  # Horrible but it works
        if 'class="repcontenu"' in line:  # Folder
            url = line.split('<a href="')[1].split('"><')[0]
            name = line.split('"nom">')[1].split("</span>")[0]
            process_page(f"{ENDPOINT}/docs{url}", os.path.join(folder, name))
        if 'class="docdonnees"' in line:  # Document
            ftype = (c := line.split('onnees">(')[1]).split(",")[0]
            date = (c := c.split(", "))[1].split(",")[0]
            size = (c := c[2]).split(")")[0].replace("&nbsp;", "")
            url = c.split('href="')[1].split('"')[0].split("&amp")[0]
            name = c.split('<span class="nom">')[1].split("</span>")[0]
            docs.append({"type": ftype, "date": date, "size": size, "url": f"{ENDPOINT}/{url}", "name": name})
    download_docs(docs, folder)


def download_docs(docs: list, folder: str):
    os.makedirs(folder, exist_ok=True)
    for doc in docs:
        path = os.path.join(folder, f"{doc['name']}.{doc['type']}".replace("/", "_"))  # Valid path on Linux (just don't use windows)
        ts = time.mktime(time.strptime(doc["date"], "%d/%m/%Y"))
        if os.path.exists(path) and int(os.path.getmtime(path)) == int(ts):
            file_size = os.path.getsize(path)
            sz_str = doc["size"]

            match = False
            if sz_str.endswith("ko"):
                val = int(sz_str[:-2])
                match = (val - 1) * 1000 <= file_size <= (val + 1) * 1024
            elif sz_str.endswith("Mo"):
                val = int(sz_str[:-2])
                match = (val - 1) * 1_000_000 <= file_size <= (val + 1) * 1024 * 1024

            if match:
                print("Skipping existing", path)
                continue

        resp = session.get(doc["url"])
        if resp.status_code != 200:
            print("Error", resp.status_code, resp.text[:120])
            continue
        with open(path, "wb") as f:
            f.write(resp.content)
        os.utime(path, (ts, ts))
        print("Downloaded", path)
        time.sleep(0.5)


if __name__ == "__main__":
    process_page(f"{ENDPOINT}/docs", OUTPUT_FOLDER)
