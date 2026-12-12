# Quiz solution

A digest is a SHA-256 fingerprint of the image content. It always means exactly the same bytes. A tag such as `:1.4` or `:latest` can be moved to new content by a later push, so a deployment by digest runs exactly what was tested.
