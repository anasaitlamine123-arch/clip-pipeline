import asyncio, edge_tts, sys
async def run(**kw):
    c = edge_tts.Communicate("What if the Moon was only two kilometers above your head?", "en-US-AndrewNeural", **kw)
    ev=[]; n=0
    async for ch in c.stream():
        if ch["type"]=="audio": n+=len(ch["data"])
        else: ev.append((ch["type"], round(ch["offset"]/1e7,2), round(ch["duration"]/1e7,2), ch["text"]))
    print(kw, "bytes", n); print(ev[:12])
for kw in ({}, {"boundary":"WordBoundary"}, {"rate":"+8%"}, {"rate":"+8%","boundary":"WordBoundary"}):
    try: asyncio.run(run(**kw))
    except Exception as e: print(kw, "ERR", type(e).__name__)
