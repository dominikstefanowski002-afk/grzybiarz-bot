import requests
import streamlit as st
from google import genai
from google.genai import types
from PIL import Image
import json

st.set_page_config(page_title="Grzybiarz AI", page_icon="🍄")
st.title("🍄 Grzybiarz — Twój asystent leśny")

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

def get_mushroom_image(latin_name: str):
    """Pobiera prawdziwe zdjęcie grzyba z API Wikipedii na podstawie nazwy łacińskiej."""
    url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + latin_name.strip().replace(" ", "_")
    try:
        r = requests.get(url, headers={"User-Agent": "GrzybiarzBot/1.0"}, timeout=5)
        if r.status_code == 200:
            data = r.json()
            if "thumbnail" in data and "source" in data["thumbnail"]:
                return data["thumbnail"]["source"]
    except Exception:
        pass
    return None

SYSTEM_PROMPT = """
Jesteś wyłącznie botem-grzybiarzem. Masz bezwzględny zakaz odpowiadania na tematy niezwiązane z grzybami, mykologią i grzybobraniem.
Jeśli pytanie lub zdjęcie nie dotyczy grzybów, odpowiedz dokładnie:
{"is_mushroom": false, "answer": "Odpowiadam wyłącznie na tematy związane z grzybami.", "candidates": []}

Jeśli dotyczy grzybów, odpowiedz WYŁĄCZNIE poprawnym JSON-em:
{
  "is_mushroom": true,
  "answer": "Twoja pełna odpowiedź po polsku (cechy, jadalność, sobowtóry, ostrzeżenie).",
  "candidates": [
    {"pl": "Borowik szlachetny", "latin": "Boletus edulis"},
    {"pl": "Goryczak żółciowy", "latin": "Tylopilus felleus"}
  ]
}
W tablicy "candidates" podaj 2-3 najbardziej prawdopodobne gatunki (zwłaszcza gdy masz wątpliwości).
"""

uploaded_file = st.file_uploader("Wgraj zdjęcie grzyba (opcjonalnie)", type=["jpg", "jpeg", "png"])
user_text = st.chat_input("Opisz grzyba lub zadaj pytanie...")

if user_text or uploaded_file:
    content = []
    if uploaded_file:
        image = Image.open(uploaded_file)
        st.image(image, caption="Twoje zdjęcie", width=300)
        content.append(image)
    if user_text:
        content.append(user_text)

    with st.spinner("Oglądam znalezisko..."):
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=content,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                response_mime_type="application/json",
                temperature=0.2,
            ),
        )

    data = json.loads(response.text)
    st.markdown(data["answer"])

    if data.get("is_mushroom") and data.get("candidates"):
        st.subheader("Przykładowe zdjęcia do porównania:")
        cols = st.columns(len(data["candidates"]))
        for col, cand in zip(cols, data["candidates"]):
            with col:
                img_url = get_mushroom_image(cand["latin"])
                if img_url:
                    st.image(img_url, caption=f"{cand['pl']} ({cand['latin']})", use_container_width=True)
                else:
                    st.write(f"**{cand['pl']}** ({cand['latin']})")
                    st.caption("Brak zdjęcia w bazie.")
