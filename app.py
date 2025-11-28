import os
import json
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Configuration
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
OLLAMA_API_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3"

# Load Data
def load_data(filename):
    filepath = os.path.join(DATA_DIR, filename)
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            return json.load(f)
    return []

college_data = load_data('college-data.json')
scholarship_data = load_data('scholarship-data.json')
hostel_data = load_data('hostels-data.json')

# RAG Utility
def retrieve_context(query, profile):
    context = []
    
    # Simple keyword matching for demonstration
    query_lower = query.lower()
    
    # College Retrieval
    if 'college' in query_lower or 'rank' in query_lower or 'engineering' in query_lower:
        context.append("Relevant Colleges:")
        for college in college_data:
            # Filter by rank if available in profile
            if profile.get('kcet_rank'):
                 # Simple logic: if rank is within reasonable range or just list top matches
                 pass 
            context.append(f"- {college['name']} ({college['type']}) in {college['location']}. Branches: {', '.join(college['branches'])}. Fees: {college['fees_per_year']}/yr.")

    # Scholarship Retrieval
    if 'scholarship' in query_lower or 'money' in query_lower or 'fee' in query_lower:
        context.append("\nAvailable Scholarships:")
        for sch in scholarship_data:
            context.append(f"- {sch['name']}: {sch['amount']}. Eligibility: {sch['eligibility']}")

    # Hostel Retrieval
    if 'hostel' in query_lower or 'stay' in query_lower or 'accommodation' in query_lower:
        context.append("\nHostel Options:")
        for hostel in hostel_data:
            context.append(f"- {hostel['name']} ({hostel['type']}). Fees: {hostel['fees']}. Location: {hostel['location']}")

    return "\n".join(context)

@app.route('/')
def home():
    return "InsightRural Backend is running! Please open 'frontend/index.html' in your browser to use the app."

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    query = data.get('query')
    profile = data.get('profile', {})
    
    if not query:
        return jsonify({"error": "No query provided"}), 400

    # 1. Retrieve Context (RAG)
    retrieved_info = retrieve_context(query, profile)
    
    # 2. Construct Prompt
    system_prompt = f"""You are an educational counselor for rural students named 'InsightRural'. 
    Your goal is to provide helpful, encouraging, and accurate guidance.
    
    Student Profile:
    - KCET Rank: {profile.get('kcet_rank', 'Not provided')}
    - 12th Marks: {profile.get('marks_12th', 'Not provided')}
    - Family Income: {profile.get('income', 'Not provided')}
    - Category: {profile.get('category', 'General')}
    
    Contextual Information (Real Data):
    {retrieved_info}
    
    Instructions:
    - Use the provided Contextual Information to answer the student's question.
    - If the answer is in the context, cite it.
    - Be empathetic and simple in your language.
    - If you don't know, suggest they visit a local help center.
    """
    
    full_prompt = f"Student Question: {query}\n\nAnswer:"

    # 3. Call Ollama
    try:
        payload = {
            "model": MODEL_NAME,
            "prompt": system_prompt + "\n" + full_prompt,
            "stream": False
        }
        response = requests.post(OLLAMA_API_URL, json=payload)
        response.raise_for_status()
        result = response.json()
        ai_response = result.get('response', '')
        
        return jsonify({"response": ai_response, "context_used": retrieved_info})
        
    except requests.exceptions.RequestException as e:
        print(f"Ollama Error: {e}")
        return jsonify({"response": "I'm having trouble connecting to my brain right now. Please make sure Ollama is running locally."}), 500

@app.route('/api/profile', methods=['POST'])
def save_profile():
    # In a real app, save to DB. Here just echo back or store in memory session if needed.
    # For this stateless RAG demo, the frontend sends profile with every chat request.
    return jsonify({"status": "success", "message": "Profile updated temporarily"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
