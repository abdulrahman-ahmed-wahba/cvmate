from cvmate.cv_data import load_cv

chunks, motivation = load_cv()

print("number of chunks:", len(chunks))
print("first chunk starts with:", chunks[0][:60])
print("motivation starts with:", motivation[:60])
