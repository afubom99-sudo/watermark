# Import the helper used to create in-memory image data.
import io
# Import the ZIP library used to package many images into one download.
import zipfile

# Import the Streamlit framework for the web interface.
import streamlit as st

# Import the custom watermark helper and its position choices.
from watermark_position import POSITION_CHOICES, apply_watermark_with_position

# --- Streamlit Web Interface ---
# Set the browser title and layout of the page.
st.set_page_config(page_title="AFUBOM Watermarker", layout="centered")

# Show the main heading at the top of the page.
st.title("AFUBOM Image Watermarker")
# Show a short instruction message to the user.
st.write("Upload your photos, customize your watermark, and download the finished versions instantly.")

# Sidebar controls
# Create a heading in the sidebar for settings.
st.sidebar.header("Settings")

# Choose watermark mode
# Let the user choose between text and image watermarking.
watermark_type = st.sidebar.radio("Watermark Type", ["Text", "Image Logo"])
# Let the user choose where the watermark should appear on the image.
position = st.sidebar.selectbox("Watermark Position", POSITION_CHOICES, index=0)

# Set default empty values before the user chooses an option.
watermark_text = ""
logo_file = None
logo_scale = 15

# If text mode is selected, show a text input box.
if watermark_type == "Text":
    watermark_text = st.sidebar.text_input("Watermark Text", value="© 2026 YourName Studios")
# If image mode is selected, show the logo uploader and size slider.
else:
    logo_file = st.sidebar.file_uploader("Upload Logo (PNG suggested)", type=["png", "jpg", "jpeg", "webp"])
    logo_scale = st.sidebar.slider("Logo Size (% of Image Width)", min_value=5, max_value=50, value=15)
    # If no logo is uploaded yet, show a reminder message.
    if logo_file is None:
        st.sidebar.info(" Please upload a logo file above to apply the image watermark.")

# Main file uploader for photos to be watermarked
# Let the user upload one or more image files at once.
uploaded_files = st.file_uploader(
    "Choose images to watermark...", 
    type=["png", "jpg", "jpeg", "webp"], 
    accept_multiple_files=True
)

# Only continue if the user has uploaded at least one image.
if uploaded_files:
    # If the user selected image watermark mode but did not upload a logo, warn them.
    if watermark_type == "Image Logo" and logo_file is None:
        st.warning("Please upload a logo image in the sidebar settings to process your photos.")
    else:
        # Show how many images will be processed.
        st.write(f"### Processing {len(uploaded_files)} image(s):")

        # Create an empty list to keep track of all processed images for ZIP download.
        processed_images = []

        # Process every uploaded image one by one.
        for uploaded_file in uploaded_files:
            # Show a spinner while the image is being processed.
            with st.spinner(f"Processing {uploaded_file.name}..."):
                # Create the watermarked image using the helper function.
                final_image = apply_watermark_with_position(
                    uploaded_file,
                    watermark_text=watermark_text,
                    watermark_type=watermark_type,
                    logo_file=logo_file,
                    logo_scale=logo_scale,
                    position=position,
                )
                # Save this processed image in the list for later ZIP creation.
                processed_images.append((uploaded_file.name, final_image))

                # Display a preview of the watermarked image in the browser.
                st.image(final_image, caption=f"Preview: {uploaded_file.name}", use_container_width=True)

                # Create a temporary in-memory image buffer.
                buf = io.BytesIO()
                # Save the image into the buffer as JPEG.
                final_image.save(buf, format="JPEG")
                # Convert the image data into bytes for downloading.
                byte_im = buf.getvalue()

                # Add a download button for this one image only.
                st.download_button(
                    label=f"Download Watermarked {uploaded_file.name}",
                    data=byte_im,
                    file_name=f"watermarked_{uploaded_file.name}",
                    mime="image/jpeg"
                )
                # Add a visual separator after each image.
                st.markdown("---")

        # If at least one image was processed, offer a ZIP download for all of them.
        if processed_images:
            # Create an in-memory ZIP file.
            zip_buffer = io.BytesIO()
            # Open the ZIP file for writing.
            with zipfile.ZipFile(zip_buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                # Add every watermarked image to the ZIP archive.
                for file_name, image in processed_images:
                    # Create a temporary buffer for each image.
                    image_bytes = io.BytesIO()
                    # Save the image as JPEG into that buffer.
                    image.save(image_bytes, format="JPEG")
                    # Write the image into the ZIP file.
                    archive.writestr(f"watermarked_{file_name}", image_bytes.getvalue())
            # Reset the ZIP buffer to the beginning for downloading.
            zip_buffer.seek(0)

            # Add a button to download the whole batch as one ZIP file.
            st.download_button(
                label="Download all watermarked images as ZIP",
                data=zip_buffer.getvalue(),
                file_name="watermarked_images.zip",
                mime="application/zip",
            )
# If no images were uploaded, show a helpful message.
else:
    st.info(" Please upload images using the main area and configure your settings in the sidebar.")