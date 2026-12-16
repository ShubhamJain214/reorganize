from openai import OpenAI
from colorama import init, Fore, Back, Style

init(autoreset=True)

client = OpenAI(
    base_url="http://localhost:1234/v1", ## local url, port
    api_key="dummy" ## not required
)

model="<model>" ## local running model

# RED = "\033[91m"
# GREEN = "\033[92m"
# YELLOW = "\033[93m"
# BLUE = "\033[94m"
# DARK_PURPLE = "\033[35m"
# DARK_CYAN = "\033[36m"
# BOLD = "\033[1m"
# RESET = "\033[0m"

RED = Fore.RED
GREEN = Fore.GREEN
YELLOW = Fore.YELLOW
BLUE = Fore.BLUE
DARK_PURPLE = Fore.MAGENTA
DARK_CYAN = Fore.CYAN
BOLD = Style.BRIGHT
RESET = Style.RESET_ALL