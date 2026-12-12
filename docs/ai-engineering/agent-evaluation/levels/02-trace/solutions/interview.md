# Interview solution

Each trial gives a transcript and a final state. Code graders check the outcome in the state and hard rules on the path, such as forbidden tools or call limits, not one exact sequence. For open text a model grader uses a specific rubric, reasons first and ends with a fixed verdict that code parses. I run several trials and report pass@k for 'can it do it' and pass^k for 'does it do it every time', which matters for customer-facing agents. I read failing and some passing transcripts and compare model grades with human grades to find broken graders.
