from PIL import Image, ImageEnhance, ImageOps
import pytesseract

def extract_text(image_file, lang='por'):
    image=Image.open(image_file).convert('RGB')
    image=ImageOps.grayscale(image)
    image=ImageEnhance.Contrast(image).enhance(2.0)
    # Simple threshold; try alternate OCR preprocessing if OCR quality is low.
    image=image.point(lambda p: 255 if p>160 else 0)
    text=pytesseract.image_to_string(image,lang=lang)
    return text
