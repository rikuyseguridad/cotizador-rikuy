"""Lee el catálogo público de todoseguridad.ar y lo guarda en catalogo.json
para el Cotizador RIKUY. Lo ejecuta GitHub Actions una vez por día."""
import json
import re
import sys
import time
from datetime import datetime, timezone, timedelta

import requests
from bs4 import BeautifulSoup

BASE = "https://www.todoseguridad.ar"
SALIDA = "catalogo.json"
MINIMO = 200  # si lee menos productos, algo cambió en la web: no se pisa el catálogo
HEADERS = {
    "User-Agent": "Mozilla/5.0 (cotizador RIKUY; actualizacion diaria)",
    "Accept-Language": "es-AR,es;q=0.9",
}


def precio(texto):
    m = re.search(r"[\d.]+(,\d+)?", texto or "")
    if not m:
        return 0
    return round(float(m.group(0).replace(".", "").replace(",", ".")))


def imagen(tag):
    if tag is None:
        return ""
    srcset = tag.get("data-srcset") or tag.get("srcset") or ""
    candidatos = [p.strip().split(" ")[0] for p in srcset.split(",") if p.strip()]
    url = (candidatos[0] if candidatos else "") or tag.get("data-src") or tag.get("src") or ""
    if url.startswith("//"):
        url = "https:" + url
    return url if url.startswith("https://") else ""


def leer():
    sesion = requests.Session()
    sesion.headers.update(HEADERS)
    vistos, items = set(), []
    for pagina in range(1, 151):
        url = f"{BASE}/productos/" if pagina == 1 else f"{BASE}/productos/page/{pagina}/"
        r = sesion.get(url, timeout=30)
        if r.status_code != 200:
            break
        sopa = BeautifulSoup(r.text, "html.parser")
        nuevos = 0
        for prod in sopa.select(".js-item-product"):
            pid = prod.get("data-product-id")
            if not pid or pid in vistos:
                continue
            vistos.add(pid)
            nuevos += 1
            nombre_tag = prod.select_one(".js-item-name, .item-name")
            nombre = re.sub(r"\s+", " ", nombre_tag.get_text() if nombre_tag else "").strip().replace("|", " ")
            precio_tag = prod.select_one(".js-price-display, .item-price")
            valor = precio(precio_tag.get_text() if precio_tag else "")
            stock = 0 if re.search(r"sin stock", prod.get_text(), re.I) else 1
            if nombre:
                items.append([nombre, valor, stock, imagen(prod.find("img"))])
        print(f"Página {pagina}: {nuevos} productos nuevos")
        if nuevos == 0:
            break
        time.sleep(1)  # pausa para no cargar la web del proveedor
    return items


def limpiar(items):
    vistos, salida = set(), []
    for nombre, valor, stock, img in items:
        if not (1000 <= valor <= 50_000_000):
            continue
        clave = f"{nombre}|{valor}"
        if clave in vistos:
            continue
        vistos.add(clave)
        salida.append([nombre, valor, stock, img])
    return salida


def main():
    crudos = leer()
    items = limpiar(crudos)
    print(f"Leídos {len(crudos)}, quedan {len(items)} después de limpiar")
    if len(items) < MINIMO:
        print("Muy pocos productos: no se actualiza el catálogo.", file=sys.stderr)
        sys.exit(1)
    ahora = datetime.now(timezone(timedelta(hours=-3)))
    datos = {
        "date": ahora.strftime("%Y-%m-%d"),
        "generated": ahora.isoformat(timespec="minutes"),
        "items": items,
    }
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, separators=(",", ":"))
    print(f"Guardado {SALIDA}")


if __name__ == "__main__":
    main()
