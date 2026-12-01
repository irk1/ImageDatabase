import os
import shutil
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont

# -------------------------------------------------
# Code generation helpers
# -------------------------------------------------
Image.MAX_IMAGE_PIXELS = None

def species_code(species, max_len=8):
    if not species:
        return "UNKNOWN"
    parts = species.strip().split()
    if len(parts) < 2:
        return parts[0][:max_len].upper()
    genus, sp = parts[0], parts[1]
    half = max_len // 2
    genus_part = genus[:half]
    sp_part = sp[:max_len - len(genus_part)]
    return (genus_part + sp_part).upper()

def species_readable(species):
    """
    Convert a species name into a readable short form.
    Example: 'Drosera binata' -> 'Dros. binat'
    """
    if not species:
        return "Unknown"
    
    parts = species.strip().split()
    if len(parts) == 1:
        # Only genus provided
        return parts[0][:6]
    
    genus = parts[0][:4] + "."
    sp = parts[1][:5] if len(parts[1]) > 0 else ""
    
    return f"{genus} {sp}"


def feature_code(feature, max_len=6):
    if not feature:
        return "GEN"
    words = feature.strip().split()
    if len(words) == 1:
        return words[0][:max_len].upper()
    return (words[0][:max_len//2] + words[1][:max_len - max_len//2]).upper()

def location_code(location, max_len=6):
    if not location:
        return "LOC"
    words = location.strip().split()
    if len(words) == 1:
        return words[0][:max_len].upper()
    return (words[0][:max_len//2] + words[1][:max_len - max_len//2]).upper()

def clean_date(date_str):
    if not date_str:
        return ""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return date_str.replace("-", "")
    except ValueError:
        raise ValueError("Date must be in YYYY-MM-DD format")

def clean_date_readable(date_str):
    """
    Convert YYYY-MM-DD into a compact, readable format: YY MM DD
    Example: '2023-06-21' -> '23 06 21'
    """
    if not date_str:
        return ""
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return dt.strftime("%y %m %d")
    except ValueError:
        raise ValueError("Date must be in YYYY-MM-DD format")

# -------------------------------------------------
# Filename builder
# -------------------------------------------------

def build_compact_filename(species, date_taken, feature, location, ext):
    parts = [
        species_code(species),
        clean_date(date_taken),
        feature_code(feature, 2),
        location_code(location, 2)
    ]
    parts = [p for p in parts if p]
    return "_".join(parts) + ext.lower()

# -------------------------------------------------
# Image stamping
# -------------------------------------------------

def stamp_image(image_path, species, feature, location, date_taken):
    img = Image.open(image_path).convert("RGBA")
    draw = ImageDraw.Draw(img)

    font_size = max(18, img.height // 45)
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()

    # Build stamp text
    stamp_lines = [
        f"{species_readable(species)} • {feature.strip()} • {location_code(location,2)} • {clean_date_readable(date_taken)}",
        "© 2026 Isaac Kriegsman • KriegsmanArts.com"
    ]
    stamp_text = "\n".join(stamp_lines)

    bbox = draw.multiline_textbbox((0, 0), stamp_text, font=font)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]

    pad = 10
    x = pad
    y = img.height - h - pad * 2

    # White background
    draw.rectangle([x-5, y-5, x+w+pad*2, y+h+pad*2], fill="white")
    draw.multiline_text((x+pad, y+pad), stamp_text, fill="black", font=font)

    ext = os.path.splitext(image_path)[1].lower()
    if ext in [".jpg", ".jpeg"]:
        img.convert("RGB").save(image_path, quality=95)
    else:
        img.save(image_path)

# -------------------------------------------------
# Main workflow
# -------------------------------------------------

def process_image(image_path, species, date_taken, feature, location, out_dir=None):
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Source file not found: {image_path}")
        
    ext = os.path.splitext(image_path)[1]
    out_dir = out_dir or os.path.dirname(image_path)
    os.makedirs(out_dir, exist_ok=True)

    # --- Collision Handling Logic ---
    counter = 1
    current_feature = feature
    
    while True:
        # Generate name with current feature/counter
        new_name = build_compact_filename(species, date_taken, current_feature, location, ext)
        new_path = os.path.join(out_dir, new_name)
        
        if not os.path.exists(new_path):
            break
        
        # If file exists, modify the feature string and try again
        counter += 1
        # Example: if feature was "Flower", it becomes "Flower2"
        current_feature = f"{feature}{counter}"

    # Proceed with copying and stamping
    shutil.copy2(image_path, new_path)
    stamp_image(new_path, species, current_feature, location, date_taken)
    
    return new_path
# -------------------------------------------------
# Interactive CLI
# -------------------------------------------------

def main():
    import sys

    # Handle paths with quotes automatically
    raw_path = input("Enter image path: ").strip()
    image_path = raw_path.strip("'\"") # Removes leading/trailing quotes
    
    while not os.path.exists(image_path):
        print(f"File does not exist: {image_path}")
        raw_path = input("Enter image path: ").strip()
        image_path = raw_path.strip("'\"")

    species = input("Species name: ").strip()
    while not species:
        species = input("Species name (required): ").strip()

    date_taken = input("Date taken (YYYY-MM-DD, optional): ").strip()
    feature = input("Feature description (optional): ").strip()
    location = input("Location description (optional): ").strip()
    
    raw_out = input("Output directory (Enter for same folder): ").strip()
    out_dir = raw_out.strip("'\"") or None

    try:
        result = process_image(
            image_path=image_path,
            species=species,
            date_taken=date_taken,
            feature=feature,
            location=location,
            out_dir=out_dir
        )
        print(f"\n[OK] Created: {result}")
    except Exception as e:
        print(f"\n[ERROR] {e}")
        sys.exit(1)
        
if __name__ == "__main__":
    main()
