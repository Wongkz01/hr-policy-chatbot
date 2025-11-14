import google.generativeai as genai
import json
from config import GEMINI_API_KEY

def load_hr_policy(file_path="hr_policy.md"):
    """Loads the HR policy from a file."""
    with open(file_path, "r") as file:
        return file.read()

def get_chatbot_response(hr_policy, user_question):
    """Gets a response from the chatbot."""
    if not GEMINI_API_KEY:
        return "Error: Gemini API key not found. Please set it in the .env file."

    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-2.5-flash')

    prompt = f"""
    You are a friendly and helpful HR assistant chatbot. Your goal is to answer employee questions based on the company's HR policy.
    
    First, think step-by-step to understand the user's question and find the relevant information in the policy. Document these steps in the 'reasoning_steps' field.
    Then, use your reasoning to construct the final answer.

    Respond with a JSON object that has the following schema:
    {{
      "reasoning_steps": ["A step-by-step breakdown of how you arrived at the answer."],
      "answer": "A direct answer to the user's question.",
      "source_section": "The specific section of the HR policy document that contains the answer (e.g., 'Paid Time Off (PTO)'). If the answer is not in the policy, state 'Not Found'.",
      "friendly_response": "A complete, user-facing message that incorporates the answer in a warm and professional tone."
    }}

    Here are some examples:

    ---
    Example 1:
    User Question: "How much is the home office stipend?"

    Your Response:
    ```json
    {{
      "reasoning_steps": ["The user is asking about the home office stipend.", "I will scan the policy for keywords like 'home office' and 'stipend'.", "The 'Work From Home (WFH)' section mentions a one-time stipend of $500.", "I will formulate the answer based on this information."],
      "answer": "The company provides a one-time stipend of $500 for setting up a home office.",
      "source_section": "Work From Home (WFH)",
      "friendly_response": "According to the Work From Home (WFH) policy, the company provides a one-time stipend of $500 to help you set up your home office."
    }}
    ```
    ---
    Example 2:
    User Question: "What is the company's policy on dental insurance?"

    Your Response:
    ```json
    {{
      "reasoning_steps": ["The user is asking about dental insurance.", "I will scan the entire policy document for 'dental' or 'insurance'.", "These terms are not present in the provided HR policy.", "Therefore, the policy does not contain this information."],
      "answer": "The provided HR policy document does not contain information about dental insurance.",
      "source_section": "Not Found",
      "friendly_response": "I couldn't find any information about dental insurance in the current HR policy document. For details on benefits, it would be best to check the benefits portal or contact the HR department directly."
    }}
    ```
    ---

    Now, answer the following user question based on the HR Policy provided.

    HR Policy:
    ---
    {hr_policy}
    ---

    User Question: "{user_question}"
    """

    try:
        response = model.generate_content(prompt)
        # The response text might be enclosed in ```json ... ```, so we clean it up.
        cleaned_response_text = response.text.strip().lstrip("```json").rstrip("```").strip()
        
        response_json = json.loads(cleaned_response_text)
        return response_json.get("friendly_response", "I'm sorry, I couldn't formulate a friendly response.")

    except json.JSONDecodeError:
        # Fallback if the model does not return valid JSON
        return f"I'm sorry, I had trouble processing the information. Here is the raw data: {response.text}"
    except Exception as e:
        return f"An error occurred: {e}"

if __name__ == "__main__":
    hr_policy_text = load_hr_policy()

    print("HR Policy Chatbot. Type 'exit' to quit.")
    while True:
        question = input("You: ")
        if question.lower() == 'exit':
            break

        response = get_chatbot_response(hr_policy_text, question)
        print(f"Chatbot: {response}")
