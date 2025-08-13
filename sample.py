import streamlit as st
import pandas as pd
from bs4 import BeautifulSoup
from collections import Counter

def parse_localities_from_html(html_content):
    soup = BeautifulSoup(html_content, "html.parser")
    rows = soup.find_all("tr")
    localities = []
    for row in rows:
        cells = row.find_all("td")
        if not cells:
            continue
        locality_cell = None
        for cell in cells:
            if cell.get("data-th") and cell.get("data-th").strip().lower() == "locality":
                locality_cell = cell
                break
        if locality_cell:
            locality_text = locality_cell.get_text(separator=" ", strip=True)
            if locality_text:
                localities.append(locality_text)
    return Counter(localities)

def process_employees_from_lines(lines):
    results = []
    i = 0
    while i < len(lines):
        employee_name = lines[i].strip()
        i += 1
        if i >= len(lines):
            break
        html_content = lines[i].strip()
        i += 1
        counts = parse_localities_from_html(html_content)
        for locality, count in counts.items():
            results.append({"Employee": employee_name, "Locality": locality, "Count": count})
    return pd.DataFrame(results)

st.title("Employee Locality Counter")

uploaded_file = st.file_uploader("Upload your .txt file", type=["txt"])
if uploaded_file is not None:
    lines = uploaded_file.read().decode("utf-8").splitlines()
    df = process_employees_from_lines(lines)
    st.write("### Results")
    st.dataframe(df)
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button("Download as CSV", csv, "employee_locality_counts.csv", "text/csv")