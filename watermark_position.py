# Import Pillow classes used to open images, draw text, and load fonts.
from PIL import Image, ImageDraw, ImageFont


# Create the available watermark placement options shown in the UI.
POSITION_CHOICES = ["Bottom Right", "Top Right", "Bottom Left", "Top Left", "Center"]


# This function calculates where the watermark should be placed on the image.
def get_position(img_width, img_height, item_width, item_height, position, padding=30):
    """Return x/y coordinates for the chosen watermark position."""
    # If the user chooses the top-left corner, place it near the upper-left edge.
    if position == "Top Left":
        return padding, padding
    # If the user chooses the top-right corner, place it near the upper-right edge.
    if position == "Top Right":
        return img_width - item_width - padding, padding
    # If the user chooses the bottom-left corner, place it near the lower-left edge.
    if position == "Bottom Left":
        return padding, img_height - item_height - padding
    # If the user chooses center, place it in the middle of the image.
    if position == "Center":
        return (img_width - item_width) // 2, (img_height - item_height) // 2
    # Default behavior is bottom-right, which is the usual watermark location.
    return img_width - item_width - padding, img_height - item_height - padding


# This function applies the watermark using the selected position.
def apply_watermark_with_position(uploaded_file, watermark_text="", watermark_type="Text", logo_file=None, logo_scale=15, position="Bottom Right"):
    """Apply a text or image logo watermark using a configurable position."""
    # Open the uploaded image and convert it to an RGBA image so transparency works.
    with Image.open(uploaded_file) as img:
        img = img.convert("RGBA")

        # If the user selected an image logo and uploaded a logo file, place the logo.
        if watermark_type == "Image Logo" and logo_file is not None:
            # Open the uploaded logo image.
            with Image.open(logo_file) as logo:
                # Convert the logo to RGBA so its transparency is preserved.
                logo = logo.convert("RGBA")
                # Convert the slider percentage into a scale factor.
                scale_factor = logo_scale / 100.0
                # Calculate the logo width based on the image width.
                target_width = max(1, int(img.width * scale_factor))
                # Keep the logo aspect ratio correct.
                aspect_ratio = logo.height / logo.width
                # Calculate the logo height from the width and aspect ratio.
                target_height = max(1, int(target_width * aspect_ratio))

                # Resize the logo to the target size using high-quality interpolation.
                logo_resized = logo.resize((target_width, target_height), Image.Resampling.LANCZOS)
                # Create a transparent layer that matches the image size.
                logo_layer = Image.new("RGBA", img.size, (255, 255, 255, 0))

                # Calculate the logo position using the selected placement option.
                x, y = get_position(img.width, img.height, target_width, target_height, position)
                # Paste the logo onto the transparent layer at the chosen position.
                logo_layer.paste(logo_resized, (x, y), logo_resized)

                # Merge the original image with the logo layer.
                watermarked = Image.alpha_composite(img, logo_layer)
        # Otherwise, use a text watermark.
        else:
            # Create a transparent layer for the text watermark.
            txt_layer = Image.new("RGBA", img.size, (255, 255, 255, 0))

            # Try to load a standard font that scales with the image size.
            try:
                font = ImageFont.truetype("arial.ttf", int(img.width * 0.04))
            except IOError:
                # If the font is not available, fall back to Pillow's default font.
                font = ImageFont.load_default()

            # Create a drawing object on the transparent text layer.
            draw = ImageDraw.Draw(txt_layer)
            # Measure the text size so the watermark can be positioned correctly.
            bbox = draw.textbbox((0, 0), watermark_text, font=font)
            # Calculate the text width from the bounding box.
            text_width = bbox[2] - bbox[0]
            # Calculate the text height from the bounding box.
            text_height = bbox[3] - bbox[1]

            # Calculate the text position using the selected placement option.
            x, y = get_position(img.width, img.height, text_width, text_height, position)
            # Draw the semi-transparent text at the chosen position.
            draw.text((x, y), watermark_text, fill=(255, 255, 255, 140), font=font)

            # Merge the original image with the text layer.
            watermarked = Image.alpha_composite(img, txt_layer)

        # Return the final image in standard RGB format for display and download.
        return watermarked.convert("RGB")
