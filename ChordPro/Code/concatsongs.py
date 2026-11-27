from pathlib import Path

def concat_txt_files(folder, output_file):
    folder = Path(folder)
    txt_files = sorted(folder.glob("*.txt"))

    separator = "-" * 60

    with open(output_file, "w", encoding="utf-8") as out:
        for file in txt_files:
            out.write(f"{separator}\n")
            out.write(f"FILE: {file.name}\n")
            out.write(f"{separator}\n\n")

            with open(file, "r", encoding="utf-8", errors="ignore") as f:
                out.write(f.read())

            out.write("\n\n")  # spacing between files

        # optional closing marker
        out.write(f"{separator}\nEND\n{separator}\n")


if __name__ == "__main__":

  print("File Path:", Path(__file__).absolute()) 
  print("Directory Path:", Path().absolute()) # Directory of current working directory, not __file__

  concat_txt_files(
        folder=r"RawLyricsIn",
        output_file=r"combined.txt"
  )