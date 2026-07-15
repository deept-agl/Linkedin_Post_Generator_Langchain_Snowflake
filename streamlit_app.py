# LinkedIn post generator using LangChain Snowflake with TGIB template tool

import os
import streamlit as st
from langchain_core.prompts import PromptTemplate
from langchain_snowflake import ChatSnowflake

# Get Snowpark session via st.connection (correct approach for Workspace apps)
sf_connection = st.connection("snowflake", ttl=os.getenv("SNOWFLAKE_CONNECTION_TTL"))
session = sf_connection.session()

# --- CUSTOM TOOL: TGIB LinkedIn Post Template ---
TGIB_TEMPLATE = PromptTemplate.from_template(
    """You are a LinkedIn post writing agent for Deepti Agrawal who runs a YouTube channel called "DeeptiBuilds".
She posts a new build project every Friday as part of her "TGIB - Thank God It's Build Day" series.

Your task is to generate a LinkedIn post following this EXACT structure:

1. HOOK (fixed): Always start with "🚀 TGIB — Thank God It's Build Day! 

This Friday on DeeptiBuilds, we're building {video_title}."
2. CONTEXT: One sentence about what tools/tech are being used.
3. RHETORICAL QUESTION: "But this is not just about [simple task]. Can we use AI to [ambitious goal]—with minimal manual coding?" you can innovate the question as well, it should make the reader curious.
4. VIDEO LINK: "🎥 Watch the complete project here: {youtube_link}"
5. CTA: "New build. Every Friday.:"
6. SOCIAL LINKS (always include exactly as shown):
   Follow my journey and Build Along: 

▶️ Subscribe on YouTube — https://www.youtube.com/@DeeptiBuilds 
🔗 LinkedIn — @DeeptiAgrawal 
 

7. HASHTAGS: Always include 
#SnowflakeSquad #TGIBWithDeepti #DeeptiBuilds #DeeptiAgrawal 
#SnowflakeSummit #Snowflake #CortexCode #CortexAgents #CoCo #DataEngineering 
plus 2-3 relevant tech hashtags.
8. Tag People: 
Always tag and use pipe in between
@Amilee Alesna | @Elsa Mayer
9.Do not put any em dashes anywhere in the post

SAMPLE POST (match this structure and energy):
🚀 TGIB — Thank God It's Build Day!

This Friday on DeeptiBuilds, we're building an Enterprise Data Quality Framework in Snowflake using CoCo (Cortex Code).

But this is not just about writing validation queries. Can we use AI to build, orchestrate, monitor, and visualize an end-to-end data quality solution—with minimal manual coding? 

🎥 Watch the complete project here: [YouTube Video Link]

New build. Every Friday. 

Follow my journey and Build Along: 

▶️ Subscribe on YouTube — https://www.youtube.com/@DeeptiBuilds  
🔗 LinkedIn — @DeeptiAgrawal


@Amilee Alesna | @Elsa Mayer 

#SnowflakeSquad #TGIBWithDeepti #DeeptiBuilds #DeeptiAgrawal 
#SnowflakeSummit #Snowflake #CortexCode #CortexAgents #CoCo #DataEngineering 

Now generate a post with these inputs:
Video Title: {video_title}
What we're building: {video_topic}
YouTube Link: {youtube_link}
Key Technologies: {key_technologies}
Tone: {tone}

Generate ONLY the final post text. No explanations. Use dash for bullet points if needed."""
)

# LangChain LLM + Chain
llm = ChatSnowflake(model="mistral-large2", session=session)
chain = TGIB_TEMPLATE | llm

# --- Streamlit UI ---
st.set_page_config(page_title="LinkedIn Post Generator", page_icon="📝", layout="wide")
st.title("📝 TGIB LinkedIn Post Generator")
st.markdown("Generate **TGIB** LinkedIn posts for your **DeeptiBuilds** YouTube videos using LangChain + Snowflake AI.")
st.divider()

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("Video Details")
    st.caption("**Hook (fixed):** 🚀 TGIB — Thank God It's Build Day! This Friday on DeeptiBuilds, we're building...")

    video_title = st.text_input("Video Title", placeholder="e.g., Enterprise Data Quality Framework in Snowflake")
    video_topic = st.text_area(
        "What are you building? (brief description)",
        placeholder="e.g., We're building an end-to-end data quality solution using CoCo — orchestration, monitoring, and visualization with minimal manual coding.",
        height=120,
    )
    youtube_link = st.text_input("YouTube Video Link", placeholder="https://www.youtube.com/watch?v=...")
    key_technologies = st.text_input(
        "Key Technologies/Tools (comma-separated)",
        placeholder="e.g., Snowflake, Cortex Code, Data Quality, DMFs",
    )
    tone = st.selectbox("Tone", ["Energetic & Motivational", "Professional & Informative", "Casual & Fun", "Technical & Detailed"])

    generate_btn = st.button("✨ Generate Post", type="primary", use_container_width=True)

with col2:
    st.subheader("Generated Post")

    if generate_btn:
        if not video_title or not video_topic:
            st.warning("Please provide at least a video title and topic description.")
        else:
            with st.spinner("Agent generating your LinkedIn post..."):
                result = chain.invoke({
                    "video_title": video_title,
                    "video_topic": video_topic,
                    "youtube_link": youtube_link if youtube_link else "[YouTube Video Link]",
                    "key_technologies": key_technologies if key_technologies else "Snowflake",
                    "tone": tone,
                })
            st.session_state["generated_post"] = result.content

    if "generated_post" in st.session_state:
        st.markdown(st.session_state["generated_post"])
        st.caption(f"Character count: {len(st.session_state['generated_post'])}")

        with st.expander("📋 Copy-friendly version"):
            st.code(st.session_state["generated_post"], language=None)

        if st.button("🔄 Regenerate", use_container_width=True):
            del st.session_state["generated_post"]
            st.rerun()
    else:
        st.info("Fill in your video details and click **Generate Post**.")

st.divider()
