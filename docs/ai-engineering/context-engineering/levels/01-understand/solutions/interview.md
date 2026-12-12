# Interview solution

Context engineering decides what the model sees in each request: instructions, tools, history, tool results and retrieved data. It matters for agents because every turn adds text, and each token costs money, adds latency and can hide the important facts. I keep instructions and tools clear and short, clear old tool results, compact old turns into a summary and use subagents for large subtasks. Lasting facts go to notes and large or changing data is fetched just in time by tools.
