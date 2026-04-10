#  OverStim - Controls sex toys based on the game Overwatch 2
#  Copyright (C) 2023-2025 cryo-es
#  Copyright (C) 2024-2026 Pharmercy69 <pharmercy69@protonmail.ch>
#
#  This program is free software: you can redistribute it and/or modify
#  it under the terms of the GNU Affero General Public License as
#  published by the Free Software Foundation, either version 3 of the
#  License, or (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU Affero General Public License for more details.
#
#  You should have received a copy of the GNU Affero General Public License
#  along with this program.  If not, see <https://www.gnu.org/licenses/>.
#
#  SPDX-License-Identifier: AGPL-3.0-or-later

import os
import shutil
import string
from typing import NamedTuple

from markdown_it import MarkdownIt

directory_in = "docs"
directory_out = "html"
html_template = "template.html"
version_filename = os.path.join("overstim", "version.txt")


class Page(NamedTuple):
    name: str
    name_short: str
    href: str
    title: str
    title_short: str
    content_md: str


def main() -> None:
    print(f"Current working directory | {os.getcwd()}")

    # Get the HTML template
    print(f"Read | {html_template}")
    with open(html_template) as file:
        template_raw = file.read()
    template = string.Template(template_raw)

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

    # Load pages
    pages: list[Page] = []
    md = MarkdownIt("commonmark")
    md.enable("table")
    for filename in os.listdir(directory_in):

        # Read markdown file
        name, extension = os.path.splitext(filename)
        if extension != ".md":
            continue
        name_short = name.partition("_")[2]
        href = "" if name_short == "home" else name_short
        file_path = os.path.join(directory_in, filename)
        print(f"Read | {file_path}")
        with open(file_path) as file:
            content_md = file.read()

        # Extract title
        title = content_md.partition("\n")[0]
        title = title.strip("#").strip()
        title_short = title.partition("-")[2]
        title_short = title_short.strip()

        # Save to pages list
        pages.append(Page(name, name_short, href, title, title_short, content_md))

    # Create pages
    for page in pages:

        # Generate header
        header_parts = ["<p>"]
        for index, page_ in enumerate(pages):
            if page_.name == page.name:
                header_parts.append("<b>")
            header_parts.append(f'<a href="/{page_.href}">{page_.title_short}</a>')
            if page_.name == page.name:
                header_parts.append("</b>")
            if index != len(pages) - 1:
                header_parts.append(" | ")
        header_parts.append("</p>")
        header_html = "".join(header_parts)

        # Convert to HTML
        content_html = md.render(page.content_md)

        # Replace inline links
        for page_ in pages:
            content_html = content_html.replace(f"{page_.name}.md", f"/{page_.href}")

        # Replace version number
        if page.name_short == "download":
            content_html = content_html.replace("X.Y.Z", version)

        # Write output page
        output = os.path.join(directory_out, f"{page.name_short}.html")
        print(f"Write | {output}")
        page_html = template.substitute({
            "title": page.title,
            "navigation": header_html,
            "content": content_html})
        with open(output, "w") as file:
            file.write(page_html)

    # Copy remaining files in input directory
    for filename in os.listdir(directory_in):
        if not filename.endswith(".png"):
            continue

        file_path = os.path.join(directory_in, filename)
        output = os.path.join(directory_out, filename)

        print(f"Copy | {file_path} | {output}")
        shutil.copy(file_path, output)

    # Copy style sheet
    file_path = "style.css"
    output = os.path.join(directory_out, "style.css")
    print(f"Copy | {file_path} | {output}")
    shutil.copy(file_path, output)

    # Copy favicon
    file_path = r"assets\icon.ico"
    output = os.path.join(directory_out, "favicon.ico")
    print(f"Copy | {file_path} | {output}")
    shutil.copy(file_path, output)


if __name__ == "__main__":
    main()
