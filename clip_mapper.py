def map_keywords(prompt):
    prompt = prompt.lower()

    mappings = {
        "tank": "military tank footage",
        "helicopter": "military helicopter footage",
        "army": "army soldiers marching",
        "algeria": "algerian army footage",
        "soldier": "soldier training",
        "city": "city b roll",
        "football": "football player highlights",
        "car": "car driving cinematic"
    }

    results = []
    for key in mappings:
        if key in prompt:
            results.append(mappings[key])

    return results
