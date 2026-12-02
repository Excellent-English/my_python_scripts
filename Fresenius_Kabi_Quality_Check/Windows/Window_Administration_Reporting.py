import customtkinter as ctk
from PIL import Image
from CTkTable import CTkTable

from Fresenius_Kabi_Quality_Check.AllClasses.Button_Brown import Button_Brown
from Fresenius_Kabi_Quality_Check.AllClasses.Button_Standard import Button_Standard
from Fresenius_Kabi_Quality_Check.AllClasses.App_Window import AppWindow
from Fresenius_Kabi_Quality_Check.AllClasses.App_Frame import AppFrame
from Fresenius_Kabi_Quality_Check.AllClasses.App_Label_Title import App_Label_Title
from Fresenius_Kabi_Quality_Check.AllClasses.App_Database import Database
from Fresenius_Kabi_Quality_Check.AllClasses.App_Database_Admin import Database_Admin
from Fresenius_Kabi_Quality_Check.AllClasses.App_Dropdown import AppComboBox
from Fresenius_Kabi_Quality_Check.AllClasses.App_Entry_Box import App_Entry_Box
from Fresenius_Kabi_Quality_Check.AllClasses.Resource_Path import resource_path
from Fresenius_Kabi_Quality_Check.AllClasses.App_Reporting import Reporting

global country, company_code, current_monthly_posted_documents, current_amount_limit, current_new_hire_percentage

db = Database()
db_admin = Database_Admin()
reporting = Reporting()
countries = db.get_countries()

def run_window_administraton_reporting(adm_page, user_email_address):
    # Zamknij / ukryj główne okno
    adm_page.withdraw()   # albo destroy()
    # ctk.deactivate_automatic_dpi_awareness()

    # Utwórz nowe okno menu
    reporting_page = AppWindow(banner_text = "Reporting", width=1100, height=600, x= 110, y = 30, fg_color="#F6F7F9")
    # Gdyby była potrzeba zmiany tytułu w kolejnych oknach:
    # menu_page = AppWindow(title="Inny tytuł okna")

    # Dodanie przycisku zawierającego ikonę power off- przycisk zamyka aplikację
    # 1. Wczytanie obrazu z pliku
    image = Image.open(resource_path("Images/Power_off_icon.png"))
    # 2. Utworzenie CTkImage
    power_off_icon = ctk.CTkImage(light_image=image, dark_image=image, size=(35, 35))
    # 3. Przycisk z ikoną (bez tekstu) osadzony na banerze
    power_btn = ctk.CTkButton(
        reporting_page.banner_frame,
        image=power_off_icon,
        text="",
        width=35, height=35,
        fg_color="transparent",
        hover_color="#755a44",
        command= lambda: reporting_page.close_the_app(adm_page)
    )
    power_btn.image = power_off_icon  # trzymaj referencję!
    power_btn.place(x=900, y=5)
    reporting_page.bind("<Escape>", lambda event: reporting_page.close_the_app(adm_page))

    logout_subtitle = ctk.CTkLabel(reporting_page, text="Logout", font= ("Open Sans", 14), text_color = "white", fg_color = "#755a44")
    logout_subtitle.place(x=955, y=12)

# ---------------------------------------------------------------------------------

    # Dodanie przycisku zawierającego ikonę return- przycisk powracający do poprzedniego okna
    def return_to_previous_window():
        reporting_page.withdraw()
        adm_page.deiconify()
        adm_page.lift()
        adm_page.focus_force()

    # 1. Wczytanie obrazu z pliku
    image = Image.open(resource_path("Images/Return_icon.png"))
    # 2. Utworzenie CTkImage
    power_off_icon = ctk.CTkImage(light_image=image, dark_image=image, size=(20,30))
    # 3. Przycisk z ikoną (bez tekstu) osadzony na banerze
    power_btn = ctk.CTkButton(
        reporting_page.banner_frame,
        image=power_off_icon,
        text="",
        width=20, height=30,
        fg_color="transparent",
        hover_color="#755a44",
        command= lambda: return_to_previous_window()
    )
    power_btn.image = power_off_icon  # trzymaj referencję!
    power_btn.place(x=50, y=7)

# ---------------------------------------------------------------------------------

    # zablokuj zamknięcie okna za pomocą "X"
    def disable_close():
        pass
    reporting_page.protocol("WM_DELETE_WINDOW", disable_close)


    line_bottom = ctk.CTkFrame(reporting_page, height=2, width=1100, fg_color="#DDE2E7", corner_radius=0)
    line_bottom.place(x=0, y=550)

# ---------------------------------------------------------------------------------








# ---------------------------------------------------------------------------------------------------------
# ramki i podpisy do ramek po lewej stronie okna
# ---------------------------------------------------------------------------------------------------------

    frame_left = AppFrame(reporting_page, height= 250)
    frame_left.place(x=70, y=170)

    label_left_title = App_Label_Title(frame_left, text="Searching criteria", font= ("Open Sans", 22, "bold"), text_color = "#755a44")
    label_left_title.place(x=40, y=20)

    label_left_subtitle = App_Label_Title(frame_left, text="Choose item status and vendor type", font= ("Open Sans", 14), text_color = "#8B7A6B", justify="center")
    label_left_subtitle.place(x=23, y=50)

    dropdown_statuses = AppComboBox(frame_left, width = 260, values=["Pending Verification (1)","Verification Failed (2)", "Requires confirmation (4)"])
    dropdown_statuses.place(x=20, y=100)
    dropdown_statuses.set("Pending Verification (1)")

    dropdown_vendor_types = AppComboBox(frame_left, width = 260, values=["Internal", "External"])
    dropdown_vendor_types.place(x=20, y=170)
    dropdown_vendor_types.set("Internal")


# ---------------------------------------------------------------------------------------------------------
# ramki i podpisy do ramek po lewej stronie okna
# ---------------------------------------------------------------------------------------------------------

    frame_right = AppFrame(reporting_page, height= 430, width= 500)
    frame_right.place(x=420, y=90)

    label_right_title = App_Label_Title(frame_right, text="Number of open items:", font= ("Open Sans", 22, "bold"), text_color = "#755a44")
    label_right_title.place(x=120, y=20)


# kod związany z tabelą widoczną po prawej stronie

    table_frame = ctk.CTkScrollableFrame(frame_right, width=430, height=320, fg_color="transparent")
    table_frame.place(x=20, y=70)

    def refresh_table(*args):
        for w in table_frame.winfo_children():
            w.destroy()
        status = int(dropdown_statuses.get()[-2])
        df = reporting.get_table_with_remaining_items(status, dropdown_vendor_types.get())
        table = CTkTable(table_frame, row=len(df) + 1, column=3,
                         values=[list(df.columns)] + df.values.tolist(),
                         header_color="#755a44",
                         colors=["#F6F1EC", "#E6DACE"],
                         text_color="#3b2f25")
        table.edit_row(0, text_color="white", font=("Open Sans", 14, "bold"))
        table.pack()
        # CTkTable(table_frame, row=len(df) + 1, column=3,
        #          values=[list(df.columns)] + df.values.tolist()).pack()

    dropdown_statuses.configure(command=refresh_table)
    dropdown_vendor_types.configure(command=refresh_table)
    refresh_table()



# ---------------------------------------------------------------------------------------------------------

if __name__ == "__main__":
    adm_page = ctk.CTk()
    adm_page.withdraw()

    run_window_administraton_reporting(adm_page, user_email_address=None)
    adm_page.mainloop()