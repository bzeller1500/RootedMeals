#!/usr/bin/env python3
"""Rooted Meals local-network server. Uses only the Python standard library."""
import sys
if sys.version_info < (3, 7):
    sys.exit("Rooted Meals needs Python 3.7 or newer (this is %d.%d). Install it from https://www.python.org/downloads/" % sys.version_info[:2])
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import json, os, socket, threading, time

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "rooted_data.json"
STARTER_FILE = ROOT / "starter_recipes.json"   # recipes used to create rooted_data.json on first run
DEFAULT_RECIPES = [
 {"id":1,"name":"Creamy Tuscan Chicken","time":30,"servings":4,"cat":"Family Friendly","image":"https://images.unsplash.com/photo-1603133872878-684f208fb84b?auto=format&fit=crop&w=800&q=80","ingredients":["4 chicken breasts","1 tsp salt","1/2 tsp black pepper","2 tbsp olive oil","3 cloves garlic","1 cup sun-dried tomatoes","2 cups spinach","1 cup heavy cream","1/2 cup Parmesan"],"steps":["Season chicken with salt and pepper.","Cook chicken in olive oil until golden and cooked through.","Sauté garlic and sun-dried tomatoes, then add cream.","Stir in spinach and Parmesan. Return chicken and simmer."]},
 {"id":2,"name":"Beef & Broccoli Stir Fry","time":20,"servings":4,"cat":"Quick","image":"https://images.unsplash.com/photo-1512058564366-18510be2db19?auto=format&fit=crop&w=800&q=80","ingredients":["1 lb beef strips","1 head broccoli","1/3 cup soy sauce","2 cloves garlic","1 tbsp sesame oil","1 tbsp honey"],"steps":["Whisk sauce ingredients.","Sear beef in a hot skillet.","Add broccoli and a splash of water; cover briefly.","Add sauce and toss until glossy."]},
 {"id":3,"name":"Chicken Fajita Bowls","time":25,"servings":4,"cat":"Budget","image":"https://images.unsplash.com/photo-1512621776951-a57141f2eefd?auto=format&fit=crop&w=800&q=80","ingredients":["1 lb chicken","2 bell peppers","1 onion","2 cups cooked rice","1 avocado","fajita seasoning"],"steps":["Season and cook chicken.","Sauté peppers and onion.","Build bowls with rice, chicken, vegetables and avocado."]},
 {"id":4,"name":"Garlic Butter Shrimp Pasta","time":20,"servings":4,"cat":"Quick","image":"https://images.unsplash.com/photo-1551183053-bf91a1d81141?auto=format&fit=crop&w=800&q=80","ingredients":["1 lb shrimp","12 oz pasta","4 tbsp butter","4 cloves garlic","1/2 cup Parmesan","2 tbsp parsley"],"steps":["Cook pasta and reserve some pasta water.","Sauté shrimp in butter and garlic.","Toss pasta with shrimp, Parmesan and pasta water."]},
 {"id":5,"name":"Sheet Pan Sausage & Veggies","time":35,"servings":4,"cat":"Easy","image":"https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&w=800&q=80","ingredients":["1 lb sausage","2 bell peppers","1 zucchini","1 onion","2 tbsp olive oil","Italian seasoning"],"steps":["Heat oven to 425°F.","Toss sausage and vegetables with oil and seasoning.","Roast 25–30 minutes, stirring halfway."]}
]
def fresh_data():
    """A brand-new data file: the starter recipes (or 5 built-in samples) and no personal history."""
    recipes, plan = DEFAULT_RECIPES, [1,2,3,5,4]
    try:
        starter=json.loads(STARTER_FILE.read_text(encoding="utf-8"))
        if isinstance(starter,dict): starter=starter.get("recipes")
        if isinstance(starter,list) and starter:
            recipes, plan = starter, []   # an empty plan makes the app pick a week of meals itself
    except Exception:
        pass
    return {"recipes":recipes,"favorites":[],"checked":[],"plan":plan,"draft":[],"gotten":[],"extras":[],
            "products":{},"aisles":{},"hidden":[],"keep":[],"hideWords":[],"cooked":[],"ratings":{},
            "history":[],"planStarted":"","servings":{}}

def load_data():
    if DATA_FILE.exists():
        try:
            obj=json.loads(DATA_FILE.read_text(encoding="utf-8"))
            if isinstance(obj,dict) and isinstance(obj.get("recipes"),list):
                return obj
        except Exception:
            pass
        # The file exists but is unreadable: keep a copy instead of silently overwriting it.
        try:
            DATA_FILE.replace(DATA_FILE.with_name("rooted_data.unreadable-%s.json"%time.strftime("%Y%m%d-%H%M%S")))
        except OSError:
            pass
    obj=fresh_data()
    DATA_FILE.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf-8")
    return obj


# ---------------------------------------------------------------------------------------------
# Shared data store. The data lives in memory behind one lock. Devices send small patches (not the
# whole file); each patch is applied onto the *current* data, so two phones saving at the same time
# both keep their changes. "rev" counts saves; "recipesRev" counts saves that touched recipes.
# ---------------------------------------------------------------------------------------------
LOCK = threading.RLock()
CACHE = {"data": None, "mtime": None}
SET_KEYS = ("favorites","checked","draft","gotten","extras","hidden","keep","hideWords","cooked")  # lists treated as sets
MAP_KEYS = ("products","aisles","ratings","servings")                                               # key -> value
REPL_KEYS = ("plan","planStarted")                                                                  # last writer wins
MAX_BODY = 20*1024*1024

class BadPatch(ValueError):
    pass

def _key(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False)

def _prim(x):
    return isinstance(x,(str,int,float)) and not isinstance(x,bool)

def _file_mtime():
    try: return DATA_FILE.stat().st_mtime_ns
    except OSError: return None

def get_data():
    """Current data, kept in memory. Re-read only if the file was changed outside the app."""
    with LOCK:
        m=_file_mtime()
        if CACHE["data"] is None or m != CACHE["mtime"]:
            old=CACHE["data"]
            obj=load_data()
            obj["rev"]=int(obj.get("rev") or 0); obj["recipesRev"]=int(obj.get("recipesRev") or 0)
            if old is not None:   # edited behind our back: make every device reload
                obj["rev"]=max(obj["rev"],old["rev"])+1
                obj["recipesRev"]=max(obj["recipesRev"],old["recipesRev"])+1
            CACHE["data"]=obj; CACHE["mtime"]=_file_mtime()
        return CACHE["data"]

def save_data(obj):
    with LOCK:
        temp=DATA_FILE.with_suffix(".tmp")
        temp.write_text(json.dumps(obj,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
        temp.replace(DATA_FILE)
        CACHE["data"]=obj; CACHE["mtime"]=_file_mtime()

def check_recipe(r):
    if not isinstance(r,dict) or not str(r.get("name","")).strip():
        raise BadPatch("Each recipe needs a name")
    if "id" not in r or not _prim(r["id"]):
        raise BadPatch("Each recipe needs an id")
    if not isinstance(r.get("ingredients",[]),list) or not isinstance(r.get("steps",[]),list):
        raise BadPatch("Recipe ingredients and steps must be lists")

def _lists(op, a, b):
    x, y = op.get(a,[]), op.get(b,[])
    if not isinstance(x,list) or not isinstance(y,list):
        raise BadPatch("Bad change")
    return x, y

def apply_patch(obj, patch):
    """Return (new_data, recipes_changed). Never modifies obj; raises BadPatch before changing anything."""
    if not isinstance(patch,dict):
        raise BadPatch("Patch must be an object")
    new=dict(obj); recipes_changed=False
    for name,op in (patch.get("sets") or {}).items():
        if name not in SET_KEYS or not isinstance(op,dict): raise BadPatch("Unknown list")
        add,dele=_lists(op,"add","del")
        if not all(_prim(x) for x in add+dele): raise BadPatch("Bad list item")
        gone={_key(x) for x in dele}
        cur=[x for x in (obj.get(name) or []) if _key(x) not in gone]
        have={_key(x) for x in cur}
        for x in add:
            if _key(x) not in have: cur.append(x); have.add(_key(x))
        new[name]=cur
    for name,op in (patch.get("maps") or {}).items():
        if name not in MAP_KEYS or not isinstance(op,dict): raise BadPatch("Unknown map")
        setv,dele=op.get("set",{}),op.get("del",[])
        if not isinstance(setv,dict) or not isinstance(dele,list) or not all(isinstance(k,str) for k in dele) \
           or not all(_prim(v) for v in setv.values()): raise BadPatch("Bad map change")
        m=dict(obj.get(name) or {})
        for k in dele: m.pop(k,None)
        m.update(setv); new[name]=m
    for name,val in (patch.get("repl") or {}).items():
        if name=="plan" and isinstance(val,list) and all(_prim(x) for x in val): new[name]=val
        elif name=="planStarted" and isinstance(val,str): new[name]=val
        else: raise BadPatch("Bad value")
    h=patch.get("history")
    if h is not None:
        if not isinstance(h,dict): raise BadPatch("Bad history change")
        add,dele=_lists(h,"add","del")
        for e in add:
            if not isinstance(e,dict) or not _prim(e.get("id")) or not isinstance(e.get("meals"),list): raise BadPatch("Bad history entry")
        gone={_key(x) for x in dele}
        cur=[e for e in (obj.get("history") or []) if _key(e.get("id")) not in gone]
        have={_key(e.get("id")) for e in cur}
        fresh=[]
        for e in add:
            if _key(e["id"]) not in have: fresh.append(e); have.add(_key(e["id"]))
        new["history"]=fresh+cur
    r=patch.get("recipes")
    if r is not None:
        if not isinstance(r,dict): raise BadPatch("Bad recipe change")
        up,dele=_lists(r,"upsert","del")
        if not all(_prim(x) for x in dele): raise BadPatch("Bad recipe id")
        for x in up: check_recipe(x)
        gone={_key(x) for x in dele}; upd={_key(x["id"]):x for x in up}; used=set(); cur=[]
        for x in obj.get("recipes",[]):
            k=_key(x.get("id"))
            if k in gone: continue
            if k in upd: cur.append(upd[k]); used.add(k)
            else: cur.append(x)
        fresh=[]
        for x in up:
            k=_key(x["id"])
            if k not in used: fresh.append(x); used.add(k)
        new["recipes"]=fresh+cur
        recipes_changed=bool(up or dele)
    return new, recipes_changed

class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,directory=str(ROOT),**kwargs)
    def end_headers(self):
        self.send_header("Cache-Control","no-store")
        super().end_headers()
    def _send_json(self, obj, code=200):
        raw=json.dumps(obj,ensure_ascii=False).encode("utf-8")
        self.send_response(code);self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length",str(len(raw)));self.end_headers();self.wfile.write(raw)
    def _read_body(self):
        size=int(self.headers.get("Content-Length","0"))
        if size > MAX_BODY: raise BadPatch("Data too large")
        return json.loads(self.rfile.read(size).decode("utf-8"))
    def do_GET(self):
        path=self.path.split("?")[0]
        if path.startswith("/api/"):
            d=get_data()
            if path=="/api/data":     return self._send_json(d)                                   # everything
            if path=="/api/rev":      return self._send_json({"rev":d["rev"],"recipesRev":d["recipesRev"]})
            if path=="/api/state":    return self._send_json({k:v for k,v in d.items() if k!="recipes"})
            if path=="/api/recipes":  return self._send_json({"recipes":d["recipes"],"recipesRev":d["recipesRev"]})
            return self.send_error(404)
        if self.path == "/": self.path="/index.html"
        return super().do_GET()
    def do_POST(self):
        path=self.path.split("?")[0]
        try:
            body=self._read_body()
            if path=="/api/patch":
                if not isinstance(body,dict): raise BadPatch("Expected an object")
                with LOCK:
                    obj=get_data()
                    new,recipes_changed=apply_patch(obj,body.get("patch"))
                    new["rev"]=obj["rev"]+1
                    new["recipesRev"]=obj["recipesRev"]+(1 if recipes_changed else 0)
                    save_data(new)
                res={"ok":True,"rev":new["rev"],"recipesRev":new["recipesRev"]}
                if body.get("baseRev")!=obj["rev"]:   # someone else saved since this device last synced
                    res["merged"]=True
                    res["state"]={k:v for k,v in new.items() if k!="recipes"}
                return self._send_json(res)
            if path=="/api/data":   # whole-file replace (kept for older copies of the app)
                if not isinstance(body,dict) or not isinstance(body.get("recipes"),list):
                    raise BadPatch("Expected an object with a recipes array")
                for r in body["recipes"]:
                    if not isinstance(r,dict) or not str(r.get("name","")).strip(): raise BadPatch("Each recipe needs a name")
                    if not isinstance(r.get("ingredients",[]),list) or not isinstance(r.get("steps",[]),list): raise BadPatch("Recipe ingredients and steps must be lists")
                with LOCK:
                    obj=get_data()
                    body["rev"]=obj["rev"]+1; body["recipesRev"]=obj["recipesRev"]+1
                    save_data(body)
                return self._send_json({"ok":True})
            return self.send_error(404)
        except BadPatch as e:
            self.send_error(400,str(e))
        except Exception:
            self.send_error(400,"Invalid JSON data")
    def log_message(self,fmt,*args):
        print("[%s] %s"%(self.log_date_time_string(),fmt%args))

def local_ip():
    s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    try:
        s.connect(("192.0.2.1",80));return s.getsockname()[0]
    except OSError:return "your-computer-ip"
    finally:s.close()

if __name__=="__main__":
    port=int(os.environ.get("PORT","8080"))
    print("\nRooted Meals is running.")
    print("On this computer: http://localhost:%d"%port)
    print("On your phone (same Wi-Fi): http://%s:%d"%(local_ip(),port))
    print("Keep this window open while using the app. Press Ctrl+C to stop.\n")
    ThreadingHTTPServer(("0.0.0.0",port),Handler).serve_forever()
