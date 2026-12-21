"""The formats the Indevlin applications read and write, each defined by the application that owns it.

    common       reading and writing TOML, front matter and JSON; format stamps
    pressroom    site.toml, pages, the site's folders; the commands Pressroom takes
    cutaway      cutaway.json and a scene's manifest; the commands Cutaway takes
    proprietor   the catalog and the brand
    igs          a game's manifest and folders; the commands IGS takes

Definitions only: dataclasses, reading, checking, writing, paths and format numbers. Nothing here
renders, and nothing imports a window toolkit.
"""
