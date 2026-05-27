import sys

class Logger:
    BLUE = "\033[94m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    RESET = "\033[0m"

    def info(self, message: str):
        print(f"{self.BLUE}INFO:{self.RESET} {message}")

    def success(self, message: str):
        print(f"{self.GREEN}SUCCESS:{self.RESET} {message}")

    def warn(self, message: str):
        print(f"{self.YELLOW}WARNING:{self.RESET} {message}")

    def error(self, message: str):
        print(f"{self.RED}ERROR:{self.RESET} {message}", file=sys.stderr)


log = Logger()
