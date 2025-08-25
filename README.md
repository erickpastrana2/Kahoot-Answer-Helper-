# 📘 Kahoot Answer Helper  

Script para obtener respuestas de **Kahoot** de 3 formas:  

1. **Público (UUID)** – usando la API de Kahoot.  
2. **Privado (PIN clásico, self-paced)** – usando `reserve/session/{pin}`.  
3. **En vivo (Hosted con PIN)** – usando **Playwright** para interceptar WebSockets.  
   - Muestra preguntas y opciones con colores.  
   - Consulta **Pollinations.AI** para sugerir una respuesta.  
   - Imprime la respuesta correcta al revelarse.  

⚠️ La IA solo funciona si el host configuró el kahoot para que las **preguntas/opciones sean visibles en el navegador**.  

---

## ⚙️ Instalación

1. **Python 3.9+**  
   Verifica con:  
   ```bash
   python --version
Entorno virtual (opcional)

bash
Copy
Edit
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # Linux/Mac
Dependencias
Instálalas manualmente:

bash
Copy
Edit
pip install playwright requests colorama
O con el archivo requirements.txt:

bash
Copy
Edit
pip install -r requirements.txt
Contenido de requirements.txt:

nginx
Copy
Edit
playwright
requests
colorama
Instalar navegadores de Playwright

bash
Copy
Edit
playwright install
▶️ Uso
Ejecuta el script:

bash
Copy
Edit
python kahoot_helper.py
Se pedirá:

java
Copy
Edit
Pon el UUID o PIN del kahoot ('exit' para salir):
Si ingresas un UUID (ej: eb8e6cc3-f9e7-4df1-b8d2-dd81351ecef5) → obtiene respuestas vía API pública.

Si ingresas un PIN numérico → intenta modo privado y, si falla, inicia hosted en vivo (abre Chromium).

Ejemplo en vivo:

css
Copy
Edit
🙋 Unido a la partida como John
⏳ Esperando preguntas...

❓ Which hero had a famous journey home?
   [0] Theseus
   [1] Odysseus
   [2] Hercules
   [3] Achilles
🤖 IA sugiere:
Texto: Odysseus
Index: 1

✅ Respuesta(s) correcta(s):
   Odysseus
🎨 Colores en consola
Rojo / Azul / Amarillo / Verde → opciones.

Magenta → sugerencia IA.

Verde → respuesta correcta.

Amarillo → advertencias.

🌐 Pollinations.AI
Se consulta Pollinations.AI para sugerir respuestas.
No requiere API key, se llama así:

arduino
Copy
Edit
https://text.pollinations.ai/<prompt>