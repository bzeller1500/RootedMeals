#!/usr/bin/env python3
"""Rooted Meals local-network server. Uses only the Python standard library."""
import sys
if sys.version_info < (3, 7):
    sys.exit("Rooted Meals needs Python 3.7 or newer (this is %d.%d). Install it from https://www.python.org/downloads/" % sys.version_info[:2])
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import json, os, socket, time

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
            "history":[],"planStarted":""}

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

class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,directory=str(ROOT),**kwargs)
    def end_headers(self):
        self.send_header("Cache-Control","no-store")
        super().end_headers()
    def do_GET(self):
        if self.path.split("?")[0] == "/api/data":
            raw=json.dumps(load_data()).encode()
            self.send_response(200);self.send_header("Content-Type","application/json; charset=utf-8")
            self.send_header("Content-Length",str(len(raw)));self.end_headers();self.wfile.write(raw);return
        if self.path == "/": self.path="/index.html"
        return super().do_GET()
    def do_POST(self):
        if self.path.split("?")[0] != "/api/data":
            self.send_error(404);return
        try:
            size=int(self.headers.get("Content-Length","0"))
            if size > 20*1024*1024:
                self.send_error(413,"Data too large");return
            obj=json.loads(self.rfile.read(size).decode("utf-8"))
            if not isinstance(obj,dict) or not isinstance(obj.get("recipes"),list):
                self.send_error(400,"Expected an object with a recipes array");return
            # Basic shape validation so a malformed request cannot wipe the data file.
            for r in obj["recipes"]:
                if not isinstance(r,dict) or not str(r.get("name","")).strip():
                    self.send_error(400,"Each recipe needs a name");return
                if not isinstance(r.get("ingredients",[]),list) or not isinstance(r.get("steps",[]),list):
                    self.send_error(400,"Recipe ingredients and steps must be lists");return
            temp=DATA_FILE.with_suffix(".tmp")
            temp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf-8")
            temp.replace(DATA_FILE)
            raw=b'{"ok":true}'
            self.send_response(200);self.send_header("Content-Type","application/json")
            self.send_header("Content-Length",str(len(raw)));self.end_headers();self.wfile.write(raw)
        except Exception as e:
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
