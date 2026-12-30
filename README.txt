N1 MECHA WORKS — gundamsell2a (Excel + JPG workflow)

Fixes:
- Previous generator only accepted filenames matching GD001.jpg etc. Your uploaded names like "GD (1).png" did not match, so it generated zero cards and made the HTML gallery appear empty.
- The new workflow uses product_catalog.xlsx and the Image Filename column, and has a fallback that lists GD*.jpg photos if Excel rows are missing.

Update workflow:
1. Add or replace JPG photos inside images/.
2. Use IDs like GD001, GD002, GD003. Photo filename should match ID, e.g. GD001.jpg.
3. Open product_catalog.xlsx -> Products sheet; edit Product Name, Category, Grade, Price (SGD), Description and Image Filename.
4. Save and close Excel.
5. Double-click update_website.bat.
6. It rebuilds index.html with current Excel data and JPG photos embedded, so it is a portable standalone preview.
7. Open index.html in browser.

Excel columns:
Product ID | Product Name | Category | Grade | Price (SGD) | Description | Image Filename | Status
Keep Image Filename exact (e.g. GD001.jpg). Price is numeric SGD.
Supported product image format in this package: JPG/JPEG.
All product images and homepage hero image in this ZIP are JPG.
Streamlit deployment entry point: app.py
If openpyxl missing: py -3 -m pip install openpyxl


gundamsell2e updates:
- Hero banner side area uses a custom blue mecha armor/panel texture background instead of flat blue/white gradient. Banner stays centered and keeps original aspect ratio.
- Added SELL001.jpg (photo of the unassembled Bandai RG Evangelion Test Type-01 model kit) to images/ and the Products sheet in product_catalog.xlsx.
- SELL###.jpg images are automatically detected and displayed in a dedicated "Available Model Kits · 未組裝模型販售" section under Model Shop, below the Completed Models / Model Kits / Custom Builds tiles.
- To add more kit-for-sale photos: save as SELL002.jpg, SELL003.jpg, etc. into images/, add/edit a row in product_catalog.xlsx for custom product info (optional; without a row, a default card is generated), then run update_website.bat.
- HTML embeds all images, so index.html is a standalone preview.

2f UI fixes: card HTML separators corrected; redundant Model Shop tiles removed; hero side background changed to smooth blue gradient.


STREAMLIT CLOUD DEPLOYMENT FIX
------------------------------
This package includes requirements.txt in the same folder as app.py.
It declares:
  - streamlit
  - openpyxl

The previous deployment failed because app.py imports openpyxl, but the
cloud environment did not have that package installed.

When deploying, upload/commit the complete project folder contents to GitHub,
make sure app.py and requirements.txt are in the repository root (or both in
the same app subfolder), then reboot the Streamlit app so Cloud installs the
declared packages. Keep only one dependency manifest in the repository.


V2H SPEED / DEPLOYMENT NOTES
----------------------------
- index.html is now generated with relative image references (images/GD001.jpg,
  assets/hero_banner.jpg) rather than embedding every JPG as base64. This makes
  the generated HTML dramatically smaller and reduces duplicate image data in Git.
- Keep requirements.txt unchanged when only updating product photos or Excel.
  Streamlit Community Cloud can apply ordinary code/content commits without a
  full dependency rebuild; changing requirements triggers dependency resolution.
- Streamlit Community Cloud may hibernate inactive apps (roughly after 12 hours),
  so a first visit after inactivity can still take longer as the app wakes up.
- Product updates: add/replace JPGs in images/, edit product_catalog.xlsx,
  run update_website.bat, then commit/push the project to GitHub. The HTML and
  images are separate files and index.html stays lightweight.
- Quote form: Submit Request creates a prefilled mailto email draft to
  theonee730801@gmail.com. It opens the visitor's configured email app; user
  must review and send. It does not send mail silently from Streamlit.
