"""Task 1: stateless baseline. One question in, one answer out. No tools."""
from llm import chat


def ask(question: str) -> str:
    return chat([
        {"role": "system", "content": "You are a helpful assistant. You have no tools."},
        {"role": "user", "content": question},
    ])


if __name__ == "__main__":
    question = "How many words are in the file notes.txt?"
    print("Question:", question)
    print("Answer:", ask(question))
