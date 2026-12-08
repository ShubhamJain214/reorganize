from agents import orchestration_agent

if __name__ == "__main__":

    print(f"reorganize files and folder, provide folder path:")
    user_input = input("You: ").strip()
    # user_input = r"Provide category for files under folder C:\Users\...\TestFolder"

    print(f'\n========= Internal Response ======================================================================================')
    result = orchestration_agent(rf"{user_input}")
    try:
        if result["status"]:
            print(f'\n========= Final Response =========================================================================================')
            print(f'{result["final_response"]}')
            print(f'\n==================================================================================================================')
    except Exception as e:
        print(f"Exception: {e}, result: {result}")