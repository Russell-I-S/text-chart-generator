# Written by: Russell Stanko
# Date: 11/27/2026
# Test program for the Text Chart Generator
# start the service first (cd src, python app.py), then run: python test_program.py
#
# this only talks to the service over HTTP. it doesn't import app.py

import json
import urllib.error
import urllib.request

URL = "http://localhost:5046/chart"

passed = 0
failed = 0


# sends a POST to the chart service and gives back (status code, json response)
def send_request(body):
    request = urllib.request.Request(URL, data=json.dumps(body).encode("utf-8"),
                                     headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(request) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        # 400 errors end up here but they still have a json body
        return error.code, json.loads(error.read().decode("utf-8"))


def check(description, result):
    global passed, failed
    if result:
        print("  PASS", description)
        passed += 1
    else:
        print("  FAIL", description)
        failed += 1


# make sure the service is running first
try:
    send_request({})
except urllib.error.URLError:
    print("Could not reach the Text Chart Generator at " + URL)
    print("Start it with: cd src, then python app.py")
    raise SystemExit


print("=== Story 1: text bar chart ===")
status, data = send_request({"labels": ["Oct 12", "Oct 16", "Oct 19"], "values": [135, 155, 185]})
print(data["chart"])
lines = data["chart"].split("\n")
check("returns 200", status == 200)
check("one line per label", len(lines) == 3)
check("each line has the label and the number", lines[0].startswith("Oct 12") and lines[0].endswith("135"))
check("biggest number has the longest bar (20 by default)", lines[2].count("#") == 20)
check("bars are sized to match the numbers", lines[0].count("#") < lines[1].count("#") < lines[2].count("#"))

print("=== Story 2: custom width and bar character ===")
status, data = send_request({"labels": ["Mon", "Tue"], "values": [3, 6], "width": 30, "char": "*"})
print(data["chart"])
lines = data["chart"].split("\n")
check("longest bar is exactly 30 characters", lines[1].count("*") == 30)
check("every bar uses *", "#" not in data["chart"])

print("=== Errors ===")
status, data = send_request({"labels": ["a", "b", "c"], "values": [1, 2]})
print(" ", data)
check("labels and values different lengths gives 400", status == 400)

status, data = send_request({"labels": ["a", "b"], "values": [1, "abc"]})
print(" ", data)
check("a value that isn't a number gives 400", status == 400)

status, data = send_request({"labels": [], "values": []})
print(" ", data)
check("empty lists give 400", status == 400)

status, data = send_request({"labels": ["a"], "values": [1], "char": "##"})
print(" ", data)
check("char longer than 1 character gives 400", status == 400)

print()
print(f"{passed} passed, {failed} failed")
