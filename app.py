import os
import gradio as gr
from google import genai
from google.genai import types

# Gemini API connection
API_KEY = os.environ.get("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is not configured.")

client = genai.Client(api_key=API_KEY)

MODEL = "gemini-3.5-flash-lite"


# TOOL 1: Outfit Recommendation
def recommend_outfit(occasion: str, style: str, budget: str) -> str:
    return (
        f"Outfit recommendation for {occasion}: "
        f"Choose a {style} outfit that fits the budget {budget}. "
        "Consider comfort, colour coordination and suitable accessories."
    )


# TOOL 2: Colour Matching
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


# TOOL 3: Fashion Trend Analysis
def fashion_trend_analysis(category: str) -> str:
    return (
        f"Fashion analysis for {category}: "
        "Consider timeless designs, versatile colours, "
        "comfortable fabrics and customer preferences. "
        "These are general styling insights, not verified live trend data."
    )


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


# AUTOMATIC AI AGENT
def run_stylepulse_agent(user_message):

    conversation = [
        types.Content(
            role="user",
            parts=[types.Part(text=user_message)]
        )
    ]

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


# GRADIO INTERFACE
def chat_with_stylepulse(message, history):
    try:
        return run_stylepulse_agent(message)
    except Exception as e:
        print("Error:", e)
        return "Sorry! Something went wrong. Please try again."


demo = gr.ChatInterface(
    fn=chat_with_stylepulse,
    title="✨ STYLEPULSE AI",
    description="Your Personal Intelligent Fashion Stylist",
    examples=[
        "Recommend an elegant outfit for university.",
        "What colours match a black outfit?",
        "Give me fashion advice for women's casual wear.",
        "Suggest an outfit for a birthday party."
    ],
    chatbot=gr.Chatbot(
        height=450,
        placeholder="Welcome to STYLEPULSE AI! Ask me anything about fashion."
    )
)


if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 8080))
    )
