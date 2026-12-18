# GUI.py -> компилируется в main.epp
from tkinter import *
from pathlib import Path
import sys
import configparser

print("If GUI falls with a error, please place the `assets` folder in POS directory!")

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


root.mainloop()

