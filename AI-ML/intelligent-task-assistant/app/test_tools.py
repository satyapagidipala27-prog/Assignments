
from app.tools.registered_tools import tools
from app.tools.registered_tools import calculator_tool

for registered_tool in tools:
    print("Tool:", registered_tool.name)
    print("Description:", registered_tool.description)
    print("Input schema:", registered_tool.args_schema)
    print("-" * 50)

calculator_result = calculator_tool.invoke({
    "a": 100,
    "b": 200,
    "operation": "add",
})
print(calculator_result)
