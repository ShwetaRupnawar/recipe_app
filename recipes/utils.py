import re


def format_recipe_steps(instructions):
    """
    Convert one long paragraph into nicely formatted recipe steps.
    """

    if not instructions:
        return []

    text = instructions.replace("\n", " ")

    # Split after periods
    steps = re.split(r'(?<=[.!?])\s+', text)

    final_steps = []

    for step in steps:

        step = step.strip()

        if len(step) < 8:
            continue

        final_steps.append(step)

    return final_steps