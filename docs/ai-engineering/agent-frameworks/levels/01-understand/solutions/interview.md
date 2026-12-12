# Interview solution

An AI agent is a program in which a language model chooses which tools to call and when the task is done. The program runs each tool and returns the result to the model, in a loop. An agent framework provides this loop, builds tool descriptions from functions, keeps the state and offers approval or permission settings. I still write the tools and the instructions. Limits on risky actions belong in code or configuration: remove the tool or require approval, because a prompt can be ignored.
