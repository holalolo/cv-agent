"""A fake AI model that follows a script. Free, fast, and always the same."""
from google.genai import types


def use_tool(name, **args):
    """The fake model asks for a tool."""
    return _answer(types.Part(function_call=types.FunctionCall(name=name, args=args)))


def say(text):
    """The fake model writes its final sentence."""
    return _answer(types.Part(text=text))


def _answer(part):
    return types.GenerateContentResponse(
        candidates=[types.Candidate(content=types.Content(role="model", parts=[part]))],
        usage_metadata=types.GenerateContentResponseUsageMetadata(
            prompt_token_count=700, candidates_token_count=40),
    )


def follow_script(*moves):
    """Give the moves one by one. An exception in the list is raised."""
    moves = iter(moves)

    def ask_model(messages):
        move = next(moves)
        if isinstance(move, Exception):
            raise move
        return move

    return ask_model
