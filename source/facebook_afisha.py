#!/usr/bin/env python3
"""Post a prepared events album to the CyNews24 Facebook Page.

Each post is a list of real photographs, one per event, in the same order as the
events in the message. Do not attach a collage or a designed poster cover.

Reads <folder>/posts.json, a list of {"id", "message", "images": [file names in <folder>]}.
Each post is published once; <folder>/posted.json remembers the result.
Environment: FB_PAGE_TOKEN, FB_PAGE_ID (repository secrets, never printed), DRY_RUN=true to
only check the Page and print the messages.
"""
import json, os, sys, uuid, urllib.request, urllib.parse, urllib.error
from social_utm import tag_text

API = "https://graph.facebook.com/v21.0"
TOKEN = os.environ.get("FB_PAGE_TOKEN", "")
PAGE = os.environ.get("FB_PAGE_ID", "")


def redact(s):
    s = str(s)
    return s.replace(TOKEN, "***") if TOKEN else s


def call(method, path, fields=None, files=None):
    fields = dict(fields or {})
    fields["access_token"] = TOKEN
    if method == "GET":
        req = urllib.request.Request(f"{API}/{path}?{urllib.parse.urlencode(fields)}")
    else:
        boundary = uuid.uuid4().hex
        body = b""
        for k, v in fields.items():
            body += f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
        for k, (fname, data) in (files or {}).items():
            body += (f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"; filename="{fname}"\r\n'
                     f'Content-Type: image/jpeg\r\n\r\n').encode() + data + b"\r\n"
        body += f"--{boundary}--\r\n".encode()
        req = urllib.request.Request(f"{API}/{path}", data=body, method="POST",
                                     headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise SystemExit("Facebook error: " + redact(e.read().decode("utf8", "replace"))[:500])


def main():
    folder = sys.argv[1]
    dry = os.environ.get("DRY_RUN", "").lower() in ("1", "true", "yes")
    if not TOKEN or not PAGE:
        raise SystemExit("FB_PAGE_TOKEN / FB_PAGE_ID are not set")
    page = call("GET", PAGE, {"fields": "name"})
    print("Page:", page.get("name"))
    posts = json.load(open(os.path.join(folder, "posts.json"), encoding="utf8"))
    state_path = os.path.join(folder, "posted.json")
    state = json.load(open(state_path)) if os.path.exists(state_path) else {}
    for p in posts:
        if p["id"] in state:
            print("skip (already posted):", p["id"], state[p["id"]].get("url"))
            continue
        p = dict(p, message=tag_text(p["message"], "facebook"))
        print("---", p["id"], f'{len(p["images"])} photos')
        print(p["message"])
        if dry:
            continue
        ids = []
        for name in p["images"]:
            data = open(os.path.join(folder, name), "rb").read()
            r = call("POST", f"{PAGE}/photos", {"published": "false"}, {"source": (name, data)})
            ids.append(r["id"])
        r = call("POST", f"{PAGE}/feed", {
            "message": p["message"],
            "attached_media": json.dumps([{"media_fbid": i} for i in ids]),
        })
        post_id = r["id"]
        info = call("GET", post_id, {"fields": "permalink_url,created_time"})
        state[p["id"]] = {"post_id": post_id, "url": info.get("permalink_url"), "created": info.get("created_time")}
        print("POSTED", p["id"], post_id, info.get("permalink_url"))
        json.dump(state, open(state_path, "w"), indent=1)


if __name__ == "__main__":
    main()
