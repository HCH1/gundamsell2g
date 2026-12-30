import streamlit as st
from pathlib import Path
import base64
from openpyxl import load_workbook
import re
from urllib.parse import quote

ROOT = Path(__file__).parent
IMG_DIR = ROOT / "images"
HERO = ROOT / "assets" / "hero_banner.jpg"
XLSX = ROOT / "product_catalog.xlsx"

st.set_page_config(page_title="N1 Mecha Works | Custom Model Studio", page_icon="🤖", layout="wide")
st.markdown("""
<style>
.block-container{padding-top:1rem;max-width:1450px}
.service{background:#0b1730;color:white;padding:1.2rem;border-radius:12px;border-bottom:5px solid #f4c400}
.service h3{color:#f4c400}.price{color:#d71920;font-size:1.25rem;font-weight:800}
.section-title{border-left:8px solid #d71920;padding-left:12px;color:#0b2b67}
</style>
""", unsafe_allow_html=True)
st.markdown("# 🔵 N1 MECHA WORKS  |  PLASTIC MODEL STUDIO")
nav = st.columns(5)
for c, label in zip(nav, ["Home / 首页", "Gallery / 作品集", "Shop / 模型販售", "Commission / 代工", "Contact / 联络"]):
    c.markdown("**" + label + "**")
if HERO.exists():
    texture = ROOT / "assets" / "mecha_blue_texture.jpg"
    hero_uri = "data:image/jpeg;base64," + base64.b64encode(HERO.read_bytes()).decode("ascii")
    texture_uri = "data:image/jpeg;base64," + base64.b64encode(texture.read_bytes()).decode("ascii") if texture.exists() else hero_uri
    st.markdown(f"""
    <div style="background:linear-gradient(90deg,rgba(3,13,31,.28),rgba(12,48,92,.12),rgba(3,13,31,.28)),url('{texture_uri}') center/cover;
    padding:18px 3%;display:flex;justify-content:center;align-items:center;border-radius:10px;">
    <img src="{hero_uri}" style="width:100%;max-width:1200px;height:auto;object-fit:contain;display:block;border-radius:8px;box-shadow:0 8px 30px #06132b66;">
    </div>
    """, unsafe_allow_html=True)

products = []
if XLSX.exists():
    wb = load_workbook(XLSX, data_only=True, read_only=True)
    ws = wb["Products"]
    headers = [str(c).strip() if c else "" for c in next(ws.iter_rows(values_only=True))]
    ix = {name: headers.index(name) for name in headers if name}
    for vals in ws.iter_rows(min_row=2, values_only=True):
        if not vals or not any(v is not None for v in vals): continue
        def get(name, default=""):
            j=ix.get(name)
            return vals[j] if j is not None and j<len(vals) and vals[j] is not None else default
        image = IMG_DIR / str(get("Image Filename", str(get("Product ID",""))+".jpg"))
        if not image.exists(): continue
        products.append((str(get("Product ID", image.stem)), str(get("Product Name", image.stem)), str(get("Category","Completed Model")), get("Price (SGD)",""), str(get("Description","")), image))
if not products:
    for image in sorted(IMG_DIR.glob("GD*.jpg")):
        products.append((image.stem,image.stem,"Completed Model","", "Custom build / painted model",image))

gd_products = [p for p in products if not p[0].upper().startswith("SELL")]
sell_products = [p for p in products if p[0].upper().startswith("SELL")]
for image in sorted(IMG_DIR.glob("SELL*.jpg"), key=lambda p: int(re.search(r"\\d+",p.stem).group()) if re.search(r"\\d+",p.stem) else 999999):
    if not any(p[5].name.lower() == image.name.lower() for p in sell_products):
        sell_products.append((image.stem,image.stem,"Unassembled Model Kit","", "Bandai model kit · Unassembled kit for sale",image))

st.markdown('<h2 class="section-title">作品展示 · Featured Works</h2>', unsafe_allow_html=True)
if not gd_products:
    st.info("Add JPG photos to images/ and product rows to product_catalog.xlsx.")
else:
    cols=st.columns(4)
    for i,(pid,name,category,price,desc,image) in enumerate(gd_products):
        with cols[i%4]:
            st.image(str(image), use_container_width=True)
            st.markdown(f"**{pid} · {name}**")
            st.caption(f"{category} | {desc}")
            try: st.markdown(f'<div class="price">S${float(price):,.2f}</div>',unsafe_allow_html=True)
            except: st.markdown('<div class="price">Contact for price / 詢價</div>',unsafe_allow_html=True)

st.markdown('<h2 class="section-title">模型販售 · Model Shop</h2>', unsafe_allow_html=True)
st.markdown("### Available Model Kits · 未組裝模型販售")
st.caption("Brand-new model kits for sale · 全新未組裝模型套件")
if sell_products:
    sell_cols = st.columns(4)
    for i,(pid,name,category,price,desc,image) in enumerate(sell_products):
        with sell_cols[i%4]:
            st.image(str(image), use_container_width=True)
            st.markdown(f"**{pid} · {name}**")
            st.caption(f"{category} | {desc}")
            try: st.markdown(f'<div class="price">S${float(price):,.2f}</div>',unsafe_allow_html=True)
            except: st.markdown('<div class="price">Contact for price / 詢價</div>',unsafe_allow_html=True)
st.markdown('<h2 class="section-title">代工服務 · Commission Service</h2>',unsafe_allow_html=True)
cols=st.columns(3)
for c,title,desc in zip(cols,["BUILD","PAINT","CUSTOMIZE"],["組裝 / Assembly","上色 / Airbrush & Hand Paint","改造 / Detailing & Custom Parts"]):
    with c: st.markdown(f'<div class="service"><h3>{title}</h3><p>{desc}</p></div>',unsafe_allow_html=True)
st.markdown("### 代工詢價 · Request a Quote")
SELLER_EMAIL = "theonee730801@gmail.com"
with st.form("quote_form"):
    name=st.text_input("Name / 姓名")
    email=st.text_input("Email / 電郵")
    model=st.text_input("Model / 模型")
    service=st.selectbox("Service / 服務",["Assembly / 組裝","Painting / 上色","Custom Detailing / 改造","Full Build / 全套代工"])
    details=st.text_area("Project details / 需求說明")
    submitted=st.form_submit_button("Submit Request / 提交詢價")
if submitted:
    subject = f"N1 Mecha Works Quote Request - {model or 'Model Commission'}"
    body = (
        f"Name: {name}\\n"
        f"Customer Email: {email}\\n"
        f"Model: {model}\\n"
        f"Service: {service}\\n"
        f"Project Details: {details}\\n"
    )
    mailto_url = f"mailto:{SELLER_EMAIL}?subject={quote(subject)}&body={quote(body)}"
    st.success(f"Request details prepared. Click below to open an email addressed to {SELLER_EMAIL}.")
    st.link_button("Open Email Draft / 開啟郵件草稿", mailto_url)
    st.caption("Your email app will open with the seller address and request details filled in. Please review and send it there; this form does not send email automatically.")
st.markdown("---")
st.markdown("**N1 MECHA WORKS** · PLASTIC MODEL STUDIO")
