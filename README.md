# AFUBOM Image Watermarker

A small Streamlit-based image watermarking project that lets you add either:
- a text watermark, or
- an image/logo watermark

to one or more uploaded photos.

## What this project does

The app allows you to:
- upload multiple images at once
- choose between text or image watermarking
- select watermark position (top/bottom, left/right, center)
- preview each output image in the browser
- download individual images or a ZIP file with all processed results

## Project files

- `app_streamlit.py` — main Streamlit app used in the browser
- `watermark_position.py` — watermark placement logic and image/text watermark application
- `watermark.py` — older batch-processing script that works from an `originals/` folder
- `originals/` — sample input folder for batch processing

## Main workflow

1. Run the Streamlit app.
2. Upload one or more images.
3. Choose the watermark type:
   - Text watermark
   - Image/logo watermark
4. Choose the watermark position.
5. Preview and download the watermarked versions.

## Requirements

Install the required Python packages:

```bash
pip install -r requirements.txt
```

## Run the app

From the project folder:

```bash
streamlit run app_streamlit.py
```

## Notes

- The current UI is driven by `app_streamlit.py`.
- `watermark_position.py` contains the core watermark logic used by the app.
- `watermark.py` is a simple batch script and can be used for folder-based processing.

## Example use

- Add a copyright notice such as `© 2026 YourName Studios`
- Or upload a logo file and place it in the corner or center of the image
- Download the processed images individually or as a ZIP archive
