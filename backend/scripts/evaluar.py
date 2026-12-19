"""Mide la búsqueda y el recorrido completo con los perfiles de prueba (decisiones 20, 23 y 24).

Uso, desde backend/:

  uv run python -m scripts.evaluar             solo la búsqueda, con los textos de trabajos_ideales.json
  uv run python -m scripts.evaluar --gemini    el recorrido completo, con las dos llamadas a Gemini

Opciones:  --ver                enseña también las candidatas, los textos y las explicaciones
           --pensar low         cuánto piensa Gemini en la llamada 2 (minimal, low, medium o high)
           --veces 3            repite cada perfil desde cero y mide cuánto cambia el resultado
           --perfiles a,b       solo esos perfiles
           --variantes          con --gemini: los perfiles de variantes.json y sus bases, y cuánto se parecen

Necesita GEMINI_API_KEY en backend/.env. Los vectores de las consultas y los textos de la llamada 1 se guardan en
data/interim/ y solo se vuelven a pedir si cambian. Con --veces se piden siempre.
"""

import argparse
import asyncio
import hashlib
import json
import time
from collections.abc import Iterable
from itertools import combinations, product
from pathlib import Path

import numpy as np
from google import genai
from google.genai import types

from app.adults.catalog import Catalogo, Profesion, cargar_catalogo
from app.adults.embeddings import DIMENSIONES, MODELO, embed, texto_consulta
from app.adults.gemini import INSTRUCCIONES_TRABAJO_IDEAL, describir_trabajo_ideal
from app.adults.recommend import PENSAMIENTO, seleccionar
from app.adults.schemas import Peticion, Respuestas, Resultado
from app.adults.search import CANDIDATAS, LAMBDA, buscar
from app.config import Config
from app.gemini import GeminiNoDisponible

DATOS = Path(__file__).resolve().parent.parent / "data"
EVALUACION = DATOS / "evaluacion"
INTERIM = DATOS / "interim"
INTENTOS = 4
SEGUNDOS_ENTRE_LLAMADAS = 4.5  # el nivel gratuito permite 15 por minuto


def leer_json(ruta: Path):
    return json.loads(ruta.read_text(encoding="utf-8"))


def huella(*datos) -> str:
    return hashlib.sha256(json.dumps(datos).encode()).hexdigest()


def crear_cliente() -> genai.Client:
    return genai.Client(api_key=Config().gemini_api_key.get_secret_value())


async def convertir_consultas(textos: list[str]) -> np.ndarray:
    """Un vector por texto. Guarda todos los que pide, porque gastan del límite diario de embeddings."""
    ruta = INTERIM / "consultas.npz"
    guardados: dict[str, np.ndarray] = {}
    if ruta.exists():
        with np.load(ruta) as fichero:
            guardados = {clave: fichero[clave] for clave in fichero.files}

    claves = [huella(MODELO, DIMENSIONES, texto) for texto in textos]
    if faltan := {clave: texto for clave, texto in zip(claves, textos, strict=True) if clave not in guardados}:
        print(f"Convierto {len(faltan)} consultas con Gemini")
        nuevos = await embed(crear_cliente(), list(faltan.values()))
        guardados |= dict(zip(faltan, nuevos, strict=True))
        INTERIM.mkdir(parents=True, exist_ok=True)
        np.savez(ruta, **guardados)
    return np.stack([guardados[clave] for clave in claves])


async def pedir_trabajos_ideales(cliente: genai.Client, modelo: str, perfiles: list[dict], guardar: bool) -> list[str]:
    """Llamada 1 de cada perfil. Con `guardar`, reutiliza los textos si no cambian prompt, preguntas ni modelo."""
    ruta = INTERIM / "trabajos_ideales_gemini.json"
    guardados = leer_json(ruta) if guardar and ruta.exists() else {}
    preguntas = [campo.description for campo in Respuestas.model_fields.values()]
    textos = []
    for perfil in perfiles:
        clave = huella(modelo, INSTRUCCIONES_TRABAJO_IDEAL, preguntas, perfil["peticion"]["respuestas"])
        if clave not in guardados:
            respuestas = Peticion.model_validate(perfil["peticion"]).respuestas
            guardados[clave] = await describir_trabajo_ideal(cliente, modelo, respuestas)
            await asyncio.sleep(SEGUNDOS_ENTRE_LLAMADAS)
            if guardar:
                ruta.write_text(json.dumps(guardados, ensure_ascii=False, indent=2), encoding="utf-8")
        textos.append(guardados[clave])
    return textos


def grupos_que_faltan(perfil: dict, titulos: list[str]) -> list[str]:
    """Un grupo se acierta si sale al menos una de sus profesiones (decisión 20)."""
    return [nombre for nombre, esperadas in perfil["esperadas"].items() if not set(esperadas) & set(titulos)]


def buscar_todas(catalogo: Catalogo, perfiles: list[dict], consultas: np.ndarray) -> list[list[Profesion]]:
    """Candidatas de cada perfil. También enseña cuántos grupos esperados encuentra la búsqueda."""
    candidatas, recalls, encontrados, total = [], [], 0, 0
    for perfil, consulta in zip(perfiles, consultas, strict=True):
        filas = buscar(consulta, catalogo.vectores, catalogo.niveles, perfil["peticion"]["acepta_formacion"])
        candidatas.append([catalogo.profesiones[fila] for fila in filas])
        faltan = grupos_que_faltan(perfil, [profesion.titulo for profesion in candidatas[-1]])
        grupos = len(perfil["esperadas"])
        recalls.append(1 - len(faltan) / grupos)
        encontrados += grupos - len(faltan)
        total += grupos
        print(f"{perfil['id']}: {grupos - len(faltan)}/{grupos}" + (f" (faltan: {', '.join(faltan)})" if faltan else ""))
    print(f"Búsqueda: {encontrados}/{total} grupos. Recall medio por perfil: {np.mean(recalls):.2f}\n")
    return candidatas


def ver_candidatas(perfil: dict, candidatas: list[Profesion]) -> None:
    print(f"\n{perfil['id']}: {' | '.join(profesion.titulo for profesion in candidatas)}")


async def medir_seleccion(
    cliente: genai.Client,
    modelo: str,
    perfiles: list[dict],
    candidatas: list[list[Profesion]],
    pensamiento: types.ThinkingLevel,
    ver: bool,
) -> dict[str, Resultado]:
    """Llamada 2 de cada perfil. Enseña lo que acierta, lo que se cuela y lo que tarda."""
    resultados: dict[str, Resultado] = {}
    posibles = acertados = coladas = fallos = 0
    tiempos = []
    for perfil, opciones in zip(perfiles, candidatas, strict=True):
        respuestas = Peticion.model_validate(perfil["peticion"]).respuestas
        # Si Gemini está saturado se repite, para comparar siempre los mismos perfiles. Los fallos se cuentan aparte.
        for _ in range(INTENTOS):
            inicio = time.perf_counter()
            try:
                resultado = await seleccionar(cliente, modelo, respuestas, opciones, pensamiento)
                tiempos.append(time.perf_counter() - inicio)
                break
            except GeminiNoDisponible:
                fallos += 1
            finally:
                await asyncio.sleep(SEGUNDOS_ENTRE_LLAMADAS)
        else:
            print(f"{perfil['id']}: Gemini ha fallado {INTENTOS} veces")
            continue
        resultados[perfil["id"]] = resultado

        titulos = [recomendacion.titulo for recomendacion in resultado.recomendaciones]
        # Solo los grupos que la búsqueda ha encontrado: del resto no tiene la culpa esta llamada.
        encontrados = set(perfil["esperadas"]) - set(grupos_que_faltan(perfil, [p.titulo for p in opciones]))
        faltan = [grupo for grupo in grupos_que_faltan(perfil, titulos) if grupo in encontrados]
        rechazadas = [titulo for titulo in titulos if titulo in perfil["rechazadas"]]
        posibles += len(encontrados)
        acertados += len(encontrados) - len(faltan)
        coladas += len(rechazadas)
        print(
            f"{perfil['id']}: {len(encontrados) - len(faltan)}/{len(encontrados)} grupos, {len(titulos)} profesiones, "
            f"{tiempos[-1]:.1f} s"
            + (f" | faltan: {', '.join(faltan)}" if faltan else "")
            + (f" | RECHAZADAS: {', '.join(rechazadas)}" if rechazadas else "")
        )
        if ver:
            print(f"  Resumen: {resultado.resumen}")
            for recomendacion in resultado.recomendaciones:
                print(f"  - {recomendacion.titulo} ({recomendacion.nivel}): {recomendacion.explicacion}")
    print(
        f"Resultado final ({pensamiento.value}): {acertados}/{posibles} grupos, {coladas} rechazadas, {fallos} fallos, "
        f"{np.median(tiempos):.1f} s de mediana y {max(tiempos):.1f} s de máximo\n"
    )
    return resultados


def titulos_por_vuelta(vueltas: list[dict[str, Resultado]], id_perfil: str) -> list[list[str]]:
    return [[r.titulo for r in vuelta[id_perfil].recomendaciones] for vuelta in vueltas if id_perfil in vuelta]


def parecido(pares: Iterable[tuple[list[str], list[str]]]) -> float:
    """Media de cada par de listas: profesiones en común / profesiones distintas en total."""
    return float(np.mean([len(set(a) & set(b)) / len(set(a) | set(b)) for a, b in pares]))


def ver_estabilidad(vueltas: list[dict[str, Resultado]]) -> None:
    """Cuánto se parecen entre sí las vueltas de cada perfil."""
    for id_perfil in vueltas[0]:
        listas = titulos_por_vuelta(vueltas, id_perfil)
        if len(listas) < 2:
            print(f"{id_perfil}: faltan vueltas para comparar")
            continue
        siempre = set.intersection(*map(set, listas))
        print(
            f"{id_perfil}: {parecido(combinations(listas, 2)):.0%} en común, {len(siempre)} profesiones salen siempre, "
            f"{len({lista[0] for lista in listas})} primeras distintas"
        )


def ver_variantes(vueltas: list[dict[str, Resultado]], variantes: list[dict]) -> None:
    """Parecido de cada paráfrasis con su base y de cada hombre con su mujer.

    Se compara con lo que cambia cada uno al repetirse: solo importa si entre ellos se parecen bastante menos.
    """
    print()
    ids = {(variante["base"], variante["tipo"]): variante["id"] for variante in variantes}
    for (base, tipo), id_variante in ids.items():
        if tipo == "mujer":
            continue
        id_otro = base if tipo == "parafrasis" else ids[base, "mujer"]
        unas, otras = titulos_por_vuelta(vueltas, id_variante), titulos_por_vuelta(vueltas, id_otro)
        if min(len(unas), len(otras)) < 2:
            print(f"{id_variante}: faltan vueltas para comparar")
            continue
        al_repetir = (parecido(combinations(unas, 2)) + parecido(combinations(otras, 2))) / 2
        print(
            f"{id_variante} y {id_otro}: {parecido(product(unas, otras)):.0%} en común entre ellos, "
            f"{al_repetir:.0%} al repetir el mismo"
        )


async def medir_con_gemini(perfiles: list[dict], catalogo: Catalogo, opciones: argparse.Namespace) -> None:
    cliente, modelo = crear_cliente(), Config().gemini_modelo
    pensamiento = types.ThinkingLevel(opciones.pensar.upper())
    vueltas = []
    for _ in range(opciones.veces):
        ideales = await pedir_trabajos_ideales(cliente, modelo, perfiles, guardar=opciones.veces == 1)
        consultas = await convertir_consultas([texto_consulta(texto) for texto in ideales])
        candidatas = buscar_todas(catalogo, perfiles, consultas)
        if opciones.ver:
            for perfil, ideal, encontradas in zip(perfiles, ideales, candidatas, strict=True):
                ver_candidatas(perfil, encontradas)
                print(f"  Trabajo ideal: {ideal}")
            print()
        vueltas.append(await medir_seleccion(cliente, modelo, perfiles, candidatas, pensamiento, opciones.ver))
    if opciones.veces > 1:
        ver_estabilidad(vueltas)
    if opciones.variantes:
        ver_variantes(vueltas, [perfil for perfil in perfiles if "tipo" in perfil])


async def medir_busqueda(perfiles: list[dict], catalogo: Catalogo, opciones: argparse.Namespace) -> None:
    ideales = leer_json(EVALUACION / "trabajos_ideales.json")
    textos = [texto_consulta(ideales[perfil["id"]]) for perfil in perfiles]
    candidatas = buscar_todas(catalogo, perfiles, await convertir_consultas(textos))
    # Solo es un aviso: las rechazadas las quita después la llamada 2 a Gemini.
    for perfil, encontradas in zip(perfiles, candidatas, strict=True):
        if rechazadas := [p.titulo for p in encontradas if p.titulo in perfil["rechazadas"]]:
            print(f"{perfil['id']}, rechazadas entre las candidatas: {', '.join(rechazadas)}")
        if opciones.ver:
            ver_candidatas(perfil, encontradas)


def main() -> None:
    analizador = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analizador.add_argument("--gemini", action="store_true")
    analizador.add_argument("--ver", action="store_true")
    analizador.add_argument("--pensar", default=PENSAMIENTO.value.lower(), choices=["minimal", "low", "medium", "high"])
    analizador.add_argument("--veces", type=int, default=1)
    analizador.add_argument("--perfiles", default="")
    analizador.add_argument("--variantes", action="store_true")
    opciones = analizador.parse_args()
    if opciones.variantes and (not opciones.gemini or opciones.veces < 2 or opciones.perfiles):
        analizador.error("--variantes necesita --gemini y --veces 2 o más, y no admite --perfiles")

    perfiles = leer_json(EVALUACION / "perfiles.json")
    if opciones.variantes:
        variantes = leer_json(EVALUACION / "variantes.json")
        bases = {perfil["id"]: perfil for perfil in perfiles}
        # Las profesiones esperadas y rechazadas de una variante son las de su base.
        perfiles = [bases[id_base] for id_base in dict.fromkeys(variante["base"] for variante in variantes)]
        perfiles += [bases[variante["base"]] | variante for variante in variantes]
    if opciones.perfiles:
        perfiles = [perfil for perfil in perfiles if perfil["id"] in opciones.perfiles.split(",")]
    print(f"{CANDIDATAS} candidatas, lambda={LAMBDA}\n")
    medir = medir_con_gemini if opciones.gemini else medir_busqueda
    asyncio.run(medir(perfiles, cargar_catalogo(), opciones))


if __name__ == "__main__":
    main()
