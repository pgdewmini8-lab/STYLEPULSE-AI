import os
import streamlit as st
import requests
import pandas as pd
from collections import Counter
from google import genai
from google.genai import types

# PAGE SETTINGS
st.set_page_config(
    page_title="STYLEPULSE AI",
    page_icon="✨",
    layout="wide"
)

# CONNECTIONS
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


# SIDEBAR NAVIGATION
st.sidebar.title("✨ STYLEPULSE AI")

page = st.sidebar.radio(
    "Navigation",
    [
        "AI Fashion Assistant",
        "Customer Portal",
        "Brand Owner Dashboard"
    ]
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
    [
        "Black", "White", "Cream", "Ivory",
        "Beige", "Champagne", "Brown", "Chocolate",
        "Caramel", "Tan", "Coffee",
        "Maroon", "Burgundy", "Wine Red",
        "Red", "Coral", "Pink", "Baby Pink",
        "Rose Pink", "Dusty Rose",
        "Peach", "Orange", "Mustard Yellow",
        "Yellow", "Gold",
        "Olive Green", "Sage Green", "Mint Green",
        "Forest Green", "Emerald Green",
        "Navy Blue", "Royal Blue", "Sky Blue",
        "Baby Blue", "Teal", "Turquoise",
        "Lavender", "Lilac", "Purple",
        "Grey", "Charcoal", "Silver"
    ]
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

                except Exception:
                    st.error(
                        "Could not connect to Google Sheets. Please try again."
                    )

    st.stop()


# BRAND OWNER DASHBOARD
if page == "Brand Owner Dashboard":

    st.title("🔐 STYLEPULSE AI")
    st.subheader("Brand Owner Dashboard")

    st.write("Private customer insights and collection analytics.")

    if not st.session_state.get("owner_authenticated", False):

        password = st.text_input(
            "Enter Owner Password",
            type="password"
        )

        if st.button("Login"):

            if password == st.secrets.get("OWNER_PASSWORD"):
                st.session_state.owner_authenticated = True
                st.rerun()

            else:
                st.error("Incorrect password.")

        st.stop()

    if st.button("Logout"):
        st.session_state.owner_authenticated = False
        st.rerun()

    st.divider()

    st.subheader("📊 Customer Insights")

    if st.button("Refresh Customer Data"):
        st.session_state.pop("owner_customers", None)

    if "owner_customers" not in st.session_state:

        try:
            response = requests.post(
                st.secrets["GOOGLE_SHEETS_URL"],
                json={
                    "action": "get_customers",
                    "token": st.secrets["DASHBOARD_TOKEN"]
                },
                timeout=30
            )

            result = response.json()

            if result.get("status") == "success":
                st.session_state.owner_customers = result.get(
                    "customers", []
                )
            else:
                st.error("Could not retrieve customer information.")
                st.stop()

        except Exception:
            st.error("Connection failed. Please try again.")
            st.stop()

    customers = st.session_state.owner_customers

    if not customers:

        st.info("No customer submissions available yet.")

    else:

        # NORMALIZE COLUMN NAMES
        def get_value(row, key):
            for column, value in row.items():
                if str(column).strip().lower() == key.lower():
                    return value
            return ""

        # CUSTOMER COUNT
        total_customers = len(customers)

        st.metric(
            "Total Customer Submissions",
            total_customers
        )

        st.divider()

        # CUSTOMER TABLE
        st.subheader("📋 Customer Submissions")

        display_data = []

        for row in customers:
            display_data.append({
                "Name": get_value(row, "Name"),
                "Category": get_value(row, "Category"),
                "Style": get_value(row, "Style"),
                "Colours": get_value(row, "Colours"),
                "Budget": get_value(row, "Budget"),
                "Idea": get_value(row, "Idea"),
                "Timestamp": get_value(row, "Timestamp")
            })

        st.dataframe(
            display_data,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # POPULAR COLOURS
        st.subheader("🎨 Popular Colours")

        colour_counter = Counter()

        for row in customers:
            colours = str(get_value(row, "Colours"))

            for colour in colours.split(","):
                if colour.strip():
                    colour_counter[colour.strip()] += 1

        if colour_counter:
            colour_df = pd.DataFrame({
                "Customer Preferences": list(colour_counter.values())
            }, index=list(colour_counter.keys()))

            st.bar_chart(colour_df)
            st.dataframe(
                colour_df,
                use_container_width=True
            )
        else:
            st.info("No colour preferences available.")

        st.divider()

        # POPULAR STYLES
        st.subheader("👗 Popular Fashion Styles")

        style_counter = Counter(
            str(get_value(row, "Style"))
            for row in customers
            if get_value(row, "Style")
        )

        if style_counter:
            style_df = pd.DataFrame({
                "Customer Preferences": list(style_counter.values())
            }, index=list(style_counter.keys()))

            st.bar_chart(style_df)
            st.dataframe(
                style_df,
                use_container_width=True
            )
        else:
            st.info("No style information available.")

        st.divider()

        # CUSTOMER BUDGET ANALYSIS
        st.subheader("💰 Customer Budget Analysis")

        budget_counter = Counter(
            str(get_value(row, "Budget"))
            for row in customers
            if get_value(row, "Budget")
        )

        if budget_counter:
            budget_df = pd.DataFrame({
                "Customer Preferences": list(budget_counter.values())
            }, index=list(budget_counter.keys()))

            st.bar_chart(budget_df)
            st.dataframe(
                budget_df,
                use_container_width=True
            )
        else:
            st.info("No budget information available.")

        st.divider()

        # COLLECTION INSIGHTS
        st.subheader("💡 Collection Insights")

        if colour_counter:
            st.write(
                "Most preferred colour:",
                colour_counter.most_common(1)[0][0]
            )

        if style_counter:
            st.write(
                "Most preferred style:",
                style_counter.most_common(1)[0][0]
            )

        if budget_counter:
            st.write(
                "Most selected budget:",
                budget_counter.most_common(1)[0][0]
            )

    st.stop()


# AI FASHION ASSISTANT
if "messages" not in st.session_state:
    st.session_state.messages = []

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
