# Standalone Shopify Product Import Engine (Matrixify-Lite)

A standalone application to import Shopify products and variants from CSV files with **MERGE-only update behavior**, similar to Matrixify.  
The system parses Shopify-style CSV files, groups product and variant rows correctly, and creates or updates data using the Shopify Admin API.

---

## Features

### Backend
- CSV file upload and parsing
- Supports Shopify / Matrixify-style product import format
- Correct grouping of products and variants
- Validation of required fields
- Data normalization (price, quantity, weight)
- MERGE update behavior (updates only fields present in CSV)
- Product identification by ID or Handle
- Variant identification by Variant ID or SKU
- Shopify Admin REST API integration
- Import summary reporting
- Non-blocking error handling
- CORS-enabled API

### Frontend
- React-based import UI
- File upload with CSV preview
- Import trigger and progress feedback
- Import result summary
- Error display
- Clean, modern UI

---

## Tech Stack

- Backend: Python, FastAPI
- Frontend: React, Vite
- API: Shopify Admin REST API
- Styling: CSS

---

## Project Structure

shopify-import-engine/
├── backend/
│ ├── main.py
│ ├── requirements.txt
│ └── .env
├── frontend/
│ ├── src/
│ │ ├── components/
│ │ ├── App.jsx
│ │ ├── main.jsx
│ │ └── styles.css
│ └── package.json
└── README.md

