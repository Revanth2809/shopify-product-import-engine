from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import csv
import io
import os
import requests

# --------------------------------------------------
# Load environment variables
# --------------------------------------------------

load_dotenv()

SHOPIFY_STORE = os.getenv("SHOPIFY_STORE")
SHOPIFY_TOKEN = os.getenv("SHOPIFY_TOKEN")

HEADERS = {
    "X-Shopify-Access-Token": SHOPIFY_TOKEN,
    "Content-Type": "application/json"
}

# --------------------------------------------------
# FastAPI app
# --------------------------------------------------

app = FastAPI(title="Standalone Shopify Product Import Engine")

# ✅ CORS FIX (CRITICAL FOR FRONTEND)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------------------------------------
# Helper functions
# --------------------------------------------------

def clean_string(value):
    if value is None:
        return None
    value = value.strip()
    return value if value != "" else None


def to_float(value):
    try:
        return float(value) if value not in ("", None) else None
    except ValueError:
        return None


def to_int(value):
    try:
        return int(value) if value not in ("", None) else None
    except ValueError:
        return None


# --------------------------------------------------
# Shopify helpers
# --------------------------------------------------

def get_product_by_handle(handle):
    url = f"https://{SHOPIFY_STORE}/admin/api/2023-10/products.json?handle={handle}"
    res = requests.get(url, headers=HEADERS)
    products = res.json().get("products", [])
    return products[0] if products else None


def create_product(payload):
    url = f"https://{SHOPIFY_STORE}/admin/api/2023-10/products.json"
    res = requests.post(url, headers=HEADERS, json={"product": payload})
    return res.json().get("product")


def update_product(product_id, payload):
    url = f"https://{SHOPIFY_STORE}/admin/api/2023-10/products/{product_id}.json"
    res = requests.put(
        url,
        headers=HEADERS,
        json={"product": {"id": product_id, **payload}}
    )
    return res.json().get("product")


def find_variant_by_sku(product, sku):
    for variant in product.get("variants", []):
        if variant.get("sku") == sku:
            return variant
    return None


def update_variant(variant_id, payload):
    url = f"https://{SHOPIFY_STORE}/admin/api/2023-10/variants/{variant_id}.json"
    res = requests.put(url, headers=HEADERS, json={"variant": payload})
    return res.json().get("variant")


def create_variant(product_id, payload):
    url = f"https://{SHOPIFY_STORE}/admin/api/2023-10/products/{product_id}/variants.json"
    res = requests.post(url, headers=HEADERS, json={"variant": payload})
    return res.json().get("variant")


# --------------------------------------------------
# Health check
# --------------------------------------------------

@app.get("/")
def health_check():
    return {"status": "ok"}


# --------------------------------------------------
# Import endpoint
# --------------------------------------------------

@app.post("/import/products")
async def import_products(file: UploadFile = File(...)):
    contents = await file.read()
    text = contents.decode("utf-8")

    reader = csv.DictReader(io.StringIO(text))
    rows = list(reader)

    products = {}
    errors = []

    # -----------------------------
    # Parse & group products
    # -----------------------------

    for index, row in enumerate(rows, start=1):
        product_key = (
            clean_string(row.get("ID"))
            or clean_string(row.get("Handle"))
            or clean_string(row.get("Title"))
        )

        if not product_key:
            errors.append(f"Row {index}: Missing product identifier")
            continue

        if product_key not in products:
            products[product_key] = {
                "product": {
                    "id": clean_string(row.get("ID")),
                    "handle": clean_string(row.get("Handle")),
                    "title": clean_string(row.get("Title")),
                    "body_html": clean_string(row.get("Body (HTML)")),
                    "vendor": clean_string(row.get("Vendor")),
                    "product_type": clean_string(row.get("Product Type")),
                    "tags": clean_string(row.get("Tags")),
                },
                "variants": []
            }

        sku = clean_string(row.get("Variant SKU"))
        if not sku:
            errors.append(f"Row {index}: Missing Variant SKU")
            continue

        variant = {
            "variant_id": clean_string(row.get("Variant ID")),
            "sku": sku,
            "price": to_float(row.get("Variant Price")),
            "compare_at_price": to_float(row.get("Variant Compare At Price")),
            "inventory_qty": to_int(row.get("Variant Inventory Qty")),
            "weight": to_float(row.get("Variant Weight")),
            "option1": clean_string(row.get("Option1 Value")),
            "option2": clean_string(row.get("Option2 Value")),
            "option3": clean_string(row.get("Option3 Value")),
        }

        products[product_key]["variants"].append(variant)

    # -----------------------------
    # Shopify MERGE logic
    # -----------------------------

    summary = {
        "products_created": 0,
        "products_updated": 0,
        "variants_created": 0,
        "variants_updated": 0,
    }

    for data in products.values():
        product_data = data["product"]
        variants = data["variants"]

        existing_product = None
        if product_data.get("handle"):
            existing_product = get_product_by_handle(product_data["handle"])

        product_payload = {
            k: v for k, v in product_data.items()
            if v is not None and k != "id"
        }

        if existing_product:
            shopify_product = update_product(existing_product["id"], product_payload)
            summary["products_updated"] += 1
        else:
            shopify_product = create_product(product_payload)
            summary["products_created"] += 1

        # -------------------------
        # Variant MERGE
        # -------------------------

        for variant in variants:
            variant_payload = {
                k: v for k, v in variant.items()
                if v is not None and k != "variant_id"
            }

            existing_variant = None
            if variant.get("variant_id"):
                existing_variant = {"id": variant["variant_id"]}
            else:
                existing_variant = find_variant_by_sku(
                    shopify_product, variant["sku"]
                )

            if existing_variant:
                update_variant(existing_variant["id"], variant_payload)
                summary["variants_updated"] += 1
            else:
                create_variant(shopify_product["id"], variant_payload)
                summary["variants_created"] += 1

    return {
        "total_rows": len(rows),
        "summary": summary,
        "errors": errors,
    }
