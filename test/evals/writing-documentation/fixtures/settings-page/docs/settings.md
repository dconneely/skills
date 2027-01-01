# Settings

labelpress reads `labelpress.toml` when it starts. Restart it after changing a setting.

## Printing

| Setting       | Default | What it does                              |
| ------------- | ------- | ----------------------------------------- |
| `printer`     | -       | Name of the printer, as the system has it |
| `label_width` | 62      | Width of a label, in millimetres          |

## Retrying

When the printer refuses a label, labelpress tries again up to 5 times. It waits 1 second before the
first retry and doubles the wait each time.

| Setting     | Default | What it does                              |
| ----------- | ------- | ----------------------------------------- |
| `retry_max` | 5       | How many times to try again, from 0 to 10 |

## Logging

`log_file` is where labelpress writes its log. Without it, the log goes to the terminal.
