from fastapi import FastAPI, APIRouter, HTTPException, Query
from fastapi.responses import Response, FileResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime
import fitz  # PyMuPDF
import base64
import io
from PIL import Image

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# PDF Path
PDF_PATH = Path("/app/quran_assets/quran_13line.pdf")
PAGES_DIR = Path("/app/quran_assets/pages")
PAGES_DIR.mkdir(parents=True, exist_ok=True)

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Quran Index Data - Surah information with approximate page numbers for 13-line Quran
SURAH_INDEX = [
    {"number": 1, "name": "Al-Fatihah", "arabic": "الفاتحة", "verses": 7, "page": 3, "juz": 1},
    {"number": 2, "name": "Al-Baqarah", "arabic": "البقرة", "verses": 286, "page": 4, "juz": 1},
    {"number": 3, "name": "Aal-Imran", "arabic": "آل عمران", "verses": 200, "page": 60, "juz": 3},
    {"number": 4, "name": "An-Nisa", "arabic": "النساء", "verses": 176, "page": 94, "juz": 4},
    {"number": 5, "name": "Al-Ma'idah", "arabic": "المائدة", "verses": 120, "page": 128, "juz": 6},
    {"number": 6, "name": "Al-An'am", "arabic": "الأنعام", "verses": 165, "page": 154, "juz": 7},
    {"number": 7, "name": "Al-A'raf", "arabic": "الأعراف", "verses": 206, "page": 181, "juz": 8},
    {"number": 8, "name": "Al-Anfal", "arabic": "الأنفال", "verses": 75, "page": 212, "juz": 9},
    {"number": 9, "name": "At-Tawbah", "arabic": "التوبة", "verses": 129, "page": 224, "juz": 10},
    {"number": 10, "name": "Yunus", "arabic": "يونس", "verses": 109, "page": 248, "juz": 11},
    {"number": 11, "name": "Hud", "arabic": "هود", "verses": 123, "page": 264, "juz": 11},
    {"number": 12, "name": "Yusuf", "arabic": "يوسف", "verses": 111, "page": 282, "juz": 12},
    {"number": 13, "name": "Ar-Ra'd", "arabic": "الرعد", "verses": 43, "page": 298, "juz": 13},
    {"number": 14, "name": "Ibrahim", "arabic": "إبراهيم", "verses": 52, "page": 306, "juz": 13},
    {"number": 15, "name": "Al-Hijr", "arabic": "الحجر", "verses": 99, "page": 314, "juz": 14},
    {"number": 16, "name": "An-Nahl", "arabic": "النحل", "verses": 128, "page": 322, "juz": 14},
    {"number": 17, "name": "Al-Isra", "arabic": "الإسراء", "verses": 111, "page": 344, "juz": 15},
    {"number": 18, "name": "Al-Kahf", "arabic": "الكهف", "verses": 110, "page": 362, "juz": 15},
    {"number": 19, "name": "Maryam", "arabic": "مريم", "verses": 98, "page": 380, "juz": 16},
    {"number": 20, "name": "Ta-Ha", "arabic": "طه", "verses": 135, "page": 392, "juz": 16},
    {"number": 21, "name": "Al-Anbiya", "arabic": "الأنبياء", "verses": 112, "page": 408, "juz": 17},
    {"number": 22, "name": "Al-Hajj", "arabic": "الحج", "verses": 78, "page": 424, "juz": 17},
    {"number": 23, "name": "Al-Mu'minun", "arabic": "المؤمنون", "verses": 118, "page": 438, "juz": 18},
    {"number": 24, "name": "An-Nur", "arabic": "النور", "verses": 64, "page": 452, "juz": 18},
    {"number": 25, "name": "Al-Furqan", "arabic": "الفرقان", "verses": 77, "page": 468, "juz": 18},
    {"number": 26, "name": "Ash-Shu'ara", "arabic": "الشعراء", "verses": 227, "page": 480, "juz": 19},
    {"number": 27, "name": "An-Naml", "arabic": "النمل", "verses": 93, "page": 498, "juz": 19},
    {"number": 28, "name": "Al-Qasas", "arabic": "القصص", "verses": 88, "page": 514, "juz": 20},
    {"number": 29, "name": "Al-Ankabut", "arabic": "العنكبوت", "verses": 69, "page": 532, "juz": 20},
    {"number": 30, "name": "Ar-Rum", "arabic": "الروم", "verses": 60, "page": 546, "juz": 21},
    {"number": 31, "name": "Luqman", "arabic": "لقمان", "verses": 34, "page": 558, "juz": 21},
    {"number": 32, "name": "As-Sajdah", "arabic": "السجدة", "verses": 30, "page": 564, "juz": 21},
    {"number": 33, "name": "Al-Ahzab", "arabic": "الأحزاب", "verses": 73, "page": 570, "juz": 21},
    {"number": 34, "name": "Saba", "arabic": "سبأ", "verses": 54, "page": 588, "juz": 22},
    {"number": 35, "name": "Fatir", "arabic": "فاطر", "verses": 45, "page": 600, "juz": 22},
    {"number": 36, "name": "Ya-Sin", "arabic": "يس", "verses": 83, "page": 612, "juz": 22},
    {"number": 37, "name": "As-Saffat", "arabic": "الصافات", "verses": 182, "page": 624, "juz": 23},
    {"number": 38, "name": "Sad", "arabic": "ص", "verses": 88, "page": 640, "juz": 23},
    {"number": 39, "name": "Az-Zumar", "arabic": "الزمر", "verses": 75, "page": 652, "juz": 23},
    {"number": 40, "name": "Ghafir", "arabic": "غافر", "verses": 85, "page": 670, "juz": 24},
    {"number": 41, "name": "Fussilat", "arabic": "فصلت", "verses": 54, "page": 688, "juz": 24},
    {"number": 42, "name": "Ash-Shura", "arabic": "الشورى", "verses": 53, "page": 700, "juz": 25},
    {"number": 43, "name": "Az-Zukhruf", "arabic": "الزخرف", "verses": 89, "page": 714, "juz": 25},
    {"number": 44, "name": "Ad-Dukhan", "arabic": "الدخان", "verses": 59, "page": 728, "juz": 25},
    {"number": 45, "name": "Al-Jathiyah", "arabic": "الجاثية", "verses": 37, "page": 734, "juz": 25},
    {"number": 46, "name": "Al-Ahqaf", "arabic": "الأحقاف", "verses": 35, "page": 742, "juz": 26},
    {"number": 47, "name": "Muhammad", "arabic": "محمد", "verses": 38, "page": 752, "juz": 26},
    {"number": 48, "name": "Al-Fath", "arabic": "الفتح", "verses": 29, "page": 760, "juz": 26},
    {"number": 49, "name": "Al-Hujurat", "arabic": "الحجرات", "verses": 18, "page": 768, "juz": 26},
    {"number": 50, "name": "Qaf", "arabic": "ق", "verses": 45, "page": 774, "juz": 26},
    {"number": 51, "name": "Adh-Dhariyat", "arabic": "الذاريات", "verses": 60, "page": 780, "juz": 26},
    {"number": 52, "name": "At-Tur", "arabic": "الطور", "verses": 49, "page": 788, "juz": 27},
    {"number": 53, "name": "An-Najm", "arabic": "النجم", "verses": 62, "page": 794, "juz": 27},
    {"number": 54, "name": "Al-Qamar", "arabic": "القمر", "verses": 55, "page": 800, "juz": 27},
    {"number": 55, "name": "Ar-Rahman", "arabic": "الرحمن", "verses": 78, "page": 808, "juz": 27},
    {"number": 56, "name": "Al-Waqi'ah", "arabic": "الواقعة", "verses": 96, "page": 816, "juz": 27},
    {"number": 57, "name": "Al-Hadid", "arabic": "الحديد", "verses": 29, "page": 824, "juz": 27},
    {"number": 58, "name": "Al-Mujadila", "arabic": "المجادلة", "verses": 22, "page": 834, "juz": 28},
    {"number": 59, "name": "Al-Hashr", "arabic": "الحشر", "verses": 24, "page": 842, "juz": 28},
    {"number": 60, "name": "Al-Mumtahanah", "arabic": "الممتحنة", "verses": 13, "page": 850, "juz": 28},
    {"number": 61, "name": "As-Saff", "arabic": "الصف", "verses": 14, "page": 856, "juz": 28},
    {"number": 62, "name": "Al-Jumu'ah", "arabic": "الجمعة", "verses": 11, "page": 860, "juz": 28},
    {"number": 63, "name": "Al-Munafiqun", "arabic": "المنافقون", "verses": 11, "page": 864, "juz": 28},
    {"number": 64, "name": "At-Taghabun", "arabic": "التغابن", "verses": 18, "page": 866, "juz": 28},
    {"number": 65, "name": "At-Talaq", "arabic": "الطلاق", "verses": 12, "page": 872, "juz": 28},
    {"number": 66, "name": "At-Tahrim", "arabic": "التحريم", "verses": 12, "page": 876, "juz": 28},
    {"number": 67, "name": "Al-Mulk", "arabic": "الملك", "verses": 30, "page": 880, "juz": 29},
    {"number": 68, "name": "Al-Qalam", "arabic": "القلم", "verses": 52, "page": 886, "juz": 29},
    {"number": 69, "name": "Al-Haqqah", "arabic": "الحاقة", "verses": 52, "page": 892, "juz": 29},
    {"number": 70, "name": "Al-Ma'arij", "arabic": "المعارج", "verses": 44, "page": 898, "juz": 29},
    {"number": 71, "name": "Nuh", "arabic": "نوح", "verses": 28, "page": 902, "juz": 29},
    {"number": 72, "name": "Al-Jinn", "arabic": "الجن", "verses": 28, "page": 906, "juz": 29},
    {"number": 73, "name": "Al-Muzzammil", "arabic": "المزمل", "verses": 20, "page": 910, "juz": 29},
    {"number": 74, "name": "Al-Muddathir", "arabic": "المدثر", "verses": 56, "page": 914, "juz": 29},
    {"number": 75, "name": "Al-Qiyamah", "arabic": "القيامة", "verses": 40, "page": 920, "juz": 29},
    {"number": 76, "name": "Al-Insan", "arabic": "الإنسان", "verses": 31, "page": 924, "juz": 29},
    {"number": 77, "name": "Al-Mursalat", "arabic": "المرسلات", "verses": 50, "page": 928, "juz": 29},
    {"number": 78, "name": "An-Naba", "arabic": "النبأ", "verses": 40, "page": 932, "juz": 30},
    {"number": 79, "name": "An-Nazi'at", "arabic": "النازعات", "verses": 46, "page": 936, "juz": 30},
    {"number": 80, "name": "Abasa", "arabic": "عبس", "verses": 42, "page": 940, "juz": 30},
    {"number": 81, "name": "At-Takwir", "arabic": "التكوير", "verses": 29, "page": 942, "juz": 30},
    {"number": 82, "name": "Al-Infitar", "arabic": "الانفطار", "verses": 19, "page": 944, "juz": 30},
    {"number": 83, "name": "Al-Mutaffifin", "arabic": "المطففين", "verses": 36, "page": 946, "juz": 30},
    {"number": 84, "name": "Al-Inshiqaq", "arabic": "الانشقاق", "verses": 25, "page": 950, "juz": 30},
    {"number": 85, "name": "Al-Buruj", "arabic": "البروج", "verses": 22, "page": 952, "juz": 30},
    {"number": 86, "name": "At-Tariq", "arabic": "الطارق", "verses": 17, "page": 954, "juz": 30},
    {"number": 87, "name": "Al-A'la", "arabic": "الأعلى", "verses": 19, "page": 956, "juz": 30},
    {"number": 88, "name": "Al-Ghashiyah", "arabic": "الغاشية", "verses": 26, "page": 958, "juz": 30},
    {"number": 89, "name": "Al-Fajr", "arabic": "الفجر", "verses": 30, "page": 960, "juz": 30},
    {"number": 90, "name": "Al-Balad", "arabic": "البلد", "verses": 20, "page": 964, "juz": 30},
    {"number": 91, "name": "Ash-Shams", "arabic": "الشمس", "verses": 15, "page": 966, "juz": 30},
    {"number": 92, "name": "Al-Layl", "arabic": "الليل", "verses": 21, "page": 968, "juz": 30},
    {"number": 93, "name": "Ad-Duhaa", "arabic": "الضحى", "verses": 11, "page": 970, "juz": 30},
    {"number": 94, "name": "Ash-Sharh", "arabic": "الشرح", "verses": 8, "page": 970, "juz": 30},
    {"number": 95, "name": "At-Tin", "arabic": "التين", "verses": 8, "page": 972, "juz": 30},
    {"number": 96, "name": "Al-Alaq", "arabic": "العلق", "verses": 19, "page": 972, "juz": 30},
    {"number": 97, "name": "Al-Qadr", "arabic": "القدر", "verses": 5, "page": 974, "juz": 30},
    {"number": 98, "name": "Al-Bayyinah", "arabic": "البينة", "verses": 8, "page": 974, "juz": 30},
    {"number": 99, "name": "Az-Zalzalah", "arabic": "الزلزلة", "verses": 8, "page": 976, "juz": 30},
    {"number": 100, "name": "Al-Adiyat", "arabic": "العاديات", "verses": 11, "page": 976, "juz": 30},
    {"number": 101, "name": "Al-Qari'ah", "arabic": "القارعة", "verses": 11, "page": 978, "juz": 30},
    {"number": 102, "name": "At-Takathur", "arabic": "التكاثر", "verses": 8, "page": 978, "juz": 30},
    {"number": 103, "name": "Al-Asr", "arabic": "العصر", "verses": 3, "page": 978, "juz": 30},
    {"number": 104, "name": "Al-Humazah", "arabic": "الهمزة", "verses": 9, "page": 978, "juz": 30},
    {"number": 105, "name": "Al-Fil", "arabic": "الفيل", "verses": 5, "page": 980, "juz": 30},
    {"number": 106, "name": "Quraysh", "arabic": "قريش", "verses": 4, "page": 980, "juz": 30},
    {"number": 107, "name": "Al-Ma'un", "arabic": "الماعون", "verses": 7, "page": 980, "juz": 30},
    {"number": 108, "name": "Al-Kawthar", "arabic": "الكوثر", "verses": 3, "page": 980, "juz": 30},
    {"number": 109, "name": "Al-Kafirun", "arabic": "الكافرون", "verses": 6, "page": 980, "juz": 30},
    {"number": 110, "name": "An-Nasr", "arabic": "النصر", "verses": 3, "page": 982, "juz": 30},
    {"number": 111, "name": "Al-Masad", "arabic": "المسد", "verses": 5, "page": 982, "juz": 30},
    {"number": 112, "name": "Al-Ikhlas", "arabic": "الإخلاص", "verses": 4, "page": 982, "juz": 30},
    {"number": 113, "name": "Al-Falaq", "arabic": "الفلق", "verses": 5, "page": 982, "juz": 30},
    {"number": 114, "name": "An-Nas", "arabic": "الناس", "verses": 6, "page": 982, "juz": 30},
]

# Juz index with starting pages (approximate for 13-line Quran)
JUZ_INDEX = [
    {"number": 1, "name": "Alif Lam Mim", "arabic": "ألم", "page": 3},
    {"number": 2, "name": "Sayaqul", "arabic": "سيقول", "page": 30},
    {"number": 3, "name": "Tilkar Rusul", "arabic": "تلك الرسل", "page": 58},
    {"number": 4, "name": "Lan Tanaloo", "arabic": "لن تنالوا", "page": 86},
    {"number": 5, "name": "Wal Muhsanat", "arabic": "والمحصنات", "page": 114},
    {"number": 6, "name": "La Yuhibbullah", "arabic": "لا يحب الله", "page": 142},
    {"number": 7, "name": "Wa Iza Sami'u", "arabic": "وإذا سمعوا", "page": 170},
    {"number": 8, "name": "Wa Lau Annana", "arabic": "ولو أننا", "page": 198},
    {"number": 9, "name": "Qalal Mala'u", "arabic": "قال الملأ", "page": 226},
    {"number": 10, "name": "Wa A'lamu", "arabic": "واعلموا", "page": 254},
    {"number": 11, "name": "Ya'tazirun", "arabic": "يعتذرون", "page": 282},
    {"number": 12, "name": "Wa Mamin Daabbah", "arabic": "وما من دابة", "page": 310},
    {"number": 13, "name": "Wa Ma Ubarri'u", "arabic": "وما أبرئ", "page": 338},
    {"number": 14, "name": "Rubama", "arabic": "ربما", "page": 366},
    {"number": 15, "name": "Subhanallazi", "arabic": "سبحان الذي", "page": 394},
    {"number": 16, "name": "Qal Alam", "arabic": "قال ألم", "page": 422},
    {"number": 17, "name": "Iqtaraba", "arabic": "اقترب", "page": 450},
    {"number": 18, "name": "Qad Aflaha", "arabic": "قد أفلح", "page": 478},
    {"number": 19, "name": "Wa Qalallazina", "arabic": "وقال الذين", "page": 506},
    {"number": 20, "name": "Amman Khalaq", "arabic": "أمن خلق", "page": 534},
    {"number": 21, "name": "Utlu Ma Uuhiya", "arabic": "اتل ما أوحي", "page": 562},
    {"number": 22, "name": "Wa Manyaqnut", "arabic": "ومن يقنت", "page": 590},
    {"number": 23, "name": "Wa Mali", "arabic": "ومالي", "page": 618},
    {"number": 24, "name": "Faman Azlamu", "arabic": "فمن أظلم", "page": 646},
    {"number": 25, "name": "Ilayhi Yuraddu", "arabic": "إليه يرد", "page": 674},
    {"number": 26, "name": "Ha Mim", "arabic": "حم", "page": 702},
    {"number": 27, "name": "Qala Fama Khatbukum", "arabic": "قال فما خطبكم", "page": 730},
    {"number": 28, "name": "Qad Sami Allah", "arabic": "قد سمع الله", "page": 758},
    {"number": 29, "name": "Tabarakallazi", "arabic": "تبارك الذي", "page": 786},
    {"number": 30, "name": "Amma", "arabic": "عم", "page": 814},
]

# Total pages in PDF
TOTAL_PAGES = 850

# Define Models
class StatusCheck(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class StatusCheckCreate(BaseModel):
    client_name: str

class Bookmark(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    page: int
    label: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)

class BookmarkCreate(BaseModel):
    page: int
    label: str = ""

class ReadingProgress(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    current_page: int = 3
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# Cache for converted pages
page_cache = {}

def crop_white_margins(img: Image.Image, threshold: int = 250, margin: int = 5) -> Image.Image:
    """Crop white margins from the image while keeping a small margin"""
    import numpy as np
    
    # Convert to numpy array
    img_array = np.array(img.convert('RGB'))
    
    # Find non-white pixels (threshold for near-white)
    non_white = np.any(img_array < threshold, axis=2)
    
    # Find bounding box of non-white content
    rows = np.any(non_white, axis=1)
    cols = np.any(non_white, axis=0)
    
    if not rows.any() or not cols.any():
        return img  # Return original if all white
    
    # Get the bounding box
    row_indices = np.where(rows)[0]
    col_indices = np.where(cols)[0]
    
    top = max(0, row_indices[0] - margin)
    bottom = min(img_array.shape[0], row_indices[-1] + margin)
    left = max(0, col_indices[0] - margin)
    right = min(img_array.shape[1], col_indices[-1] + margin)
    
    # Crop the image
    return img.crop((left, top, right, bottom))

def get_pdf_page_as_base64(page_number: int, quality: int = 85, crop: bool = True) -> str:
    """Convert a PDF page to base64 encoded JPEG image with optional cropping"""
    cache_key = f"{page_number}_{crop}"
    if cache_key in page_cache:
        return page_cache[cache_key]
    
    # Check if pre-converted image exists
    image_path = PAGES_DIR / f"page_{page_number:04d}.png"
    if image_path.exists():
        with open(image_path, "rb") as f:
            img_data = f.read()
            img = Image.open(io.BytesIO(img_data))
            
            # Crop white margins if requested
            if crop:
                img = crop_white_margins(img, threshold=245, margin=2)
            
            buffer = io.BytesIO()
            img.convert('RGB').save(buffer, format='JPEG', quality=quality)
            base64_str = base64.b64encode(buffer.getvalue()).decode('utf-8')
            page_cache[cache_key] = base64_str
            return base64_str
    
    # Convert from PDF on-the-fly
    if not PDF_PATH.exists():
        raise HTTPException(status_code=404, detail="PDF file not found")
    
    doc = fitz.open(str(PDF_PATH))
    if page_number < 1 or page_number > len(doc):
        doc.close()
        raise HTTPException(status_code=404, detail=f"Page {page_number} not found. Valid range: 1-{len(doc)}")
    
    page = doc[page_number - 1]  # 0-indexed
    zoom = 2.0  # Higher quality for cropping
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat)
    
    # Convert to PIL Image
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    
    # Crop white margins if requested
    if crop:
        img = crop_white_margins(img, threshold=245, margin=2)
    
    buffer = io.BytesIO()
    img.save(buffer, format='JPEG', quality=quality)
    base64_str = base64.b64encode(buffer.getvalue()).decode('utf-8')
    
    doc.close()
    
    # Cache the result
    page_cache[cache_key] = base64_str
    return base64_str

# API Routes
@api_router.get("/")
async def root():
    return {"message": "Quran App API", "total_pages": TOTAL_PAGES}

@api_router.get("/info")
async def get_info():
    """Get Quran app information"""
    return {
        "total_pages": TOTAL_PAGES,
        "total_surahs": len(SURAH_INDEX),
        "total_juz": len(JUZ_INDEX)
    }

@api_router.get("/surahs")
async def get_surahs():
    """Get list of all Surahs with page numbers"""
    return SURAH_INDEX

@api_router.get("/juz")
async def get_juz():
    """Get list of all Juz with page numbers"""
    return JUZ_INDEX

@api_router.get("/page/{page_number}")
async def get_page(page_number: int, quality: int = Query(default=80, ge=10, le=100)):
    """Get a single page as base64 encoded image"""
    if page_number < 1 or page_number > TOTAL_PAGES:
        raise HTTPException(status_code=404, detail=f"Page {page_number} not found. Valid range: 1-{TOTAL_PAGES}")
    
    try:
        base64_image = get_pdf_page_as_base64(page_number, quality)
        return {
            "page_number": page_number,
            "total_pages": TOTAL_PAGES,
            "image": f"data:image/jpeg;base64,{base64_image}"
        }
    except Exception as e:
        logger.error(f"Error getting page {page_number}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/pages")
async def get_pages(start: int = Query(default=1, ge=1), count: int = Query(default=2, ge=1, le=10), quality: int = Query(default=75, ge=10, le=100)):
    """Get multiple pages at once for dual-page view"""
    pages = []
    for i in range(count):
        page_num = start + i
        if page_num > TOTAL_PAGES:
            break
        try:
            base64_image = get_pdf_page_as_base64(page_num, quality)
            pages.append({
                "page_number": page_num,
                "image": f"data:image/jpeg;base64,{base64_image}"
            })
        except Exception as e:
            logger.error(f"Error getting page {page_num}: {e}")
    
    return {
        "pages": pages,
        "total_pages": TOTAL_PAGES
    }

# Bookmark endpoints
@api_router.get("/bookmarks", response_model=List[Bookmark])
async def get_bookmarks():
    """Get all bookmarks"""
    bookmarks = await db.bookmarks.find().sort("created_at", -1).to_list(100)
    return [Bookmark(**b) for b in bookmarks]

@api_router.post("/bookmarks", response_model=Bookmark)
async def create_bookmark(bookmark: BookmarkCreate):
    """Create a new bookmark"""
    if bookmark.page < 1 or bookmark.page > TOTAL_PAGES:
        raise HTTPException(status_code=400, detail=f"Invalid page number. Valid range: 1-{TOTAL_PAGES}")
    
    # Check if bookmark for this page already exists
    existing = await db.bookmarks.find_one({"page": bookmark.page})
    if existing:
        raise HTTPException(status_code=400, detail="Bookmark for this page already exists")
    
    bookmark_obj = Bookmark(page=bookmark.page, label=bookmark.label)
    await db.bookmarks.insert_one(bookmark_obj.dict())
    return bookmark_obj

@api_router.delete("/bookmarks/{bookmark_id}")
async def delete_bookmark(bookmark_id: str):
    """Delete a bookmark"""
    result = await db.bookmarks.delete_one({"id": bookmark_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Bookmark not found")
    return {"message": "Bookmark deleted"}

@api_router.delete("/bookmarks/page/{page_number}")
async def delete_bookmark_by_page(page_number: int):
    """Delete a bookmark by page number"""
    result = await db.bookmarks.delete_one({"page": page_number})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Bookmark not found")
    return {"message": "Bookmark deleted"}

# Reading progress endpoints
@api_router.get("/progress")
async def get_progress():
    """Get current reading progress"""
    progress = await db.reading_progress.find_one()
    if not progress:
        # Create default progress
        default_progress = ReadingProgress()
        await db.reading_progress.insert_one(default_progress.dict())
        return default_progress
    return ReadingProgress(**progress)

@api_router.put("/progress")
async def update_progress(current_page: int = Query(..., ge=1, le=TOTAL_PAGES)):
    """Update reading progress"""
    progress = await db.reading_progress.find_one()
    if progress:
        await db.reading_progress.update_one(
            {"id": progress["id"]},
            {"$set": {"current_page": current_page, "updated_at": datetime.utcnow()}}
        )
    else:
        new_progress = ReadingProgress(current_page=current_page)
        await db.reading_progress.insert_one(new_progress.dict())
    
    return {"message": "Progress updated", "current_page": current_page}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
