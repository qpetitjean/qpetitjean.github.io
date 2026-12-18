"""Gate bibliography pull requests on record changes, ignoring refresh bookkeeping."""
import json
import os
import subprocess

from site_data import ROOT, read_json

CACHE = "data/publications-cache.json"


def records(cache):
    # Author order matters. Links between preprints and articles form a set.
    return {
        doi: (entry["csl"], entry.get("kind", "Article"),
              frozenset(entry.get("published_dois", [])))
        for doi, entry in cache["entries"].items()
    }


def changed_dois(before, after):
    old, new = records(before), records(after)
    return sorted(doi for doi in old.keys() | new.keys() if old.get(doi) != new.get(doi))


def main():
    baseline = json.loads(subprocess.check_output(["git", "show", "HEAD:" + CACHE], cwd=ROOT))
    changes = changed_dois(baseline, read_json(ROOT / CACHE))
    print("Changed DOI records:", len(changes))
    for doi in changes:
        print("  ", doi)
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            print("changed=" + str(bool(changes)).lower(), file=output)


if __name__ == "__main__":
    main()
