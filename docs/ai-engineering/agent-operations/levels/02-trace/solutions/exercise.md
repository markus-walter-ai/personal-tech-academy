# Exercise solution

Model call 1: try 1 fails with 529, wait about 0.5 s; try 2 fails, wait about 1 s; try 3 succeeds. These retries come from the SDK's max_retries setting, not from an extra loop.

After the restart the checkpoint does not list the change, because the crash came before the save. The runner calls change_address again with the same request ID; the Order Service finds the ID and returns the stored result without a second change.

Model call 2: json.loads fails, so validation raises ValueError. The program sends the model a short message with the error and asks for the JSON decision again; if it fails again, it hands over to a person.

Streaming: the customer sees progress such as 'Changing the address of order 43...' instead of a silent page, so they do not reload and start a second session.
