from pathlib import Path
from PIL import Image, ImageDraw

qa = Path(__file__).parent
for document in sorted(qa.glob("final_*")):
    if not document.is_dir():
        continue
    pages = sorted(document.glob("page-*.png"), key=lambda page: int(page.stem.split("-")[1]))
    print(document.name, len(pages))
    for offset in range(0, len(pages), 6):
        group = pages[offset:offset+6]
        contact = Image.new("RGB", (1270, ((len(group)+2)//3)*606), "#dce1e6")
        ink = ImageDraw.Draw(contact)
        for i, page in enumerate(group):
            with Image.open(page) as original:
                tile = original.convert("RGB")
            tile.thumbnail((405, 567))
            x, y = (i%3)*423+8, (i//3)*606+24
            ink.text((x, y-18), document.name[6:] + "  " + page.stem, fill="#152633")
            contact.paste(tile, (x, y))
        contact.save(qa / f"{document.name}[{offset+1}-{offset+len(group)}].png")
