from cvmate.cv_data import load_cv

chunks, motivation = load_cv()

print("number of chunks:", len(chunks))
print("types:", [c["type"] for c in chunks])
print("first chunk starts with:", chunks[0]["text"][:60])
print("motivation starts with:", motivation[:60])
