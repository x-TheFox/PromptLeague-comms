"""Prints finished real-game matches from results/real.jsonl as a table."""
import json, pathlib
rows = [json.loads(l) for l in open(pathlib.Path(__file__).resolve().parent.parent / "results" / "real.jsonl")]
print("| When | Blue | Orange | Score | Overtime |\n|---|---|---|---|---|")
for r in rows:
    if r["finished"]: print(f"| {r['when'][:16]} | {r['blue']} | {r['orange']} | {r['score'][0]}-{r['score'][1]} | {'yes' if r['overtime'] else 'no'} |")
