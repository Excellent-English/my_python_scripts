from time import sleep
import tkinter as tk
from tkinter import messagebox, simpledialog
import keyring

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# ---------------------------------------------------------
# DEA credentials
# ---------------------------------------------------------
SERVICE_NAME = "DEA_Database_Access"
USERNAME = "USCUSTOMERMASTERSSC@FRESENIUS-KABI.COM"

# ---------------------------------------------------------
# Get password
# ---------------------------------------------------------

root = tk.Tk()
root.withdraw()
password = keyring.get_password(SERVICE_NAME, USERNAME)

# No password saved yet
if password is None:
    password = simpledialog.askstring(
        "DEA Database",
        "No password is currently saved.\n\nEnter your DEA password:",
        show="*")

# User clicked Cancel
    if not password:
        root.destroy()
        raise SystemExit

    keyring.set_password(
        SERVICE_NAME,
        USERNAME,
        password)

# Password already exists
else:
    use_saved_password = messagebox.askyesno(
        "DEA Database",
        "A DEA password is already saved.\n\n"
        "Do you want to continue with the saved password?\n\n"
        "Yes = Continue\n"
        "No = Change password")

    if not use_saved_password:
        new_password = simpledialog.askstring(
            "DEA Database",
            "Enter your new DEA password:",
            show="*")

        # User entered a new password
        if new_password:
            password = new_password
            keyring.set_password(
                SERVICE_NAME,
                USERNAME,
                password)

# User cancelled password change
        else:
            root.destroy()
            raise SystemExit

root.destroy()

# ---------------------------------------------------------
# Open Chrome instance and go to the website
# ---------------------------------------------------------
service = Service(ChromeDriverManager().install())
wd = webdriver.Chrome(service=service)
wd.get("https://apps.deadiversion.usdoj.gov/RDA/login.xhtml?jfwid=cvV6CkBE8inccxhHDrJsJtXWWlOFNjTr9NxFbIbd:0#no-back-button")
sleep(1)
wd.maximize_window()

# ---------------------------------------------------------
# Type email address
# ---------------------------------------------------------
WebDriverWait(wd, 30).until(
    EC.presence_of_element_located(
        (By.XPATH,
        "/html/body/div[1]/div[2]/form/fieldset/div/table[2]/tbody/tr[1]/td[2]/input"))).send_keys(USERNAME)
sleep(1)

# ---------------------------------------------------------
# Type saved password
# ---------------------------------------------------------
WebDriverWait(wd, 30).until(
    EC.presence_of_element_located(
        (By.XPATH,
        "/html/body/div[1]/div[2]/form/fieldset/div/table[2]/tbody/tr[2]/td[2]/input"))).send_keys(password)
sleep(1)

# ---------------------------------------------------------
# Click Login
# ---------------------------------------------------------
WebDriverWait(wd, 30).until(
    EC.presence_of_element_located(
        (By.XPATH,
        "/html/body/div[1]/div[2]/form/fieldset/div/div[2]/button[1]/span"))).click()
sleep(2)

# ---------------------------------------------------------
# Agree to the terms
# ---------------------------------------------------------
WebDriverWait(wd, 30).until(
    EC.presence_of_element_located(
        (By.XPATH,
        "/html/body/div[1]/div[2]/form[1]/fieldset/div/table/tbody/tr[2]/td/div/div[2]/span"))).click()
sleep(2)

# ---------------------------------------------------------
# Download Registrant Datasets
# ---------------------------------------------------------
WebDriverWait(wd, 30).until(
    EC.presence_of_element_located(
        (By.XPATH,"/html/body/div[1]/div[2]/form[1]/fieldset/div/table[2]/tbody/tr[2]/td/button[1]/span"))).click()
sleep(2)

# ---------------------------------------------------------
# Download Active Controlled Substance Registrant File
# ---------------------------------------------------------
WebDriverWait(wd, 30).until(
    EC.presence_of_element_located(
        (By.XPATH,"/html/body/div[1]/div[2]/form[1]/fieldset/div/table/tbody/tr[2]/td/button/span[2]"))).click()

input("Press 'Enter' to confirm download is complete.")