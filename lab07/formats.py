import json

def csv_to_records(text: str) -> list[dict]:
    lines = [line for line in text.splitlines() if line.strip()]
    if not lines:
        return []
    first_line, *rest_lines = lines
    headers = [h.strip() for h in first_line.split(",")]
    records = []
    for line in rest_lines:
        values = [v.strip() for v in line.split(",")]
        record = {}
        for i, header in enumerate(headers):
            record[header] = values[i] if i < len(values) else ""
        records.append(record)
    return records

def _parse_yaml_scalar(val: str):
    val = val.strip()
    lower = val.lower()
    if lower in ("true", "yes"):
        return True
    if lower in ("false", "no"):
        return False
    if "_" not in val and lower not in ("nan", "inf", "+inf", "-inf", "infinity", "+infinity", "-infinity"):
        try:
            return int(val)
        except ValueError:
            pass
        try:
            return float(val)
        except ValueError:
            pass
    return val

def parse_settings(lines: list[str]) -> dict:
    result = {}
    current_list_key = None
    for raw_line in lines:
        before_comment, *_ = raw_line.split("#", 1)
        line = before_comment.strip()
        if not line:
            continue
        if line.startswith("- "):
            if current_list_key is not None:
                result[current_list_key].append(line[2:].strip())
        elif line == "-":
            if current_list_key is not None:
                result[current_list_key].append("")
        elif ":" in line:
            key, val = line.split(":", 1)
            key = key.strip()
            val = val.strip()
            if val == "":
                result[key] = []
                current_list_key = key
            else:
                result[key] = _parse_yaml_scalar(val)
                current_list_key = None
    return result

def merge_by_key(rows: list[dict], extra: dict, key: str = "id") -> list[dict]:
    merged = []
    for row in rows:
        new_row = {}
        row_id = row.get(key)
        if row_id is not None and str(row_id) in extra:
            new_row.update(extra[str(row_id)])
        elif row_id in extra:
            new_row.update(extra[row_id])
        new_row.update(row)
        merged.append(new_row)
    return merged

def records_to_json(records: list[dict]) -> str:
    return json.dumps(records, ensure_ascii=False, sort_keys=True, indent=2)
