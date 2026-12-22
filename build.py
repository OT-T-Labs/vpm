"""Builds the VPM listing from GitHub releases.

Reads source.json and writes two files into site/:
  index.json  the VPM listing: every release of the package repos that has a package ZIP
  apps.json   the newest release of each Windows app, for the download section of the page

A ZIP is only downloaded when the published listing does not hold it yet. Any error ends the run
with a non-zero exit code, so the published listing stays as it is.
"""
import hashlib
import io
import json
import os
import sys
import urllib.error
import urllib.request
import zipfile

API = os.environ.get("GITHUB_API_URL", "https://api.github.com")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")


def fetch(url, headers=None):
    request = urllib.request.Request(url, headers={"User-Agent": "vpm-listing", **(headers or {})})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def api(path):
    headers = {"Accept": "application/vnd.github+json"}
    if TOKEN:
        headers["Authorization"] = "Bearer " + TOKEN
    try:
        return json.loads(fetch(API + path, headers))
    except urllib.error.HTTPError as e:
        hint = " (repository private, or no release yet?)" if e.code == 404 else ""
        sys.exit(f"{path}: HTTP {e.code}{hint}")


def releases(repo):
    page = 1
    while batch := api(f"/repos/{repo}/releases?per_page=100&page={page}"):
        yield from (r for r in batch if not r["draft"] and not r["prerelease"])
        page += 1


def published(url):
    """The entries of the listing that is online, by download URL."""
    try:
        listing = json.loads(fetch(url))
    except (urllib.error.URLError, ValueError):
        return {}
    return {m["url"]: m for p in listing["packages"].values() for m in p["versions"].values()}


def manifest(tag, asset, known):
    """package.json of a package ZIP, with the download URL and checksum the listing needs."""
    url = asset["browser_download_url"]
    digest = (asset.get("digest") or "").removeprefix("sha256:")
    if digest and url in known and known[url].get("zipSHA256") == digest:
        return known[url]
    data = fetch(url)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if "package.json" not in z.namelist():
            return None
        entry = json.loads(z.read("package.json"))
    if "v" + entry["version"] != tag:
        sys.exit(f"{url}: package.json says {entry['version']}, the release is {tag}")
    entry["url"] = url
    entry["zipSHA256"] = hashlib.sha256(data).hexdigest()
    return entry


def version_key(version):
    core, _, pre = version.partition("-")
    return [int(n) for n in core.split(".")], pre == "", pre


def build_listing(source):
    known = published(source["url"])
    packages = {}
    for repo in source["packages"]:
        found = 0
        for release in releases(repo):
            for asset in release["assets"]:
                if not asset["name"].endswith(".zip"):
                    continue
                entry = manifest(release["tag_name"], asset, known)
                if entry:
                    packages.setdefault(entry["name"], {})[entry["version"]] = entry
                    found += 1
        if not found:
            sys.exit(f"{repo}: no release with a package ZIP")
        print(f"{repo}: {found} version(s)")
    return {
        **{key: source[key] for key in ("name", "id", "url", "author")},
        "packages": {
            name: {"versions": {v: versions[v] for v in sorted(versions, key=version_key)}}
            for name, versions in packages.items()
        },
    }


def build_apps(source):
    apps = []
    for app in source["apps"]:
        release = api(f"/repos/{app['repo']}/releases/latest")
        files = {a["name"].rsplit(".", 1)[-1]: a["browser_download_url"] for a in release["assets"]}
        if "exe" not in files or "zip" not in files:
            sys.exit(f"{app['repo']} {release['tag_name']}: installer or ZIP missing")
        apps.append({**app, "version": release["tag_name"].removeprefix("v"), "page": release["html_url"],
                     "installer": files["exe"], "zip": files["zip"]})
        print(f"{app['repo']}: {release['tag_name']}")
    return apps


def main():
    with open(os.path.join(os.path.dirname(SITE), "source.json"), encoding="utf-8") as f:
        source = json.load(f)
    for name, content in (("index.json", build_listing(source)), ("apps.json", build_apps(source))):
        with open(os.path.join(SITE, name), "w", encoding="utf-8", newline="\n") as f:
            json.dump(content, f, indent=2, ensure_ascii=False)
            f.write("\n")


if __name__ == "__main__":
    main()
