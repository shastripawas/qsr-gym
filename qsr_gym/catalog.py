"""Everything the simulator knows about the menu, read from config/menu_items.csv."""

from pathlib import Path

import pandas as pd

CONFIG = Path(__file__).parent / "config"
COOKED = ("mains", "sides", "breads")  # cooked ahead, held, can expire
COMPONENTS = COOKED + ("salads", "sauces", "drinks")
VARIETIES = {"sauces": 6, "drinks": 8}  # kinds stocked separately
CHANNELS = ("dt", "di", "ta", "del", "cs")  # drive-through, dine-in, takeaway, delivery, curbside

menu = pd.read_csv(CONFIG / "menu_items.csv").set_index("item")
menu_items = list(menu.index)
menu_map = menu[list(COMPONENTS)].to_dict("index")
