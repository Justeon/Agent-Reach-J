# -*- coding: utf-8 -*-
"""linux.do (Discourse) — public JSON, read-only, no login.

Uses Discourse public endpoints: /latest.json /hot.json /top.json
/search.json?q= /t/<id>.json . No posting/commenting/liking.
Note: linux.do sits behind Cloudflare; datacenter IPs may get a
"Just a moment" challenge (403). We surface that as PLATFORM_BLOCKED
instead of retrying aggressively.
"""
import json, re, urllib.request, urllib.error
from urllib.parse import urlencode
from agent_reach.runtime.result import BAD_INPUT, NOT_FOUND, ReachError, make_item
try:
    from agent_reach.runtime.result import PLATFORM_BLOCKED
except ImportError:
    PLATFORM_BLOCKED = "PLATFORM_BLOCKED"
from .base import Action, Channel, Param

_BASE="https://linux.do"; _UA="agent-reach/1.0 (+read-only)"; _TIMEOUT=15; _MAX=2*1024*1024

def _get(path, **params):
    url=_BASE+path+(("?"+urlencode(params)) if params else "")
    req=urllib.request.Request(url, headers={"User-Agent":_UA,"Accept":"application/json"})
    try:
        with urllib.request.urlopen(req, timeout=_TIMEOUT) as r:
            raw=r.read(_MAX+1)
    except urllib.error.HTTPError as e:
        if e.code in (403,429):
            raise ReachError(PLATFORM_BLOCKED, f"linux.do blocked this IP (HTTP {e.code}, Cloudflare/rate-limit). Try again later or from another network; do not retry in a loop.")
        if e.code==404:
            raise ReachError(NOT_FOUND, "linux.do resource not found")
        raise
    if len(raw)>_MAX: raise ValueError("response too large")
    try: return json.loads(raw.decode("utf-8"))
    except Exception:
        raise ReachError(PLATFORM_BLOCKED, "linux.do returned non-JSON (likely Cloudflare challenge).")

def _topics(data, limit):
    users={u.get("id"):u.get("username") for u in data.get("users",[])}
    out=[]
    for t in (data.get("topic_list") or {}).get("topics",[])[:limit]:
        posters=t.get("posters") or []
        author=users.get(posters[0].get("user_id")) if posters else None
        out.append(make_item(title=t.get("title"), url=f"{_BASE}/t/{t.get('slug','topic')}/{t.get('id')}",
            author=author, published_at=t.get("created_at"), text=t.get("excerpt"), raw=t))
    return out

class LinuxDoChannel(Channel):
    name="linuxdo"; description="linux.do 最新/热门/搜索/帖子（Discourse 公开 JSON，只读）"; level="default"
    actions=(
        Action("latest","Latest topics",(Param("limit","max items",required=False,type=int,default=10),),(("discourse-json","_latest"),),live_test={"limit":3}),
        Action("hot","Hot topics",(Param("limit","max items",required=False,type=int,default=10),),(("discourse-json","_hot"),),live_test={"limit":3}),
        Action("top","Top topics",(Param("limit","max items",required=False,type=int,default=10),),(("discourse-json","_top"),)),
        Action("search","Search topics",(Param("query","search query"),Param("limit","max items",required=False,type=int,default=10)),(("discourse-json","_search"),)),
        Action("read","Read a topic",(Param("target","topic link or id"),),(("discourse-json","_read"),)),
    )
    def can_handle(self,url):
        from agent_reach.utils.url import host_matches
        return host_matches(url,"linux.do")
    def _latest(self,*,limit,timeout): return _topics(_get("/latest.json"),limit)
    def _hot(self,*,limit,timeout): return _topics(_get("/hot.json"),limit)
    def _top(self,*,limit,timeout): return _topics(_get("/top.json"),limit)
    def _search(self,*,query,limit,timeout):
        data=_get("/search.json",q=query)
        users={u.get("id"):u.get("username") for u in data.get("users",[])}
        out=[]
        for t in data.get("topics",[])[:limit]:
            out.append(make_item(title=t.get("title"),url=f"{_BASE}/t/{t.get('slug','topic')}/{t.get('id')}",published_at=t.get("created_at"),raw=t))
        return out
    def _read(self,*,target,timeout):
        m=re.search(r"/t/(?:[^/]+/)?(\d+)",str(target)) or re.fullmatch(r"\s*(\d+)\s*",str(target))
        if not m: raise ReachError(BAD_INPUT,"target must be linux.do topic link or id")
        data=_get(f"/t/{m.group(1)}.json")
        posts=(data.get("post_stream") or {}).get("posts",[])
        text="\n\n".join(re.sub(r"<[^>]+>","",p.get("cooked") or "") for p in posts[:20])
        return [make_item(title=data.get("title"),url=f"{_BASE}/t/{data.get('slug','topic')}/{data.get('id')}",published_at=data.get("created_at"),text=text,raw=data)]
