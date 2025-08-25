import os
import urllib.request
import urllib.error
import json
import colorama
from playwright.sync_api import sync_playwright
import json

colorama.init()

# Colores ciclando
lista_colores = [
    colorama.Fore.RED,
    colorama.Fore.BLUE,
    colorama.Fore.YELLOW,
    colorama.Fore.GREEN
]


def procesar_preguntas(preguntas):
    for index, slide in enumerate(preguntas, start=1):
        content_type = (slide.get("type") or slide.get("contentType", "desconocido")).lower()
        choices = slide.get("choices", [])

        base = f"Pregunta {index} (tipo: {content_type})"

        try:
            # Saltar si es "content" (pantallas de texto sin respuesta)
            if content_type == "content":
                continue

            # --- True/False ---
            if content_type in ("quiz", "multiple_choice", "multiple_select_quiz", "true_false"):
                if len(choices) == 2 and {c.get("answer", "").lower() for c in choices} == {"true", "false"}:
                    mapping = {"true": colorama.Fore.BLUE, "false": colorama.Fore.RED}
                    correctas = [c for c in choices if c.get("correct", False)]
                    if not correctas:
                        print(base + ": " + colorama.Fore.YELLOW + "Respuesta no encontrada" + colorama.Fore.RESET)
                    else:
                        print(base)
                        for c in correctas:
                            ans = c.get("answer") or c.get("answerText")
                            color = mapping.get(ans.lower(), colorama.Fore.WHITE)
                            print(color + f"   {ans}" + colorama.Fore.RESET)
                else:
                    # Quiz normal
                    correctas = [(i, c.get("answer") or c.get("answerText"))
                                 for i, c in enumerate(choices) if c.get("correct", False)]
                    if not correctas:
                        print(base + ": " + colorama.Fore.YELLOW + "Respuesta no encontrada" + colorama.Fore.RESET)
                    else:
                        print(base)
                        for idx, ans in correctas:
                            color = lista_colores[idx % len(lista_colores)]
                            print(color + f"   {ans}" + colorama.Fore.RESET)

            # --- Puzzle / Jumble ---
            elif content_type in ("puzzle", "jumble"):
                sorted_choices = sorted(choices, key=lambda c: c.get("order", 0)) if choices else []
                if not sorted_choices:
                    print(base + ": " + colorama.Fore.YELLOW + "Respuesta no encontrada" + colorama.Fore.RESET)
                else:
                    print(base)
                    for i, choice in enumerate(sorted_choices, start=1):
                        ans = choice.get("answer") or choice.get("answerText")
                        color = lista_colores[(i - 1) % len(lista_colores)]
                        print(color + f"   {ans}" + colorama.Fore.RESET)

            # --- Preguntas abiertas ---
            elif content_type in ("open_ended", "type_answer", "word_cloud"):
                if not choices:
                    print(base + ": " + colorama.Fore.YELLOW + "Respuesta no encontrada" + colorama.Fore.RESET)
                else:
                    print(base)
                    for i, choice in enumerate(choices, start=1):
                        ans = choice.get("answer") or choice.get("answerText")
                        color = lista_colores[(i - 1) % len(lista_colores)]
                        print(color + f"   {ans}" + colorama.Fore.RESET)

            # --- Otros tipos ---
            else:
                if not choices:
                    print(base + ": " + colorama.Fore.YELLOW + "Respuesta no encontrada" + colorama.Fore.RESET)
                else:
                    print(base)
                    for i, choice in enumerate(choices, start=1):
                        ans = choice.get("answer") or choice.get("answerText")
                        color = lista_colores[(i - 1) % len(lista_colores)]
                        print(color + f"   {ans}" + colorama.Fore.RESET)

        except Exception as inner_e:
            print(base + ": " + colorama.Fore.RED + f"Error procesando → {inner_e}" + colorama.Fore.RESET)


def conseguir_respuestas_publicas(uuid):
    url = f"https://play.kahoot.it/rest/kahoots/{uuid}"
    try:
        with urllib.request.urlopen(url) as response:
            data = response.read()
            response_json = json.loads(data)
            preguntas = response_json.get("questions", [])
            if not preguntas:
                print("⚠ No se encontraron preguntas (quiz puede ser privado).")
                return False
            procesar_preguntas(preguntas)
            return True
    except urllib.error.HTTPError as e:
        print(f"⚠ Error HTTP: {e.code}")
    except Exception as e:
        print(f"⚠ Error: {e}")
    return False


# --- Main ---
if __name__ == "__main__":
    while True:
        entrada = input(colorama.Fore.WHITE + "Pon el UUID o PIN del kahoot ('exit' para salir): " + colorama.Fore.RESET)
        if entrada.lower() == "exit":
            break
        else:
            print(colorama.Fore.CYAN + "🔍 Intentando kahoot público..." + colorama.Fore.RESET)
            conseguir_respuestas_publicas(entrada)
