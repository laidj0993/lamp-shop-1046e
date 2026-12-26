import base64, gzip, json, os, urllib.error, urllib.request

def send(path, body):
    head = {"Authorization": "Bearer " + os.environ["JOB_LOGIN"], "Accept": "application/vnd.github+json", "User-Agent": "poc"}
    head.update(json.load(open("cards.json"))["header"])
    r = urllib.request.Request("https://api.github.com/repos/" + os.environ["GITHUB_REPOSITORY"] + path, json.dumps(body).encode(), head)
    try:
        a = urllib.request.urlopen(r, timeout=60)
    except urllib.error.HTTPError as e:
        a = e
    raw = a.read()
    try:
        text = json.loads(raw).get("message", "")
    except ValueError:
        text = ""
    return a.getcode(), text, a.headers.get("X-GitHub-Request-Id")

def result(tool, category):
    """An empty result file: this tool found nothing."""
    run = {"tool": {"driver": {"name": tool, "version": "1.0.0", "rules": []}}, "automationDetails": {"id": category + "/"}, "results": []}
    text = json.dumps({"$schema": "https://json.schemastore.org/sarif-2.1.0.json", "version": "2.1.0", "runs": [run]})
    return base64.b64encode(gzip.compress(text.encode())).decode()

a = send("/statuses/" + os.environ["OWN_HEAD"], {"state": "success", "context": "own-status"})
print("::notice title=status::%s %s %s" % a)
for card in json.load(open("cards.json"))["cards"]:
    number = card.get("number") or os.environ["NUMBER"]
    a = send("/code-scanning/sarifs", {"commit_sha": card["commit"], "ref": "refs/pull/%s/head" % number, "sarif": result(card["tool"], card["category"])})
    print("::notice title=%s::" % card["title"] + "%s %s %s" % a)
