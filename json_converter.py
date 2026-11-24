import csv
import json
import os


def convert_csv_to_json(
    filename,
    card_id="",
    card_name="",
    arcana_type="major_arcana",  # "major_arcana", "wands", "pentacles", "cups", "swords"
    anchor_col=15,
    anchor_row=15,
    keywords=None,
    upright="",
    reversed_meaning="",
):
  if not filename.endswith(".csv"):
    csv_filename = f"{filename}.csv"
  else:
    csv_filename = filename

  base_name = os.path.splitext(csv_filename)[0]
  script_dir = os.path.dirname(os.path.abspath(__file__))

  if not card_id:
    clean_name = base_name.split("-")[-1].strip()
    card_id = clean_name.lower().replace(" ", "_")

  # Xác định thư mục xuất file và đường dẫn tương đối cho index.json
  data_dir = os.path.join(script_dir, "data")
  if arcana_type == "major_arcana":
    output_folder = os.path.join(data_dir, "major_arcana")
    relative_card_path = f"major_arcana/{card_id}.json"
  else:
    output_folder = os.path.join(data_dir, "minor_arcana", arcana_type)
    relative_card_path = f"minor_arcana/{arcana_type}/{card_id}.json"

  os.makedirs(output_folder, exist_ok=True)

  input_path = os.path.join(script_dir, "csv", csv_filename)
  output_path = os.path.join(output_folder, f"{card_id}.json")

  pattern_rows = []
  with open(input_path, "r", encoding="utf-8") as file:
    data = csv.reader(file)
    for row in data:
      line = "".join(cell.strip() if cell.strip() != "" else "." for cell in row)
      if line:
        pattern_rows.append(line)

  card_data = {
      "id": card_id,
      "name": card_name if card_name else base_name,
      "anchorCol": anchor_col,
      "anchorRow": anchor_row,
      "keywords": keywords if keywords is not None else [],
      "meaning": {"upright": upright, "reversed": reversed_meaning},
      "pattern": pattern_rows,
  }

  with open(output_path, "w", encoding="utf-8") as json_file:
    json.dump(card_data, json_file, ensure_ascii=False, indent=2)

  print(f"Exported at {output_path}")

  # Tự động cập nhật vào data/index.json
  update_index_json(data_dir, arcana_type, relative_card_path)


def update_index_json(data_dir, arcana_type, relative_card_path):
  index_path = os.path.join(data_dir, "index.json")

  if os.path.exists(index_path):
    with open(index_path, "r", encoding="utf-8") as f:
      index_data = json.load(f)
  else:
    index_data = {
        "palette": [],
        "items": {},
        "cards": {
            "major_arcana": [],
            "minor_arcana": {
                "wands": [],
                "pentacles": [],
                "cups": [],
                "swords": [],
            },
        },
    }

  cards_section = index_data.setdefault("cards", {})

  if arcana_type == "major_arcana":
    target_list = cards_section.setdefault("major_arcana", [])
  else:
    minor_section = cards_section.setdefault("minor_arcana", {})
    target_list = minor_section.setdefault(arcana_type, [])

  if relative_card_path not in target_list:
    target_list.append(relative_card_path)
    with open(index_path, "w", encoding="utf-8") as f:
      json.dump(index_data, f, ensure_ascii=False, indent=2)
    print(f"Added '{relative_card_path}' to {index_path}")
  else:
    print(f"'{relative_card_path}' already exists in {index_path}")


# Ví dụ chạy thử
convert_csv_to_json(
    filename="THE WITCH - THE CHARIOT",
    card_id="the_chariot",
    card_name="VII. The Chariot",
    arcana_type="major_arcana",
    keywords=[],
    upright="",
    reversed_meaning="",
)