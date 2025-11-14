
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
import requests
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Gemini Chatbot", docs_url="/docs")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Store user questions temporarily (in production, use database)
user_questions = {}

# Request models for Swagger documentation
class UserRequest(BaseModel):
    user_id: str = "default"

class ChatResponse(BaseModel):
    reply: str
    status: str

class QuestionResponse(BaseModel):
    status: str
    message: str
    user_id: str
    next_step: str

@app.get("/ask", response_model=QuestionResponse)
async def ask_question(
    question: str = Query(..., description="Your question for the chatbot"),
    user_id: str = Query("default", description="Your user ID to track conversation")
):
    """
    GET endpoint - User sends input/question to the chatbot
    
    - **question**: Your question for the chatbot
    - **user_id**: Your unique ID to track conversation (optional)
    """
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=500, detail="API key not configured")
    
    if not question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    
    # Store the question with user ID
    user_questions[user_id] = question
    
    return QuestionResponse(
        status="success",
        message=f"Question received: {question}",
        user_id=user_id,
        next_step="Use POST /reply with your user_id to get Gemini's response"
    )

@app.post("/reply", response_model=ChatResponse)
async def get_reply(request: UserRequest):
    """
    POST endpoint - Get Gemini's reply to your question
    
    - **user_id**: Your user ID to get response for your question
    """
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=500, detail="API key not configured")
    
    user_id = request.user_id
    
    if user_id not in user_questions:
        raise HTTPException(
            status_code=400, 
            detail=f"No question found for user '{user_id}'. Please use GET /ask first."
        )
    
    question = user_questions[user_id]
    
    try:
        # Use gemini-2.0-flash model
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_API_KEY}"
        
        headers = {
            'Content-Type': 'application/json'
        }
        
        data = {
            "contents": [
                {
                    "parts": [
                        {"text": question}
                    ]
                }
            ]
        }
        
        # Make the API request to Gemini
        response = requests.post(url, headers=headers, json=data, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            reply = result['candidates'][0]['content']['parts'][0]['text']
            
            # Optional: Clear the question after successful reply
            # del user_questions[user_id]
            
            return ChatResponse(
                reply=reply,
                status="success"
            )
        else:
            error_msg = f"Gemini API Error {response.status_code}"
            return ChatResponse(
                reply=error_msg,
                status="error"
            )
            
    except Exception as e:
        return ChatResponse(
            reply=f"Error: {str(e)}",
            status="error"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)