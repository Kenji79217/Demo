import os
import traceback


def handle_test_failure(e, page, current_file, report_dir=None):
    base = os.path.basename(current_file)
    name_only = os.path.splitext(base)[0]
    case_id = name_only.split("_")[0]

    output_dir = report_dir if report_dir else os.path.join(os.path.dirname(current_file), "report")
    os.makedirs(output_dir, exist_ok=True)

    fail_img_filename = os.path.join(output_dir, f"{case_id}_FAIL_{name_only}.png")
    report_filename = os.path.join(output_dir, f"{case_id}_FAIL_Report.html")

    page.screenshot(path=fail_img_filename)

    error_trace = traceback.format_exc()
    print("❌ 測試失敗：")
    print(error_trace)

    with open(report_filename, "w", encoding="utf-8") as f:
        f.write(f"<html><head><meta charset='utf-8'><title>{case_id}</title></head><body>")
        f.write(f"<h2>❌ 測試失敗報告 - {name_only}</h2>")
        f.write("<p><strong>錯誤訊息：</strong></p>")
        f.write(f"<pre>{error_trace}</pre>")
        f.write("<p><strong>當下截圖：</strong></p>")
        f.write(f"<img src='{fail_img_filename}' width='400'>")
        f.write("</body></html>")

    raise e
