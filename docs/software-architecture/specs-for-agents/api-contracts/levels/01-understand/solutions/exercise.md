# Exercise solution

The order is invalid. `quantity` must be an integer, and 1.5 is not one.

Add `note: { type: string }` under `properties`. Do not add it to `required`.

The new optional field is safe. A required `note` breaks consumers, because they do not send it. The new name `amount` breaks them too.

The Mail Service reads the messages. Its file describes the action `receive`.
