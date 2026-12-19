"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state, tracking the conversation and accumulated metrics."""
    session: ClientSession
    asker_id: str
    tools: list[dict]
    conversation: list[types.Content]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    steps: list[dict]
    tool_results: list[dict]


async def model_step(state: State) -> State:
    """Call the AI model and update the state with its response.
    
    This node increments the AI call counter, calls Gemini with the current
    conversation and available tools, and accumulates tokens and steps.
    """
    state["ai_calls"] += 1
    
    # Call the AI model
    result = await call_model(state["conversation"], state["tools"])
    
    # Append the model's response to the conversation
    state["conversation"].append(result["content"])
    
    # Accumulate tokens
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    # Add this AI call to the steps
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    return state


async def tool_step(state: State) -> State:
    """Call the tools the model requested and update the state with results.
    
    This node extracts tool calls from the last model response, calls each tool
    through the MCP server, handles errors gracefully, and adds results to the
    conversation for the model to see.
    """
    # Get the last message (the model's response with tool calls)
    last_message = state["conversation"][-1]
    
    # Extract tool calls from the message parts
    tool_calls = [part.function_call for part in last_message.parts if part.function_call]
    
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        
        try:
            # Call the tool through MCP
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            # Tool failed; the model will see the error
            result = e
        
        duration = round(time.time() - start, 2)
        
        # Add to steps
        state["steps"].append(make_tool_step(call.name, result, duration))
        
        # Add to tool_results if successful
        if not isinstance(result, Exception):
            state["tool_results"].append({"name": call.name, "data": result})
        
        calls_and_results.append((call, result))
    
    # Create the tool reply message for Gemini
    tool_reply_message = tool_reply(calls_and_results)
    state["conversation"].append(tool_reply_message)
    
    return state


def should_continue(state: State) -> str:
    """Routing edge: decide whether to call tools or end.
    
    This edge checks the AI call limit and whether the model requested tools.
    It returns "tools" to route to the tool step, or END to finish.
    
    Important: This edge only decides routing. It does NOT modify state;
    LangGraph ignores state changes in edges.
    """
    # Stop if we've reached the limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Check if the last message has tool calls
    last_message = state["conversation"][-1]
    has_tool_calls = any(part.function_call for part in last_message.parts if part.function_call)
    
    if has_tool_calls:
        return "tools"
    else:
        return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Fetch the available tools from the MCP server
    tools = await list_tools(session)
    
    # Create the initial state
    initial_state: State = {
        "session": session,
        "asker_id": asker_id,
        "tools": tools,
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "steps": [],
        "tool_results": [],
    }
    
    # Build the StateGraph
    builder = StateGraph(State)
    
    # Add nodes (steps)
    builder.add_node("model", model_step)
    builder.add_node("tools", tool_step)
    
    # Set the entry point
    builder.set_entry_point("model")
    
    # Add conditional edge from model: goes to tools or END
    builder.add_conditional_edges("model", should_continue)
    
    # Add edge from tools back to model
    builder.add_edge("tools", "model")
    
    # Compile and run the graph
    graph = builder.compile()
    final_state = await graph.ainvoke(initial_state)
    
    # Extract the reply text from the last model message
    reply = ""
    for message in reversed(final_state["conversation"]):
        if message.role == "model":
            # Get text from parts, excluding thought parts
            reply = "".join(part.text for part in message.parts if part.text and not part.thought).strip()
            break
    
    # Return the result in the format handler.py expects
    return {
        "reply": reply,
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
