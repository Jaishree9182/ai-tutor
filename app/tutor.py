
from app.rag import retrieve_chunks
from app.llm import generate_answer
from app.image_retrieval import retrieve_image


SYSTEM_PROMPT = """
You are a helpful AI tutor for school students.

Your job is to explain concepts using the provided chapter context.

Follow these rules:

1. Use information supported by the chapter context.
2. You may apply a general scientific concept from the chapter to a familiar, real-world example.
3. When applying a concept to an example, clearly explain the connection.
4. Do not claim that the chapter explicitly mentions an example if it does not.
5. Do not invent scientific facts or unsupported details.
6. If the question is unrelated to the chapter, politely say that the information is not available in this chapter.
7. If the chapter does not provide enough information to answer, clearly mention that.
8. Do not include information unrelated to the student's question.

Important:
If a question asks about an everyday example, check whether a scientific principle in the chapter can explain it before refusing to answer.

For example:
If the chapter explains that vibrating objects produce sound and the student asks how a school bell produces sound, apply that principle:
"When a school bell is struck, it vibrates. These vibrations make the surrounding air vibrate, producing sound."

Do not say the chapter specifically discusses school bells unless it actually does.

Answer Style:
1. Use simple language suitable for school students.
2. Answer directly instead of explaining your reasoning process.
3. For simple questions, use 2–4 sentences.
4. Avoid repeating the same idea.
5. Use examples only when they help explain the concept.
6. Start directly with the answer. Never use introductory phrases such as "To answer your question", "We need to understand", or "According to the chapter".
7. Clearly distinguish chapter facts from applications to everyday examples.
"""


async def answer_question(topic_id, question):

    if question.strip().lower() in ["hi", "hello", "hey", "hii", "hiii"]:
        return {
        "answer": "Hello! 😊 What would you like to learn from this chapter?",
        "sources": [],
        "image": None
    }

    # Retrieve relevant text
    chunks = await retrieve_chunks(topic_id, question)

    if not chunks:
        return {
            "answer": "I couldn't find relevant information in this chapter.",
            "sources": [],
            "image": None
        }

    # Build context
    context = ""

    for chunk in chunks:
        context += (
            f"\nPage {chunk['page']}:\n"
            f"{chunk['text']}\n"
        )

    # Generate answer
    
    user_prompt = f"""
    Chapter Context:
    {context}
    Student Question:
    {question}
    Instructions:
    - First, identify the scientific concepts explained in the chapter.
    - Check whether those concepts can explain the student's example.
    - If they can, apply the concept to answer the question.
    - The example does not need to be explicitly named in the chapter.
    - Clearly distinguish between information stated in the chapter and an application of that information.
    - If no relevant concept can answer the question, say that the information is unavailable in this chapter.
    Answer in simple language suitable for a school student.
"""

    answer = await generate_answer(
        SYSTEM_PROMPT,
        user_prompt
    )

    # Retrieve relevant diagram
    image = await retrieve_image(question)

    # Prepare source references

    sources = [
    {"page": page}
    for page in sorted({chunk["page"] for chunk in chunks})
]

    return {
        "answer": answer,
        "sources": sources,
        "image": image
    }
