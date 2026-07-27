
from Agents import AgentManager

def main():
    question = "Solve 2x + 4 = 10"
    print(f"Testing with question: {question}")
    result = AgentManager(question)
    print("Result keys:", list(result.keys()))
    print("\nHTML Solution:")
    print(result.get("html_solution"))
    print("\nStructured:")
    print(result.get("structured"))
    print("\nQuiz:")
    print(result.get("quiz"))

if __name__ == "__main__":
    main()
