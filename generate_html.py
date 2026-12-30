from pathlib import Path
import re, html
from openpyxl import load_workbook

ROOT = Path(__file__).parent
IMG_DIR = ROOT / "images"
HERO = ROOT / "assets" / "hero_banner.jpg"
OUT = ROOT / "index.html"
XLSX = ROOT / "product_catalog.xlsx"

def image_path(path):
    # Keep HTML lightweight; images are served as adjacent project files.
    return path.relative_to(ROOT).as_posix()

def read_products():
    rows = []
    if XLSX.exists():
        wb = load_workbook(XLSX, data_only=True, read_only=True)
        ws = wb["Products"]
        headers = [str(c).strip() if c is not None else "" for c in next(ws.iter_rows(values_only=True))]
        idx = {name: headers.index(name) for name in headers if name}
        for vals in ws.iter_rows(min_row=2, values_only=True):
            if not vals or not any(v is not None for v in vals):
                continue
            def get(name, default=""):
                j = idx.get(name)
                return vals[j] if j is not None and j < len(vals) and vals[j] is not None else default
            pid = str(get("Product ID", "")).strip()
            image_name = str(get("Image Filename", "")).strip()
            if not image_name and pid:
                image_name = pid + ".jpg"
            img = IMG_DIR / image_name
            if not img.exists() and pid:
                img = IMG_DIR / (pid + ".jpg")
            if not img.exists():
                continue
            price = get("Price (SGD)", "")
            try:
                price = float(price)
                price_text = f"S${price:,.2f}"
            except (TypeError, ValueError):
                price_text = html.escape(str(price)) if price else "Contact for price"
            rows.append({
                "id": pid or img.stem,
                "name": str(get("Product Name", pid or img.stem)),
                "category": str(get("Category", "Completed Model")),
                "grade": str(get("Grade", "")),
                "price": price_text,
                "description": str(get("Description", "Custom build / painted model")),
                "image": img
            })
    # If catalog has no valid rows, list images so a photo-only update still works.
    if not rows:
        for img in sorted(IMG_DIR.glob("GD*.jpg")):
            rows.append({"id":img.stem,"name":img.stem,"category":"Completed Model","grade":"","price":"Contact for price","description":"Custom build / painted model","image":img})
    return rows

products = read_products()
# Split completed/display builds from for-sale unassembled kits by product ID prefix.
gd_products = [p for p in products if not str(p["id"]).upper().startswith("SELL")]
sell_products = [p for p in products if str(p["id"]).upper().startswith("SELL")]
# Automatically discover newly added SELL###.jpg photos even if a catalog row has not been added yet.
catalog_sell_names = {p["image"].name.lower() for p in sell_products}
for img in sorted(IMG_DIR.glob("SELL*.jpg"), key=lambda p: int(re.search(r"\\d+", p.stem).group()) if re.search(r"\\d+", p.stem) else 999999):
    if img.name.lower() not in catalog_sell_names:
        sell_products.append({"id":img.stem,"name":img.stem,"category":"Unassembled Model Kit","grade":"","price":"Contact for price","description":"Bandai model kit · Unassembled kit for sale","image":img})
def make_cards(items):
    cards = []
    for p in items:
        cards.append(
            '<article class="product"><img src="' + html.escape(image_path(p["image"])) + '" alt="' + html.escape(p["name"]) + '">'
            '<div class="pid">' + html.escape(p["id"]) + '</div><h3>' + html.escape(p["name"]) + '</h3>'
            '<p class="meta">' + html.escape(p["category"]) + (' · ' + html.escape(p["grade"]) if p["grade"] else '') + '</p>'
            '<p>' + html.escape(p["description"]) + '</p><b class="price">' + p["price"] + '</b></article>'
        )
    return "\n".join(cards)
cards_html = make_cards(gd_products)
sell_cards_html = make_cards(sell_products)
hero_uri = image_path(HERO) if HERO.exists() else ""
TEXTURE = ROOT / "assets" / "mecha_blue_texture.jpg"
texture_uri = image_path(TEXTURE) if TEXTURE.exists() else hero_uri
template = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>N1 Mecha Works | Custom Model Studio</title><style>
*{box-sizing:border-box}body{margin:0;font-family:Arial,"Noto Sans",sans-serif;background:#f4f5f8;color:#111}
header{background:#07152d;color:white;padding:18px 5%;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap}
.logo{font-size:26px;font-weight:900;font-style:italic}.logo span{color:#e31b23}nav a{color:white;text-decoration:none;margin:0 12px;font-weight:bold}
.hero{background:linear-gradient(90deg,#07152d 0%,#102f5a 22%,#214b7d 50%,#102f5a 78%,#07152d 100%);padding:18px 4%;display:flex;justify-content:center;align-items:center;position:relative;overflow:hidden}.hero img{width:100%;max-width:1200px;position:relative;z-index:1;display:block;max-height:430px;object-fit:contain;object-position:center;background:transparent;border-radius:8px;box-shadow:0 8px 32px #06132b66}.wrap{max-width:1300px;margin:auto;padding:28px 22px}
h2{color:#0b2b67;border-left:8px solid #d71920;padding-left:12px}.tiles{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.tile{background:#0b1730;color:white;padding:24px;border-radius:10px;border-bottom:5px solid #f4c400}.tile h3{color:#f4c400}.shop-subtitle{margin-top:28px;color:#0b2b67;font-size:1.35rem}
.products{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}.product{background:white;border:1px solid #ddd;border-radius:10px;padding:12px;box-shadow:0 3px 10px #0001}
.product img{width:100%;height:260px;object-fit:contain;object-position:center;background:#f4f5f8;border-radius:6px;cursor:zoom-in;transition:transform .18s}.product img:hover{transform:scale(1.025)}.lightbox{display:none;position:fixed;inset:0;background:rgba(3,10,25,.92);z-index:9999;align-items:center;justify-content:center;padding:24px;cursor:zoom-out}.lightbox.open{display:flex}.lightbox img{max-width:96vw;max-height:92vh;object-fit:contain;box-shadow:0 0 35px #0008}.lightbox .close{position:absolute;top:16px;right:24px;color:white;font-size:36px;font-weight:bold;cursor:pointer}.product b{color:#d71920}.pid{font-size:12px;color:#d71920;font-weight:bold}.meta{color:#555;font-size:13px}
.steps{display:flex;gap:12px;flex-wrap:wrap}.steps div{flex:1;min-width:160px;background:#e7ebf2;padding:18px;border-radius:8px}
footer{background:#07152d;color:white;text-align:center;padding:20px}
@media(max-width:800px){.tiles{grid-template-columns:1fr}.products{grid-template-columns:repeat(2,1fr)}nav a{display:inline-block;margin:8px}}
@media(max-width:480px){.products{grid-template-columns:1fr}}
</style></head><body>
<header><div class="logo">N<span>1</span> MECHA WORKS <small>PLASTIC MODEL STUDIO</small></div>
<nav><a href="#home">Home</a><a href="#gallery">Gallery / 作品集</a><a href="#shop">Shop / 販售</a><a href="#commission">Commission / 代工</a><a href="#contact">Contact</a></nav></header>
<section class="hero" id="home"><img src="__HERO__" alt="Custom Mecha Works red blue yellow homepage banner"></section>
<div class="wrap"><h2>作品展示 · Featured Works</h2><p>BUILD · PAINT · DETAIL　|　理想の機体を、作品に。</p><div class="tiles">
<div class="tile"><h3>GALLERY / 作品集</h3><p>Custom painted models, detailing and showcase builds.</p><p>塗装作品・改造・ディテールアップ</p></div>
<div class="tile"><h3>SHOP / 模型販售</h3><p>Model kits, completed models and custom creations.</p><p>模型・完成品・限定カスタム作品</p></div>
<div class="tile"><h3>COMMISSION / 代工服務</h3><p>Assembly, painting, detailing and custom builds.</p><p>組立・塗装・カスタム制作</p></div></div>
<section id="gallery"><h2>作品 Gallery · Product Collection</h2><div class="products">__CARDS__</div></section>
<section id="shop"><h2>Model Shop · 模型販售</h2><h3 class="shop-subtitle">Available Model Kits · 未組裝模型販售</h3><p>Brand-new model kits for sale · 全新未組裝模型套件</p><div class="products">__SELL_CARDS__</div></section>
<section id="commission"><h2>Commission Flow · 代工流程</h2><div class="steps"><div><b>01 需求諮詢</b><p>Tell us your idea</p></div><div><b>02 報價確認</b><p>Quotation</p></div><div><b>03 組立與塗裝</b><p>Build & Paint</p></div><div><b>04 完成交付</b><p>Delivery</p></div></div></section></div>
<footer>BUILT BY HAND · MADE FOR YOUR COLLECTION　|　N1 MECHA WORKS</footer><div class="lightbox" id="imageLightbox" onclick="closeLightbox()"><span class="close">&times;</span><img id="lightboxImage" src="" alt="Full size product photo" onclick="event.stopPropagation()"></div><script>function openLightbox(src){document.getElementById("lightboxImage").src=src;document.getElementById("imageLightbox").classList.add("open")}function closeLightbox(){document.getElementById("imageLightbox").classList.remove("open")}document.querySelectorAll(".product img").forEach(function(img){img.addEventListener("click",function(){openLightbox(this.src)})});document.addEventListener("keydown",function(e){if(e.key==="Escape")closeLightbox()});</script></body></html>"""
OUT.write_text(template.replace("__HERO__", hero_uri).replace("__TEXTURE__", texture_uri).replace("__CARDS__", cards_html).replace("__SELL_CARDS__", sell_cards_html), encoding="utf-8")
print(f"HTML refreshed: {len(products)} product cards from Excel/images.")
