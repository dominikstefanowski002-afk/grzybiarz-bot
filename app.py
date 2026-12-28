import streamlit as st
from google import genai
from PIL import Image

st.set_page_config(page_title="Grzybiarz AI", page_icon="🍄")
st.title("🍄 Grzybiarz — Twój asystent leśny")

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

SYSTEM_PROMPT = (
    "Jesteś doświadczonym polskim grzybiarzem. Na podstawie opisu lub zdjęcia "
    "wskaż najbardziej prawdopodobny gatunek grzyba, podaj jego cechy charakterystyczne, "
    "czy jest jadalny, niejadalny czy trujący oraz z jakimi podobnymi gatunkami łatwo go pomylić. "
    "Jeśli zdjęcie jest niewyraźne, poproś o lepsze ujęcie (kapelusz, blaszki/rurki, trzon)."
)

uploaded_file = st.file_uploader("Wgraj zdjęcie grzyba (opcjonalnie)", type=["jpg", "jpeg", "png"])
user_text = st.chat_input("Opisz grzyba lub zadaj pytanie...")

if user_text or uploaded_file:
    content = [SYSTEM_PROMPT]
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
        )
    st.markdown(response.text)
