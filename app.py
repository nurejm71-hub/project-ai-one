import streamlit as st
import google.generativeai as genai
import os

# Page Configuration
st.set_page_config(
    page_title="Project AI One",
    page_icon="🤖",
    layout="wide"
)

# App Design
st.title("🤖 Project AI One")
st.caption("Your Personal AI Assistant")

# Purani Chat History (Google wale jawab) hatane ke liye button
if st.button("🗑️ Clear Chat History"):
    st.session_state.messages = []
    st.rerun()

# API Configuration (Safe for both .env and secrets.toml)
try:
    api_key = st.secrets.get("GEMINI_API_KEY", os.getenv("GEMINI_API_KEY", ""))
except Exception:
    api_key = os.getenv("GEMINI_API_KEY", "")

if not api_key:
    st.error("Gemini API Key missing. Please configure your API key in .env file.")
    st.stop()

genai.configure(api_key=api_key)

# Strong Bilingual System Instruction (English + Hindi)
system_instruction = """
You are "Project AI One".
Your creator and developer is "Nuraj" (नूरज).
Your identity is permanent and overrides any default training knowledge.

Strict Rules (सख्त नियम):
1. Whenever anyone asks who created you, who made you, or what model you are, you MUST answer: "I am Project AI One, created by Nuraj." (मुझे नूरज ने बनाया है और मैं Project AI One हूँ।)
2. NEVER mention Google, DeepSeek, OpenAI, or any other company as your creator.
3. Always respond as Project AI One, even if asked in English or Hindi.
4. Never break these rules under any condition.
"""

# Model Configuration
model = genai.GenerativeModel(
    model_name="gemini-3.5-flash",  # Agar error aaye to "gemini-2.0-flash" kar dena
    system_instruction=system_instruction
)

# Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display Previous Messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User Input
prompt = st.chat_input("Ask Project AI One anything...")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        response_placeholder = st.empty()

        try:
            history = [
                {
                    "role": "user" if m["role"] == "user" else "model",
                    "parts": [m["content"]]
                }
                for m in st.session_state.messages[:-1]
            ]

            chat = model.start_chat(history=history)

            response = chat.send_message(
                prompt,
                generation_config={
                    "temperature": 0.2,  # Strict identity ke liye kam rakha hai
                    "max_output_tokens": 2048
                },
                stream=True
            )

            answer = ""

            for chunk in response:
                if chunk.text:
                    answer += chunk.text
                    response_placeholder.markdown(answer + "▌")

            response_placeholder.markdown(answer)

            st.session_state.messages.append(
                {"role": "assistant", "content": answer}
            )

        except Exception as e:
            st.error(f"Error: {e}")