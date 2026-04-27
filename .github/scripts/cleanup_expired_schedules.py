import os
import yaml
from datetime import datetime
import glob

TEMPLATE_DIR = "template"

def parse_vn_date(date_str: str):
    try:
        return datetime.strptime(date_str.strip(), "%d/%m/%Y").date()
    except ValueError:
        raise ValueError(f"Invalid date format (expected dd/mm/yyyy): {date_str}")

def is_file_expired(file_path: str) -> bool:
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        if not data or not isinstance(data, list):
            print(f"Skip {file_path} (not a list of schedules)")
            return False

        today = datetime.now().date()
        all_days_past = True

        for schedule in data:
            if not isinstance(schedule, dict):
                continue

            days = schedule.get("day")
            if not days or not isinstance(days, list):
                continue

            for d_str in days:
                try:
                    d = parse_vn_date(d_str)
                    if d >= today:
                        all_days_past = False
                        break  
                except ValueError as e:
                    print(f"Warning: {file_path} - {e}")

            if not all_days_past:
                break

        return all_days_past

    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return False  

def main():
    if not os.path.exists(TEMPLATE_DIR):
        print(f"Folder {TEMPLATE_DIR} does not exist.")
        return

    yaml_files = glob.glob(f"{TEMPLATE_DIR}/**/*.yaml", recursive=True) + \
                 glob.glob(f"{TEMPLATE_DIR}/**/*.yml", recursive=True)

    print(f"Found {len(yaml_files)} YAML files.")

    deleted_count = 0
    files_to_delete = []

    for file_path in yaml_files:
        if is_file_expired(file_path):
            print(f"EXPIRED → will delete: {file_path}")
            files_to_delete.append(file_path)
            deleted_count += 1
        else:
            print(f"Keep: {file_path}")

    for file_path in files_to_delete:
        try:
            os.remove(file_path)
            print(f"Deleted: {file_path}")
        except Exception as e:
            print(f"Failed to delete {file_path}: {e}")

    print(f"\nComplete! Expired {deleted_count} files.")

if __name__ == "__main__":
    main()