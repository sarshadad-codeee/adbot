# Deployment to Hugging Face Spaces

Hugging Face Spaces allows you to host Streamlit applications for free. Follow these steps to deploy your AI Chatbot:

## 1. Create a Hugging Face Account
If you don't already have one, sign up at [huggingface.co](https://huggingface.co/join).

## 2. Create a New Space
1. Go to your Hugging Face profile and click on **New Space**.
2. **Space Name:** Choose a name for your chatbot (e.g., `ai-customer-support`).
3. **License:** Choose a license (e.g., `mit` or `apache-2.0`).
4. **Space SDK:** Select **Streamlit**.
5. **Space Hardware:** Select **Blank Space** (Free tier).
6. Click **Create Space**.

## 3. Upload Files
You can upload the files directly via the Hugging Face web interface:
1. In your new Space, click on the **Files** tab.
2. Click **+ Add file** > **Upload files**.
3. Upload the following files from your computer (`c:\Users\Admin\Downloads\adbot`):
   * `app.py`
   * `requirements.txt`
4. Commit the changes.

## 4. Add Secret for API Token
To ensure your app has access to the Hugging Face Inference API without needing users to type it in:
1. Go to your Space **Settings**.
2. Scroll down to **Variables and secrets**.
3. Click **New secret**.
4. Set the **Name** to `HF_TOKEN`.
5. Set the **Value** to your Hugging Face Access Token.
6. Click **Save**.

*Note: The app is configured to automatically load the `HF_TOKEN` from the secrets / environment variables. Setting it in the Space secrets will make the experience completely seamless for end-users without requiring manual entry in the sidebar!*

## 5. Your App is Live!
Hugging Face will automatically build your environment using `requirements.txt` and launch your Streamlit app. It will be accessible via a public link (e.g., `https://huggingface.co/spaces/your-username/ai-customer-support`).
