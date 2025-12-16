# Suntek AI Chatbot

A Streamlit-based chatbot powered by Groq API for POC demonstration.

## 🚀 Quick Start

The chatbot is now set up and ready to use!

### Running the Application

```bash
cd /Users/navtech/Documents/projects/suntekAIchatbot
streamlit run app.py
```

The application will automatically open in your browser at `http://localhost:8501`

## 📁 Project Structure

```
suntekAIchatbot/
├── app.py                    # Main Streamlit application
├── requirements.txt          # Python dependencies
├── .streamlit/
│   └── secrets.toml         # API key configuration (not in git)
├── .gitignore               # Git ignore file
└── README.md                # This file
```

## ✨ Features

- 🤖 Interactive chat interface with message history
- ⚙️ Model selection (Llama 3.1, Mixtral, Gemma)
- 🌡️ Temperature control for response randomness
- 📊 Chat statistics
- 🗑️ Clear chat functionality
- 💬 Real-time responses from Groq API

## 🔧 Configuration

The Groq API key is stored in `.streamlit/secrets.toml` for local development.

**Note:** The `secrets.toml` file is in `.gitignore` to protect your API key.

## 📦 Dependencies

- `streamlit>=1.28.0` - Web framework
- `groq>=0.4.0` - Groq API client
- `python-dotenv>=1.0.0` - Environment variable management

## 🚢 Deployment to Streamlit Cloud

When ready to deploy:

1. Push your code to GitHub (make sure `.streamlit/secrets.toml` is NOT committed)
2. Go to [Streamlit Cloud](https://streamlit.io/cloud)
3. Connect your repository
4. Add the Groq API key in the secrets section:
   - Go to Settings → Secrets
   - Add: `GROQ_API_KEY = "your-api-key-here"`

## 🛑 Stopping the Application

Press `Ctrl+C` in the terminal where Streamlit is running, or close the terminal window.






