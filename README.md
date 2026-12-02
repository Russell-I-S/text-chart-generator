# text-chart-generator

Flask microservice that turns a list of labels and numbers into a bar chart made of plain text.

## Run

```sh
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
cd src
python app.py
```

Runs on http://localhost:5046. Test it with `python test_program.py` from this folder.

## How to request data

Send a `POST` to `/chart` with JSON:

| Field | Required | What it is |
| ----- | -------- | ---------- |
| `labels` | yes | list of text labels, one per bar |
| `values` | yes | list of numbers (0 or more), same length as `labels` |
| `width` | no | length of the longest bar, 1 to 100. Default 20 |
| `char` | no | the bar character. Default `#` |

```python
import json, urllib.request

body = {"labels": ["Oct 12", "Oct 16", "Oct 19"], "values": [135, 155, 185]}
request = urllib.request.Request("http://localhost:5046/chart", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"}, method="POST")
response = urllib.request.urlopen(request)
```

## How to receive data

The response is JSON with the chart in `"chart"`, one line per label.

```python
data = json.loads(response.read().decode("utf-8"))
print(data["chart"])
```

```
Oct 12  ###############       135
Oct 16  #################     155
Oct 19  ####################  185
```

Bad requests (lists missing or different lengths, a value that isn't a number, a bad width or char) get a 400 with `{"error": "..."}`.

## UML sequence diagram

```mermaid
sequenceDiagram
    actor Client as Test program
    participant API as text-chart-generator

    Client->>API: POST /chart (labels and values)
    API->>API: chart() checks the request
    alt valid request
        API->>API: make_chart() builds the bars
        API-->>Client: 200 JSON with chart text
    else bad request
        API-->>Client: 400 JSON error
    end
```
