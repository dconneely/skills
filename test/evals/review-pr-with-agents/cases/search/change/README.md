# search

Finds notes by word. `index.find("tide")` gives the names of the notes that hold the word, and
`index.find("tide", lang="cy")` only those in one language. The command builds one index, answers
its requests and exits.

An answer is kept, so that asking again is fast. Adding, changing or removing a note drops the kept
answers.
