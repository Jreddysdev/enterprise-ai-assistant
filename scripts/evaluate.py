import json
import os
import time
from urllib.request import Request,urlopen

base=os.getenv("ASSISTANT_URL","http://127.0.0.1:8000")
def post(path,body):
    with urlopen(Request(base+path,data=json.dumps(body).encode(),headers={"Content-Type":"application/json"}),timeout=90) as r:
        return json.load(r)
cases=[("What token role does Prometheus require?","monitoring"),("How long are database backups retained?","backup"),("What happens for conflicting verification submissions?","verification"),("What should I validate before rolling deployment?","deployment"),("How do I close an incident?","incident")]
rows=[]
for question,source in cases:
    start=time.monotonic()
    matches=post("/search",{"question":question})["matches"]
    ids=[m["source"] for m in matches]
    answer=post("/answer",{"question":question})
    rows.append({"question":question,"expected":source,"rank":ids.index(source)+1 if source in ids else None,"cited":source in [c["source"] for c in answer["citations"]],"method":answer["method"],"abstained":answer["abstained"],"fallback_reason":answer.get("fallback_reason"),"elapsed_seconds":round(time.monotonic()-start,3)})
unknown=post("/answer",{"question":"Quantum entanglement photons"})
report={"cases":rows,"recall_at_3":sum(r["rank"] is not None for r in rows)/len(rows),"mrr":sum(1/r["rank"] if r["rank"] else 0 for r in rows)/len(rows),"expected_source_citation_rate":sum(r["cited"] for r in rows)/len(rows),"unknown_abstained":unknown["abstained"]}
print(json.dumps(report,indent=2))
assert report["recall_at_3"]>=0.8
if os.getenv("REQUIRE_GENERATIVE")=="1":
    assert all(r["method"]=="local-generative" and not r["abstained"] for r in rows)
    assert report["expected_source_citation_rate"]>=0.8
