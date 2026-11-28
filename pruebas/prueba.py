# Canal de cada video fuente (oEmbed), para los créditos
import json, urllib.request
ids = ["_EnkF4qSd_w", "VveGhDSYq9o", "LN-kS0giqrs", "DHpqBx0ZBSc", "09839DpTctU", "Q0ngG4lefGo"]
for v in ids:
    try:
        u = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={v}&format=json"
        d = json.load(urllib.request.urlopen(u, timeout=20))
        print(v, "|", d.get("author_name"), "|", d.get("author_url"), "|", d.get("title"))
    except Exception as e:
        print(v, "ERROR", e)
