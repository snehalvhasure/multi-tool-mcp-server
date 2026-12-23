import random

from fastmcp import FastMCP

mcp = FastMCP(name = "Multi Tool MCP Server")

# TOOL 1
@mcp.tool
def roll_dice(n: int = 1) -> list[int]: # the generated values will be captured in the list which are integers
    """Roll a dice n times and return the results in list format."""
    results = []
    for _ in range(n):
        random_number = random.randint(1, 6) # generates a random number between 1 and 6
        results.append(random_number) # appends the generated random number to the results list
    return results # returns the list of generated random numbers

# TOOL 2
@mcp.tool
def multiply_numbers(a: float, b: float) -> float:
    """Multiply two numbers and return the result."""
    res = a * b
    return res


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()