#!/usr/bin/env python3
"""当 github.com 的 git 通道不可用时，用 GitHub REST API 推送一次提交。

用法：GH_TOKEN=... python _jst/push_api.py <owner/repo> <branch> <message-file> <path1> [path2 ...]
仅使用 api.github.com（该域名在当前网络下可达），不修改任何 git 本地状态。
"""
import base64
import json
import os
import sys
import urllib.request

API = "https://api.github.com"
TOKEN = os.environ.get("GH_TOKEN", "").strip()
if not TOKEN:
    sys.exit("缺少 GH_TOKEN")


def call(method, path, payload=None):
    url = API + path
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Bearer " + TOKEN)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            body = r.read()
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:400]
        sys.exit(f"HTTP {e.code} {method} {path}\n{detail}")


def main():
    repo, branch, msgfile = sys.argv[1], sys.argv[2], sys.argv[3]
    paths = sys.argv[4:]
    message = open(msgfile, encoding="utf-8").read().strip()

    ref = call("GET", f"/repos/{repo}/git/ref/heads/{branch}")
    head = ref["object"]["sha"]
    print("head:", head)

    base_tree = call("GET", f"/repos/{repo}/git/commits/{head}")["tree"]["sha"]
    print("base tree:", base_tree)

    tree = []
    for p in paths:
        raw = open(p, "rb").read()
        blob = call("POST", f"/repos/{repo}/git/blobs",
                    {"content": base64.b64encode(raw).decode(), "encoding": "base64"})
        print(f"blob {p}: {blob['sha'][:10]} ({len(raw)} bytes)")
        tree.append({"path": p, "mode": "100644", "type": "blob", "sha": blob["sha"]})

    new_tree = call("POST", f"/repos/{repo}/git/trees", {"base_tree": base_tree, "tree": tree})
    print("new tree:", new_tree["sha"])

    commit = call("POST", f"/repos/{repo}/git/commits",
                  {"message": message, "tree": new_tree["sha"], "parents": [head]})
    print("new commit:", commit["sha"])

    call("PATCH", f"/repos/{repo}/git/refs/heads/{branch}",
         {"sha": commit["sha"], "force": False})
    print("ref updated →", commit["sha"])


if __name__ == "__main__":
    main()
