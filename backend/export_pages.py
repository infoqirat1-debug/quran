#!/usr/bin/env python3
"""
Script to export all Quran pages as JPEG images for offline use.
This will create 850 images in the frontend/assets/quran_pages folder.
"""

import fitz  # PyMuPDF
from PIL import Image
import numpy as np
import io
import os
from pathlib import Path

# Paths
PDF_PATH = Path("/app/quran_assets/quran_13line.pdf")
OUTPUT_DIR = Path("/app/frontend/assets/quran_pages")

# Ensure output directory exists
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def crop_white_margins(img: Image.Image, threshold: int = 240, margin: int = 0) -> Image.Image:
    """Crop white margins from the image"""
    img_array = np.array(img.convert('RGB'))
    non_white = np.any(img_array < threshold, axis=2)
    rows = np.any(non_white, axis=1)
    cols = np.any(non_white, axis=0)
    
    if not rows.any() or not cols.any():
        return img
    
    row_indices = np.where(rows)[0]
    col_indices = np.where(cols)[0]
    
    top = max(0, row_indices[0] - margin)
    bottom = min(img_array.shape[0], row_indices[-1] + margin)
    left = max(0, col_indices[0] - margin)
    right = min(img_array.shape[1], col_indices[-1] + margin)
    
    return img.crop((left, top, right, bottom))

def export_all_pages():
    """Export all pages from PDF as JPEG images"""
    if not PDF_PATH.exists():
        print(f"ERROR: PDF file not found at {PDF_PATH}")
        return
    
    print(f"Opening PDF: {PDF_PATH}")
    doc = fitz.open(str(PDF_PATH))
    total_pages = len(doc)
    print(f"Total pages: {total_pages}")
    
    for page_num in range(1, total_pages + 1):
        output_path = OUTPUT_DIR / f"page_{page_num}.jpg"
        
        # Skip if already exists
        if output_path.exists():
            print(f"Page {page_num}/{total_pages} - already exists, skipping")
            continue
        
        print(f"Processing page {page_num}/{total_pages}...")
        
        page = doc[page_num - 1]
        zoom = 2.0
        mat = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat)
        
        # Convert to PIL Image
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        
        # Crop white margins
        img = crop_white_margins(img)
        
        # Save as JPEG with good quality
        img.save(str(output_path), format='JPEG', quality=85)
        
        if page_num % 50 == 0:
            print(f"Progress: {page_num}/{total_pages} pages exported")
    
    doc.close()
    print(f"\n✅ Done! All {total_pages} pages exported to {OUTPUT_DIR}")

if __name__ == "__main__":
    export_all_pages()
