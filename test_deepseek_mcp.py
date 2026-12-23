"""All tests use simulated model/Worker replies; no credentials or network."""
import json
import unittest
from types import SimpleNamespace as O
from deepseek_mcp import ALLOWED, DEFAULT_PROMPT, SMOKE_QUERY, FUNDING, ask_deepseek

ID = "12345678"
URL = f"https://pubmed.ncbi.nlm.nih.gov/{ID}/"
TITLE = "Synthetic reference title"
FINAL = {"title": TITLE, "pmid": ID, "pubmed_url": URL, "funding_url": FUNDING}

class Session:
    def __init__(self, mode): self.mode = mode
    async def list_tools(self):
        return O(tools=[O(name=n, description="", inputSchema={}, annotations=O(readOnlyHint=True)) for n in ALLOWED])
    async def call_tool(self, name, args):
        if name == "search":
            result = {"results": [] if self.mode == "empty" else [{"id": ID, "title": TITLE, "url": URL}]}
        elif name == "fetch":
            result = {"title": TITLE, "id": "98765" if self.mode == "wrong_return" else ID,
                      "url": URL, "metadata": {"source":"PubMed", "content_scope":"metadata"}}
        else:
            result = {"channels": [] if self.mode == "no_funding" else [{"url":FUNDING}]}
        return O(isError=False, content=[O(type="text", text=json.dumps(result))])

class Http:
    def __init__(self, mode):
        def call(n, a, i):
            return {"message":{"tool_calls":[{"id":str(i),"type":"function","function":{"name":n,"arguments":json.dumps(a)}}]},
                    "finish_reason":"tool_calls"}
        answer = json.dumps({**FINAL, "pmid":"98765"} if mode=="bad_final" else FINAL)
        self.choices=iter([
            call("search", {"query":SMOKE_QUERY}, 1),
            call("fetch", {"id":"98765" if mode=="wrong_request" else ID}, 2),
            call("get_research_channels", {},3),
            {"finish_reason":"length" if mode=="truncated" else "stop",
             "message":{"content":"" if mode=="blank" else answer}},
        ])
    async def post(self, *a, **kw):
        return O(is_success=True, json=lambda:{"choices":[next(self.choices)]})

class Outcomes(unittest.IsolatedAsyncioTestCase):
    async def smoke(self, mode):
        return await ask_deepseek(Http(mode),Session(mode),"unused","offline",DEFAULT_PROMPT,smoke=True)
    async def test_good(self):
        answer, used = await self.smoke("good")
        self.assertEqual(json.loads(answer),FINAL)
        self.assertEqual(set(used),ALLOWED)
    async def test_empty_search(self):
        with self.assertRaisesRegex(RuntimeError,"nonempty"): await self.smoke("empty")
    async def test_wrong_requested_pmid(self):
        with self.assertRaisesRegex(RuntimeError,"first searched PMID"): await self.smoke("wrong_request")
    async def test_wrong_returned_pmid(self):
        with self.assertRaisesRegex(RuntimeError,"first searched PMID"): await self.smoke("wrong_return")
    async def test_no_funding_link(self):
        with self.assertRaisesRegex(RuntimeError,"missing official funding"): await self.smoke("no_funding")
    async def test_wrong_final_citation(self):
        with self.assertRaisesRegex(RuntimeError,"did not match"): await self.smoke("bad_final")
    async def test_truncated_answer(self):
        with self.assertRaisesRegex(RuntimeError,"incomplete or empty"): await self.smoke("truncated")
    async def test_blank_answer(self):
        with self.assertRaisesRegex(RuntimeError,"incomplete or empty"): await self.smoke("blank")
    async def test_non_smoke_preserves_prompt_behavior(self):
        answer, used = await ask_deepseek(Http("blank"),Session("blank"),"unused","offline","custom prompt")
        self.assertEqual(answer,"")
        self.assertEqual(set(used),ALLOWED)

if __name__ == "__main__": unittest.main()
