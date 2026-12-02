import streamlit as st
from graph import graph
from langgraph.types import Command

st.set_page_config(page_title="Visual AI Travel Planner", layout="wide")

# Unique thread_id for a fresh session
if "thread_id" not in st.session_state:
    st.session_state.thread_id = "v25_final_stable"
if "step" not in st.session_state:
    st.session_state.step = "start"

config = {"configurable": {"thread_id": st.session_state.thread_id}}
state = graph.get_state(config)
vals = state.values if state else {}

st.title("🗺️ Visual Agentic Travel Planner")

# --- UI STEPS ---

if st.session_state.step == "start":
    d_type = st.selectbox("Trip Vibe", ["Mountain", "Beach", "Snow", "Religious", "Adventure"])
    u_loc = st.text_input("Departure City", "Mumbai")
    if st.button("Find Trending Places"):
        with st.spinner("Searching live web data..."):
            graph.invoke({"dest_type": d_type, "user_location": u_loc}, config)
            st.session_state.step = "select_place"
            st.rerun()

elif st.session_state.step == "select_place":
    st.subheader("Step 1: Live Destinations & Weather")
    st.markdown(vals.get("weather_info", "Fetching weather..."))
    
    suggested = vals.get("suggested_places", "")
    if suggested:
        opts = [o.strip() for o in suggested.split(",")]
        choice = st.selectbox("Choose a destination:", opts)
        if st.button("Research Destination"):
            graph.invoke(Command(resume={"selected_place": choice}), config)
            st.session_state.step = "view_details"
            st.rerun()

elif st.session_state.step == "view_details":
    target_city = vals.get('selected_place', 'India')
    st.subheader(f"📖 Detailed Guide: {target_city}")
    
    # --- FIXED IMAGE GALLERY ---
    st.write("### 📸 Local Highlights")
    # Using public placeholder service to ensure images load
    image_urls = [
        f"https://loremflickr.com/400/300/{target_city},landscape?lock=1",
        f"https://loremflickr.com/400/300/{target_city},landmark?lock=2",
        f"https://loremflickr.com/400/300/{target_city},nature?lock=3",
        f"https://loremflickr.com/400/300/{target_city},tourism?lock=4",
        f"https://loremflickr.com/400/300/{target_city},beach?lock=5"
    ]
    
    cols = st.columns(5)
    for idx, col in enumerate(cols):
        with col:
            st.image(image_urls[idx], use_container_width=True, caption=f"Sight {idx+1}")
    
    st.markdown(vals.get("place_details", "Generating guide..."))
    
    if st.button("Check Travel Costs"):
        graph.invoke(Command(resume={}), config)
        st.session_state.step = "select_budget"
        st.rerun()

elif st.session_state.step == "select_budget":
    st.subheader("💰 Live Budget Estimates")
    st.write(vals.get("transport_options", "Calculating..."))
    plan = st.radio("Choose Plan Type:", ["Cheap", "Affordable"])
    if st.button("Generate Final Itinerary"):
        with st.spinner("Crafting your plan..."):
            graph.invoke(Command(resume={"selected_plan": plan}), config)
            st.session_state.step = "final"
            st.rerun()

elif st.session_state.step == "final":
    f_vals = graph.get_state(config).values
    if "itinerary" in f_vals:
        st.success(f"Plan Ready! (Score: {f_vals.get('critic_score', 'N/A')}/10)")
        st.markdown(f_vals["itinerary"])
    
    if st.button("Restart New Search"):
        st.session_state.clear()
        st.rerun()