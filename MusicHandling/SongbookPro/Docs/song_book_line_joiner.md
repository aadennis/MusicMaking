# SongBookPro Line Joiner

The SongBookPro Line Joiner is a browser-based utility that joins pairs of
chord and lyric lines horizontally. It preserves the spacing within each
chord/lyric pair, creating a compact layout for pasted song text.

Open `Code/song_book_line_joiner.html` in a browser. No server or installation
is required.

## Input format

Enter lines in alternating pairs:

```text
E                            A
 There's something happening here
        E                A
What it is ain't exactly clear
          E                   A
There's a man with a gun over there
        E                 A
Telling me I got to beware
```

Blank lines are ignored. The utility treats each pair as a chord/lyric
rectangle:

1. The first line contains the chord placement.
2. The second line contains the corresponding lyric.
3. The next pair is considered the next rectangle.

## Controls

- **Gap between rectangles:** Number of spaces inserted between rectangles.
- **Merge count:** Number of rectangles to place on each output line. Choose
  two, three, or four.
- **Process:** Generates the joined output.
- **Copy Output:** Copies the generated text to the clipboard.

The status below the panels reports how many rectangles were generated.

## How it works

For every pair of non-blank lines, the utility creates a fixed-width rectangle:

- The rectangle width is the length of the longer of the two lines.
- The chord line is padded on the right with spaces.
- The lyric line is padded on the right with spaces.

Rectangles are joined in groups according to the selected merge count. For
joining lyric text after the first rectangle, the utility trims leading spaces
from that rectangle and adds a comma-space separator.

## Example

With a merge count of `2` and a gap of `4`, two chord/lyric pairs are placed
side by side in the output. The process runs automatically when the page loads
and can be rerun after changing an input or control.
