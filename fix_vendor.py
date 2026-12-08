#!/usr/bin/env python3
import os, shutil

ROOT = "/android/lineage"
MK = [
    f"{ROOT}/vendor/xiaomi/sm6125-common/sm6125-common-vendor.mk",
    f"{ROOT}/vendor/xiaomi/ginkgo/ginkgo-vendor.mk",
]

# index of all files available in the mounted ROM images, by basename
bmap = {}
for base in ("/mnt/sys", "/mnt/vend"):
    for dp, dns, fns in os.walk(base):
        for fn in fns:
            bmap.setdefault(fn, os.path.join(dp, fn))

def sources(path):
    out = set()
    for line in open(path, errors="replace"):
        for tok in line.split():
            if tok.startswith("vendor/xiaomi/") and "/proprietary/" in tok:
                out.add(tok.split(":")[0])
    return out

missing = set()
for mf in MK:
    for s in sources(mf):
        if not os.path.exists(os.path.join(ROOT, s)):
            missing.add(s)

recovered = 0
for s in sorted(missing):
    b = os.path.basename(s)
    if b in bmap:
        dst = os.path.join(ROOT, s)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(bmap[b], dst)
        recovered += 1
print("recovered real blobs from images:", recovered)

def prune(path):
    lines = open(path, errors="replace").read().splitlines()
    out, i, n, dropped = [], 0, len(lines), 0
    while i < n:
        line = lines[i]
        if line.lstrip().startswith("PRODUCT_COPY_FILES") and ("+=" in line or ":=" in line):
            toks, j, first = [], i, True
            while j < n:
                cur = lines[j]
                rhs = (cur.split("+=", 1)[1] if "+=" in cur else cur.split(":=", 1)[1]) if first else cur
                cont = rhs.rstrip().endswith("\\")
                r = rhs.rstrip()[:-1] if cont else rhs.rstrip()
                toks += r.split()
                j += 1
                first = False
                if not cont:
                    break
            kept = []
            for t in toks:
                s = t.split(":")[0]
                if s.startswith("vendor/xiaomi/") and "/proprietary/" in s and not os.path.exists(os.path.join(ROOT, s)):
                    dropped += 1
                    continue
                kept.append(t)
            if kept:
                out.append("PRODUCT_COPY_FILES += \\")
                for k, t in enumerate(kept):
                    out.append("    " + t + (" \\" if k < len(kept) - 1 else ""))
            else:
                out.append("PRODUCT_COPY_FILES :=")
            i = j
        else:
            out.append(line)
            i += 1
    open(path, "w").write("\n".join(out) + "\n")
    return dropped

for mf in MK:
    print(os.path.basename(mf), "dropped:", prune(mf))

left = 0
for mf in MK:
    for s in sources(mf):
        if not os.path.exists(os.path.join(ROOT, s)):
            left += 1
            print("STILL MISSING:", s)
print("remaining missing:", left)
