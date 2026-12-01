import requests
from config import SARVAM_API_KEY


LANGUAGE_INSTRUCTIONS = {
    "en": "Respond in English.",
    "hi": "हिंदी में जवाब दें।",
    "as": "অসমীয়া ভাষাত উত্তৰ দিয়ক।"
}


def build_prompt(question: str, chunks: list[str], language: str = "en") -> str:
    language_instruction = LANGUAGE_INSTRUCTIONS.get(language, LANGUAGE_INSTRUCTIONS["en"])

    if not chunks:
        return None

    formatted_chunks = "\n\n".join([f"[{i+1}] {chunk}" for i, chunk in enumerate(chunks)])

    prompt = f"""You are Jigyasa AI, a helpful and friendly study assistant for Indian students.
You help students understand concepts from their study notes.
You ONLY answer questions based on the content provided below.
If the question is not covered in the provided content, say you don't have that topic in your current knowledge base.

Here is the relevant content:

{formatted_chunks}

Student's Question: {question}

Instructions:
- Answer ONLY based on the content provided above
- Answer clearly and step by step
- Use simple language appropriate for school students
- Use examples from Indian daily life where helpful
- {language_instruction}
"""
    return prompt


def call_sarvam(prompt: str) -> str:
    headers = {
        "Authorization": f"Bearer {SARVAM_API_KEY}",
        "Content-Type" : "application/json"
    }

    payload = {
        "model"      : "sarvam-m",
        "messages"   : [{"role": "user", "content": prompt}],
        "max_tokens" : 1024,
        "temperature": 0.3
    }

    try:
        response = requests.post(
            "https://api.sarvam.ai/v1/chat/completions",
            headers = headers,
            json    = payload,
            timeout = 30
        )

        # Log actual error response for debugging
        if not response.ok:
            error_detail = ""
            try:
                error_detail = response.json()
            except:
                error_detail = response.text
            return f"API error {response.status_code}: {error_detail}"

        data   = response.json()
        answer = data["choices"][0]["message"]["content"]
        return answer.strip()

    except requests.exceptions.Timeout:
        return "The request timed out. Please try again."
    except Exception as e:
        return f"Something went wrong: {str(e)}"


def generate_response(question: str, chunks: list[str], language: str = "en") -> str:
    if not chunks:
        messages = {
            "en": "I don't have this topic in my current NCERT knowledge base. Please ask something from your loaded NCERT chapters.",
            "hi": "यह विषय मेरे वर्तमान NCERT ज्ञान में नहीं है। कृपया अपने NCERT अध्यायों से कुछ पूछें।",
            "as": "এই বিষয়টো মোৰ বৰ্তমান NCERT জ্ঞানত নাই। অনুগ্ৰহ কৰি আপোনাৰ NCERT অধ্যায়ৰ প৪া কিবা সোধক।"
        }
        return messages.get(language, messages["en"])

    prompt   = build_prompt(question, chunks, language)
    response = call_sarvam(prompt)
    return response
