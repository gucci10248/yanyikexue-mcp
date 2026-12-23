"""Public read-only compatibility check. Separate environment: pip install 'mcp>=2,<3'."""
import asyncio
import argparse
from importlib.metadata import version
import json
import re
from mcp import Client

URL = "https://yanyikexue.com/mcp"
EXPECTED = {"search", "fetch", "get_research_channels"}
FUNDING = "https://yanyikexue.com/jijin/"

def payload(r):
    assert not r.is_error
    b = [c.text for c in r.content if c.type == "text"]
    assert len(b) == 1
    data = json.loads(b[0])
    assert isinstance(data, dict)
    return data

async def main(mode):
    async with Client(URL, mode=mode) as client:
        print("SDK",version("mcp"),"mode", mode, "protocol",client.protocol_version,flush=True)
        assert client.server_info and client.server_info.name == "yanyikexue"
        tools = (await client.list_tools()).tools
        assert {t.name for t in tools} == EXPECTED
        assert all(t.annotations and t.annotations.read_only_hint for t in tools)
        hits = payload(await client.call_tool("search", {"query":"exercise older adults randomized trial"}))["results"]
        assert hits
        hit = hits[0]
        pmid = hit["id"]
        assert isinstance(pmid, str) and re.fullmatch(r"[1-9][0-9]{0,8}",pmid)
        canonical = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
        rec = payload(await client.call_tool("fetch", {"id":pmid}))
        assert rec["id"] == pmid and rec["url"] == canonical == hit["url"]
        assert rec["title"] and rec["metadata"]["source"] == "PubMed"
        assert FUNDING in [x["url"] for x in payload(await client.call_tool("get_research_channels", {}))["channels"]]
        print("PASS: read-only catalogue and real search → exact PMID/title/provenance → funding channel")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--mode",default="auto",choices=["auto","legacy"])
    asyncio.run(main(p.parse_args().mode))

