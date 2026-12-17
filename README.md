# Rooted Meals

A recipe collection, weekly meal planner and grocery list that runs on one computer in your home and works from any phone or computer on the same Wi-Fi. It comes with over 1,600 recipes with photos. Everything is stored on the computer running it, with no accounts and no cloud.

## What you need

Only **Python 3.7 or newer**. The app uses nothing but Python's built-in libraries, so there is nothing else to install and no internet connection is needed (the only online feature is the Walmart links on the grocery list). The start scripts check for Python and offer to install it if it's missing.

## Start it

Extract the whole folder first (don't run anything from inside the ZIP).

**Windows:** double-click `Start Rooted Meals.bat`.
- If Python is missing, the script offers to install it for you (using Windows' built-in `winget`). If that isn't available, it opens the Python download page. When installing manually, tick **Add python.exe to PATH**.
- The first time, Windows may ask whether to let Python through the firewall. Choose **Private networks** and **Allow**, or your phone won't be able to connect.

**macOS / Linux:** open Terminal in this folder and run `sh start_rooted_meals.sh`.
- If Python is missing, the script shows the install command for your system and asks before running it.

The window then prints two addresses:
- On this computer: `http://localhost:8080`
- On a phone or other device on the same Wi-Fi: `http://<this-computer's-IP>:8080`

Keep that window open while you use the app. Press Ctrl+C (or close the window) to stop it. On a phone, use the browser's **Add to Home Screen** for a shortcut.

To use a different port, set `PORT` before starting, e.g. `set PORT=9090` on Windows or `PORT=9090 sh start_rooted_meals.sh` on macOS/Linux.

### Start automatically with Windows (optional)

Right-click `Install Auto Start.bat` and choose **Run as administrator**. This makes the app start by itself whenever the computer starts, with no window and no login needed. It also opens port 8080 for private and domain networks in the Windows firewall. Messages are written to `server.log`. To undo it, run `Remove Auto Start.bat` as administrator.

## Using the app

**Home** shows this week's meals and a shuffled set of recipe ideas.

**Recipes** is the main library. Tabs: Entrées, Quick & easy (30 minutes or less, with filters for under 20 minutes and "simple" recipes), Cultural (cuisines are detected automatically: Italian, Mexican & Latin, East Asian, Southeast Asian, Indian, Mediterranean & Greek, French, Southern & Cajun), Breakfast, Snacks, Sweets & treats, Favorites & ratings, All dishes, and Hidden. Search works within the current tab.
- **＋** adds a recipe to your *selected meals*. When you're done choosing, tap **Generate meal plan**.
- **♡** saves a favorite.
- Open any recipe to 👍 like or 👎 dislike it, mark it cooked, edit or delete it, or **hide** it. Likes make similar dishes show up more often in random picks, and dislikes make them rarer. Nothing is ever banned.
- **Hidden** dishes stay out of your lists and random plans. Under the Hidden tab you can also hide every dish containing an ingredient (for example "mushrooms").

**Meal Plan** shows the current plan. Tap ✓ on a meal when you've cooked it, × to remove it, or **Random** for a week of entrées weighted toward what you like. Starting a new plan saves the old one automatically.
- **Servings:** each meal has its own picker (2, 4, 6 or 8 servings; recipes start at their own size, normally 4). Changing it rescales the ingredients in the recipe and in the grocery list. The same picker is in the recipe popup. Sizes you choose are saved with the plan, so **Use this plan again** in History brings them back.

**Grocery** builds a shopping list from the plan and combines duplicates ("1 cucumber" + "2 cucumbers" becomes "3 cucumbers", and "1/2 cup" + "1 cup" becomes "1 1/2 cups"). Quantities follow each meal's serving size, and amounts are tidied into natural units (for example 6 tsp becomes 2 tbsp). Items are grouped by aisle, in the order you'd walk through a kitchen: spices, canned, dry goods, oils & sauces, dairy, meat, produce, bread, frozen.
- Tick items off as you shop. Checked items move to a "Checked off / in cart" section and can be restored.
- **🛒** opens a Walmart search for the item. With **Shopping mode** on, tapping it also checks the item off.
- **⋯** lets you move an item to a different aisle and save the exact Walmart product link, so 🛒 opens that product next time.
- Add your own items at the top, or tap **Copy list** to paste it elsewhere.

**History** keeps every past plan, with which meals were cooked. **Use this plan again** restores one.

**Favorites** lists everything you've hearted.

## Back button

Every page and every popup (recipe, add/edit form, import, product link) has its own entry in the browser's history, so the Back button on a phone or browser closes the popup first and then returns to the previous page, instead of leaving the app. Pages also have their own web addresses (such as `…/#/grocery`), so a reload comes back to the same place.

## Using it on more than one device

Several phones or computers can use the same server at the same time (for example, one person adds to the grocery list while another checks things off in the store). Each device sends only what it changed, and the server merges the changes, so one device can't wipe out another's. Other devices pick up changes within about 15 seconds, or right away when you switch back to the app.

**If the connection drops** (for example, weak signal in the store) the page you already have open keeps working. Check-offs, extras and plan changes are kept on the device, a banner says you're offline, and everything is sent when the connection returns. Adding, editing, deleting or importing recipes needs a connection.

**Limit:** closing the page and opening it again while offline only works if the browser treats the address as secure (`https://…` or `localhost`). A plain `http://192.168…` address can't do that. Keep the page open in the store, or serve the app over HTTPS (for example with Tailscale's HTTPS option). Only people you trust should be able to reach the server, because there is no login.

## Adding recipes

Tap **＋ Add recipe**, or use **Import file** (on the Entrées and All dishes tabs).

The image field accepts a web address (`https://…`) or a file in the `images` folder (`images/lasagna.jpg`).

Import accepts `.json`, `.txt` or `.md` files. JSON can be a single recipe, a list of recipes, or an object with a `recipes` list. Common recipe-site field names (such as `recipeIngredient` and `recipeInstructions`) are understood too.

```json
{
  "name": "Example recipe",
  "time": 35,
  "servings": 4,
  "category": "Dinner",
  "image": "https://example.com/food.jpg",
  "ingredients": ["2 cups rice", "1 tsp salt"],
  "instructions": ["Rinse rice", "Cook until tender"]
}
```

Text files: the first line is the recipe name, then an `Ingredients` heading followed by one ingredient per line, then an `Instructions` (or `Directions`, `Method`, `Steps`) heading followed by one step per line.

## Your data

- Everything lives in **`rooted_data.json`** in this folder: recipes, favorites, ratings, plans, serving sizes, history, hidden dishes and saved Walmart links. It's created the first time the app runs, from `starter_recipes.json`, and every change is saved to it immediately. Phones and computers all see the same data.
- **Back up** by copying `rooted_data.json` (and the `images` folder if you've added pictures). The **Export backup** button saves only your recipes, not plans, ratings or history.
- **Move to another computer:** copy this whole folder, including `rooted_data.json`, and start it there.
- **Start over:** stop the app, delete `rooted_data.json`, and start it again. You'll get the starter recipes with no history.
- If `rooted_data.json` is ever unreadable, the app keeps it under a new name (`rooted_data.unreadable-<date>.json`) and starts fresh. Your old file is not overwritten.
- Updating the app files (`index.html`, `server.py`) never touches `rooted_data.json`.

## If something goes wrong

- **Phone can't connect:** check that both devices are on the same Wi-Fi, the server window is still open, and Python is allowed through the firewall on private networks. Some routers block devices from talking to each other ("client isolation" or a guest network).
- **Page says it can't connect to the server:** open it from the computer running the server, and check the server window is still running.
- **Pictures are blank:** the `images` folder must sit next to `server.py`.
- **"Port already in use":** another copy is already running (or the auto-start task is). Close it, or start on another port as described above.
- **Changes to the app don't appear:** hard-refresh the page (Ctrl+F5, or Cmd+Shift+R). The app also keeps a cached copy for phones.

## What's in this folder

| File | Purpose |
|---|---|
| `Start Rooted Meals.bat` | Windows: checks for Python, offers to install it, starts the app |
| `start_rooted_meals.sh` | macOS / Linux: the same |
| `Install Auto Start.bat`, `Remove Auto Start.bat` | Windows: optional start-at-boot (run as administrator) |
| `server.py` | The server (Python standard library only) |
| `index.html`, `sw.js`, `manifest.webmanifest` | The app itself |
| `starter_recipes.json` | Recipes used to create your data file the first time |
| `images/` | Recipe pictures |
| `rooted_data.json` | Your data (created on first run) |
| `tools/prepare_images.py` | Only for whoever builds this package: checks the pictures and fixes accented file names |

## Notes

- The computer running the server must be on, with the server running, for other devices to use the app.
- This is meant for a trusted home network. There are no user accounts, and anyone on your network can open the app. Don't expose port 8080 to the internet.
