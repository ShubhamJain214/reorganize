from agents import orchestration_agent

if __name__ == "__main__":

    print(f"reorganize files and folder, provide folder path:")
    user_input = input("You: ").strip()

    result = orchestration_agent(rf"provide all files and folders under folder {user_input}")
    if result["status"] == "DONE":
        print(f'\n {result["final_response"]}')