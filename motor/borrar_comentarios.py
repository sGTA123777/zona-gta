#!/usr/bin/env python3
"""Borra comentarios por id (jobs/borrar_comentarios.txt, uno por línea) con la cuenta del token."""
import os, requests
ids=[l.strip() for l in open("jobs/borrar_comentarios.txt") if l.strip()]
t=requests.post("https://oauth2.googleapis.com/token",data={"client_id":os.environ["YT_CLIENT_ID"],"client_secret":os.environ["YT_CLIENT_SECRET"],"refresh_token":os.environ["YT_REFRESH_TOKEN"],"grant_type":"refresh_token"},timeout=30).json()["access_token"]
for c in ids:
    r=requests.delete("https://www.googleapis.com/youtube/v3/comments",params={"id":c},headers={"Authorization":"Bearer "+t},timeout=30)
    print("BORRADO" if r.status_code==204 else f"ERROR {r.status_code} {r.text[:150]}", c)
