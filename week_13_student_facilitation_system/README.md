# Student Facilitation System

Registration agent with planning, a dependency graph, replanning and an MCP server and client.

## Run
pip install -r requirements.txt
python main.py
python dependency_graph.py
python -m unittest test_agent -v
python mcp_client.py

Note: requirements pin mcp<2 because mcp 2.x removed FastMCP.
