import os
# PIL uses uppercase 'Image' for the main module
from PIL import Image, ImageDraw, ImageFont


def watermark_batch(input_folder, out_folder, watermark_text="", watermark_image=None, logo_scale=15):
    # 1. Corrected variable name to match the parameter 'out_folder'
    if not os.path.exists(out_folder):
        os.makedirs(out_folder)
        print(f"Created directory: {out_folder}")
        
    # 2. Fixed indentation and variable name (loop through input_folder, not output)
    for filename in os.listdir(input_folder):
        # Added missing dot for .webp
        if filename.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            # Fixed typo: os.path.jion -> os.path.join
            image_path = os.path.join(input_folder, filename)
            
            # Fixed module name: image.open -> Image.open
            with Image.open(image_path) as img:
                img = img.convert("RGBA")

                if watermark_image and os.path.exists(watermark_image):
                    with Image.open(watermark_image) as logo:
                        logo = logo.convert("RGBA")
                        scale_factor = logo_scale / 100.0
                        target_width = max(1, int(img.width * scale_factor))
                        aspect_ratio = logo.height / logo.width
                        target_height = max(1, int(target_width * aspect_ratio))

                        logo_resized = logo.resize((target_width, target_height), Image.Resampling.LANCZOS)
                        logo_layer = Image.new("RGBA", img.size, (255, 255, 255, 0))
                        x = img.width - target_width - 30
                        y = img.height - target_height - 30
                        logo_layer.paste(logo_resized, (x, y), logo_resized)

                        watermarked = Image.alpha_composite(img, logo_layer)
                else:
                    txt_layer = Image.new("RGBA", img.size, (255, 255, 255, 0))

                    try:
                        font = ImageFont.truetype("arial.ttf", int(img.width * 0.03))
                    except IOError:
                        font = ImageFont.load_default()

                    draw = ImageDraw.Draw(txt_layer)
                    bbox = draw.textbbox((0, 0), watermark_text, font=font)
                    text_width = bbox[2] - bbox[0]
                    text_height = bbox[3] - bbox[1]

                    x = img.width - text_width - 20
                    y = img.height - text_height - 20
                    draw.text((x, y), watermark_text, fill=(255, 255, 255, 128), font=font)

                    watermarked = Image.alpha_composite(img, txt_layer)

                final_img = watermarked.convert("RGB")
                
                # Save to the correct output folder
                output_path = os.path.join(out_folder, f"watermarked_{filename}")
                final_img.save(output_path, "JPEG")
                print(f"Successfully watermarked: {filename}")

# --- Execution ---
# Fixed indentation so this runs outside of the function definition
input_dir = "originals"
output_dir = "watermarked_outputs"
my_text = "© 2026 YourName Studios"
logo_path = ""  # set this to a logo file like "logo.png" to use an image watermark

# Ensure your 'originals' folder exists so the script can find images to process
if not os.path.exists(input_dir):
    os.makedirs(input_dir)
    print(f"Created an empty '{input_dir}' folder. Please place some images inside it and run the script again!")
else:
    watermark_batch(input_dir, output_dir, my_text, logo_path)