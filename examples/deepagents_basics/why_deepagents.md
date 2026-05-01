"""
================================================================================
 Concept 00 — Why DeepAgents? (LangChain vs LangGraph vs DeepAgents)
================================================================================

GOAL
----
Before writing a single agent, understand WHY DeepAgents exists and how it
differs from LangChain and LangGraph.

THE 3 LAYERS OF THE LANGCHAIN STACK
-----------------------------------

    +------------------------------------------------------+
    |                    DeepAgents                        |   <- Agent harness
    |  Planning · Files · Subagents · Memory · Permissions |      (this repo)
    +------------------------------------------------------+
    |                     LangGraph                        |   <- Runtime
    |   Durable graphs · State · Streaming · HITL          |
    +------------------------------------------------------+
    |                     LangChain                        |   <- Components
    |   Models · Tools · Prompts · create_agent()          |
    +------------------------------------------------------+


1) LangChain
   - The *components library*: models, tools, prompts, simple agents.
   - Use `create_agent(...)` for a basic ReAct-style tool-calling agent.
   - Best when:  task is simple, single-step or short multi-step.

2) LangGraph
   - The *runtime* under everything.
   - You design the agent as a graph of nodes and edges.
   - Best when:  you need full control, branching, custom workflows.

3) DeepAgents  (this repo)
   - A pre-built *agent harness* on top of LangChain + LangGraph.
   - Ships with batteries already included:
       * write_todos    -> automatic task decomposition
       * ls/read/write  -> virtual filesystem for huge context
       * task           -> spawn specialist subagents
       * memory store   -> long-term memory across threads
       * permissions    -> control file access
       * human-in-loop  -> require approval before sensitive ops
   - Best when:  task is complex, multi-step, long-running, needs planning.


WHEN TO USE WHAT  (quick decision guide)
----------------------------------------

    Question                                 -> Use
    ---------------------------------------- ------------
    "Just call a tool and reply"             -> LangChain
    "Custom branching workflow I designed"   -> LangGraph
    "Plan, delegate, manage long context"    -> DeepAgents



