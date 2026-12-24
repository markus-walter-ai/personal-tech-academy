# Interview solution

I start with the situation. If the caller needs the answer now, I use a direct call. For one receiver with slow work or peaks, I use SQS. For several independent receivers, I use EventBridge with one SQS queue per receiver. For continuous data with several readers or repeated reading, I use Kinesis. For fixed steps with undo, I use Step Functions. I name the price of each choice. For one small team, function calls in one application are often enough.
