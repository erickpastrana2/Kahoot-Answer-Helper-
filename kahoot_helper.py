import os
import urllib.request
import urllib.error
import json
import colorama
from playwright.sync_api import sync_playwright
import requests, urllib.parse, re

colorama.init()

# Colores ciclando
lista_colores = [
    colorama.Fore.RED,
    colorama.Fore.BLUE,
    colorama.Fore.YELLOW,
    colorama.Fore.GREEN
]

# -------------------------------
# IA Pollinations
# -------------------------------
def consulta_pollinations(pregunta, opciones):
    opciones_texto = "\n".join([f"{i}. {opt}" for i, opt in enumerate(opciones)])
    prompt = f"""
    Pregunta: {pregunta}
    Opciones:
    {opciones_texto}
    Dame la respuesta SOLO en el formato:
    Texto: <texto de la opción>
    Index: <número de la opción>
    """
    try:
        url = "https://text.pollinations.ai/" + urllib.parse.quote(prompt)
        resp = requests.get(url, timeout=30)
        if resp.status_code == 200:
            texto = resp.text.strip()
            match = re.search(r"Index:\s*(\d+)", texto)
            idx = int(match.group(1)) if match else None
            return texto, idx
        else:
            return f"(Error {resp.status_code})", None
    except Exception as e:
        return f"(Error IA: {e})", None

# -------------------------------
# Procesar preguntas de JSON directo (public/privado)
# -------------------------------
def procesar_preguntas(preguntas):
    for index, slide in enumerate(preguntas, start=1):
        content_type = (slide.get("type") or slide.get("contentType", "desconocido")).lower()
        choices = slide.get("choices", [])

        base = f"Pregunta {index} (tipo: {content_type})"

        if content_type == "content":
            continue

        if content_type in ("quiz", "multiple_choice", "multiple_select_quiz", "true_false"):
            correctas = [(i, c.get("answer") or c.get("answerText"))
                         for i, c in enumerate(choices) if c.get("correct", False)]
            if not correctas:
                print(base + ": " + colorama.Fore.YELLOW + "Respuesta no encontrada" + colorama.Fore.RESET)
            else:
                print(base)
                for idx, ans in correctas:
                    color = lista_colores[idx % len(lista_colores)]
                    print(color + f"   {ans}" + colorama.Fore.RESET)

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

        elif content_type in ("open_ended", "type_answer", "word_cloud"):
            if not choices:
                print(base + ": " + colorama.Fore.YELLOW + "Respuesta no encontrada" + colorama.Fore.RESET)
            else:
                print(base)
                for i, choice in enumerate(choices, start=1):
                    ans = choice.get("answer") or choice.get("answerText")
                    color = lista_colores[(i - 1) % len(lista_colores)]
                    print(color + f"   {ans}" + colorama.Fore.RESET)

        else:
            if not choices:
                print(base + ": " + colorama.Fore.YELLOW + "Respuesta no encontrada" + colorama.Fore.RESET)
            else:
                print(base)
                for i, choice in enumerate(choices, start=1):
                    ans = choice.get("answer") or choice.get("answerText")
                    color = lista_colores[(i - 1) % len(lista_colores)]
                    print(color + f"   {ans}" + colorama.Fore.RESET)

# -------------------------------
# Público
# -------------------------------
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
    except:
        return False

# -------------------------------
# Privado
# -------------------------------
def conseguir_respuestas_privadas(pin):
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        url_reserve = f"https://kahoot.it/reserve/session/{pin}/"
        req = urllib.request.Request(url_reserve, method="POST", headers=headers)
        with urllib.request.urlopen(req) as response:
            data = response.read()
            reserve_json = json.loads(data)

        session_token = reserve_json.get("sessionToken")
        if not session_token:
            return False

        url_service = f"https://kahoot.it/service/v2/session/{pin}/?access_token={session_token}"
        req2 = urllib.request.Request(url_service, headers=headers)
        with urllib.request.urlopen(req2) as response:
            data = response.read()
            session_json = json.loads(data)

        preguntas = session_json.get("quiz", {}).get("questions", [])
        if not preguntas:
            return False

        procesar_preguntas(preguntas)
        return True
    except:
        return False

# -------------------------------
# Hosted en vivo
# -------------------------------
def conseguir_respuestas_hosted(pin, nickname="John"):
    preguntas_actuales = {}
    preguntas_mostradas = set()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        client_cdp = page.context.new_cdp_session(page)
        client_cdp.send("Network.enable")

        page.goto(f"https://kahoot.it/?pin={pin}")
        page.wait_for_selector("input[type='text']", timeout=15000)
        page.fill("input[type='text']", nickname)
        page.keyboard.press("Enter")
        print(f"🙋 Unido a la partida como {nickname}")

        def on_ws_frame(params):
            try:
                payload = params.get("response", {}).get("payloadData")
                if not payload or not payload.strip().startswith("["):
                    return
                data = json.loads(payload)
                for m in data:
                    d = m.get("data", {})
                    if d.get("type") == "message" and "content" in d:
                        inner = json.loads(d["content"])
                        gindex = inner.get("gameBlockIndex", inner.get("questionIndex", -1))

                        # Nueva pregunta
                        if inner.get("type") == "quiz" and "choices" in inner and gindex not in preguntas_mostradas:
                            preguntas_mostradas.add(gindex)
                            qtext = inner.get("title", f"Pregunta {gindex}")
                            opciones = [c.get("answer", "") for c in inner.get("choices", [])]
                            preguntas_actuales[gindex] = {"texto": qtext, "opciones": opciones}

                            print(colorama.Fore.CYAN + f"\n❓ {qtext}" + colorama.Fore.RESET)
                            for i, opt in enumerate(opciones):
                                color = lista_colores[i % len(lista_colores)]
                                print(color + f"   [{i}] {opt}" + colorama.Fore.RESET)

                            # IA Pollinations
                            sugerida, idx = consulta_pollinations(qtext, opciones)
                            if idx is not None and 0 <= idx < len(opciones):
                                color = lista_colores[idx % len(lista_colores)]
                                print(color + f"🤖 IA sugiere:\n{sugerida}" + colorama.Fore.RESET)
                            else:
                                print(colorama.Fore.MAGENTA + f"🤖 IA sugiere:\n{sugerida}" + colorama.Fore.RESET)

                        # Respuesta correcta
                        if "correctChoices" in inner or "correctAnswers" in inner:
                            correctas = inner.get("correctChoices") or inner.get("correctAnswers") or []
                            qdata = preguntas_actuales.get(gindex, {"texto": "", "opciones": []})

                            print(colorama.Fore.GREEN + "✅ Respuesta(s) correcta(s):" + colorama.Fore.RESET)
                            for i in correctas:
                                if i < len(qdata["opciones"]):
                                    ans_text = qdata["opciones"][i]
                                else:
                                    ans_text = f"Opción {i}"
                                color = lista_colores[i % len(lista_colores)]
                                print(color + f"   {ans_text}" + colorama.Fore.RESET)
            except:
                pass

        client_cdp.on("Network.webSocketFrameReceived", on_ws_frame)
        print("⏳ Esperando preguntas en tiempo real...")
        page.wait_for_timeout(600000)
        browser.close()

# -------------------------------
# Main
# -------------------------------
if __name__ == "__main__":
    while True:
        entrada = input(colorama.Fore.WHITE + "Pon el UUID o PIN del kahoot ('exit' para salir): " + colorama.Fore.RESET)
        if entrada.lower() == "exit":
            break

        if entrada.isdigit():
            print(colorama.Fore.CYAN + "🔍 Intentando sesión privada..." + colorama.Fore.RESET)
            if not conseguir_respuestas_privadas(entrada):
                print(colorama.Fore.YELLOW + "⚠ No se encontraron preguntas en modo privado, intentando hosted..." + colorama.Fore.RESET)
                conseguir_respuestas_hosted(entrada)
        else:
            print(colorama.Fore.CYAN + "🔍 Intentando kahoot público..." + colorama.Fore.RESET)
            conseguir_respuestas_publicas(entrada)
