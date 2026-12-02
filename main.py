import customtkinter as ctk
from interface import EstoqueTIApp

if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    app = EstoqueTIApp()
    app.mainloop()
