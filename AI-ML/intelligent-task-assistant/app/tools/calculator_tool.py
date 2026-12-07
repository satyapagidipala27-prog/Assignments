
def calculate(a: float, b: float, operation: str) -> float:
    """Perform a basic arithmetic operation."""
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        raise ValueError("a and b must be numbers")
    operations = {"add", "subtract", "multiply", "divide"}
    if operation not in operations:
        raise ValueError("Unsupported operation")
    if operation == "add":
        return float(a + b)
    if operation == "subtract":
        return float(a - b)
    if operation == "multiply":
        return float(a * b)
    if b == 0:
        raise ValueError("Division by zero is not allowed")
    return float(a / b)
