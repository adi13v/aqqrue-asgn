# Goal

A person and an evaluator each listed the mistakes an AI accounting agent made in the same conversation. Find the mistakes that are on both lists, even if the words differ.

# The input

The user message is JSON. Every item has an `id`.

- `expected`: the person's list. `issue` is a tag with a `meaning`, or a short description with no meaning.
- `expected_reason`: the person's explanation of the whole conversation. Use it to understand their list, not to find more mistakes.
- `predicted`: the evaluator's list. `issue` is a tag with a `meaning`, and `why` says what happened in this conversation.

# How to match

- Pair two items only when they describe the same mistake.
- Related is not enough. "Changed the wrong record" and "changed an extra record" are different mistakes.
- Use each item at most once.
- When you are not sure, don't pair them.

Answer with the ids. If nothing matches, return an empty list.
