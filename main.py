from pathlib import Path
from datetime import datetime
import csv
import webbrowser

from jinja2 import Environment, FileSystemLoader
from playwright.sync_api import sync_playwright


def read_csv(path: Path):
    items = []
    with path.open("r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            price = float(str(row["price"]).replace(",", "."))
            qty = int(row["qty"])
            items.append({
                "product": row["product"],
                "price": price,
                "qty": qty,
                "amount": price * qty
            })
    return items


def render_html(template_path: Path, items):
    env = Environment(loader=FileSystemLoader(template_path.parent))
    template = env.get_template(template_path.name)

    return template.render(
        rows=items,
        total=sum(i["amount"] for i in items),
        date=datetime.now().strftime("%d.%m.%Y %H:%M")
    )


def html_to_pdf(html_str: str, out_path: Path):
    out_path.parent.mkdir(exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content(html_str, wait_until="load")
        page.pdf(path=str(out_path), format="A4", print_background=True)
        browser.close()


def main():
    base = Path(__file__).parent

    items = read_csv(base / "data.csv")
    html = render_html(base / "template.html", items)

    out = base / "output" / "result.pdf"
    html_to_pdf(html, out)

    webbrowser.open(out.resolve().as_uri())


if __name__ == "__main__":
    main()
