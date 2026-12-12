# Exercise solution

- **Registry:** stores and delivers images; unaffected when a container is replaced.
- **Image:** the read-only package; stays the same.
- **Running process:** the container; a replacement starts a new one from the image, and its own writable files are lost.
- **Persistent order data:** lives outside, in a database or volume, so it survives replacement.
