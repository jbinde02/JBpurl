import json
import tkinter as tk
from tkinter import ttk
import requests
from time import time
from pathlib import Path


log_file_path = Path("request_response.json")
class JBRequest:
    def __init__(self, method, url, query_params=None, headers=None, body=None):
        self.request_method = method
        self.request_url = url
        self.request_query_params = query_params if query_params else {}
        self.request_headers = headers if headers else {}
        self.request_body = body if body else {}

        self._response = None
        self.response_status_code = 0
        self.response_headers = {}
        self.response_text = ""
        self.response_content = bytes()

    @property
    def response(self):
        return self._response

    @response.setter
    def response(self, resp):
        self._response = resp
        self.response_status_code = resp.status_code
        self.response_headers = resp.headers
        self.response_text = resp.text
        self.response_content = resp.content

    def send(self):
        data = self.request_body
        if self.request_headers.get("content-type") == "application/json":
            data = json.dumps(self.request_body)
        self.response = requests.request(method=self.request_method, url=self.request_url, params=self.request_query_params, headers=self.request_headers, data=data)
    

def send_request():
    print("Gathering request information.")
    ### URL ###
    url = urlEntry.get()
    if url.strip() == "":
        print("No URL provided.")
        return
    ### Method ###
    method = methodComboBox.get()

    ## Query Parameters ###
    query_params = {}
    if queryParamsComboBox.get() == "Line":
        jbr = queryParamsText.get("1.0",'end-1c').split("\n")
        for line in jbr:
            if line.strip() == "":
                continue
            key, value = line.split(":")
            key = key.strip().lower()
            value = value.strip().lower()
            query_params.update({key: value})
    elif queryParamsComboBox.get() == "Raw":
        query_params = json.loads(queryParamsText.get("1.0",'end-1c'))

    ### Headers ###
    headers = {}
    if headersComboBox.get() == "Line":
        jbr = headersText.get("1.0",'end-1c').split("\n")
        for line in jbr:
            if line.strip() == "":
                continue
            key, value = line.split(":")
            key = key.strip().lower()
            value = value.strip().lower()
            headers.update({key: value})
    elif headersComboBox.get() == "Raw":
        headers = json.loads(headersText.get("1.0",'end-1c'))

    ### Body ###
    body = {}
    if headers.get("content-type") == "application/json":
        if bodyComboBox.get() == "Line":
            jbr = bodyText.get("1.0",'end-1c').split("\n")
            for line in jbr:
                if line.strip() == "":
                    continue
                key, value = line.split(":")
                key = key.strip()
                value = value.strip()
                body.update({key: value})
        elif bodyComboBox.get() == "Raw":
            body = json.loads(bodyText.get("1.0",'end-1c'))
    else:
        body = bodyText.get("1.0",'end-1c')

    ### Sending request ###
    print("Sending request.")
    jbr = JBRequest(method=method, url=url, query_params=query_params, headers=headers, body=body)
    jbr.send()

    # Log the request/response
    log_entry = {
            "request": {
                "method": jbr.request_method,
                "url": jbr.request_url,
                "query_params": jbr.request_query_params,
                "headers": jbr.request_headers,
                "body": jbr.request_body
            },
            "response": {
                "status_code": jbr.response_status_code,
                "headers": dict(jbr.response_headers),
                "text": jbr.response_text
            },
            "timestamp": time()
        }
    add_log(log_entry)

    print("Displaying response.")
    resultStatusText.delete("1.0", tk.END)
    resultStatusText.insert(tk.END, str(jbr.response_status_code))
    resultHeadersText.delete("1.0", tk.END)
    for header_key in jbr.response_headers:
        resultHeadersText.insert(tk.END, f"{header_key}: {jbr.response_headers[header_key]}\n")

    resultBodyText.delete("1.0", tk.END)
    if jbr.response_headers.get("content-type") == "application/json":
        response_json = json.loads(jbr.response_text)
        for body_key in response_json:
            resultBodyText.insert(tk.END, f"{body_key}: {response_json[body_key]}\n")
    else:
        resultBodyText.insert(tk.END, jbr.response_text)


def add_log(log):
    with log_file_path.open("rt") as file:
        logs = json.load(file)
        logs.append(log)
    with log_file_path.open("wt") as file:
        json.dump(logs, file)
    load_history_entries()


def expire_logs():
    current_time = time()
    EXPIRE_AFTER = 2592000 # Seconds
    with log_file_path.open("rt") as file:
        logs = json.load(file)
        logs_copy = [log for log in logs if current_time <= log["timestamp"] + EXPIRE_AFTER]
    with log_file_path.open("wt") as file:
        json.dump(logs_copy, file)


if not log_file_path.is_file():
    with log_file_path.open("at+") as file:
        file.write("[]")
else:
    try:
        with log_file_path.open("rt") as file:
            json.load(file)
    except json.JSONDecodeError as jde:
        print("Log file is invalid JSON. Issue could be a syntax error or a completely blank file. Fix the log file into valid JSON or delete it and try again.")
        raise SystemExit
expire_logs()
window = tk.Tk()
window.title("JBPURLUI")

row_num = 0

methodLabel = tk.Label(text="Method:")
methodLabel.grid(row=row_num, column=0)
methodComboBox = ttk.Combobox(values=["GET", "POST", "PATCH", "DELETE", "CONNECT", "HEAD", "OPTIONS", "PUT", "TRACE"])
methodComboBox.current(0)
methodComboBox.grid(row=row_num, column=1, padx=5, pady=5, sticky='W')
row_num += 1

urlLabel = tk.Label(text="URL:")
urlLabel.grid(row=row_num, column=0)
urlEntry = tk.Entry(width=50)
urlEntry.grid(row=row_num, column=1, padx=5, pady=5, sticky='W')
row_num += 1

queryParamsLabel = tk.Label(text="Query Parameters:")
queryParamsLabel.grid(row=row_num, column=0)
queryParamsText = tk.Text(width=50, height=5, wrap="none")
queryParamsText.grid(row=row_num, column=1, padx=5, pady=5, sticky='W')
queryParamsComboBox = ttk.Combobox(values=["Line", "Raw"])
queryParamsComboBox.current(0)
queryParamsComboBox.grid(row=row_num, column=2)
row_num += 1

headersLabel = tk.Label(text="Headers:")
headersLabel.grid(row=row_num, column=0)
headersText = tk.Text(width=50, height=5, wrap="none")
headersText.grid(row=row_num, column=1, padx=5, pady=5, sticky='W')
headersComboBox = ttk.Combobox(values=["Line", "Raw"])
headersComboBox.current(0)
headersComboBox.grid(row=row_num, column=2)
headersListBox = tk.Listbox(height=5)
headerPDV = ["content-type: application/json\n", "accept: application/json\n", "authorization: Bearer <token>\n", "user-agent: JBPURLUI/1.0\n", "cache-control: no-cache\n"]
for header in headerPDV:
    headersListBox.insert(tk.END, header)
def write_header(event):
    headersText.insert(tk.END, headersListBox.get(headersListBox.curselection()))
    headersListBox.selection_clear(0, tk.END)
headersListBox.bind('<<ListboxSelect>>', write_header)
headersListBox.grid(row=row_num, column=3)
ttk.Scrollbar(orient="vertical", command=headersListBox.yview).grid(row=row_num, column=4, sticky='ns')
row_num += 1

bodyLabel = tk.Label(text="Body:")
bodyLabel.grid(row=row_num, column=0)
bodyText = tk.Text(width=50, height=5, wrap="none")
bodyText.grid(row=row_num, column=1, padx=5, pady=5, sticky='W')
bodyComboBox = ttk.Combobox(values=["Line", "Raw"])
bodyComboBox.current(0)
bodyComboBox.grid(row=row_num, column=2)
row_num += 1

submitButton = tk.Button(text="Send Request", command=send_request)
submitButton.grid(row=row_num, column=1, padx=5, pady=5)
row_num += 1

resultStatusLabel = tk.Label(text="Result Status Code:")
resultStatusLabel.grid(row=row_num, column=0)
resultStatusText = tk.Text(width=10, height=1, wrap="none")
resultStatusText.grid(row=row_num, column=1, padx=5, pady=5, sticky='W')
row_num += 1

resultHeadersLabel = tk.Label(text="Result Headers:")
resultHeadersLabel.grid(row=row_num, column=0)
resultHeadersText = tk.Text(width=50, height=5, wrap="none")
resultHeadersText.grid(row=row_num, column=1, padx=5, pady=5, sticky='W')
row_num += 1

resultBodyLabel = tk.Label(text="Result Body:")
resultBodyLabel.grid(row=row_num, column=0)
resultBodyText = tk.Text(width=50, height=5, wrap="none")
resultBodyText.grid(row=row_num, column=1, padx=5, pady=5, sticky='W')
row_num += 1

row_num = 0
historyLabel = tk.Label(text="History:")
historyLabel.grid(row=row_num, column=10)
historyListBox = tk.Listbox(width=60, height=5)
def load_history_entries():
    historyListBox.delete(0, tk.END)
    with log_file_path.open("rt") as file:
        logs = json.load(file)
        for log in logs:
            entry = f"{log['request']['method']} - {log['request']['url']} - {log['response']['status_code']} - {log['timestamp']}"
            historyListBox.insert(tk.END, entry)
load_history_entries()
def copy_history(event):
    selection = historyListBox.get(historyListBox.curselection()).split(" - ")[3]
    with log_file_path.open("rt") as file:
        logs = json.load(file)
        for log in logs:
            if str(log["timestamp"]) == selection:
                urlEntry.delete(0, tk.END)
                urlEntry.insert(tk.END, log["request"]["url"])

                methodComboBox.set(log["request"]["method"])

                queryParamsText.delete("1.0", tk.END)
                for key in log["request"]["query_params"]:
                    queryParamsText.insert(tk.END, f"{key}: {log['request']['query_params'][key]}\n")
                queryParamsComboBox.set("Line")

                headersText.delete("1.0", tk.END)
                for key in log["request"]["headers"]:
                    headersText.insert(tk.END, f"{key}: {log['request']['headers'][key]}\n")
                headersComboBox.set("Line")

                bodyText.delete("1.0", tk.END)
                if log["request"]["headers"].get("content-type") == "application/json":
                    for key in log["request"]["body"]:
                        bodyText.insert(tk.END, f"{key}: {log['request']['body'][key]}\n")
                    bodyComboBox.set("Line")
                else:
                    if log["request"]["body"]:
                        bodyText.insert(tk.END, log["request"]["body"])
                        bodyComboBox.set("Raw")

                resultStatusText.delete("1.0", tk.END)
                resultStatusText.insert(tk.END, str(log["response"]["status_code"]))

                resultHeadersText.delete("1.0", tk.END)
                for header_key in log["response"]["headers"]:
                    resultHeadersText.insert(tk.END, f"{header_key}: {log['response']['headers'][header_key]}\n")

                resultBodyText.delete("1.0", tk.END)
                if log["response"]["headers"].get("content-type") == "application/json":
                    for body_key in log["response"]["text"]:
                        resultBodyText.insert(tk.END, f"{body_key}: {log['response']['body'][body_key]}\n")
                else:
                    if log["response"]["text"]:
                        resultBodyText.insert(tk.END, log["response"]["text"])
                
                break

historyListBox.bind('<<ListboxSelect>>', copy_history)
historyListBox.grid(row=row_num, column=11, padx=0, pady=5, sticky='W')
ttk.Scrollbar(orient="vertical", command=historyListBox.yview).grid(row=row_num, column=12, sticky='ns')
row_num += 1

window.mainloop()