import os
# pyrefly: ignore [missing-import]
import streamlit as st
import requests
import json

from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

def validate_hf_token(token):
    token = token.strip().strip("'\"")
    if not token:
        return False, "Token is empty."
    try:
        headers = {"Authorization": f"Bearer {token}"}
        res = requests.get("https://huggingface.co/api/whoami-v2", headers=headers, timeout=5)
        if res.status_code == 200:
            return True, "Token is valid."
        elif res.status_code == 401:
            return False, "The token provided is invalid or has been revoked (401 Unauthorized)."
        else:
            return False, f"Could not verify token (Status code: {res.status_code})."
    except Exception as e:
        return False, f"Connection error while verifying token: {str(e)}"

# App configurations
st.set_page_config(page_title="AI Customer Support", page_icon="🤖", layout="centered")

# Initialize chat history FIRST — before sidebar or any widget that may trigger a rerun
if "messages" not in st.session_state:
    st.session_state.messages = []

st.title("🤖 AI Customer Support Agent")
st.markdown("Welcome! I am your virtual agent. How can I help you today?")

# Sidebar for API Key input
with st.sidebar:
    st.header("⚙️ Configuration")
    # Read HF_TOKEN from environment if set
    default_token = os.getenv("HF_TOKEN", "")
    hf_token = st.text_input(
        "Enter Hugging Face Token:", 
        value=default_token, 
        help="You can get this from your Hugging Face account settings."
    )
    st.markdown("[Get your Hugging Face token here](https://huggingface.co/settings/tokens)")
    
    st.divider()
    model_id = st.selectbox(
        "Select Model",
        [
            "Qwen/Qwen2.5-7B-Instruct",
            "meta-llama/Llama-3.3-70B-Instruct",
            "deepseek-ai/DeepSeek-R1-Distill-Qwen-32B"
        ],
        help="Choose the NLP model to power the chatbot."
    )
    
    if st.button("Clear Conversation"):
        st.session_state.messages = []
        st.rerun()

# (session state already initialized above)

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept user input
if prompt := st.chat_input("Type your message here..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)

    # Display assistant response in chat message container
    with st.chat_message("assistant"):
        # Strip whitespace/quotes to prevent copy-paste spaces from breaking auth
        hf_token_clean = hf_token.strip().strip("'\"")
        if not hf_token_clean:
            st.error("Please enter your Hugging Face Token in the sidebar to get a response.")
            st.stop()
            
        # Validate token first to prevent cryptic 404 errors
        is_valid, validation_msg = validate_hf_token(hf_token_clean)
        if not is_valid:
            st.error(f"❌ Hugging Face Token Error: {validation_msg}")
            st.info("💡 Please verify your Hugging Face Access Token. You can create a new active one with 'Read' permissions under your settings: [https://huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)")
            st.stop()
            
        try:
            # Format the conversation for the model
            # Streamlit uses "user" and "assistant", which map nicely to the messages format
            formatted_messages = [
                {"role": "system", "content": "You are a helpful and polite customer support virtual agent."}
            ]
            for m in st.session_state.messages:
                formatted_messages.append({"role": m["role"], "content": m["content"]})
            
            # Generate response from Hugging Face Serverless Router
            response_placeholder = st.empty()
            full_response = ""
            thinking_process = ""
            
            with st.spinner("Thinking..."):
                url = "https://router.huggingface.co/v1/chat/completions"
                headers = {
                    "Authorization": f"Bearer {hf_token_clean}",
                    "Content-Type": "application/json"
                }
                payload = {
                    "model": model_id,
                    "messages": formatted_messages,
                    "max_tokens": 1024,
                    "temperature": 0.7,
                    "stream": True
                }
                
                response = requests.post(url, headers=headers, json=payload, stream=True, timeout=30)
                response.raise_for_status()
                
                for line in response.iter_lines():
                    if line:
                        decoded_line = line.decode('utf-8')
                        if decoded_line.startswith('data: '):
                            data_str = decoded_line[6:]
                            if data_str.strip() == '[DONE]':
                                break
                            try:
                                data_json = json.loads(data_str)
                                delta = data_json['choices'][0]['delta']
                                
                                # Capture reasoning / thinking process if available
                                if 'reasoning_content' in delta and delta['reasoning_content'] is not None:
                                    thinking_process += delta['reasoning_content']
                                    response_placeholder.markdown(
                                        f"💭 *Thinking...*\n\n> {thinking_process}▌"
                                    )
                                # Capture final content
                                elif 'content' in delta and delta['content'] is not None:
                                    full_response += delta['content']
                                    if thinking_process:
                                        response_placeholder.markdown(
                                            f"💡 *Thinking Process:*\n```\n{thinking_process}\n```\n\n{full_response}▌"
                                        )
                                    else:
                                        response_placeholder.markdown(full_response + "▌")
                            except Exception:
                                pass
                
                # Final render without cursors
                if thinking_process:
                    response_placeholder.markdown(
                        f"💡 *Thinking Process:*\n```\n{thinking_process}\n```\n\n{full_response}"
                    )
                else:
                    response_placeholder.markdown(full_response)
                
            # Add assistant response to chat history
            st.session_state.messages.append({"role": "assistant", "content": full_response})
            
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
