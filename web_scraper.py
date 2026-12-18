import re

import pandas as pd
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/catalogue/page-{}.html"
MAX_PAGE = 50
CALIFICACIONES = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}


def solicitar_paginas():
    try:
        last_page = int(input("¿Hasta qué página quieres paginar? (1-50): "))
    except ValueError:
        print("Error: ingresa un número entero entre 1 y 50.")
        return None

    if not 1 <= last_page <= MAX_PAGE:
        print("Error: la página debe estar entre 1 y 50.")
        return None

    return last_page


def obtener_libros(url):
    respuesta = requests.get(url, timeout=10)
    respuesta.raise_for_status()
    soup = BeautifulSoup(respuesta.text, "lxml")
    libros = []

    for articulo in soup.select("article.product_pod"):
        titulo = articulo.select_one("h3 a")
        precio = articulo.select_one("p.price_color")
        disponibilidad = articulo.select_one("p.instock.availability")
        calificacion = articulo.select_one("p.star-rating")

        clases_calificacion = (
            calificacion.get("class", []) if calificacion else []
        )
        calificacion_texto = next(
            (
                clase
                for clase in clases_calificacion
                if clase in CALIFICACIONES
            ),
            None,
        )
        titulo_libro = (
            titulo.get("title", titulo.get_text(strip=True)) if titulo else ""
        )
        precio_texto = re.sub(
            r"[^\d.,]",
            "",
            precio.get_text(strip=True) if precio else "",
        )
        precio_libro = float(precio_texto) if precio_texto else None
        disponibilidad_libro = (
            disponibilidad.get_text(strip=True) if disponibilidad else None
        )

        libros.append(
            {
                "titulo": titulo_libro,
                "precio": precio_libro,
                "disponibilidad": disponibilidad_libro,
                "calificacion": CALIFICACIONES.get(calificacion_texto),
            }
        )

    return libros


def obtener_catalogo(last_page):
    libros = []
    for page_number in range(1, last_page + 1):
        url = BASE_URL.format(page_number)
        libros.extend(obtener_libros(url))
    return libros


def guardar_catalogo(libros):
    dataframe_libros = pd.DataFrame(libros)
    dataframe_libros.columns = dataframe_libros.columns.str.capitalize()
    dataframe_libros.to_excel("catalogo_competencia.xlsx", index=False)


def main():
    last_page = solicitar_paginas()
    if last_page is None:
        return

    libros = obtener_catalogo(last_page)
    guardar_catalogo(libros)


if __name__ == "__main__":
    main()
