# src/ai_committee.py
async def committee_vote(signal):
    if not config.OPENAI_API_KEY:
        return "LONG", 2.0          # fallback
    votes = await asyncio.gather(*[agent.analyze(signal) for agent in AGENTS])
    bullish = sum(v["size"] for v in votes if v["vote"] == "LONG")
    bearish = sum(v["size"] for v in votes if v["vote"] == "SHORT")
    return ("LONG" if bullish > bearish else "SHORT", abs(bullish - bearish))