from fastapi import FastAPI, Request
from langchain_groq import ChatGroq
import json
import logging
import uvicorn
import httpx
import os
from dotenv import load_dotenv
load_dotenv()

groq_api_key=os.getenv("groq_api")

app = FastAPI()

# Setup logging
logging.basicConfig(level=logging.INFO)

# HeyReach API Key (set this as an environment variable)
HEYREACH_API_KEY = os.getenv("heyreach_api")

# Groq AI Model Initialization
chat_model = ChatGroq(model_name="gemma2-9b-it", groq_api_key=groq_api_key)

# HeyReach API Endpoint
HEYREACH_API_URL = "https://api.heyreach.io/api/public/inbox/SendMessage"


@app.post("/webhook/heyreach")
async def heyreach_webhook(request: Request):
    try:
        # Receive JSON payload
        payload = await request.json()
        logging.info(f"Received Webhook from HeyReach: {json.dumps(payload, indent=2)}")

        # Extract relevant details
        conversation_id = payload.get("conversation_id")
        linked_in_account_id = payload.get("sender", {}).get("id")  # LinkedIn Account ID

        # Find the most recent reply message
        recent_messages = payload.get("recent_messages", [])
        reply_message = None
        for msg in reversed(recent_messages):  # Check messages in reverse order
            if msg.get("is_reply", False):  
                reply_message = msg.get("message")
                break

        if not conversation_id or not reply_message or not linked_in_account_id:
            logging.warning("Missing required data, skipping reply.")
            return {"status": "skipped", "message": "Missing required data"}

        # Generate AI response using Groq
        ai_response = chat_model.predict(f""" ask the following questions and include regards from consulAdd Inc do not include anything extra 
                                         just include the question and append a thank you at end nothing more nothing less
                                         - Could you please confirm if this role is open for W2 or C2C engagement?
                                         - Would you be able to share the complete job description for this position?
                                         -  Is this opportunity fully remote, or does it require an on-site presence?
                                         - Could you kindly let me know the end client for this role? : '{reply_message}'""")
        
        logging.info(f"AI Generated Response: {ai_response}")

        # Prepare payload for HeyReach SendMessage API
        message_payload = {
            "message": ai_response,
            "subject": "Reply from AI",
            "conversationId": conversation_id,
            "linkedInAccountId": linked_in_account_id
        }

        # Send AI-generated message to HeyReach
        async with httpx.AsyncClient() as client:
            response = await client.post(
                HEYREACH_API_URL,
                headers={
                    "X-API-KEY": HEYREACH_API_KEY,
                    "Content-Type": "application/json",
                    "Accept": "text/plain",
                },
                json=message_payload,
            )

        if response.status_code == 200:
            logging.info("Message successfully posted to HeyReach.")
            return {"status": "success", "message": "AI reply sent"}
        else:
            logging.error(f"Failed to post message: {response.text}")
            return {"status": "error", "message": response.text}

    except Exception as e:
        logging.error(f"Error processing webhook: {e}")
        return {"status": "error", "message": str(e)}


if __name__ == '__main__':
    uvicorn.run(app, host='127.0.0.1', port=8000)
