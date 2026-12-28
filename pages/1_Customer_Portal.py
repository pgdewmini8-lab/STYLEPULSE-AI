import streamlit as st

st.set_page_config(
    page_title="STYLEPULSE | Customer Portal",
    page_icon="👗",
    layout="wide"
)

st.title("👗 STYLEPULSE AI")
st.subheader("Customer Fashion Idea Portal")

st.write(
    "Share your fashion preferences and ideas with us. "
    "Your ideas will help us create future collections."
)

st.divider()

with st.form("customer_idea_form"):

    st.subheader("Your Details")

    name = st.text_input("Your Name")

    category = st.selectbox(
        "Fashion Category",
        ["Women's Wear", "Men's Wear", "Unisex Wear", "Accessories"]
    )

    style = st.selectbox(
        "Preferred Fashion Style",
        ["Casual", "Elegant", "Luxury", "Streetwear",
         "Minimalist", "Traditional", "Other"]
    )

    colours = st.multiselect(
        "Favourite Colours",
        ["Black", "White", "Beige", "Brown", "Maroon",
         "Olive Green", "Pink", "Blue", "Other"]
    )

    budget = st.selectbox(
        "Your Budget",
        ["Below Rs. 2,000", "Rs. 2,000 - 5,000",
         "Rs. 5,000 - 10,000", "Above Rs. 10,000"]
    )

    idea = st.text_area(
        "Describe Your Fashion Idea",
        placeholder="Tell us about the clothing designs you would love to see..."
    )

    submitted = st.form_submit_button("Submit My Idea")

    if submitted:

        if not name.strip() or not idea.strip():
            st.warning("Please enter your name and fashion idea.")

        else:
            st.success("Thank you! Your fashion idea has been submitted.")

            st.write("### Your Submission")
            st.write("**Name:**", name)
            st.write("**Category:**", category)
            st.write("**Style:**", style)
            st.write("**Colours:**", ", ".join(colours))
            st.write("**Budget:**", budget)
            st.write("**Fashion Idea:**", idea)

st.divider()

st.caption("STYLEPULSE AI | Wear Your Style. Define Your Identity.")
