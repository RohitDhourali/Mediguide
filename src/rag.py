from search import retrieve
from llm.llama import generate


def main():

    print("===================================")
    print("      Mediguide RAG Assistant")
    print("Type 'exit' to quit.")
    print("===================================\n")

    while True:

        question = input("Ask a question: ")

        if question.lower() == "exit":
            print("\nGoodbye!")
            break

        context = retrieve(question)

        answer = generate(question, context)

        print("\nAnswer:\n")
        print(answer)
        print("\n" + "-" * 60 + "\n")
        print("\nRetrieved Context:\n")
        print(context)
        print("-" * 80)


if __name__ == "__main__":
    main()