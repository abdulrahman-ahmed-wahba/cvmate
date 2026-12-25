from cvmate.chunker import find_numbers


def check_numbers(answer, excerpts):
    source = "\n".join(excerpts)
    invented = find_numbers(answer) - find_numbers(source)
    return sorted(invented)
