from agents import orchestration_agent

if __name__ == "__main__":

    print(f"Reorganize files and folder, provide folder directory path:")
    dir_path = input("You: ").strip()
    input_prompt = rf"""Explore files under Directory: {dir_path}.
    Analyse the content and categorize based on the content of the files.
    Reorganize files under same category folder. 
    multiple files can be placed in same folder.
    Always pass Directory."""

    print(f'\n========= Internal Response ======================================================================================')
    result = orchestration_agent(rf"{input_prompt}")
    try:
        if result["status"]:
            print(f'\n========= Final Response =========================================================================================')
            print(f'{result["final_response"]}')
            print(f'\n==================================================================================================================')
    except Exception as e:
        print(f"Exception: {e}, result: {result}")