#  OverStim - Controls sex toys based on the game Overwatch 2
#  Copyright (C) 2023-2025 cryo-es
#  Copyright (C) 2024-2025 Pharmercy69 <pharmercy69@protonmail.ch>

import os
import shutil
import subprocess

directory_in = "docs"
directory_out = "html"
temporary_header = os.path.join(directory_out, "header.html")
include_in_header = os.path.join(directory_in, "include_in_header.html")
version_filename = "overstim\\version.txt"
pandoc_exe = r"C:\Program Files\Pandoc\pandoc.exe"

pandoc_options = [
    "--standalone",
    "--variable=mainfont=Sans-Serif",
    "--variable=fontcolor=white",
    "--variable=linkcolor=#FE0080",
    "--variable=monobackgroundcolor=#363636",
    "--variable=backgroundcolor=#1E1E1E",
    "--variable=maxwidth=38em",
    "--lua-filter=links_to_html.lua",
    f"--include-in-header={include_in_header}",
    f"--include-before-body={temporary_header}",
]

pages = [
    ("home", "Home"),
    ("getting_started", "Getting started"),
    ("download", "Download"),
    ("community", "Community"),
    ("source_code", "Source code"),
    ("contact", "Contact"),
]


def main() -> None:
    print(f"Current working directory | {os.getcwd()}")

    # Get version number
    print(f"Read | {version_filename}")
    with open(version_filename) as file:
        version = file.read()

    # Clear the output directory
    if not os.path.exists(directory_out):
        os.mkdir(directory_out)
    for filename in os.listdir(directory_out):
        file_path = os.path.join(directory_out, filename)
        print(f"Delete | {file_path}")
        os.unlink(file_path)

    # Create pages
    for page, title in pages:

        # Generate header
        print(f"Generate | {temporary_header}")
        with open(temporary_header, "w") as file:
            file.write("<nav>")
            file.write("<p>")
            for index, (page_, title_) in enumerate(pages):
                if page_ == page:
                    file.write("<b>")
                file.write(f'<a href="{page_}.html">{title_}</a>')
                if index != len(pages) - 1:
                    file.write(" | ")
                if page_ == page:
                    file.write("</b>")
            file.write("</p>")
            file.write('<hr style="border-top: 2px solid gray;">')
            file.write("</nav>")

        # Generate HTML
        file_path = os.path.join(directory_in, f"{page}.md")
        output = os.path.join(directory_out, f"{page}.html")
        args = [pandoc_exe]
        args.extend(pandoc_options)
        args.extend([file_path, "-o", output])
        print(f"Run | {' '.join(args)}")
        completed_process = subprocess.run(args, shell=True)
        completed_process.check_returncode()

        # Replace version number
        if page == "download":
            print(f"Replace version | {output} | {version}")
            with open(output, "r", encoding="utf_8") as file:
                content = file.read()
            new_content = content.replace("X.Y.Z", version)
            with open(output, "w", encoding="utf_8") as file:
                file.write(new_content)

    # Delete temporary header
    print(f"Delete | {temporary_header}")
    os.unlink(temporary_header)

    # Copy remaining files in input directory
    for filename in os.listdir(directory_in):
        if not filename.endswith(".png"):
            continue

        file_path = os.path.join(directory_in, filename)
        output = os.path.join(directory_out, filename)

        print(f"Copy | {file_path} | {output}")
        shutil.copy(file_path, output)

    # Copy favicon
    file_path = r"assets\icon.ico"
    output = os.path.join(directory_out, "favicon.ico")
    print(f"Copy | {file_path} | {output}")
    shutil.copy(file_path, output)


if __name__ == "__main__":
    main()
