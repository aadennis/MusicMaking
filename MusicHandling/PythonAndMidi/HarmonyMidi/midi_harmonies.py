import argparse
from pathlib import Path
import mido

MAJOR = [0, 2, 4, 5, 7, 9, 11]
MINOR = [0, 2, 3, 5, 7, 8, 10]

ROOTS = {
    "C": 0, "C#": 1, "Db": 1,
    "D": 2, "D#": 3, "Eb": 3,
    "E": 4, "F": 5, "F#": 6,
    "Gb": 6, "G": 7, "G#": 8,
    "Ab": 8, "A": 9, "A#": 10,
    "Bb": 10, "B": 11
}


def harmony_note(note, root, scale, steps):
    """Find a diatonic third (2 steps) or sixth (5 steps) above."""

    pitch_class = (note - root) % 12

    if pitch_class not in scale:
        raise ValueError(
            f"MIDI note {note} is outside the selected scale. "
            "Check the key or adjust this note manually."
        )

    degree = scale.index(pitch_class)
    target_degree = degree + steps

    interval = (
        scale[target_degree % 7]
        - scale[degree]
        + 12 * (target_degree // 7)
    )

    result = note + interval

    if not 0 <= result <= 127:
        raise ValueError("Harmony note outside MIDI pitch range")

    return result


def read_melody(mid):
    """Extract a monophonic melody with absolute tick positions."""

    merged = mido.merge_tracks(mid.tracks)
    notes = []
    metadata = []
    active = {}
    tick = 0

    for msg in merged:
        tick += msg.time

        if msg.is_meta:
            if msg.type not in ("end_of_track", "track_name"):
                metadata.append((tick, msg.copy(time=0)))
            continue

        if msg.type == "note_on" and msg.velocity > 0:
            key = (msg.channel, msg.note)

            if active:
                raise ValueError(
                    "Overlapping notes detected. "
                    "Input must contain one melody voice."
                )

            active[key] = (tick, msg.velocity)

        elif msg.type == "note_off" or (
            msg.type == "note_on" and msg.velocity == 0
        ):
            key = (msg.channel, msg.note)

            if key not in active:
                raise ValueError(f"Unmatched Note Off: {msg.note}")

            start, velocity = active.pop(key)
            notes.append((start, tick, msg.note, velocity))

    if active:
        raise ValueError("Some notes have no matching Note Off")

    if not notes:
        raise ValueError("No MIDI notes found")

    notes.sort(key=lambda n: n[0])
    return notes, metadata


def make_track(name, notes, channel):
    track = mido.MidiTrack()
    track.append(mido.MetaMessage("track_name", name=name, time=0))

    events = []

    for start, end, pitch, velocity in notes:
        events.append((
            start, 1,
            mido.Message(
                "note_on", channel=channel,
                note=pitch, velocity=velocity, time=0
            )
        ))
        events.append((
            end, 0,
            mido.Message(
                "note_off", channel=channel,
                note=pitch, velocity=0, time=0
            )
        ))

    events.sort(key=lambda e: (e[0], e[1]))

    previous = 0
    for tick, _, msg in events:
        track.append(msg.copy(time=tick - previous))
        previous = tick

    track.append(mido.MetaMessage("end_of_track", time=0))
    return track


def make_metadata_track(metadata):
    track = mido.MidiTrack()
    previous = 0

    for tick, msg in sorted(metadata, key=lambda x: x[0]):
        track.append(msg.copy(time=tick - previous))
        previous = tick

    track.append(mido.MetaMessage("end_of_track", time=0))
    return track


def main():
    parser = argparse.ArgumentParser(
        description="Create MIDI harmonies in thirds and sixths",
        epilog=(
            "Example: python a.py melody.mid --key G --mode minor "
            "--output melody_harmonies.mid"
        ),
    )

    parser.add_argument(
        "input",
        help="Input MIDI file path (required)"
    )
    parser.add_argument(
        "--key", default="G", choices=ROOTS.keys(),
        metavar="KEY",
        help="Root note; one of: C, C#/Db, D, D#/Eb, E, F, F#/Gb, "
             "G, G#/Ab, A, A#/Bb, B (default: G)"
    )
    parser.add_argument(
        "--mode", default="major",
        choices=["major", "minor"],
        help="Scale mode (default: major)"
    )
    parser.add_argument(
        "--output",
        default=None,
        metavar="FILE",
        help="Output MIDI file path (default: input name with "
             "'_harmonies' appended)"
    )

    args = parser.parse_args()

    source = Path(args.input)
    destination = (
        Path(args.output)
        if args.output
        else source.with_name(source.stem + "_harmonies.mid")
    )

    if source.resolve() == destination.resolve():
        parser.error("Output must differ from input")

    mid = mido.MidiFile(source)

    if mid.type == 2:
        parser.error("Type 2 MIDI files are not supported")

    melody, metadata = read_melody(mid)

    scale = MAJOR if args.mode == "major" else MINOR
    root = ROOTS[args.key]

    thirds = []
    sixths = []

    for start, end, pitch, velocity in melody:
        third = harmony_note(pitch, root, scale, 2)
        sixth = harmony_note(pitch, root, scale, 5)

        thirds.append((start, end, third, velocity))
        sixths.append((start, end, sixth, velocity))

    output = mido.MidiFile(
        type=1,
        ticks_per_beat=mid.ticks_per_beat
    )

    output.tracks.append(make_metadata_track(metadata))
    output.tracks.append(make_track("Original Melody", melody, 0))
    output.tracks.append(make_track("Thirds", thirds, 1))
    output.tracks.append(make_track("Sixths", sixths, 2))

    output.save(destination)

    print(f"Created: {destination}")
    print(f"Melody notes: {len(melody)}")
    print("Tracks: Original Melody, Thirds, Sixths")


if __name__ == "__main__":
    main()
    