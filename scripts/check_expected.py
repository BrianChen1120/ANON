"""Compare demo predictions with the reference outputs shipped in examples/expected.jsonl."""
import json
import os
import sys

got = {os.path.basename(json.loads(l)["image"]): json.loads(l)["raw"] for l in open(sys.argv[1])}
ref = {os.path.basename(json.loads(l)["image"]): json.loads(l)["raw"] for l in open(sys.argv[2])}
same = [k for k in ref if got.get(k) == ref[k]]
print(f"{len(same)}/{len(ref)} outputs identical to examples/expected.jsonl")
for k in sorted(set(ref) - set(same)):
    print(f"  differs: {k}  (small numeric differences can come from a different GPU / CUDA build)")
