# GUI.py -> компилируется в main.epp
from tkinter import *
from pathlib import Path
import sys
import configparser

print("If GUI falls with a error, please place the `assets` folder in POS directory!")
GUIwrite = configparser.ConfigParser()
GUIread = configparser.ConfigParser()
GUIwrite["MISC"] = {
    "autostart": "test",
}


def setupGUIcfg():
    GUIread.read("GUI.ini", encoding="utf-8")
    if GUIread.get("MISC", "autostart", fallback="test")
    with open(GUI.ini, "w", encoding="utf-8") as f:
        GUIwrite.write(f)
debug = "debug" in sys.argv[1:]
if debug:
    print("debug", debug)

root = Tk()
root.title("POS-GUI")

try:
    icon = PhotoImage(file="assets/logo.png")
    root.iconphoto(False, icon)
except Exception as e:
    if debug:
        print("Icon load error:", e)

root.geometry("800x600")

setupGUIcfg()
root.mainloop()

