# początkowy kod

try:
    import pyi_splash          # istnieje tylko w exe zbudowanym z --splash
except ImportError:
    pyi_splash = None          # np. uruchomienie z PyCharma

import tkinter as tk

# ---------------------------------------------------------------------------------------------------------
# 1. Małe okienko oczekiwania - pierwsza rzecz w pliku
# ---------------------------------------------------------------------------------------------------------
splash = tk.Tk()
splash.overrideredirect(True)
splash.configure(bg="white", highlightbackground="#755a44", highlightthickness=2)

w, h = 340, 90
x = (splash.winfo_screenwidth() - w) // 2
y = (splash.winfo_screenheight() - h) // 2
splash.geometry(f"{w}x{h}+{x}+{y}")

tk.Label(
    splash,
    text="Starting the application...\nPlease sign in when the Microsoft window appears.",
    font=("Open Sans", 11), fg="#755a44", bg="white"
).pack(expand=True)
splash.update()

if pyi_splash:
    pyi_splash.close()

# ---------------------------------------------------------------------------------------------------------
# 2. Logowanie do bazy w wątku, okienko jest cały czas odświeżane
# ---------------------------------------------------------------------------------------------------------
import threading
import time
import win32api
from Fresenius_Kabi_Quality_Check.AllClasses.App_Database import Database

user_email_address = win32api.GetUserNameEx(8)
print(f"E-mail address of the user: {user_email_address}", flush=True)

Database._login_hint = user_email_address
db = Database()
login_result = {}


def login():
    try:
        login_result["data"] = db.get_sap_id_based_on_email_address(user_email_address)
    except Exception as e:
        login_result["error"] = e


login_thread = threading.Thread(target=login, daemon=True)
login_thread.start()

while login_thread.is_alive():
    splash.update()
    time.sleep(0.05)

if "data" in login_result:
    sap_id, admin_role, user_email_address = login_result["data"]
    login_failed = False
else:
    print(f"Login failed: {login_result.get('error')}", flush=True)
    sap_id, admin_role = None, 0
    login_failed = True

if sap_id is None:
    print("User not found")

# ---------------------------------------------------------------------------------------------------------
# 3. Importy zależne od GUI i bazy - dopiero po zalogowaniu
# ---------------------------------------------------------------------------------------------------------
splash.update()
import customtkinter as ctk
from PIL import Image
from Fresenius_Kabi_Quality_Check.AllClasses.Button_Standard import Button_Standard
from Fresenius_Kabi_Quality_Check.AllClasses.Resource_Path import resource_path
from Fresenius_Kabi_Quality_Check.AllClasses.App_Label_Title import App_Label_Title

# Window_Menu importujemy tylko, gdy logowanie się udało. Jego moduły odpytują bazę przy imporcie,
# a przy nieudanym logowaniu wywołałoby to kolejne okno logowania.
if not login_failed and sap_id is not None:
    from Fresenius_Kabi_Quality_Check.Windows.Window_Menu import run_window_menu
else:
    run_window_menu = None

# ---------------------------------------------------------------------------------------------------------
# 4. Okno główne z przyciskiem "Let's get started!"
# ---------------------------------------------------------------------------------------------------------
splash.destroy()

main_page = ctk.CTk(fg_color="white")
main_page.title("Verify quality check & proposal items")
main_page.geometry('400x300+600+250')
main_page.resizable(False, False)

image = Image.open(resource_path("Images/kabi_logo.png"))
photo_for_main_page = ctk.CTkImage(light_image=image, dark_image=image, size=(280, 90))
label = ctk.CTkLabel(main_page, image=photo_for_main_page, text="")
label.place(x=65, y=50)

system_warning = App_Label_Title(main_page, text="", font=("Open Sans", 14), text_color="#A94442")
system_warning.place(x=90, y=250)

button_start_app = Button_Standard(
    main_page,
    text="Let's get started!",
    command=lambda: run_window_menu(main_page, user_email_address, sap_id, admin_role)
)
button_start_app.place(x=120, y=190)

if login_failed:
    button_start_app.configure(state="disabled")
    system_warning.configure(text="Database connection failed.\nPlease restart the application.")
elif sap_id is None:
    button_start_app.configure(state="disabled")
    system_warning.configure(text="Your account has not been found.\nPlease contact the administrator.")
else:
    button_start_app.configure(state="normal")

main_page.mainloop()





# ---------------------------------------------------------------------------------------------------------
# Poniżej wersja sprzed okienka informującego o ładowaniu aplikacji
# ---------------------------------------------------------------------------------------------------------

#
# import customtkinter as ctk
# from PIL import Image
# import win32api
# from Fresenius_Kabi_Quality_Check.Windows.Window_Menu import run_window_menu
# from Fresenius_Kabi_Quality_Check.AllClasses.Button_Standard import Button_Standard
# from Fresenius_Kabi_Quality_Check.AllClasses.App_Database import Database
# from Fresenius_Kabi_Quality_Check.AllClasses.Resource_Path import resource_path
# from Fresenius_Kabi_Quality_Check.AllClasses.App_Label_Title import App_Label_Title
#
#
# # Pobranie adresu e-mail zalogowanego użytkownika
# user_email_address = win32api.GetUserNameEx(8)
# print(f"E-mail address of the user: {user_email_address}")
#
# # podpowiedź dla okna logowania Microsoftu, musi być ustawiona przed pierwszym połączeniem
# Database._login_hint = user_email_address
#
# # Pobranie SAP ID i roli administratora
# db = Database()
# sap_id, admin_role, user_email_address = db.get_sap_id_based_on_email_address(user_email_address)
#
# if sap_id is None:
#     print("User not found")
#
#
# # wymiary głównego okna oraz przesunięcie od krawędzi ekranu
# main_page = ctk.CTk(fg_color="white")
# main_page.title("Verify quality check & proposal items")
# main_page.geometry('400x300+600+250')
# main_page.resizable(False,False)
#
# # Photo for main page
# # 1. Wczytanie obrazu z pliku.
# image = Image.open(resource_path("Images/kabi_logo.png"))
# # image = Image.open("../Images/kabi_logo.png")
# # 2. Utworzenie obiektu CTkImage.
# photo_for_main_page = ctk.CTkImage(light_image=image, dark_image=image, size=(280,90))
# # 3. Utworzenie Labela, który TEN obraz wyświetla.
# label = ctk.CTkLabel(main_page, image=photo_for_main_page, text="")
# label.place(x=65, y=50)
#
# # label pokazujący komunikat w razie nieznalezienia usera w bazie
# system_warning = App_Label_Title(main_page, text="", font= ("Open Sans", 14), text_color = "#A94442")
# system_warning.place(x=90, y=250)
#
# # przycisk "Let's get started!" wraz z parametrami i ułożeniem na ekranie
# button_start_app= Button_Standard(main_page, text="Let's get started!", command=lambda: run_window_menu(main_page, user_email_address, sap_id, admin_role))
# button_start_app.place(x=120, y=190)
#
# # wyłączenie przycisku i pojawienie się komunikatu, gdy SAP ID nie został znaleziony
# if sap_id is None:
#     button_start_app.configure(state="disabled")
#     system_warning.configure(text="Your account has not been found.\nPlease contact the administrator.")
# else:
#     button_start_app.configure(state="normal")
#
# main_page.mainloop()