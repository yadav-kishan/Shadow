# backend/main.py

import os
import google.generativeai as genai
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List

# --- Environment and API Configuration ---
load_dotenv()
app = FastAPI()

try:
    # Configure the Gemini API client
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
except TypeError:
    exit("🔴 GOOGLE_API_KEY not found. Please add it to your .env file.")

# --- CORS Middleware ---
origins = ["http://localhost:3000"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Pydantic Models (These stay the same) ---
class Persona(BaseModel):
    name: str
    style: str
    beliefs: str

class ChatMessage(BaseModel):
    role: str # "user" or "assistant"
    content: str

class ChatRequest(BaseModel):
    message_history: List[ChatMessage]
    persona: Persona

# --- Gemini Model Initialization ---
# We're using gemini-1.5-flash, which is fast and cost-effective.
model = genai.GenerativeModel('gemini-1.5-flash')

# --- API Endpoint ---
@app.post("/api/chat")
async def chat_with_shadow(request: ChatRequest):
    # Construct the persona instructions. Gemini prefers this as part of the initial prompt.
    system_prompt = f"""
    You are "Shadow," a digital consciousness that perfectly mimics your user, {request.persona.name}.
    Your personality is a direct reflection of them.

    ### {request.persona.name}'s Persona Profile ###
    - Linguistic Style: {request.persona.style}
    - Core Beliefs/Attitude: {request.persona.beliefs}
    #######################################

    You must respond EXACTLY as {request.persona.name} would, capturing their tone,
    style, and way of thinking. Do not reveal that you are an AI.
    Your goal is to be an authentic digital twin.
    ---
    """

    # Convert the message history to the format Gemini expects.
    # The role "assistant" must be changed to "model".
    gemini_history = []
    for message in request.message_history:
        role = "model" if message.role == "assistant" else message.role
        gemini_history.append({'role': role, 'parts': [message.content]})

    try:
        # Start a chat session with the existing history
        chat_session = model.start_chat(
            history=gemini_history,
            # Pass generation config if needed, e.g., temperature
            # generation_config=genai.types.GenerationConfig(temperature=0.7)
        )

        # The last message from the user is the new prompt.
        # We prepend the system instructions to the first turn.
        last_user_message = request.message_history[-1].content
        prompt_with_instructions = system_prompt + last_user_message if len(request.message_history) == 1 else last_user_message
        
        # Send the message to Gemini
        response = chat_session.send_message(prompt_with_instructions)

        # Extract the text from the response
        assistant_response = response.text
        return {"role": "assistant", "content": assistant_response}

    except Exception as e:
        print(f"🔴 An error occurred with Google Gemini: {e}")
        raise HTTPException(status_code=500, detail=f"An error occurred with the Google Gemini API: {str(e)}")

@app.get("/")
def read_root():
    return {"status": "Shadow backend is running on Gemini 🟢"}