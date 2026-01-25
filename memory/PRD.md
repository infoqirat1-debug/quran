# Quran App - Product Requirements Document

## Overview
A mobile-first Quran reading application with dual-page landscape view, featuring a 13-line color-coded tajweed Quran PDF.

## Core Features

### 1. Dual Page View (Landscape)
- Full landscape orientation lock
- Two pages displayed side-by-side like an open book
- Right-to-left reading (Arabic style)
- 850 pages total

### 2. Color-Coded Tajweed
- Pages from the 13-line Quran PDF with tajweed rules
- Color coding indicates different recitation rules:
  - IKHFA (light nasal sound)
  - GHUNNA (nasal sound from nose)
  - IKHFA MEEM SAAKIN
  - IDGHAAM
  - QALQALA
  - QALB
  - IDGHAAM MEEM SAAKIN

### 3. Navigation Features
- **Surah Navigation**: Jump to any of 114 Surahs
  - Arabic name
  - English transliteration
  - Number of verses
  - Starting page
  - Juz number
  
- **Juz Navigation**: Jump to any of 30 Juz
  - Arabic name
  - English transliteration
  - Starting page

- **Page Navigation**: 
  - Next/Previous page buttons
  - Current page indicator

### 4. Bookmarks
- Add/remove bookmarks on current page
- View all bookmarks
- Quick navigation to bookmarked pages
- Delete bookmarks

### 5. Reading Progress
- Auto-save last read page
- Resume reading from last position

## Technical Architecture

### Backend (FastAPI + MongoDB)
- **Endpoints**:
  - `GET /api/info` - App information
  - `GET /api/surahs` - List of all Surahs
  - `GET /api/juz` - List of all Juz
  - `GET /api/page/{page_number}` - Single page as base64 image
  - `GET /api/pages` - Multiple pages for dual view
  - `GET /api/bookmarks` - User bookmarks
  - `POST /api/bookmarks` - Create bookmark
  - `DELETE /api/bookmarks/{id}` - Delete bookmark
  - `GET /api/progress` - Reading progress
  - `PUT /api/progress` - Update reading progress

### Frontend (Expo React Native)
- Screen orientation locked to landscape
- AsyncStorage for local progress
- Image-based page rendering
- Modal navigation system
- Touch-to-show/hide controls

## File Structure
```
/app
├── backend/
│   └── server.py          # FastAPI backend with PDF conversion
├── frontend/
│   └── app/
│       ├── _layout.tsx    # Root layout with landscape lock
│       └── index.tsx      # Main Quran reader screen
└── quran_assets/
    └── quran_13line.pdf   # Source PDF (850 pages)
```

## Offline Support
- PDF pages are served from backend
- Bookmarks stored in MongoDB
- Progress saved locally via AsyncStorage

## UI/UX Design
- Dark theme background (#1a1a1a)
- Gold accent color (#D4AF37) for Islamic aesthetic
- Green accents (#1a5f3c) for Surah numbers
- Clean, minimal controls that auto-hide
- Tap to show/hide navigation controls
