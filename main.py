import google.generativeai as genai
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
    When answering, maintain a warm and professional tone.

    HR Policy:
    ---
    {hr_policy}
    ---

    User Question: {user_question}
    """

    try:
        response = model.generate_content(prompt)
        return response.text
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
