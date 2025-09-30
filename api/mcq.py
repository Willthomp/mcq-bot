import os
import re
import random
import asyncio
from telegram import Bot, Poll
from google import genai

BOT_TOKEN = os.getenv("BOT_TOKEN")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
CHAT_LISTT = os.getenv("CHAT_LISTT", "@upsc_ssc_mcq").split(",")

bot = Bot(token=BOT_TOKEN)
client = genai.Client(api_key=GOOGLE_API_KEY)

topics = ["History", "Geography", "Science", "Polity"]

async def post_mcq():
    topic = random.choice(topics)
    prompt = f"""
Generate a SSC themed, strictly factual and easy exam type multiple-choice question on the topic "{topic}". 
The question must be based on direct general knowledge, no reasoning and analysis.

Output ONLY the following Python variables, strictly nothing else:

question = "..."
options = ["Option1", "Option2", "Option3", "Option4"]
correct_answer = "..."

The correct_answer must strictly match exactly one of the options. 
Do NOT include explanations, extra text, or numbering. 
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    text = response.text
    question_match = re.search(r'question\s*=\s*"(.*?)"', text, re.DOTALL)
    options_match = re.search(r'options\s*=\s*\[(.*?)\]', text, re.DOTALL)
    answer_match = re.search(r'correct_answer\s*=\s*"(.*?)"', text, re.DOTALL)

    if question_match and options_match and answer_match:
        question = question_match.group(1).strip()
        options = [opt.strip().strip('"') for opt in options_match.group(1).split(',')]
        correct_answer = answer_match.group(1).strip()

        for chat_id in CHAT_LISTT:
            await bot.send_poll(
                chat_id=chat_id,
                question=question,
                options=options,
                type=Poll.QUIZ,
                correct_option_id=options.index(correct_answer),
                is_anonymous=True
            )
        return {"status": "MCQ posted", "topic": topic}
    else:
        return {"status": "Failed to parse", "raw": text}

def handler(request):
    return asyncio.run(post_mcq())
