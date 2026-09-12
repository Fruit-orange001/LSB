from PIL import Image
import os

input_folder = "input_images"
output_folder = "output_images"
new_size = (1768, 1666) # 新分辨率

os.makedirs(output_folder, exist_ok=True)

for filename in os.listdir(input_folder):
    if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
        img_path = os.path.join(input_folder, filename)
        img = Image.open(img_path)
        img_resized = img.resize(new_size, Image.LANCZOS)
        img_resized.save(os.path.join(output_folder, filename))