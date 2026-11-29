# Text Chart Generator
Text Chart Generator microservice for PNW Monoliths CS361.

Takes a list of labels and a list of numbers and sends back a bar chart made of plain text,
so a terminal program can show trends without any graphics. The biggest number gets the
longest bar and the rest are sized to match. Uses Python and Flask.

- Endpoint: `POST http://localhost:5046/chart`
- Communication: REST API (JSON in, JSON out)

## Running it

1. Open a terminal in this folder
2. Make a virtual environment: `python -m venv .venv`
3. Turn it on: `.venv\Scripts\activate` on Windows, or `source .venv/bin/activate` on Mac/Linux
4. Install Flask: `python -m pip install -r requirements.txt`
5. Start the service:
```sh
cd src
python app.py
```
The service runs at http://localhost:5046

## How to request data

Send a `POST` to `/chart` with a JSON body:

| Field | Required | What it is |
| ----- | -------- | ---------- |
| `labels` | yes | list of text labels, one per bar |
| `values` | yes | list of numbers (0 or more), same length as `labels` |
| `width` | no | how long the longest bar is, a whole number from 1 to 100. Default is 20 |
| `char` | no | the character the bars are made of. Default is `#` |

Example request (Python):

```python
import json
import urllib.request
import urllib.error

# labels and values are required, width and char are optional
body = {
    "labels": ["Oct 12", "Oct 16", "Oct 19"],
    "values": [135, 155, 185],
    "width": 20,
    "char": "#"
}

request = urllib.request.Request("http://localhost:5046/chart", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"}, method="POST")
```

## How to receive data

The chart comes back in the response to the same request.

- Success: `200` with JSON `{"chart": "<the chart text>"}`. The chart has one line per label,
  and each line is the label, the bar, and the number. Lines are split with `\n`.
- Failure: `400` with JSON `{"error": "<what went wrong>"}`. This happens when:
  - `labels` or `values` is missing, empty, or not a list
  - `labels` and `values` are different lengths
  - a value isn't a number or is negative
  - `width` isn't a whole number from 1 to 100
  - `char` isn't exactly one character

Example of receiving (Python):

```python
try:
    with urllib.request.urlopen(request) as response:
        data = json.loads(response.read().decode("utf-8"))
        print(data["chart"])

except urllib.error.HTTPError as error:
    # 400 errors end up here, the body has the error message
    problem = json.loads(error.read().decode("utf-8"))
    print(error.code, problem["error"])
```

That prints:
```
Oct 12  ###############       135
Oct 16  #################     155
Oct 19  ####################  185
```

The full test program is in `test_program.py`. Start the service, then run
`python test_program.py` from this folder. It runs the cases for both user stories and some
bad requests, and prints PASS or FAIL for each one.

## UML sequence diagram

```mermaid
sequenceDiagram
    actor Client as Test program
    participant API as text-chart-generator

    Client->>API: POST /chart (JSON with labels and values)
    API->>API: chart() checks the request

    alt valid request
        API->>API: make_chart() builds the bars
        API-->>Client: 200 JSON with chart text
    else bad request
        API-->>Client: 400 JSON error
    end
```
