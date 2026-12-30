import os
import streamlit as st
import requests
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

if "messages" not in st.session_state:
    st.session_state.messages = []

if "customer_ideas" not in st.session_state:
    st.session_state.customer_ideas = []

st.sidebar.title("STYLEPULSE AI")

page = st.sidebar.radio(
    "Navigation",
    ["AI Fashion Assistant", "Customer Portal"]
)

# CUSTOMER PORTAL
if page == "Customer Portal":

    st.title("👗 STYLEPULSE AI")
    st.subheader("Customer Fashion Idea Portal")

    st.write(
        "Share your fashion preferences and ideas "
        "to help us create future collections."
    )

    with st.form("customer_idea_form"):

        name = st.text_input("Your Name")

        category = st.selectbox(
            "Fashion Category",
            ["Women's Wear", "Men's Wear",
             "Unisex Wear", "Accessories"]
        )

        style = st.selectbox(
            "Preferred Style",
            ["Casual", "Elegant", "Luxury",
             "Streetwear", "Minimalist", "Traditional"]
        )

        colours = st.multiselect(
            "Favourite Colours",
            ["Black", "White", "Beige", "Brown",
             "Maroon", "Olive Green", "Pink", "Blue"]
        )

        budget = st.selectbox(
            "Your Budget",
            ["Below Rs. 2,000",
             "Rs. 2,000 - 5,000",
             "Rs. 5,000 - 10,000",
             "Above Rs. 10,000"]
        )

        idea = st.text_area("Describe Your Fashion Idea")

        submitted = st.form_submit_button("Submit My Idea")

        if submitted:

            if not name.strip() or not idea.strip():
                st.warning("Please enter your name and fashion idea.")

            else:
                try:
                    response = requests.post(
                        st.secrets["GOOGLE_SHEETS_URL"],
                        json={
                            "name": name,
                            "category": category,
                            "style": style,
                            "colours": ", ".join(colours),
                            "budget": budget,
                            "idea": idea
                        },
                        timeout=30
                    )

                    result = response.json()

                    if result.get("status") == "success":
                        st.success(
                            "Your fashion idea has been submitted successfully! 🎉"
                        )
                    else:
                        st.error("Submission failed. Please try again.")

                except Exception as e:
                    st.error(
                        "Could not connect to Google Sheets. Please try again."
                    )
                    print("Submission error:", e)

    st.stop()


# AI FASHION ASSISTANT
st.title("✨ STYLEPULSE AI")
st.subheader("Your Personal Intelligent Fashion Stylist")

st.write(
    "Ask me about outfits, colour combinations "
    "and fashion styling ideas!"
)

if st.sidebar.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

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
