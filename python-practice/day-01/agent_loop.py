from argparse import Action


class FakeModel:
    def next_action(self, messages: list[dict])-> dict:
        if messages[-1]["role"] == "tool":
            return {
                "type": "final",
                "answer": messages[-1]["content"],
            }

        return {
            "type": "tool_call",
            "name": "campaign_lookup",
            "arguments": {"campaign_id": "summer"},

        }


def campaign_lookup(campaign_id: str)-> dict:
    campaigns = {
        "summer": {"clicks": 120, "impressions": 4000}

    }
    return campaigns.get(campaign_id, {})


def execute_tool(tool, arguments: dict, max_attempts: int = 3):

    if max_attempts <=0:
        raise ValueError

    for attempt in range(0, max_attempts):
        try:
            result  = tool(**arguments)
            return result

        except TimeoutError:
            if attempt == max_attempts - 1:
                raise TimeoutError
    

Tools = {
    "campaign_lookup": campaign_lookup,
}


def trim_memory(messages: list[dict], budget: int)-> list[dict]:
    system_size = len(messages[0]["content"].split())

    if system_size > budget:
        raise ValueError("System Message exceeds the token limit")

    remaining_budget = budget - system_size

    kept_pairs = []
    result = [messages[0]]
    for i in range(len(messages) - 2, 0, -2):
        pair = messages[i:i+2]

        pair_size= len(pair[0]["content"].split())+len(pair[1]["content"].split())

        if remaining_budget >= pair_size:
            remaining_budget -= pair_size
            kept_pairs.insert(0,pair)

        else:
            break
    
    for pair in kept_pairs:
        result.extend(pair)

    return result

        
    

def run_agent(task: str, model, tools: dict, max_steps:int = 3):
    messages = [
    {"role": "system", "content": "You help marketers"},  # 3
    {"role": "user", "content": "Check summer"},          # 2
    {"role": "assistant", "content": "Summer looks good"},# 3
    {"role": "user", "content": "Check winter"},          # 2
    {"role": "assistant", "content": "Winter needs work"},# 3
]

    for step in range(max_steps):
        action = model.next_action(messages)
        
        if action["type"] == "final":
            return action["answer"]

        elif action["type"] == "tool_call":
            tool_name = action["name"]

            if tool_name not in tools:
                raise ValueError(f"Unknown tool: {tool_name}")
            tool = tools[tool_name]

            result = tool(**action["arguments"])

            messages.append({
                "role": "tool",
                "content": "results"
            })
        else:
            raise ValueError(f"Unknown Action Type: {action["type"]}")


    raise RuntimeError("Step limit exceeded!!")





            

            


