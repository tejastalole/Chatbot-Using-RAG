import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="PDF AI CHATBOT",
    page_icon="📄",
    layout="centered"
)

st.title("PDF AI CHATBOT (RAG Enabled)")
st.caption("This app uses Retrieval Augmented Generation (RAG) to answer questions based on the content of your uploaded PDF")


# Footer
st.markdown("""
<style>
.footer {
    position: fixed;
    bottom: 0;
    left: 0;
    width: 100%;
    background-color: #0e1117;
    color: #9ca3af;
    text-align: center;
    padding: 12px 0;
    font-size: 13px;
    border-top: 1px solid #333;
    z-index: 999;
}

.footer span {
    color: #ffffff;
    font-weight: 600;
}
</style>

<div class="footer">
    Designed & Developed by <span>Tejas Talole</span>
    | Powered by Generative AI
</div>
""", unsafe_allow_html=True)



# Initialize session state
if "doc_id" not in st.session_state:
    st.session_state.doc_id = None

if "messages" not in st.session_state:
    st.session_state.messages = []

# PDF upload
uploaded_file = st.file_uploader(
    "Upload your PDF",
    type=["pdf"]
)

if uploaded_file:

    if st.button("Process PDF"):

        with st.spinner("Processing your PDF..."):

            response = requests.post(
                f"{API_URL}/upload",
                files={
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        "application/pdf"
                    )
                },
                timeout=300
            )

            if response.ok:

                data = response.json()

                st.session_state.doc_id = data["doc_id"]
                st.session_state.messages = []

                st.success(
                    f"PDF processed! "
                    f"{data['total_chunks']} chunks created."
                )

            else:
                st.error(response.text)

# Chat interface
if st.session_state.doc_id:

    st.divider()

    st.subheader("Chat with your PDF")

    # Display conversation
    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if message.get("sources"):
                with st.expander("View sources"):
                    st.write(message["sources"])

    # User question
    question = st.chat_input(
        "Ask something about your PDF..."
    )

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                try:
                    response = requests.post(
                        f"{API_URL}/ask",
                        json={
                            "doc_id": st.session_state.doc_id,
                            "question": question
                        },
                        timeout=120
                    )

                    response.raise_for_status()

                    data = response.json()

                    answer = data["answer"]

                    st.markdown(answer)

                    sources = data.get("sources", [])

                    if sources:
                        with st.expander("View sources"):
                            for source in sources:
                                st.write(
                                    f"Page {source['page']} "
                                    f"| Similarity: "
                                    f"{source['score']:.3f}"
                                )

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources
                    })

                except requests.RequestException as e:

                    st.error(f"Error: {e}")
