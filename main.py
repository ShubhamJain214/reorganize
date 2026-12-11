from agents import orchestration_agent
from config import GREEN, DARK_CYAN, DARK_PURPLE, BOLD, RESET

if __name__ == "__main__":

    print(f"{GREEN}Reorganize files and folder, provide folder path:{RESET}")
    dir_path = input("You: ").strip()
    input_prompt = f"""Explore files under Directory: {DARK_CYAN}{BOLD}{dir_path}{RESET}{GREEN}.
Analyse the content and categorize based on the content of the files.
Reorganize files under same category folder. 
multiple files can be placed in same folder.
Always pass Directory.
Lastly verify the intent is done or not."""

    print(f'\n{GREEN}========= Internal Response ======================================================================================{RESET}')
    result = orchestration_agent(f"{input_prompt}")
    try:
        if result["status"]:
            print(f'\n{GREEN}========= Final Response ========================================================================================={RESET}')
            print(f'{BOLD}{DARK_PURPLE}{result["final_response"]}{RESET}')
            print(f'\n{GREEN}=================================================================================================================={RESET}')
    except Exception as e:
        print(f"Exception: {e}, result: {result}")