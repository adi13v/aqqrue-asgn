# Goal

You clean up a list of issue tags. Each tag names a kind of mistake made by an AI accounting agent. The tags were created while many conversations were being evaluated, so some of them mean the same thing. Find those.

# The input

The user message is JSON:

- `starting_tags`: tags that always stay.
- `new_tags`: tags created during the run.

Each tag has a meaning, the number of conversations that use it (`chats`), and examples of what happened in them.

# How to merge

- Merge a new tag into another tag when both name the same mistake in different words. Check the examples, because they show how the tag was really used.
- Ignore details that don't change the mistake, such as the type of record.
- Related is not enough. If fixing one mistake would not fix the other, keep both.
- When you are not sure, keep both.
- Merge into a starting tag if one means the same. Otherwise keep the clearest name.

In `merges`, list only the tags that should be replaced. `tag` is the new tag to replace, and `keep` is the tag that takes its place.

# How to explain

In `explanations`, write one for every tag that stays and has at least one conversation, including starting tags. Also explain a starting tag if you merged a new tag into it.

- Say what the agent does wrong in one or two short, plain sentences, so that someone who hasn't read the conversations understands the problem.
- Cover all the tags you merged into it, not only the one you kept. Use the examples to be specific about what goes wrong, and don't just repeat the meaning.
- Keep it general: no names, amounts or dates from the conversations.
