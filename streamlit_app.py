import os
import streamlit as st
from google import genai
from google.genai import types

# PAGE SETTINGS
st.set_page_config(
    page_title="STYLEPULSE AI",
    page_icon="✨",
    layout="centered"
)

# GEMINI CONNECTION
API_KEY = st.secrets.get(
    "GEMINI_API_KEY",
    os.environ.get("GEMINI_API_KEY")
)

if not API_KEY:
    st.error("Gemini API Key is not configured.")
    st.stop()

client = genai.Client(api_key=API_KEY)
MODEL = "gemini-3.5-flash-lite"

# TOOL 1
def recommend_outfit(occasion: str, style: str, budget: str) -> str:
    return (
        f"Outfit recommendation for {occasion}: "
        f"Choose a {style} outfit that fits the budget {budget}. "
        "Consider comfort, colour coordination and suitable accessories."
    )

# TOOL 2
def match_colours(main_colour: str) -> str:

    colour_combinations = {
        "black": ["White", "Beige", "Burgundy", "Olive Green"],
        "white": ["Black", "Brown", "Navy Blue", "Olive Green"],
        "brown": ["Cream", "Beige", "White", "Olive Green"],
        "beige": ["White", "Brown", "Black", "Chocolate"],
        "maroon": ["Black", "Cream", "Beige", "White"],
        "olive green": ["Beige", "White", "Brown", "Black"]
    }

    result = colour_combinations.get(
        main_colour.lower(),
        ["White", "Black", "Beige"]
    )

    return f"Colours matching {main_colour}: {', '.join(result)}"

# TOOL 3
def fashion_trend_analysis(category: str) -> str:
    return (
        f"Fashion analysis for {category}: "
        "Consider timeless designs, versatile colours, "
        "comfortable fabrics and customer preferences. "
        "These are general styling insights, not verified live trend data."
    )

# SYSTEM INSTRUCTION
SYSTEM_INSTRUCTION = """
You are STYLEPULSE AI, an intelligent fashion assistant.

Your responsibilities:
1. Help users choose suitable outfits.
2. Recommend beautiful colour combinations.
3. Provide fashion advice and styling ideas.
4. Support small clothing brands with creative ideas.

You have three tools:
- recommend_outfit
- match_colours
- fashion_trend_analysis

Use the appropriate tool whenever required.

Give clear, friendly and useful answers.
Do not invent live fashion trends or current sales data.
You can communicate in English and Sinhala.
"""

# AI AGENT
def run_stylepulse_agent(user_message, history):

    conversation = []

    for item in history:
        conversation.append(
            types.Content(
                role=item["role"],
                parts=[types.Part(text=item["content"])]
            )
        )

    conversation.append(
        types.Content(
            role="user",
            parts=[types.Part(text=user_message)]
        )
    )

    for _ in range(5):

        response = client.models.generate_content(
            model=MODEL,
            contents=conversation,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                tools=[
                    recommend_outfit,
                    match_colours,
                    fashion_trend_analysis
                ]
            )
        )

        candidate = response.candidates[0]
        conversation.append(candidate.content)

        function_calls = response.function_calls

        if not function_calls:
            return response.text or "Please try again."

        for call in function_calls:

            if call.name == "recommend_outfit":
                result = recommend_outfit(**call.args)

            elif call.name == "match_colours":
                result = match_colours(**call.args)

            elif call.name == "fashion_trend_analysis":
                result = fashion_trend_analysis(**call.args)

            else:
                result = "Unknown tool."

            conversation.append(
                types.Content(
                    role="user",
                    parts=[
                        types.Part.from_function_response(
                            name=call.name,
                            response={"result": result}
                        )
                    ]
                )
            )

    return "Please try again."


# STREAMLIT INTERFACE
st.title("✨ STYLEPULSE AI")
st.subheader("Your Personal Intelligent Fashion Stylist")

st.write(
    "Ask me about outfits, colour combinations "
    "and fashion styling ideas!"
)

if "messages" not in st.session_state:
    st.session_state.messages = []

# CLEAR CHAT
if st.sidebar.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()
# CUSTOMER PORTAL LINK
st.sidebar.page_link(
    "pages/1_Customer_Portal.py",
    label="Customer Portal",
    icon="👗"
)
# DISPLAY CHAT HISTORY
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# CHAT INPUT
if prompt := st.chat_input("Ask STYLEPULSE AI..."):

    with st.chat_message("user"):
        st.markdown(prompt)

    previous_history = st.session_state.messages.copy()

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("assistant"):

        with st.spinner("STYLEPULSE AI is thinking..."):

            try:
                answer = run_stylepulse_agent(
                    prompt,
                    previous_history
                )

            except Exception as e:
                print("Error:", e)
                answer = "Sorry! Something went wrong. Please try again."

        st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })
