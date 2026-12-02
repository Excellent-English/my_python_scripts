import os
from PIL import Image, ImageDraw, ImageFont

# plik leży np. w Fresenius_Kabi_Quality_Check\Windows\ obok Window_main.py
# (jeśli położysz go gdzie indziej, popraw ścieżkę do folderu Images)
images_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Images")
images_dir = os.path.normpath(images_dir)
os.makedirs(images_dir, exist_ok=True)

img = Image.new("RGB", (340, 90), "white")
d = ImageDraw.Draw(img)
d.rectangle([0, 0, 339, 89], outline="#755a44", width=2)
try:
    font = ImageFont.truetype("arial.ttf", 15)
except OSError:
    font = ImageFont.load_default()
d.text((170, 45), "Starting the application...", fill="#755a44", font=font, anchor="mm")

path = os.path.join(images_dir, "splash.png")
img.save(path)
print("Zapisano:", path)