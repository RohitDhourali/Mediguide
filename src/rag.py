from src.search import retrieve
from src.llm.llama import generate


def ask(question: str):
    context = retrieve(question)
    answer = generate(question, context)
    return answer


def main():
    print("===================================")
    print("      Mediguide RAG Assistant")
    print("Type 'exit' to quit.")
    print("===================================\n")

    while True:
        question = input("Ask a question: ")

        if question.lower() == "exit":
            print("Goodbye!")
            break

        answer = ask(question)
        print("\nAnswer:\n")
        print(answer)
        print()


if __name__ == "__main__":
    main()